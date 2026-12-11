"""One-card recovery contracts using synthetic SQLite boards only."""
import contextlib
import importlib.util
import inspect
from typing import Any
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    from hermes_cli import kanban_db as installed_native
    native: Any = installed_native
except ImportError:
    native = None

PACKAGE = Path(__file__).resolve().parents[2] / 'skill'
SCRIPT = PACKAGE / 'skills/brownfield-feature-planning/scripts/recover_triage.py'


@unittest.skipIf(native is None, 'Installed Hermes Python required for native recovery tests')
class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.is_file(), 'Ship the reusable recovery script')
        assert native is not None
        spec = importlib.util.spec_from_file_location('recover_triage', SCRIPT)
        assert spec is not None and spec.loader is not None
        self.recovery = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.recovery)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / 'synthetic.db'
        try:
            native._assert_not_delegated_child_mutation(self.db)
        except PermissionError:
            # Denial tests need only the base fixture, not fenced migrations.
            pass
        else:
            native.init_db(self.db)
        self.conn = sqlite3.connect(self.db)
        self.conn.row_factory = sqlite3.Row
        self.addCleanup(self.conn.close)
        self.conn.executescript(native.SCHEMA_SQL)
        # Isolate optional external lifecycle hooks, never the native DB guard.
        hooks = patch.object(native, '_fire_kanban_lifecycle_hook')
        hooks.start()
        self.addCleanup(hooks.stop)
        self.card('target', 'triage')
        self.card('child', 'todo')
        self.conn.execute('INSERT INTO task_links VALUES (?, ?)', ('target', 'child'))
        self.conn.commit()

    def card(self, task, status, run=None):
        self.conn.execute('INSERT INTO tasks (id, title, body, assignee, status, created_at, '
                          'current_run_id, consecutive_failures, block_kind, block_recurrences) '
                          'VALUES (?, ?, ?, ?, ?, 1, ?, 3, ?, 2)',
                          (task, 'Exact title', 'Exact body', 'fixture-coder', status, run, 'capability'))
        self.conn.commit()

    def row(self, task='target'):
        return dict(self.conn.execute('SELECT * FROM tasks WHERE id = ?', (task,)).fetchone())

    def run_recovery(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = self.recovery.main(['--db', str(self.db), '--task-id', 'target',
                                         '--planner-profile', 'fixture-planner'])
        return result, json.loads(output.getvalue())

    def require_native_mutation(self):
        try:
            native._assert_not_delegated_child_mutation(self.db)
        except PermissionError as error:
            self.skipTest(str(error))

    def test_missing_nontriage_and_active_run_refuse_without_mutation(self):
        for status, run in [('ready', None), ('triage', 7)]:
            with self.subTest(status=status, run=run):
                self.conn.execute('UPDATE tasks SET status = ?, current_run_id = ? WHERE id = ?',
                                  (status, run, 'target'))
                self.conn.commit()
                before = self.conn.iterdump()
                before = list(before)
                with self.assertRaisesRegex(RuntimeError, 'Reinspect'):
                    self.run_recovery()
                self.assertEqual(list(self.conn.iterdump()), before)
        self.conn.execute('DELETE FROM tasks WHERE id = ?', ('target',))
        self.conn.commit()
        with self.assertRaisesRegex(RuntimeError, 'Reinspect'):
            self.run_recovery()

    def test_wrong_path_does_not_create_database(self):
        self.db = self.db.parent / 'missing.db'
        with self.assertRaises(FileNotFoundError):
            self.run_recovery()
        self.assertFalse(self.db.exists())

    def test_native_denial_propagates_without_sql_fallback(self):
        before = self.row()
        signature = inspect.signature(native.specify_triage_task)
        with patch.object(native, 'specify_triage_task', side_effect=PermissionError('guard denied')) as denied:
            # Keep the actual signature when simulating an execution guard.
            denied.__signature__ = signature
            with self.assertRaisesRegex(PermissionError, 'guard denied'):
                self.run_recovery()
        self.assertEqual(self.row(), before)

    def test_delegation_guard_denial_leaves_synthetic_board_unchanged(self):
        try:
            native._assert_not_delegated_child_mutation(self.db)
        except PermissionError:
            before = list(self.conn.iterdump())
            with self.assertRaisesRegex(PermissionError, 'delegate_task child contexts'):
                self.run_recovery()
            self.assertEqual(list(self.conn.iterdump()), before)
        else:
            self.skipTest('No delegation fence in this process')

    def test_signature_drift_refuses_before_transition(self):
        def incompatible(conn, task_id, *, force=False):
            raise AssertionError('Do not call a changed API')
        with patch.object(native, 'specify_triage_task', incompatible):
            with self.assertRaisesRegex(RuntimeError, 'signature'):
                self.run_recovery()
        self.assertEqual(self.row()['status'], 'triage')

    def test_cli_uses_explicit_db_despite_inherited_board_override(self):
        self.require_native_mutation()
        import os
        wrong = self.db.parent / 'wrong.db'
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), '--db', str(self.db),
                                 '--task-id', 'target', '--planner-profile', 'fixture-planner'],
                                env=dict(os.environ, HERMES_KANBAN_DB=str(wrong)),
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['task']['status'], 'ready')
        self.assertFalse(wrong.exists())

    def execution_fixture(self):
        """Initial synthetic state only; recovery itself always uses native APIs."""
        self.conn.execute('UPDATE tasks SET status = ?, block_kind = NULL, '
                          "block_recurrences = 0, consecutive_failures = 0, "
                          "completion_contract = 'local-only' WHERE id = ?",
                          ('ready', 'target'))
        self.conn.commit()

    def enter_review(self, reviewer='fixture-reviewer'):
        self.execution_fixture()
        coder = native.claim_task(self.conn, 'target', claimer='fixture-coder')
        self.assertIsNotNone(coder)
        self.assertTrue(native.request_review(self.conn, 'target', summary='Candidate checked',
                                              reviewer=reviewer,
                                              expected_run_id=coder.current_run_id))
        claimed = native.claim_review_task(self.conn, 'target', claimer=reviewer)
        self.assertIsNotNone(claimed)
        return claimed.current_run_id

    def check_legacy_parked_review_migration(self, triaged):
        self.require_native_mutation()
        run = self.enter_review('fixture-planner')
        handoff = self.conn.execute(
            "SELECT payload FROM task_events WHERE kind = 'review_requested' ORDER BY id DESC LIMIT 1").fetchone()[0]
        attempts = native.BLOCK_RECURRENCE_LIMIT if triaged else 1
        for number in range(1, attempts + 1):
            self.assertTrue(native.block_task(self.conn, 'target', kind='needs_input',
                                             reason=f'Legacy customer question {number}', expected_run_id=run))
            native.add_comment(self.conn, 'target', 'fixture-planner', f'Scoped answer {number}; continue Coder')
            self.assertIsNone(self.row()['current_run_id'])
            if number == native.BLOCK_RECURRENCE_LIMIT:
                self.assertTrue(self.run_recovery()[1]['specified'])
            else:
                self.assertTrue(native.unblock_task(self.conn, 'target'))
            self.assertEqual(self.row()['status'], 'review')
            self.assertEqual(self.row()['assignee'], 'fixture-planner')
            if number < attempts:
                run = native.claim_review_task(self.conn, 'target', claimer='fixture-planner').current_run_id
        # Clarification is resolved and implementation continuation is required.
        # Reopen is not the operation for a still-pending independent verdict.
        before = self.row()
        if triaged:
            self.card('parent', 'blocked')
            self.conn.execute('INSERT INTO task_links VALUES (?, ?)', ('parent', 'target'))
            self.conn.commit()
        self.assertTrue(native.reopen_review_task(self.conn, 'target'))
        after = self.row()
        self.assertEqual(after['status'], 'todo' if triaged else 'ready')
        self.assertEqual(after['assignee'], 'fixture-coder')
        self.assertEqual(after['block_recurrences'], before['block_recurrences'])
        self.assertEqual(after['consecutive_failures'], before['consecutive_failures'])
        self.assertEqual(self.conn.execute(
            "SELECT payload FROM task_events WHERE kind = 'review_requested' ORDER BY id DESC LIMIT 1").fetchone()[0], handoff)
        self.assertEqual(self.row('child')['status'], 'todo')
        comments = [r[0] for r in self.conn.execute('SELECT body FROM task_comments WHERE task_id = ?', ('target',))]
        self.assertIn(f'Scoped answer {attempts}; continue Coder', comments)
        snapshot = list(self.conn.iterdump())
        self.assertFalse(native.reopen_review_task(self.conn, 'target'))
        self.assertEqual(list(self.conn.iterdump()), snapshot)
        if triaged:
            self.assertIsNone(native.claim_task(self.conn, 'target', claimer='fixture-coder'))
        else:
            coder = native.claim_task(self.conn, 'target', claimer='fixture-coder')
            self.assertTrue(native.request_review(self.conn, 'target', summary='Candidate after legacy clarification',
                                                 reviewer='fixture-reviewer', expected_run_id=coder.current_run_id))
            self.assertEqual(self.row()['assignee'], 'fixture-reviewer')
            self.assertEqual(self.row()['status'], 'review')

    def test_request_changes_reapplies_parent_gate_and_rejects_stale_owner(self):
        self.require_native_mutation()
        review_run = self.enter_review()
        snapshot = list(self.conn.iterdump())
        ok, reason = native.request_changes(self.conn, 'target', reason='Question', expected_run_id=review_run + 1)
        self.assertFalse(ok)
        self.assertIn('run_id mismatch', reason)
        self.assertEqual(list(self.conn.iterdump()), snapshot)
        # New upstream prerequisite is fixture input, not recovery bypass.
        self.card('parent', 'blocked')
        self.conn.execute('INSERT INTO task_links VALUES (?, ?)', ('parent', 'target'))
        self.conn.commit()
        self.assertEqual(native.request_changes(self.conn, 'target', reason='Question', expected_run_id=review_run),
                         (True, 'fixture-coder'))
        self.assertEqual(self.row()['status'], 'todo')
        self.assertIsNone(native.claim_task(self.conn, 'target', claimer='fixture-coder'))

    def check_review_interruption(self, recover_triage):
        self.require_native_mutation()
        review_run = self.enter_review()
        attempts = native.BLOCK_RECURRENCE_LIMIT if recover_triage else 1
        for number in range(1, attempts + 1):
            self.assertTrue(native.block_task(self.conn, 'target', kind='capability',
                                             reason=f'Review capability interruption {number}',
                                             expected_run_id=review_run))
            if self.row()['status'] == 'triage':
                self.assertTrue(self.run_recovery()[1]['specified'])
            else:
                self.assertTrue(native.unblock_task(self.conn, 'target'))
            self.assertEqual(self.row()['status'], 'review')
            self.assertEqual(self.row()['assignee'], 'fixture-reviewer')
            resumed = native.claim_review_task(self.conn, 'target', claimer='fixture-reviewer')
            self.assertIsNotNone(resumed)
            review_run = resumed.current_run_id
        handoff = json.loads(self.conn.execute(
            'SELECT payload FROM task_events WHERE task_id = ? AND kind = ? ORDER BY id DESC LIMIT 1',
            ('target', 'review_requested')).fetchone()[0])
        self.assertEqual(handoff['implementer'], 'fixture-coder')
        self.assertEqual(handoff['reviewer'], 'fixture-reviewer')
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM task_events WHERE kind = ?',
                                           ('changes_requested',)).fetchone()[0], 0)

    def test_active_claim_and_done_are_not_recovered_again(self):
        self.require_native_mutation()
        review_run = self.enter_review()
        snapshot = list(self.conn.iterdump())
        with self.assertRaisesRegex(RuntimeError, 'Reinspect'):
            self.run_recovery()
        self.assertFalse(native.unblock_task(self.conn, 'target'))
        self.assertEqual(list(self.conn.iterdump()), snapshot)
        metadata = {'review_outcome': 'approved', 'reviewer_checks': ['synthetic state checks'],
                    'reviewed_commit': 'a' * 40}
        self.assertTrue(native.complete_task(self.conn, 'target', summary='Exact candidate approved',
                                            metadata=metadata, expected_run_id=review_run))
        self.assertEqual(self.row()['status'], 'done')
        self.assertEqual(self.row('child')['status'], 'ready')
        run = self.conn.execute('SELECT metadata FROM task_runs WHERE id = ?', (review_run,)).fetchone()
        self.assertEqual(json.loads(run[0]), metadata)
        snapshot = list(self.conn.iterdump())
        with self.assertRaisesRegex(RuntimeError, 'Reinspect'):
            self.run_recovery()
        self.assertFalse(native.unblock_task(self.conn, 'target'))
        self.assertIsNone(native.claim_task(self.conn, 'target', claimer='fixture-coder'))
        self.assertEqual(list(self.conn.iterdump()), snapshot)


if __name__ == '__main__':
    unittest.main()
