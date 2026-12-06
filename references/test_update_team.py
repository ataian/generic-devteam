"""Isolated updater contracts. No live Hermes calls or profile writes."""
from typing import Any
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import update_team as u


class UpdaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The fixture uses real local files and a real Git repository.
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        directory = Path(tmp.name)
        cls.root = directory / 'test'
        cls.root.mkdir(mode=0o700)
        cls.repo = cls.root / 'maker'
        cls.repo.mkdir()
        cls.image = directory / 'image'
        cls.image.mkdir()
        original = Path(__file__).resolve().parents[1]
        for name in ['templates', 'skills', 'references']:
            shutil.copytree(original / name, cls.repo / name, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy(original / 'manifest.json', cls.repo)
        shutil.copy(original / 'SKILL.md', cls.repo)
        cls.git('init', '-q')
        cls.git('config', 'user.name', 'Fixture')
        cls.git('config', 'user.email', 'fixture@example.invalid')
        cls.commit('fixture baseline')
        cls.base = cls.git('rev-parse', 'HEAD').strip()
        cls.repo_modes = {
            path: u.file_mode(path) for path in cls.repo.rglob('*')
            if '.git' not in path.relative_to(cls.repo).parts and not path.is_symlink()
        }
        shutil.copytree(cls.repo / '.git', cls.image / '.git')
        cls.build_home_image()

    @classmethod
    def build_home_image(cls):
        roles = {}
        for role in ['planner', 'coder', 'reviewer', 'team-codex']:
            home = (cls.root / 'coder/devteam/user-home' if role == 'team-codex'
                    else cls.root / role)
            home.mkdir(mode=0o700, parents=True)
            roles[role] = {'id': 'fixture-' + role, 'home': str(home)}
        cls.home = Path(roles['planner']['home'])
        cls.state = cls.home / 'devteam'
        cls.state.mkdir(mode=0o700)
        values = {key: 'medium' if 'REASONING' in key else 'sample' for key in [
            'PLANER_NAME', 'CODER_NAME', 'REVIEWER_NAME', 'PROJECT_NAME',
            'HINDSIGHT_BANK_NAME', 'KANBAN_BOARD_NAME', 'CODER_PROFILE', 'REVIEWER_PROFILE',
            'CODEX_REASONING_DEFAULT', 'CODEX_REASONING_MAX', 'ROLE_REASONING_DEFAULT', 'ROLE_REASONING_HIGH']}
        values['PLANNER_PROFILE'] = roles['planner']['id']
        values['PROJECT_DIR'] = "/synthetic/client's workspace"
        values['REPOSITORY_ROOTS'] = "Planning: /synthetic/plans; implementation: /synthetic/client's workspace/code"
        values['CODER_PROFILE'] = roles['coder']['id']
        values['REVIEWER_PROFILE'] = roles['reviewer']['id']
        values['CODEX_BINARY'] = '/synthetic/bin/codex'
        values['CODEX_PROCESS_HOME'] = roles['team-codex']['home']
        values['CODEX_HOME'] = str(Path(roles['coder']['home']) / 'devteam/codex-home')
        values['CODEX_MODEL'] = 'fixture-model'
        cls.codex_config = Path(values['CODEX_HOME']) / 'config.toml'
        cls.codex_config.parent.mkdir(parents=True, exist_ok=True)
        cls.codex_config.write_bytes(
            b'model = "fixture-model"\nmodel_reasoning_effort = "medium"\n'
            b'[plugins.fixture]\nenabled = true\n')
        cls.codex_config.chmod(0o600)
        # Synthetic demonstration password; never a real credential.
        values['DEMO_PASSWORD'] = 'Synthetic-Demo-Passphrase-9'
        bindings = {'board': 'sample', 'roles': roles, 'triage_recovery': {
            'python': '/synthetic/python',
            'script': str(cls.home / 'skills/brownfield-feature-planning/scripts/recover_triage.py'),
            'db': str(cls.root / "board with 'quotes'.db"),
            'planner_profile': roles['planner']['id']}}
        record = {'confirmed_values': values, 'confirmed_bindings': bindings}
        (cls.state / 'setup.md').write_text('```json\n' + json.dumps(record) + '\n```\n')
        (cls.state / 'setup.md').chmod(0o600)
        for entry in u.desired(cls.repo, cls.base, roles, values, bindings=bindings):
            path = Path(entry['target'])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(entry['content'])
            path.chmod(entry['mode'])
        # Render at the paths used by every test, then save pristine home trees.
        for name in ('planner', 'coder', 'reviewer'):
            (cls.root / name).rename(cls.image / name)

    def setUp(self):
        self.addCleanup(self.restore_fixture)
        for name in ('planner', 'coder', 'reviewer'):
            shutil.copytree(self.image / name, self.root / name)
        self.bindings = u.setup_data(self.state)['confirmed_bindings']
        self.roles = self.bindings['roles']

    @classmethod
    def restore_fixture(cls):
        for path in cls.root.iterdir():
            if path == cls.repo:
                continue
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
        # Replace Git metadata before resetting so even unreachable fetched objects are discarded.
        git_dir = cls.repo / '.git'
        shutil.rmtree(git_dir)
        shutil.copytree(cls.image / '.git', git_dir)
        git_paths = cls.git('rev-parse', '--path-format=absolute', '--git-common-dir',
                            '--git-path', 'index', '--git-path', 'objects').splitlines()
        if [Path(path).resolve() for path in git_paths] != [git_dir, git_dir / 'index', git_dir / 'objects']:
            raise RuntimeError('Fixture reset requires fixture-local Git metadata')
        cls.git('reset', '--hard', '-q', cls.base)
        cls.git('clean', '-ffdxq')
        for path, mode in cls.repo_modes.items():
            if u.file_mode(path) != mode:
                path.chmod(mode)

    @classmethod
    def git(cls, *args):
        return subprocess.check_output(
            ['git', '-C', str(cls.repo), '--git-dir=.git', '--work-tree=.', *args], text=True)

    @classmethod
    def commit(cls, message):
        cls.git('add', '.')
        cls.git('commit', '-qm', message)

    def initialize(self, legacy=False):
        return u.initialize(self.repo, self.home, 'fixture-team', self.roles, legacy=legacy)

    def assert_no_installation_baseline(self):
        self.assertFalse((self.state / 'installation.json').exists())
        self.assertFalse((self.state / 'baselines').exists())

    def change_codex_setup_value(self, key, value, *, render_coder=False):
        setup = u.setup_data(self.state)
        values = setup['confirmed_values']
        if value is None:
            del values[key]
        else:
            values[key] = value
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        if render_coder:
            for entry in u.desired(self.repo, self.base, self.roles, values, bindings=self.bindings):
                if entry['role'] == 'coder' and Path(entry['target']).name == 'SOUL.md':
                    Path(entry['target']).write_bytes(entry['content'])

    def test_codex_readback_cli_rejects_missing_top_level_settings(self):
        config = b'[plugins.fixture]\nenabled = true\n'
        self.codex_config.write_bytes(config)
        delivered = {e['target']: Path(e['target']).read_bytes() for e in
                     u.desired(self.repo, self.base, self.roles,
                               u.setup_data(self.state)['confirmed_values'], bindings=self.bindings)}
        result = subprocess.run([sys.executable, '-B', u.__file__, '--repo', str(self.repo),
                                 'init', '--home', str(self.home), '--team-id', 'fixture-team'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, 'init accepted missing Codex settings')
        self.assertIn('Team-Codex model missing', result.stderr)
        self.assertIn(str(self.codex_config), result.stderr)
        self.assert_no_installation_baseline()
        self.assertEqual(self.codex_config.read_bytes(), config)
        self.assertEqual({p: Path(p).read_bytes() for p in delivered}, delivered)

    def test_codex_readback_rejects_wrong_saved_values(self):
        good = self.codex_config.read_bytes()
        for config, message in (
            (good.replace(b'fixture-model', b'other-model'), 'Team-Codex model missing'),
            (good.replace(b'"medium"', b'"high"'), 'Team-Codex model_reasoning_effort missing'),
            (good.replace(b'model_reasoning_effort = "medium"\n', b''),
             'Team-Codex model_reasoning_effort missing'),
            (b'[profiles.fixture]\n' + good, 'Team-Codex model missing'),
            (good.replace(b'"fixture-model"', b'123'), 'Team-Codex model missing'),
        ):
            with self.subTest(config=config):
                self.codex_config.write_bytes(config)
                with self.assertRaisesRegex(ValueError, message) as failure:
                    self.initialize()
                self.assertIn(str(self.codex_config), str(failure.exception))
                self.assertNotIn('other-model', str(failure.exception))
                self.assert_no_installation_baseline()

    def test_codex_readback_rejects_missing_confirmed_model(self):
        self.change_codex_setup_value('CODEX_MODEL', None)
        with self.assertRaisesRegex(ValueError, 'Missing or invalid confirmed CODEX_MODEL'):
            self.initialize()
        self.assert_no_installation_baseline()

    def test_codex_readback_rejects_blank_confirmed_effort(self):
        self.change_codex_setup_value('CODEX_REASONING_DEFAULT', ' ')
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()

    def test_codex_readback_rejects_missing_or_invalid_toml(self):
        for content, message in ((None, 'Missing required file'),
                                 (b'\xff', 'Invalid Team-Codex TOML'),
                                 (b'model = [ # fixture-private-content', 'Invalid Team-Codex TOML')):
            with self.subTest(content=content):
                if content is None:
                    self.codex_config.unlink()
                else:
                    self.codex_config.write_bytes(content)
                with self.assertRaisesRegex(ValueError, message) as failure:
                    self.initialize()
                self.assertIn(str(self.codex_config), str(failure.exception))
                self.assertNotIn('fixture-private-content', str(failure.exception))
                self.assert_no_installation_baseline()

    def test_codex_readback_propagates_config_read_failure_before_writes(self):
        original_read = u.read

        def read(path):
            if Path(path) == self.codex_config:
                raise PermissionError('Unreadable fixture config: ' + str(path))
            return original_read(path)

        with patch.object(u, 'read', side_effect=read):
            with self.assertRaises(PermissionError) as failure:
                self.initialize()
        self.assertIn(str(self.codex_config), str(failure.exception))
        self.assert_no_installation_baseline()

    def test_codex_readback_ignores_ambient_config_homes(self):
        ambient = self.root / 'ambient'
        for home in (ambient, ambient / '.codex', Path(self.roles['team-codex']['home'])):
            home.mkdir(exist_ok=True)
            (home / 'config.toml').write_bytes(self.codex_config.read_bytes())
        self.codex_config.write_bytes(b'model = "wrong-model"\nmodel_reasoning_effort = "medium"\n')
        with patch.dict(os.environ, HOME=str(ambient), CODEX_HOME=str(ambient)):
            with self.assertRaisesRegex(ValueError, 'Team-Codex model missing') as failure:
                self.initialize()
        self.assertIn(str(self.codex_config), str(failure.exception))
        self.assert_no_installation_baseline()

    def test_codex_readback_rejects_relocated_and_symlinked_config(self):
        foreign = self.root / 'other-codex-home'
        foreign.mkdir()
        (foreign / 'config.toml').write_bytes(self.codex_config.read_bytes())
        self.change_codex_setup_value('CODEX_HOME', str(foreign), render_coder=True)
        with self.assertRaisesRegex(ValueError, 'CODEX_HOME must match the team config home'):
            self.initialize()
        self.assert_no_installation_baseline()
        self.change_codex_setup_value('CODEX_HOME', str(self.codex_config.parent), render_coder=True)
        self.codex_config.unlink()
        self.codex_config.symlink_to(foreign / 'config.toml')
        with self.assertRaisesRegex(ValueError, 'Symlink rejected') as failure:
            self.initialize()
        self.assertIn(str(self.codex_config), str(failure.exception))
        self.assert_no_installation_baseline()

    def test_codex_readback_retry_preserves_unmanaged_config(self):
        self.change_codex_setup_value('CODEX_REASONING_MAX', 'high', render_coder=True)
        correct = (self.codex_config.read_bytes() +
                   b'[model_providers.fixture]\nname = "fixture"\n')
        self.codex_config.write_bytes(correct.replace(b'"medium"', b'"high"'))
        with self.assertRaisesRegex(ValueError, 'Team-Codex model_reasoning_effort missing'):
            self.initialize()
        self.assert_no_installation_baseline()
        self.codex_config.write_bytes(correct)
        record = self.initialize()
        self.assertTrue((self.state / 'installation.json').is_file())
        self.assertTrue((self.state / 'baselines').is_dir())
        self.assertNotIn(str(self.codex_config), {entry['target'] for entry in record['managed']})
        self.assertEqual(self.codex_config.read_bytes(), correct)
        self.assertEqual(u.file_mode(self.codex_config), 0o600)

    def change(self, relative='skills/brownfield-feature-planning/SKILL.md', text='\nNew upstream instruction.\n'):
        path = self.repo / relative
        path.write_text(path.read_text() + text)
        self.commit('new upstream')

    def proposal(self):
        return u.prepare(self.repo, self.home, 'HEAD')

    def paragraph_fixture(self):
        self.enterContext(patch.object(u, 'activity', return_value={'state': 'unknown', 'visible_pids': []}))
        relative = 'skills/brownfield-feature-planning/SKILL.md'
        pristine = b'Alpha\r\n\r\nBeta\r\n\r\nOmega\r\n'
        target = self.home / relative
        (self.repo / relative).write_bytes(pristine)
        target.write_bytes(pristine)
        self.commit('fixture with stable paragraph anchors')
        return target, self.initialize()

    def test_local_addition_is_reported_as_absorb_candidate(self):
        target, record = self.paragraph_fixture()
        local = b'Alpha\r\n\r\nSite note.\r\n\r\nBeta\r\n\r\nOmega\r\n'
        target.write_bytes(local)

        proposal = json.loads(self.proposal().read_bytes())
        entry = next(entry for entry in proposal['entries'] if entry['target'] == str(target))
        self.assertEqual(entry['local_delta'], {
            'version': record['maker_version'],
            'added': [{'id': 1, 'text': 'Site note.', 'index': 1}],
            'changed': [],
        })
        self.assertEqual(proposal['conflicts'], [])
        self.assertEqual(target.read_bytes(), local)
        self.assertFalse((self.state / 'runs').exists())

    def test_absorb_inserts_at_the_recorded_index(self):
        target, _ = self.paragraph_fixture()
        target.write_bytes(b'Unapproved.\n\nAlpha\n\nMiddle.\n\nBeta\n\nOmega\n\nEnd.\n')
        plan = self.proposal()
        proposal = json.loads(plan.read_bytes())
        entry = next(entry for entry in proposal['entries'] if entry['target'] == str(target))
        self.assertCountEqual([(item['id'], item['index']) for item in entry['local_delta']['added']],
                              [(1, 0), (2, 1), (3, 3)])

        result = u.apply(self.home, plan, 'proceed', 'Approved middle and EOF additions',
                         absorb=[f'{target}#3', f'{target}#2'])
        self.assertEqual(result['absorbed'], {str(target): [2, 3]})
        self.assertEqual(target.read_bytes(), b'Alpha\r\n\r\nMiddle.\r\n\r\nBeta\r\n\r\nOmega\r\n\r\nEnd.\r\n')

    def test_absorb_rejects_unknown_id(self):
        target, _ = self.paragraph_fixture()
        local = b'Alpha\r\n\r\nSite note.\r\n\r\nBeta\r\n\r\nOmega\r\n'
        target.write_bytes(local)
        plan = self.proposal()
        proposal_bytes = plan.read_bytes()
        marker = self.state / 'installation.json'
        before = marker.read_bytes()

        with patch.object(u, 'atomic', wraps=u.atomic) as write:
            with self.assertRaises(ValueError):
                u.apply(self.home, plan, 'proceed', 'Reviewed site note', absorb=[f'{target}#1', f'{target}#99'])
            write.assert_not_called()
        self.assertEqual(target.read_bytes(), local)
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'runs').exists())
        self.assertEqual(plan.read_bytes(), proposal_bytes)

        result = u.apply(self.home, plan, 'proceed', 'Reviewed site note', absorb=[f'{target}#1'])
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(result['absorbed'], {str(target): [1]})

    def test_changed_paragraph_is_reported_as_loss_with_both_texts(self):
        target, record = self.paragraph_fixture()
        local = b'Alpha\r\n\r\nLocal rewrite.\r\n\r\nOmega\r\n'
        target.write_bytes(local)
        replacement = b'Alpha\r\n\r\nMaker rewrite.\r\n\r\nOmega\r\n'
        (self.repo / target.relative_to(self.home)).write_bytes(replacement)
        self.commit('fixture paragraph replacement')

        plan = self.proposal()
        proposal = json.loads(plan.read_bytes())
        entry = next(entry for entry in proposal['entries'] if entry['target'] == str(target))
        self.assertEqual(entry['local_delta'], {
            'version': record['maker_version'],
            'added': [],
            'changed': [{'alt': 'Local rewrite.', 'neu': 'Maker rewrite.'}],
        })
        self.assertEqual(proposal['conflicts'], [])
        self.assertEqual(target.read_bytes(), local)
        u.apply(self.home, plan, 'proceed', 'Accepted the reported replacement')
        self.assertEqual(target.read_bytes(), replacement)

    def test_foreign_skill_is_reported_and_left_untouched(self):
        self.enterContext(patch.object(u, 'activity', return_value={'state': 'unknown', 'visible_pids': []}))
        self.initialize()
        planner_root = self.home / 'skills'
        codex_root = Path(self.roles['team-codex']['home']) / '.agents/skills'
        planner_local = planner_root / 'project-notes'
        codex_local = codex_root / 'team-notes'
        files = {
            planner_local / 'SKILL.md': b'Planner local.\n',
            codex_local / 'SKILL.md': b'Codex local.\n',
            codex_local / 'references/notes.md': b'Keep this.\n',
        }
        for root, names in (
            (planner_root, ('grill-me', 'grilling', 'domain-modeling', 'to-questionnaire',
                            'dev-environment')),
            (codex_root, ('find-skills',)),
        ):
            for name in names:
                files[root / name / 'SKILL.md'] = b'Synthetic upstream skill.\n'
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.change()

        plan = self.proposal()
        self.assertEqual(json.loads(plan.read_bytes())['foreign'], [
            {'role': 'planner', 'name': 'project-notes', 'root': str(planner_local), 'files': 1, 'bytes': 15},
            {'role': 'team-codex', 'name': 'team-notes', 'root': str(codex_local), 'files': 2, 'bytes': 24},
        ])
        self.assertEqual({path: path.read_bytes() for path in files}, files)
        result = u.apply(self.home, plan, 'proceed', 'Reviewed the foreign skill inventory')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual({path: path.read_bytes() for path in files}, files)

    def test_absorb_plan_apply_and_followup(self):
        record = self.initialize()
        self.assertEqual(record['schema'], 1)
        relative = 'skills/brownfield-feature-planning/SKILL.md'
        skill, soul = self.home / relative, self.home / 'SOUL.md'
        pristine = b'Alpha\r\n\r\n  Beta\r\n\r\nOmega\r\n'
        (self.repo / relative).write_bytes(pristine)
        self.commit('fixture update with stable paragraph anchors')
        local = b'Head\r\n\r\nAlpha\r\n\r\nFirst\r\n\r\nSecond\r\n\r\n  Beta\r\n\r\nOmega\r\n\r\nTail\r\n'
        skill.write_bytes(local)
        soul_base = soul.read_bytes()
        soul.write_bytes(soul_base + b'\nLocal team rule.\n')

        def cli(*args):
            result = subprocess.run([sys.executable, '-B', u.__file__, '--repo', str(self.repo), *args],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

        proposal = cli('plan', '--home', str(self.home))
        self.assertEqual(proposal['schema'], 2)
        self.assertEqual(skill.read_bytes(), local)
        entry = next(e for e in proposal['entries'] if e['target'] == str(skill))
        self.assertNotIn('installed_maker_version', entry)
        self.assertEqual(u.decoded(entry['merged']), pristine)
        self.assertEqual(entry['local_delta'], {'version': record['maker_version'], 'added': [
            {'id': 1, 'text': 'Head', 'index': 0},
            {'id': 2, 'text': 'First', 'index': 1},
            {'id': 3, 'text': 'Second', 'index': 1},
            {'id': 4, 'text': 'Tail', 'index': 3},
        ], 'changed': []})
        result = cli('apply', '--home', str(self.home), '--proposal', proposal['proposal'],
                     '--activity-decision', 'proceed', '--semantic-review', 'Approved site rules',
                     '--absorb', f'{skill}#4', '--absorb', f'{soul}#1',
                     '--absorb', f'{skill}#3', '--absorb', f'{skill}#2')
        self.assertEqual(list((self.state / 'proposals').iterdir()), [Path(proposal['proposal'])])
        journal = json.loads((Path(result['run']) / 'result.json').read_text())
        self.assertEqual({f['target']: f['absorbed'] for f in journal['files'] if f['absorbed']},
                         {str(skill): [2, 3, 4], str(soul): [1]})
        self.assertEqual(result['absorbed'], {str(skill): [2, 3, 4], str(soul): [1]})
        self.assertEqual(result['installed_maker_version'], record['maker_version'])
        self.assertEqual(skill.read_bytes(), local.removeprefix(b'Head\r\n\r\n'))
        self.assertEqual(soul.read_bytes(), soul_base + b'\nLocal team rule.\n')
        updated = u.load_record(self.home)[2]
        entry = next(e for e in updated['managed'] if e['target'] == str(skill))
        self.assertEqual(entry['installed_hash'], u.digest(pristine))
        self.assertEqual((self.state / 'baselines' / entry['baseline']).read_bytes(), pristine)
        following = self.proposal()
        u.apply(self.home, following, decision='proceed', review='Use Maker paragraphs')
        self.assertEqual(skill.read_bytes(), pristine)
        self.assertEqual(soul.read_bytes(), soul_base)

    def test_absorb_rejects_unmodified_target(self):
        self.initialize()
        target = self.home / 'SOUL.md'
        other = Path(self.roles['coder']['home']) / 'SOUL.md'
        other.write_bytes(other.read_bytes() + b'\nCandidate for a different file.\n')
        before = (self.state / 'installation.json').read_bytes(), target.read_bytes()
        plan = self.proposal()
        with patch.object(u, 'prepare', wraps=u.prepare) as prepare:
            for token in (f'{target}#1', f'{other}#2', f'{other}#01', 'malformed'):
                with self.subTest(token=token), self.assertRaisesRegex(ValueError, 'absorb'):
                    u.apply(self.home, plan, 'proceed', 'checked', absorb=[token])
            prepare.assert_not_called()
        inspected = json.loads(plan.read_text())
        forged = next(e for e in inspected['entries'] if e['target'] == str(target))
        forged['local_delta'] = {'version': inspected['maker_version'],
                                 'added': [{'id': 1, 'text': 'Unverified text', 'index': 0}], 'changed': []}
        plan.write_bytes(u.json_bytes(inspected))
        with self.assertRaisesRegex(ValueError, 'Unknown absorb'):
            u.apply(self.home, plan, 'proceed', 'checked', absorb=[f'{target}#1'])
        self.assertEqual((self.state / 'installation.json').read_bytes(), before[0])
        self.assertEqual(target.read_bytes(), before[1])
        self.assertFalse((self.state / 'runs').exists())

    def test_apply_rejects_settings_type_drift(self):
        self.initialize()
        path = self.proposal()
        proposal = json.loads(path.read_text())
        proposal['settings']['planner']['kanban.auto_subscribe_on_create'] = 0
        path.write_text(json.dumps(proposal))
        with self.assertRaisesRegex(ValueError, 'drift'):
            u.apply(self.home, path, decision='proceed', review='checked')

    def test_settings_required_only_in_target_manifest(self):
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        manifest.pop('settings', None)
        path.write_text(json.dumps(manifest))
        self.commit('old manifest without settings')
        self.initialize()
        with self.assertRaisesRegex(ValueError, 'settings'):
            self.proposal()
        manifest['settings'] = {'planner': {'kanban.auto_subscribe_on_create': False}}
        path.write_text(json.dumps(manifest))
        self.commit('target settings')
        self.assertEqual(json.loads(self.proposal().read_text())['settings'], manifest['settings'])

    def deassigned_reviewer_skill(self, name='screenshot-to-code'):
        """Install one Maker skill into the Reviewer home, then deassign it."""
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['own_skills'][name]['targets']['hermes'].append('reviewer')
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture old reviewer equipment')
        setup = u.setup_data(self.state)
        installed = {}
        for entry in u.desired(self.repo, 'HEAD', self.roles, setup['confirmed_values'], bindings=self.bindings):
            if entry['role'] == 'reviewer' and entry['source'].startswith('skills/' + name + '/'):
                target = Path(entry['target'])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(entry['content'])
                target.chmod(entry['mode'])
                installed[str(target)] = target.read_bytes()
        self.assertTrue(installed)
        self.initialize()
        manifest['own_skills'][name]['targets']['hermes'].remove('reviewer')
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture deassign reviewer skill')
        return installed

    def test_setup_scalars_survive_initialize_discovery_and_update(self):
        setup = u.setup_data(self.state)
        # A fresh 4.0.0 setup carries no retired DEMO_PASSWORD; retirement has dedicated coverage.
        setup['confirmed_values'].pop('DEMO_PASSWORD')
        scalars = {'CREATE_BANK': True, 'CREATE_BOARD': False, 'WATCHER': True,
                   'OPTIONAL_VALUE': None, 'INTEGER_VALUE': 7, 'NUMBER_VALUE': 1.5,
                   'STRING_VALUE': 'confirmed'}
        setup['confirmed_values'].update(scalars)
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        self.initialize()
        _, _, record = u.load_record(self.home)
        for key, value in scalars.items():
            with self.subTest(key=key):
                self.assertEqual(record['confirmed_values'][key], value)
                self.assertIs(type(record['confirmed_values'][key]), type(value))
        self.assertEqual(u.discover([{'home': str(self.home)}])[0]['status'], 'recorded')
        self.change()
        result = u.apply(self.home, self.proposal(), decision='proceed', review='checked scalar preservation')
        self.assertEqual(result['status'], 'applied')
        _, _, updated = u.load_record(self.home)
        self.assertEqual(updated['confirmed_values'], setup['confirmed_values'])
        for key, value in scalars.items():
            self.assertIs(type(updated['confirmed_values'][key]), type(value))

    def test_setup_values_reject_structures_and_non_json_numbers(self):
        record = self.initialize()
        marker = self.state / 'installation.json'
        for value in ([], {}, ['nested'], {'nested': True}, float('nan'), float('inf'), -float('inf')):
            with self.subTest(value=value):
                values = dict(record['confirmed_values'], INVALID=value)
                marker.write_text(json.dumps(dict(record, confirmed_values=values)))
                with self.assertRaisesRegex(ValueError, 'Invalid installation setup data'):
                    u.load_record(self.home)
                self.assertEqual(u.discover([{'home': str(self.home)}])[0]['status'], 'failed')

    def test_setup_record_template_preserves_update_round_trip(self):
        import bind_recovery as b

        setup = u.setup_data(self.state)
        # A fresh 4.0.0 setup carries no retired DEMO_PASSWORD; retirement has dedicated coverage.
        setup['confirmed_values'].pop('DEMO_PASSWORD')
        setup['confirmed_values'].update(CODEX_MODEL='native-model-id',
                                         PLANNER_REASONING='high', CODER_REASONING='medium')
        self.codex_config.write_bytes(self.codex_config.read_bytes().replace(b'fixture-model', b'native-model-id'))
        template = (self.repo / 'templates/setup-record.md').read_text()
        self.assertEqual(template.count('```json\n'), 1)
        head, block = template.split('```json\n', 1)
        _, tail = block.split('\n```', 1)
        setup_path = self.state / 'setup.md'
        setup_path.write_text(head + '```json\n' + json.dumps(setup, ensure_ascii=True, indent=2) + '\n```' + tail)
        setup_path.chmod(0o600)
        self.assertEqual(u.setup_data(self.state), setup)
        launcher = b.install(self.home)
        self.assertEqual(launcher, self.home / b.SOURCE)
        self.assertEqual(launcher.read_bytes(), b.render_launcher(
            (self.repo / b.SOURCE).read_bytes(), self.bindings['triage_recovery'], self.roles))
        self.assertEqual(u.file_mode(launcher), 0o700)

        record = u.initialize(self.repo, self.home, 'fixture-team')
        self.assertEqual(record['maker_version'], u.package_version(self.repo, self.base))
        self.assertEqual(record['maker_commit'], self.base)
        self.assertEqual(record['roles'], self.roles)
        self.assertEqual(record['confirmed_values'], setup['confirmed_values'])
        self.assertEqual(record['confirmed_bindings'], setup['confirmed_bindings'])
        self.assertEqual(record['provenance'], 'verified-initial-file-readback')
        self.assertTrue(record['historical_installation_verified'])
        expected = u.desired(self.repo, self.base, self.roles, setup['confirmed_values'], bindings=self.bindings)
        self.assertEqual(record['managed'], [
            {key: entry[key] for key in ('role', 'source', 'target', 'transform')} |
            {'baseline': u.digest(entry['content']), 'installed_hash': u.digest(entry['content'])}
            for entry in expected])
        process_home = Path(self.roles['team-codex']['home'])
        self.assertEqual(process_home, Path(self.roles['coder']['home']) / 'devteam/user-home')
        codex_entries = [entry for entry in expected if entry['role'] == 'team-codex']
        self.assertTrue(codex_entries)
        for entry in codex_entries:
            self.assertTrue(Path(entry['target']).is_relative_to(process_home / '.agents/skills'))
        for entry in expected:
            self.assertEqual((self.state / 'baselines' / u.digest(entry['content'])).read_bytes(), entry['content'])

        marker = self.state / 'installation.json'
        before_metadata = marker.read_bytes()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.write_bytes(b'Local heading\n' + target.read_bytes())
        target.chmod(0o640)
        before_targets = {entry['target']: (Path(entry['target']).read_bytes(), u.file_mode(entry['target']))
                          for entry in expected}
        self.change()
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertFalse(proposal['conflicts'])
        self.assertIn(str(target), {e['target'] for e in proposal['entries'] if 'local_delta' in e})
        self.assertEqual(marker.read_bytes(), before_metadata)
        result = u.apply(self.home, plan, decision='proceed', review='Checked template record round trip',
                         dependency_review='Reviewed operational changes; no runtime migration authorized')
        self.assertEqual(result['status'], 'applied')
        updated = json.loads(marker.read_text())
        self.assertEqual(updated['maker_commit'], self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(updated['maker_version'], proposal['maker_version'])
        self.assertEqual(updated['roles'], self.roles)
        self.assertEqual(updated['confirmed_values'], setup['confirmed_values'])
        self.assertEqual(updated['confirmed_bindings'], setup['confirmed_bindings'])
        self.assertEqual(updated['last_run'], result['run'])
        for entry in proposal['entries']:
            self.assertEqual(Path(entry['target']).read_bytes(), u.decoded(entry['merged']))
            self.assertEqual(u.file_mode(entry['target']), entry['mode'])
        new_expected = u.desired(self.repo, updated['maker_commit'], self.roles,
                                 setup['confirmed_values'], bindings=self.bindings)
        for entry in new_expected:
            managed = next(item for item in updated['managed'] if item['target'] == entry['target'])
            self.assertEqual({key: managed[key] for key in ('role', 'source', 'target', 'transform')},
                             {key: entry[key] for key in ('role', 'source', 'target', 'transform')})
            self.assertEqual(managed['installed_hash'], u.digest(Path(entry['target']).read_bytes()))
            self.assertEqual(managed['baseline'], u.digest(entry['content']))
            self.assertEqual((self.state / 'baselines' / managed['baseline']).read_bytes(), entry['content'])
        new_file = next(entry for entry in new_expected
                        if entry['source'] == 'skills/brownfield-feature-planning/SKILL.md')
        self.assertEqual(target.read_bytes(), new_file['content'])
        self.assertFalse(target.read_text().startswith('Local heading'))
        self.assertEqual(json.loads((Path(result['run']) / 'result.json').read_text())['status'], 'applied')
        self.assertEqual(u.rollback(self.home, Path(result['run']), decision='proceed')['status'], 'rolled-back')
        self.assertEqual(marker.read_bytes(), before_metadata)
        for path, (content, mode) in before_targets.items():
            self.assertEqual(Path(path).read_bytes(), content)
            self.assertEqual(u.file_mode(path), mode)
        self.assertEqual(u.setup_data(self.state), setup)
        self.assertFalse(self.state.is_relative_to(self.repo))
        for path in [self.state, *self.state.rglob('*')]:
            self.assertEqual(u.file_mode(path), 0o700 if path.is_dir() else 0o600, str(path))

    def historical_installation(self, commit, legacy=False):
        original = Path(__file__).resolve().parents[1]
        self.git('fetch', '-q', str(original), commit)
        setup_path = self.state / 'setup.md'
        setup = u.setup_data(self.state)
        old_values = {key: value for key, value in setup['confirmed_values'].items()
                      if key not in ('PROJECT_DIR', 'REPOSITORY_ROOTS', 'PLANNER_PROFILE',
                                     'CODEX_BINARY', 'CODEX_PROCESS_HOME', 'CODEX_HOME')}
        setup_path.write_text('```json\n' + json.dumps(dict(setup, confirmed_values=old_values)) + '\n```\n')
        historical_renderer = {}
        exec(u.blob(self.repo, commit, 'references/render_text.py'), historical_renderer)
        for entry in u.desired(self.repo, commit, self.roles, old_values, souls_only=legacy, bindings=self.bindings):
            content = entry['content']
            if entry['transform'] == 'render-role-v1':
                role = entry['role']
                template = u.blob(self.repo, commit, entry['source']).decode()
                fields = historical_renderer['role_fields'](template, role)
                raw = dict(old_values, ROLE_NAME=old_values[u.ROLE_NAMES[role]])
                content = historical_renderer['render_role'](template, {key: raw[key] for key in fields}, role).encode()
                self.assertEqual(entry['content'], content, 'Current renderer must reproduce exact historical output')
            target = Path(entry['target'])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        if legacy:
            self.initialize(legacy=True)
        else:
            u.initialize(self.repo, self.home, 'fixture-team', self.roles, base_commit=commit,
                         basis_evidence='Synthetic exact source installation')
        return setup

    def check_historical_binding_upgrade(self, commit, legacy=False):
        setup = self.historical_installation(commit, legacy)
        # Existing confirmed evidence is supplied by the operator, not the role.
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        target = self.home / 'SOUL.md'
        target.write_text('Local team note\n' + target.read_text())
        plan = self.proposal()
        self.assertFalse(json.loads(plan.read_text())['conflicts'])
        result = u.apply(self.home, plan, decision='proceed', review='Checked bindings and local note',
                         dependency_review='Approved file-only migration')
        self.assertEqual(result['status'], 'applied')
        self.assertFalse(target.read_text().startswith('Local team note\n'))
        self.assertIn(str(target), {e['target'] for e in json.loads(plan.read_text())['entries'] if 'local_delta' in e})
        self.assertIn("`/synthetic/client's workspace`", target.read_text())
        self.assertIn("`Planning: /synthetic/plans; implementation: /synthetic/client's workspace/code`", target.read_text())
        coder = (Path(self.roles['coder']['home']) / 'SOUL.md').read_text()
        self.assertIn('kanban_block(kind="needs_input", reason=...)', coder)
        self.assertIn('keep card and assignment', coder)
        self.assertIn('confirm the existing subscription wakes `fixture-planner`', coder)
        self.assertIn('one TIMER request to fixture-planner through `kanban_create`', coder)
        record = json.loads((self.state / 'installation.json').read_text())
        self.assertEqual(record['confirmed_values']['PROJECT_DIR'], setup['confirmed_values']['PROJECT_DIR'])
        self.assertEqual(record['confirmed_values']['REPOSITORY_ROOTS'], setup['confirmed_values']['REPOSITORY_ROOTS'])
        self.assertEqual(record['confirmed_values']['PLANNER_PROFILE'], 'fixture-planner')
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        self.assertFalse(json.loads(self.proposal().read_text())['conflicts'])

    def test_codex_process_home_conflict_is_rejected(self):
        values = dict(u.setup_data(self.state)['confirmed_values'], CODEX_PROCESS_HOME='/other/home')
        with self.assertRaisesRegex(ValueError, 'Codex process HOME differs'):
            u.desired(self.repo, self.base, self.roles, values, bindings=self.bindings)

    def test_fresh_team_records_and_renders_no_demonstration_password(self):
        """4.0.0 new-team contract: no role field, literal or skill copy carries the value."""
        record = self.initialize()
        # The retired key is not kept in active configuration even when the input record has it.
        self.assertNotIn('DEMO_PASSWORD', record['confirmed_values'])
        for role in ('planner', 'coder', 'reviewer'):
            with self.subTest(role=role):
                text = (Path(self.roles[role]['home']) / 'SOUL.md').read_text()
                self.assertNotIn('Synthetic-Demo-Passphrase-9', text)
                self.assertNotIn('DEMO_PASSWORD', text)
                self.assertNotIn('{{', text)
        for entry in record['managed']:
            if entry['source'].startswith('skills/'):
                with self.subTest(source=entry['source'], role=entry['role']):
                    self.assertNotIn(b'Synthetic-Demo-Passphrase-9', Path(entry['target']).read_bytes())

    def test_fresh_team_needs_no_demo_password_and_renders_none(self):
        setup = u.setup_data(self.state)
        path = self.state / 'setup.md'
        absent = dict(setup['confirmed_values'])
        absent.pop('DEMO_PASSWORD')
        path.write_text('```json\n' + json.dumps(dict(setup, confirmed_values=absent)) + '\n```\n')
        record = u.initialize(self.repo, self.home, 'fresh-team', self.roles)
        self.assertNotIn('DEMO_PASSWORD', record['confirmed_values'])
        # A retained historical value is retired, never rendered, even when it is unsafe old text.
        for value in ('tick`value', 'two\nlines', '{{DEMO_PASSWORD}}'):
            values = dict(setup['confirmed_values'], DEMO_PASSWORD=value)
            path.write_text('```json\n' + json.dumps(dict(setup, confirmed_values=values)) + '\n```\n')
            (self.state / 'installation.json').unlink(missing_ok=True)
            shutil.rmtree(self.state / 'baselines', ignore_errors=True)
            with self.subTest(value=value):
                record = u.initialize(self.repo, self.home, 'fresh-team', self.roles)
                self.assertNotIn('DEMO_PASSWORD', record['confirmed_values'])
            for role in ('planner', 'coder', 'reviewer'):
                text = (Path(self.roles[role]['home']) / 'SOUL.md').read_text()
                self.assertNotIn(value.strip(), text)

    OLD_311 = '4e2fe1e29c2050b8835fdb4a268e0ed14f29d410'

    def environment_311_installation(self):
        """Exact 3.1.1 source fixture, including the old owned demo/environment trees."""
        original = Path(__file__).resolve().parents[1]
        self.git('fetch', '-q', str(original), self.OLD_311)
        self.assertEqual(u.package_version(self.repo, self.OLD_311), '3.1.1')
        setup = u.setup_data(self.state)
        for entry in u.desired(self.repo, self.OLD_311, self.roles, setup['confirmed_values'],
                               bindings=self.bindings):
            target = Path(entry['target'])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(entry['content'])
            target.chmod(entry['mode'])
        return u.initialize(self.repo, self.home, 'fixture-team', self.roles, base_commit=self.OLD_311,
                            basis_evidence='Synthetic exact 3.1.1 installation incl. owned demo/environment trees')

    def test_311_adoption_retires_password_without_asking_again(self):
        """One-off migration: real prepare/apply drops the value; the operator output never shows it."""
        record = self.environment_311_installation()
        old = 'Synthetic-Demo-Passphrase-9'
        self.assertEqual(record['confirmed_values']['DEMO_PASSWORD'], old)
        script = Path(__file__).with_name('update_team.py')
        roles = self.root / 'native-roles.json'
        roles.write_text(json.dumps(self.roles))

        def cli(*arguments):
            result = subprocess.run([sys.executable, '-B', str(script), '--repo', str(self.repo), *arguments],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout

        soul = Path(self.roles['coder']['home']) / 'SOUL.md'
        private_note = f'Local reference to retired value: {old}'
        soul.write_text(soul.read_text() + f'\n{private_note}\n')
        printed = cli('plan', '--home', str(self.home))
        self.assertNotIn(old, printed)
        self.assertNotIn('{{DEMO_PASSWORD}}', printed)
        proposal = json.loads(printed)
        stored = json.loads(Path(proposal['proposal']).read_text())
        delta = next(entry['local_delta'] for entry in stored['entries'] if entry['target'] == str(soul))
        self.assertTrue(any(private_note in item['text'] for item in delta['added']) or
                        any(private_note in item['alt'] for item in delta['changed']))
        failure = subprocess.run(
            [sys.executable, '-B', str(script), '--repo', str(self.repo), 'apply', '--home', str(self.home),
             '--proposal', proposal['proposal'], '--activity-decision', 'proceed',
             '--semantic-review', 'Checked', '--dependency-decision', 'Checked', '--absorb', f'{soul}#{old}'],
            text=True, capture_output=True)
        self.assertEqual(failure.returncode, 1)
        self.assertIn('absorb', failure.stderr)
        self.assertNotIn(old, failure.stdout + failure.stderr)
        self.assertNotIn('DEMO_PASSWORD', stored['confirmed_values'])
        self.assertNotIn('DEMO_PASSWORD', stored['confirmed_bindings'])
        for entry in stored['entries']:
            payload = u.decoded(entry['new_base'])
            self.assertNotIn(old.encode(), payload)
            self.assertNotIn(b'DEMO_PASSWORD', payload)
        self.assertIn(str(Path(self.roles['coder']['home']) / 'skills/demo-handover/SKILL.md'),
                      u.obsolete_targets(stored['obsolete']))
        self.assertIn(str(self.home / 'skills/dev-environment/references/requested-demo.md'),
                      u.obsolete_targets(stored['obsolete']))

        result = u.apply(self.home, proposal['proposal'], decision='proceed',
                         review='Checked the rendered roles and the retired demo policy',
                         dependency_review='Reviewed one-off 4.0.0 adoption; no live team touched')
        self.assertEqual(result['status'], 'applied')
        updated = u.load_record(self.home)[2]
        self.assertEqual(updated['maker_version'], u.package_version(self.repo, self.base))
        self.assertNotIn('DEMO_PASSWORD', updated['confirmed_values'])
        self.assertNotIn('DEMO_PASSWORD', updated['confirmed_bindings'])
        for role in ('planner', 'coder', 'reviewer'):
            text = (Path(self.roles[role]['home']) / 'SOUL.md').read_text()
            with self.subTest(role=role):
                self.assertNotIn(old, text)
                self.assertNotIn('DEMO_PASSWORD', text)
        # The file helper removes the deassigned Maker copies with a complete backup.
        self.assertFalse((Path(self.roles['coder']['home']) / 'skills/demo-handover/SKILL.md').exists())
        self.assertFalse((self.home / 'skills/dev-environment/references/requested-demo.md').exists())
        self.assertEqual({Path(item['root']).name for item in result['removed']},
                         {'demo-handover', 'dev-environment'})

    def test_cli_redaction_swaps_only_the_rendered_literal(self):
        secret = 'Synthetic-Demo-Passphrase-9'
        masked = u.redacted({'merged': u.encoded(b'password `' + secret.encode() + b'` in demonstration text\n'),
                             'new_base': u.encoded(b'no secret here\n'),
                             'confirmed_values': {'DEMO_PASSWORD': secret, 'PROJECT_NAME': 'keep'}}, secret)
        self.assertIsInstance(masked, dict)
        assert isinstance(masked, dict)
        self.assertEqual(u.decoded(masked['merged']), b'password `{{DEMO_PASSWORD}}` in demonstration text\n')
        self.assertEqual(u.decoded(masked['new_base']), b'no secret here\n')
        self.assertEqual(masked['confirmed_values'], {'DEMO_PASSWORD': '{{DEMO_PASSWORD}}', 'PROJECT_NAME': 'keep'})
        delta = {'local_delta': {'added': [{'text': f'Local literal `{secret}`.'}],
                                 'changed': [{'alt': f'Local stray {secret}', 'neu': 'Upstream'}]}}
        self.assertEqual(u.redacted(delta, secret), {
            'local_delta': {'added': [{'text': 'Local literal `{{DEMO_PASSWORD}}`.'}],
                            'changed': [{'alt': u.WITHHELD, 'neu': 'Upstream'}]}})
        self.assertEqual(u.redacted({'merged': secret}, secret), {'merged': u.WITHHELD})
        self.assertIn(secret, delta['local_delta']['changed'][0]['alt'])
        stray = u.redacted({'merged': u.encoded(secret.encode() + b' outside code\n')}, secret)
        self.assertIsInstance(stray, dict)
        assert isinstance(stray, dict)
        self.assertEqual(stray['merged'], u.WITHHELD)
        self.assertEqual(u.redacted({'a': ['b', {'DEMO_PASSWORD': secret}]}, secret),
                         {'a': ['b', {'DEMO_PASSWORD': '{{DEMO_PASSWORD}}'}]})

    def pre200_installation(self):
        """Exact local source fixture, not an inferred package-version baseline."""
        original = Path(__file__).resolve().parents[1]
        commit = 'bd7664b531250c5583dec58d21570de1cace1120'
        self.git('fetch', '-q', str(original), commit)
        setup = u.setup_data(self.state)
        self.assertEqual(u.package_version(self.repo, commit), '1.1.22')
        for entry in u.desired(self.repo, commit, self.roles, setup['confirmed_values'], bindings=self.bindings):
            target = Path(entry['target'])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(entry['content'])
            target.chmod(entry['mode'])
        return u.initialize(self.repo, self.home, 'fixture-team', self.roles, base_commit=commit,
                            basis_evidence='Synthetic exact 1.1.22 source and complete managed-tree installation')

    def test_old_installation_missing_path_binding_stops_without_writes(self):
        setup = self.historical_installation('da11a12710aace9a0522c88fd8fb3ef378711d0c')
        marker = (self.state / 'installation.json').read_bytes()
        before = (self.home / 'SOUL.md').read_bytes()
        for field in ('PROJECT_DIR', 'REPOSITORY_ROOTS'):
            values = dict(setup['confirmed_values'])
            del values[field]
            (self.state / 'setup.md').write_text('```json\n' + json.dumps(dict(setup, confirmed_values=values)) + '\n```\n')
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'Missing confirmed.*' + field):
                self.proposal()
            self.assertEqual((self.home / 'SOUL.md').read_bytes(), before)
            self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        with self.assertRaisesRegex(ValueError, 'Missing confirmed.*operator'):
            self.proposal()
        self.assertEqual((self.state / 'installation.json').read_bytes(), marker)

    def test_old_installation_rejects_conflicting_planner_id(self):
        setup = self.historical_installation('da11a12710aace9a0522c88fd8fb3ef378711d0c')
        setup['confirmed_values']['PLANNER_PROFILE'] = 'wrong-planner'
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        with self.assertRaisesRegex(ValueError, 'profile ID'):
            self.proposal()

    def test_bound_launcher_is_regenerated_and_binding_survives_updates(self):
        source = 'skills/brownfield-feature-planning/scripts/recover-triage'
        entries = u.desired(self.repo, self.base, self.roles,
                            json.loads((self.state / 'setup.md').read_text().split('```json\n')[1].split('\n```')[0])['confirmed_values'],
                            bindings=self.bindings)
        launcher = next((entry for entry in entries if entry['source'] == source), None)
        self.assertIsNotNone(launcher, 'Bound launcher must be delivered with the complete skill')
        self.assertEqual(launcher['transform'], 'bound-recovery-v1')
        target = Path(launcher['target'])
        target.write_bytes(launcher['content'])
        target.chmod(0o700)
        self.initialize()
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        self.change(source, '\n# New launcher revision\n')
        plan = self.proposal()
        self.assertFalse(json.loads(plan.read_text())['conflicts'])
        result = u.apply(self.home, plan, decision='proceed', review='Checked bound launcher')
        self.assertEqual(result['status'], 'applied')
        self.assertTrue(target.read_text().endswith('# New launcher revision\n'))

        self.assertIn('/synthetic/python', target.read_text())
        self.assertEqual(target.stat().st_mode & 0o777, 0o700)
        record = json.loads((self.state / 'installation.json').read_text())
        self.assertEqual(record['confirmed_bindings'], self.bindings)
        entry = next(x for x in record['managed'] if x['source'] == source)
        self.assertEqual(entry['transform'], 'bound-recovery-v1')
        self.assertEqual((self.state / 'baselines' / entry['baseline']).read_bytes(), target.read_bytes())
        self.change(source, '# Another revision\n')
        self.assertFalse(json.loads(self.proposal().read_text())['conflicts'])

    def test_old_copy_installation_adopts_bound_launcher_from_maker_setup(self):
        source = 'skills/brownfield-feature-planning/scripts/recover-triage'
        template = (self.repo / source).read_bytes()
        manifest = json.loads((self.repo / 'manifest.json').read_text())
        del manifest['recovery_launcher']
        (self.repo / 'manifest.json').write_text(json.dumps(manifest))
        self.git('rm', source)
        self.commit('old generic copy installation')
        (self.home / source).unlink()
        setup = json.loads((self.state / 'setup.md').read_text().split('```json\n')[1].split('\n```')[0])
        del setup['confirmed_bindings']['triage_recovery']
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        self.initialize()
        setup['confirmed_bindings']['triage_recovery'] = self.bindings['triage_recovery']
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')
        manifest['recovery_launcher'] = source
        (self.repo / 'manifest.json').write_text(json.dumps(manifest))
        (self.repo / source).write_bytes(template)
        self.commit('add bound launcher')
        plan = self.proposal()
        result = u.apply(self.home, plan, decision='proceed', review='Checked Maker binding adoption')
        self.assertEqual(result['status'], 'applied')
        record = json.loads((self.state / 'installation.json').read_text())
        self.assertEqual(record['confirmed_bindings']['triage_recovery'], self.bindings['triage_recovery'])
        self.assertIn('/synthetic/python', (self.home / source).read_text())
        self.assertEqual((self.home / source).stat().st_mode & 0o777, 0o700)
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        self.assertFalse(json.loads(self.proposal().read_text())['conflicts'])

    def test_complete_skill_tree_and_personalized_baseline(self):
        record = self.initialize()
        mapped = {(x['role'], x['source']) for x in record['managed']}
        self.assertIn(('planner', 'skills/brownfield-feature-planning/references/kanban-triage-recovery.md'), mapped)
        manifest = json.loads((self.repo / 'manifest.json').read_text())
        expected_skills = set()
        for name, skill in manifest['own_skills'].items():
            for harness, roles in skill['targets'].items():
                for role in roles:
                    for path in (self.repo / 'skills' / name).rglob('*'):
                        if path.is_file():
                            expected_skills.add((role, path.relative_to(self.repo).as_posix()))
        self.assertEqual({(x['role'], x['source']) for x in record['managed']
                          if x['source'].startswith('skills/')}, expected_skills)
        launcher = next(x for x in record['managed'] if x['source'].endswith('/recover-triage'))
        self.assertEqual(launcher['transform'], 'bound-recovery-v1')
        self.assertNotEqual(Path(launcher['target']).read_bytes(), (self.repo / launcher['source']).read_bytes())
        script_source = 'skills/brownfield-feature-planning/scripts/recover_triage.py'
        script = next(x for x in record['managed'] if x['source'] == script_source)
        self.assertEqual(script['role'], 'planner')
        self.assertEqual(script['transform'], 'copy-v1')
        self.assertEqual(Path(script['target']).read_bytes(), (self.repo / script_source).read_bytes())
        self.assertIn(('team-codex', 'skills/screenshot-to-code/LICENSE'), mapped)
        codex_entry = next(x for x in record['managed'] if x['role'] == 'team-codex' and x['source'] == 'skills/screenshot-to-code/LICENSE')
        self.assertEqual(codex_entry['target'], str(Path(self.roles['team-codex']['home']) / '.agents/skills/screenshot-to-code/LICENSE'))
        self.assertEqual(record['maker_commit'], self.base)
        self.assertEqual((self.state / 'installation.json').stat().st_mode & 0o777, 0o600)
        soul = next(x for x in record['managed'] if x['role'] == 'planner' and x['target'].endswith('/SOUL.md'))
        self.assertNotIn(b'{{', (self.state / 'baselines' / soul['baseline']).read_bytes())

        codex_root = Path(self.roles['team-codex']['home']) / '.agents/skills'
        for root, name in ((self.home / 'skills', 'grill-me'), (self.home / 'skills', 'dev-environment'),
                           (codex_root, 'find-skills')):
            (root / name).mkdir()
        foreign = codex_root / 'project-local'
        (foreign / 'nested').mkdir(parents=True)
        (foreign / 'SKILL.md').write_bytes(b'team')
        (foreign / 'nested/resource').write_bytes(b'local')
        (foreign / 'external').symlink_to(self.repo)
        (codex_root / 'linked-tree').symlink_to(self.repo)
        outside = self.home / 'skills/project-notes'
        outside.mkdir()
        (outside / 'notes').write_bytes(b'notes')
        marker = self.state / 'installation.json'
        before = marker.read_bytes()
        plan = self.proposal()
        self.assertEqual(json.loads(plan.read_text())['foreign'], [
            {'role': 'planner', 'name': 'project-notes', 'root': str(outside), 'files': 1, 'bytes': 5},
            {'role': 'team-codex', 'name': 'project-local', 'root': str(foreign), 'files': 2, 'bytes': 9},
        ])
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'runs').exists())
        extra = foreign / 'unreviewed'
        extra.write_bytes(b'changed inventory')
        with self.assertRaisesRegex(ValueError, 'drift'):
            u.apply(self.home, plan, 'proceed', 'Foreign paths reviewed')
        self.assertEqual(extra.read_bytes(), b'changed inventory')
        self.assertFalse((self.state / 'runs').exists())
        extra.unlink()
        u.apply(self.home, plan, 'proceed', 'Foreign paths reviewed')
        self.assertEqual((foreign / 'SKILL.md').read_bytes(), b'team')
        self.assertEqual((foreign / 'nested/resource').read_bytes(), b'local')
        self.assertEqual((foreign / 'external').readlink(), self.repo)
        self.assertEqual((outside / 'notes').read_bytes(), b'notes')

    def test_setup_delivers_each_skill_to_every_assigned_profile(self):
        # Upstream entries are recipe assignments, including native prerequisites
        # and both eligible analysis choices. The renderer delivers owned trees.
        owned = {
            ('hermes', 'planner'): {
                'brownfield-feature-planning', 'devteam-cleanup', 'minimal-change-engineering',
                'plan-versioning-semver', 'prototype', 'retro', 'screenshot-to-code',
            },
            ('hermes', 'coder'): set(),
            ('hermes', 'reviewer'): {'build-evidence'},
            ('codex', 'team-codex'): {
                'build-evidence', 'diagnosing-bugs', 'plan-versioning-semver', 'screenshot-to-code',
            },
        }
        upstream = {
            ('hermes', 'planner'): {
                'codebase-memory', 'dev-environment', 'graphify', 'grill-me',
                'hermes-core', 'hindsight', 'superpowers',
            },
            ('hermes', 'coder'): {
                'dev-environment', 'hermes-codex', 'hermes-core', 'hindsight',
            },
            ('hermes', 'reviewer'): {
                'codebase-memory', 'dev-environment', 'graphify',
                'hermes-core', 'hindsight', 'sdlc-review',
            },
            ('codex', 'team-codex'): {
                'codebase-memory', 'codex-cli', 'codex-custom-agents', 'find-skills', 'graphify', 'ponytail',
            },
        }
        manifest = json.loads((self.repo / 'manifest.json').read_bytes())
        for collection, table in (('own_skills', owned), ('upstream_components', upstream)):
            with self.subTest(collection=collection):
                self.assertEqual(
                    {(harness, role, name) for name, component in manifest[collection].items()
                     for harness, roles in component['targets'].items() for role in roles},
                    {(harness, role, name) for (harness, role), names in table.items() for name in names},
                )

        source_root = self.repo / 'skills'
        roots = {'hermes': 'skills', 'codex': '.agents/skills'}
        launcher = Path('brownfield-feature-planning/scripts/recover-triage')
        for (harness, role), names in owned.items():
            with self.subTest(role=role):
                target_root = Path(self.roles[role]['home']) / roots[harness]
                sources = {path.relative_to(source_root) for name in names
                           for path in (source_root / name).rglob('*') if path.is_file()}
                self.assertEqual({path.relative_to(target_root) for path in target_root.rglob('*')
                                  if path.is_file()}, sources)
                for relative in sources - {launcher}:
                    self.assertEqual((target_root / relative).read_bytes(), (source_root / relative).read_bytes(),
                                     str(relative))
                if launcher in sources:
                    binding = self.bindings['triage_recovery']
                    command = (target_root / launcher).read_bytes().splitlines()[-1].decode()
                    self.assertEqual(shlex.split(command), [
                        'exec', binding['python'], binding['script'], '--db', binding['db'],
                        '--planner-profile', 'fixture-planner', '--task-id=$1',
                    ])

    def test_new_recovery_script_is_delivered_by_existing_updater(self):
        source = 'skills/brownfield-feature-planning/scripts/recover_triage.py'
        original = (self.repo / source).read_bytes()
        target = self.home / source
        self.git('rm', source)
        self.commit('fixture before script extraction')
        target.unlink()
        self.initialize()
        (self.repo / source).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / source).write_bytes(original)
        self.commit('ship reusable recovery script')
        plan = self.proposal()
        result = u.apply(self.home, plan, decision='proceed', review='Reviewed recovery extraction and preserved gates')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(target.read_bytes(), original)
        record = json.loads((self.state / 'installation.json').read_text())
        entry = next(x for x in record['managed'] if x['source'] == source)
        self.assertEqual(entry['transform'], 'copy-v1')
        self.assertEqual((self.state / 'baselines' / entry['baseline']).read_bytes(), original)
        self.assertEqual(record['maker_commit'], self.git('rev-parse', 'HEAD').strip())

    def test_same_name_environment_tree_is_removed_before_the_pinned_install(self):
        self.environment_311_installation()
        root = self.home / 'skills/dev-environment'
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        candidates = {item['root']: item for item in proposal['obsolete'] if item['kind'] == 'tree'}
        self.assertEqual(candidates[str(root)]['state'], 'pristine')
        result = u.apply(self.home, plan, decision='proceed',
                         review='Checked the 4.0.0 role and removal scope',
                         dependency_review='Reviewed one-off adoption; no live team touched')
        self.assertEqual(result['status'], 'applied')
        # The helper frees the path before the companion installs the pinned tree.
        self.assertFalse(root.exists())
        self.assertIn(str(root), [item['root'] for item in result['removed']])

        stage = self.root / 'environment-stage'
        (stage / 'references').mkdir(parents=True)
        (stage / 'SKILL.md').write_text('pinned skill\n')
        (stage / 'references/install.md').write_text('pinned install\n')
        (stage / 'references/toolchain.md').write_text('pinned toolchain\n')
        shutil.copytree(stage, root)
        self.assertEqual((root / 'SKILL.md').read_text(), 'pinned skill\n')
        self.assertFalse((root / 'references/requested-demo.md').exists())
        repeat = json.loads(self.proposal().read_text())
        self.assertEqual([item['root'] for item in repeat['obsolete'] if item['kind'] == 'tree'], [])

        # Rollback refuses to overwrite the pinned install that took the path.
        with self.assertRaisesRegex(ValueError, 'changed since update'):
            u.rollback(self.home, result['run'], decision='proceed')

    def test_prototype_complete_tree_maps_only_to_planner(self):
        record = self.initialize()
        entries = [e for e in record['managed'] if e['source'].startswith('skills/prototype/')]
        source = self.repo / 'skills/prototype'
        self.assertEqual({e['source'] for e in entries},
                         {p.relative_to(self.repo).as_posix() for p in source.rglob('*') if p.is_file()})
        self.assertEqual({e['role'] for e in entries}, {'planner'})
        for e in entries:
            self.assertEqual(e['target'], str(self.home / e['source']))
            self.assertEqual(e['transform'], 'copy-v1')
            self.assertEqual(Path(e['target']).read_bytes(), (self.repo / e['source']).read_bytes())
        main = self.home / 'skills/prototype/SKILL.md'
        main.write_bytes(b'Approved local planning note\n' + main.read_bytes())
        self.change('skills/prototype/SKILL.md', '\nUpdated prototype clarification instruction.\n')
        plan = self.proposal()
        self.assertIn(str(main), {e['target'] for e in json.loads(plan.read_text())['entries'] if 'local_delta' in e})
        u.apply(self.home, plan, decision='proceed', review='Fixture prototype update reviewed')
        self.assertFalse(main.read_bytes().startswith(b'Approved local planning note\n'))
        self.assertTrue(main.read_bytes().endswith(b'Updated prototype clarification instruction.\n'))

    def test_new_prototype_tree_collision_and_guarded_rollback(self):
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        entry = manifest['own_skills'].pop('prototype')
        files = {p.relative_to(self.repo).as_posix(): p.read_bytes()
                 for p in (self.repo / 'skills/prototype').rglob('*') if p.is_file()}
        self.git('rm', '-r', 'skills/prototype')
        path.write_text(json.dumps(manifest))
        self.commit('fixture before prototype assignment')
        target = self.home / 'skills/prototype'
        shutil.rmtree(target)
        self.initialize()
        before = (self.state / 'installation.json').read_bytes()
        manifest['own_skills']['prototype'] = entry
        path.write_text(json.dumps(manifest))
        for relative, content in files.items():
            p = self.repo / relative
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(content)
        self.commit('fixture add Planner-only prototype')
        target.mkdir()
        main = target / 'SKILL.md'
        main.write_bytes(b'Unrelated local skill.\n')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertFalse(proposal['conflicts'])
        entries = [e for e in proposal['entries'] if e['source'] in files]
        self.assertEqual({e['source'] for e in entries}, set(files))
        self.assertEqual({e['role'] for e in entries}, {'planner'})
        collision = next(e for e in entries if e['target'] == str(main))
        self.assertEqual(collision['local_delta']['version'], json.loads(before)['maker_version'])
        self.assertIn('Unrelated local skill.', collision['local_delta']['changed'][0]['alt'])
        self.assertEqual(main.read_bytes(), b'Unrelated local skill.\n')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        result = u.apply(self.home, plan, decision='proceed', review='Fixture prototype addition reviewed')
        for e in entries:
            self.assertEqual(Path(e['target']).read_bytes(), files[e['source']])
        deployed = main.read_bytes()
        main.write_bytes(deployed + b'Later local edit\n')
        with self.assertRaisesRegex(ValueError, 'changed since update'):
            u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(main.read_bytes(), deployed + b'Later local edit\n')
        main.write_bytes(deployed)
        restored = u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(set(restored['retained_additions']), {e['target'] for e in entries} - {str(main)})
        self.assertEqual(main.read_bytes(), b'Unrelated local skill.\n')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def diagnosis_added_to_existing_team(self):
        """Synthetic prior install without this owned skill; no live discovery."""
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        self.assertIn('diagnosing-bugs', manifest['own_skills'], 'Missing owned diagnosis delivery')
        source = self.repo / 'skills/diagnosing-bugs'
        files = {p.relative_to(self.repo).as_posix(): p.read_bytes() for p in source.rglob('*') if p.is_file()}
        self.assertEqual(set(files), {'skills/diagnosing-bugs/' + name for name in
                                     ('SKILL.md', 'README.md', 'LICENSE', 'NOTICE.md', 'references/method.md')})
        entry = manifest['own_skills'].pop('diagnosing-bugs')
        self.git('rm', '-r', 'skills/diagnosing-bugs')
        path.write_text(json.dumps(manifest))
        self.commit('fixture prior installation without diagnosis')
        target = Path(self.roles['team-codex']['home']) / '.agents/skills/diagnosing-bugs'
        shutil.rmtree(target)
        self.initialize()
        before = (self.state / 'installation.json').read_bytes()
        manifest['own_skills']['diagnosing-bugs'] = entry
        path.write_text(json.dumps(manifest))
        for relative, content in files.items():
            p = self.repo / relative
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(content)
        self.commit('fixture newly assigned whole diagnosis tree at same package version')
        return files, target, before

    def test_new_owned_diagnosis_tree_maps_only_to_codex_and_retains_rollback_additions(self):
        files, target, before = self.diagnosis_added_to_existing_team()
        unaffected = {str(p): p.read_bytes() for role in ('planner', 'coder', 'reviewer')
                      for p in Path(self.roles[role]['home']).glob('SOUL.md')}
        # A real operational recipe change retains the existing dependency gate.
        self.change('references/setup.md', '\nDiagnosis delivery recipe fixture update.\n')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertIn('references/setup.md', proposal['dependencies'])
        entries = [e for e in proposal['entries'] if e['source'] in files]
        self.assertEqual({e['source'] for e in entries}, set(files))
        self.assertEqual({e['role'] for e in entries}, {'team-codex'})
        for e in entries:
            self.assertEqual(e['target'], str(target / Path(e['source']).relative_to('skills/diagnosing-bugs')))
            self.assertEqual(e['transform'], 'copy-v1')
            self.assertIsNone(e['before_hash'])
            self.assertEqual(u.decoded(e['merged']), files[e['source']])
        with self.assertRaisesRegex(ValueError, 'Operational dependency changes'):
            u.apply(self.home, plan, decision='proceed', review='Fixture static review')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        self.assertFalse(target.exists())
        result = u.apply(self.home, plan, decision='proceed', review='Fixture static review',
                         dependency_review='Approved synthetic file-only scope; no native activation')
        self.assertEqual(result['status'], 'applied')
        record = u.load_record(self.home)[2]
        for e in entries:
            self.assertEqual(Path(e['target']).read_bytes(), files[e['source']])
            managed = next(x for x in record['managed'] if x['target'] == e['target'])
            self.assertEqual((self.state / 'baselines' / managed['baseline']).read_bytes(), files[e['source']])
        for p, content in unaffected.items():
            self.assertEqual(Path(p).read_bytes(), content)
        restored = u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(set(restored['retained_additions']), {e['target'] for e in entries})
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def test_new_owned_diagnosis_collision_and_existing_local_edits_are_reported(self):
        files, target, before = self.diagnosis_added_to_existing_team()
        target.mkdir(parents=True)
        main = target / 'SKILL.md'
        main.write_bytes(b'Unrelated same-name local skill.\n')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertFalse(proposal['conflicts'])
        collision = next(e for e in proposal['entries'] if e['target'] == str(main))
        self.assertEqual(collision['local_delta']['version'], json.loads(before)['maker_version'])
        self.assertEqual(collision['local_delta']['changed'][0]['alt'], 'Unrelated same-name local skill.')
        self.assertEqual(main.read_bytes(), b'Unrelated same-name local skill.\n')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        u.apply(self.home, plan, decision='proceed', review='Fixture collision reviewed')
        self.assertEqual(main.read_bytes(), files['skills/diagnosing-bugs/SKILL.md'])
        main.write_bytes(b'Local approved note\n' + main.read_bytes())
        main.chmod(0o640)
        self.change('skills/diagnosing-bugs/SKILL.md', '\nNew diagnosis instruction.\n')
        plan = self.proposal()
        self.assertIn(str(main), {e['target'] for e in json.loads(plan.read_text())['entries'] if 'local_delta' in e})
        u.apply(self.home, plan, decision='proceed', review='Fixture local adaptation reported and replaced')
        self.assertFalse(main.read_bytes().startswith(b'Local approved note\n'))
        self.assertTrue(main.read_bytes().endswith(b'New diagnosis instruction.\n'))
        self.assertEqual(u.file_mode(main), 0o640)

    def test_reviewer_investigation_reaches_existing_soul_and_replaces_local_policy(self):
        """Actual old/new SOUL delivery; no runtime activation or model call."""
        source = self.repo / 'templates/roles/reviewer.SOUL.md.template'
        candidate = source.read_text()
        heading = '## Proportional investigation\n'
        self.assertIn(heading, candidate)
        body = candidate.split(heading, 1)[1].split('\n## ', 1)[0]
        source.write_text(candidate.replace(heading + body + '\n', '', 1))
        self.commit('synthetic prior reviewer without investigation method')
        self.base = self.git('rev-parse', 'HEAD').strip()
        target = Path(self.roles['reviewer']['home']) / 'SOUL.md'
        setup = u.setup_data(self.state)
        old = next(e for e in u.desired(self.repo, self.base, self.roles,
                                       setup['confirmed_values'], bindings=self.bindings)
                   if e['role'] == 'reviewer' and e['transform'] == 'render-role-v1')
        target.write_bytes(old['content'])
        self.initialize()
        local = '\nLocal customer resource cap remains binding.\n'
        target.write_text(target.read_text() + local)
        neighbors = {r: (Path(self.roles[r]['home']) / 'SOUL.md').read_bytes()
                     for r in ('planner', 'coder')}
        source.write_text(candidate)
        self.commit('deliver candidate investigation through existing SOUL mapping')
        proposal = self.proposal()
        self.assertIn(str(target), {e['target'] for e in json.loads(proposal.read_text())['entries'] if 'local_delta' in e})
        result = u.apply(self.home, proposal, decision='proceed', review='Static candidate and local-cap replacement')
        self.assertEqual(result['status'], 'applied')
        self.assertIn(heading, target.read_text())
        self.assertIn('Spec / requirement fidelity', target.read_text())
        self.assertIn('Technical quality / standards', target.read_text())
        self.assertFalse(target.read_text().endswith(local))
        _, _, record = u.load_record(self.home)
        managed = next(e for e in record['managed'] if e['target'] == str(target))
        baseline = (self.state / 'baselines' / managed['baseline']).read_bytes()
        self.assertEqual(target.read_bytes(), baseline)
        self.assertEqual(managed['transform'], 'render-role-v1')
        self.assertEqual(managed['installed_hash'], u.digest(target.read_bytes()))
        for role, before in neighbors.items():
            self.assertEqual((Path(self.roles[role]['home']) / 'SOUL.md').read_bytes(), before)
        self.assertEqual(u.rollback(self.home, Path(result['run']), decision='proceed')['status'], 'rolled-back')
        self.assertEqual(target.read_bytes(), old['content'] + local.encode())

    def test_reviewer_investigation_local_text_is_reported_and_replaced(self):
        self.initialize()
        source = self.repo / 'templates/roles/reviewer.SOUL.md.template'
        target = Path(self.roles['reviewer']['home']) / 'SOUL.md'
        clause = 'Review small, clearly bounded corrections directly'
        self.assertIn(clause, source.read_text())
        target.write_text(target.read_text().replace(clause, 'Locally amended small-correction policy'))
        source.write_text(source.read_text().replace(clause, 'Revised upstream small-correction policy'))
        self.commit('synthetic reviewer policy revision')
        proposal = self.proposal()
        data = json.loads(proposal.read_text())
        self.assertFalse(data['conflicts'])
        entry = next(e for e in data['entries'] if e['target'] == str(target))
        changed = entry['local_delta']['changed']
        pair = next(item for item in changed if 'Locally amended small-correction policy' in item['alt'])
        self.assertIn('Revised upstream small-correction policy', pair['neu'])
        self.assertEqual(entry['local_delta']['added'], [])
        u.apply(self.home, proposal, decision='proceed', review='Reported local policy replacement')
        self.assertIn('Revised upstream small-correction policy', target.read_text())
        self.assertNotIn('Locally amended small-correction policy', target.read_text())

    def test_local_edit_is_replaced_and_new_baseline_is_pristine(self):
        self.initialize()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.write_text('Local heading\n' + target.read_text())
        self.change()
        plan = self.proposal()
        self.assertIn(str(target), {e['target'] for e in json.loads(plan.read_text())['entries'] if 'local_delta' in e})
        result = u.apply(self.home, plan, decision='proceed', review='Agent checked all changed context files')
        self.assertEqual(result['status'], 'applied')
        self.assertFalse(target.read_text().startswith('Local heading\n'))
        self.assertTrue(target.read_text().endswith('New upstream instruction.\n'))
        record = json.loads((self.state / 'installation.json').read_text())
        entry = next(x for x in record['managed'] if x['target'] == str(target))
        self.assertFalse((self.state / 'baselines' / entry['baseline']).read_text().startswith('Local heading'))
        self.assertEqual(record['maker_commit'], self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(u.rollback(self.home, Path(result['run']), decision='proceed')['status'], 'rolled-back')
        self.assertEqual(target.read_text().splitlines()[0], 'Local heading')
        self.assertNotIn('New upstream instruction.', target.read_text())
        self.assertEqual(json.loads((self.state / 'installation.json').read_text())['maker_commit'], self.base)

    def test_build_evidence_and_grant_rules_reach_fresh_and_existing_teams(self):
        record = self.initialize()
        sources = {entry['source'] for entry in record['managed']}
        self.assertIn('skills/build-evidence/SKILL.md', sources)
        self.assertIn('skills/build-evidence/references/production-build-selectors.md', sources)
        for role, subpath in (('reviewer', 'skills'), ('team-codex', '.agents/skills')):
            target = Path(self.roles[role]['home']) / subpath / 'build-evidence/SKILL.md'
            self.assertTrue(target.is_file(), (role, target))
        self.assertFalse((Path(self.roles['coder']['home']) / 'skills/build-evidence/SKILL.md').exists())
        coder = Path(self.roles['coder']['home']) / 'SOUL.md'
        reviewer = Path(self.roles['reviewer']['home']) / 'SOUL.md'
        self.assertNotIn('$build-evidence', coder.read_text())
        self.assertIn('never change your own `command_allowlist`', coder.read_text())
        self.assertIn('never change this profile\'s `command_allowlist`', reviewer.read_text())

        target = Path(self.roles['reviewer']['home']) / 'skills/build-evidence/references/jfr-observer.md'
        local = b'\nLocal build note.\n'
        target.write_bytes(target.read_bytes() + local)
        self.change('skills/build-evidence/SKILL.md', '\nNew build evidence rule.\n')
        plan = self.proposal()
        entry = next(e for e in json.loads(plan.read_text())['entries'] if e['target'] == str(target))
        self.assertEqual(entry['local_delta']['version'], record['maker_version'])
        self.assertEqual(entry['local_delta']['added'][0]['text'], 'Local build note.')
        result = u.apply(self.home, plan, decision='proceed', review='Reported and replaced local build note')
        self.assertFalse(target.read_bytes().endswith(local))
        self.assertEqual(u.rollback(self.home, Path(result['run']), decision='proceed')['status'], 'rolled-back')
        self.assertTrue(target.read_bytes().endswith(local))

    def test_local_managed_text_replacement_precedes_both_sides(self):
        self.initialize()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.write_text(target.read_text().replace('name:', 'local-name:', 1))
        source = self.repo / 'skills/brownfield-feature-planning/SKILL.md'
        source.write_text(source.read_text().replace('name:', 'upstream-name:', 1))
        self.commit('local and upstream text change')
        plan = self.proposal()
        data = json.loads(plan.read_text())
        self.assertFalse(data['conflicts'])
        self.assertIn(str(target), {e['target'] for e in data['entries'] if 'local_delta' in e})
        u.apply(self.home, plan, decision='proceed', review='Reported local text replacement')
        self.assertIn('upstream-name:', target.read_text())
        self.assertNotIn('local-name:', target.read_text())

    def test_activity_and_semantic_review_gates_and_skip(self):
        self.initialize()
        self.change()
        plan = self.proposal()
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, review='checked')
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed')
        self.assertEqual(u.apply(self.home, plan, decision='skip')['status'], 'skipped')
        self.assertEqual(json.loads((self.state / 'installation.json').read_text())['maker_commit'], self.base)

    def test_stale_target_and_metadata_are_rejected(self):
        self.initialize()
        self.change()
        plan = self.proposal()
        target = self.home / 'SOUL.md'
        target.write_text(target.read_text() + '\nConcurrent edit\n')
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertTrue(target.read_text().endswith('Concurrent edit\n'))

    def test_symlink_and_traversal_rejected(self):
        self.initialize()
        self.change()
        target = self.home / 'SOUL.md'
        outside = self.root / 'outside'
        outside.write_text('untouched')
        target.unlink()
        target.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.proposal()
        self.assertEqual(outside.read_text(), 'untouched')
        with self.assertRaises(ValueError):
            u.safe_relative('../outside')

    def test_operational_changes_require_explicit_user_decision(self):
        self.initialize()
        self.change('references/integrations.md')
        plan = self.proposal()
        self.assertTrue(json.loads(plan.read_text())['dependencies'])
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        result = u.apply(self.home, plan, decision='proceed', review='checked', dependency_review='User approved file-only changes; runtime remains unchanged')
        self.assertEqual(result['status'], 'applied')

    def test_voltagent_revision_change_requires_decision_without_writing_agent_files(self):
        """Pinned metadata gates file updates; external TOMLs stay operator-owned."""
        self.initialize()
        agents = self.root / 'coder/devteam/codex-home/agents'
        agents.mkdir(parents=True)
        original = b'name = "reviewer"\nmodel = "local-model"\n'
        target = agents / 'reviewer.toml'
        target.write_bytes(original)
        target.chmod(0o600)
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        # Synthetic commit identifier; this offline fixture never fetches upstream.
        manifest['upstream_components']['codex-custom-agents']['source_revision'] = 'a' * 40
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture change pinned VoltAgent revision')
        plan = self.proposal()
        self.assertIn('manifest.json:upstream_components', json.loads(plan.read_text())['dependencies'])
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        result = u.apply(self.home, plan, decision='proceed', review='checked',
                         dependency_review='Approved file-only update; VoltAgent companion update pending')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(target.read_bytes(), original)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(str(target), {entry['target'] for entry in u.load_record(self.home)[2]['managed']})

    def test_domain_tree_addition_gates_files_without_installing_upstream(self):
        """The existing file-only updater gates a missing upstream dependency."""
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        domain = 'skills/engineering/domain-modeling'
        self.assertIn(domain, manifest['upstream_components']['grill-me']['subpaths'])
        manifest['upstream_components']['grill-me']['subpaths'].remove(domain)
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture before domain assignment')
        self.initialize()
        manifest['upstream_components']['grill-me']['subpaths'].insert(-1, domain)
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture add domain assignment at same revision and version')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertIn('manifest.json:upstream_components', proposal['dependencies'])
        marker = (self.state / 'installation.json').read_bytes()
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
        for role in ('planner', 'coder', 'reviewer'):
            self.assertFalse((Path(self.roles[role]['home']) / 'skills/domain-modeling').exists())
        self.assertFalse(any('domain-modeling' in entry['target']
                             for entry in u.load_record(self.home)[2]['managed']))

    def test_questionnaire_addition_gates_files_without_installing_upstream(self):
        """A new Matt subtree needs the approved upstream companion path."""
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        skill = 'skills/productivity/to-questionnaire'
        manifest['upstream_components']['grill-me']['subpaths'].remove(skill)
        path.write_text(json.dumps(manifest))
        self.commit('fixture before questionnaire assignment')
        self.initialize()
        manifest['upstream_components']['grill-me']['subpaths'].insert(-1, skill)
        path.write_text(json.dumps(manifest))
        self.commit('fixture add questionnaire at same Matt revision and Maker version')
        plan = self.proposal()
        self.assertIn('manifest.json:upstream_components', json.loads(plan.read_text())['dependencies'])
        marker = (self.state / 'installation.json').read_bytes()
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
        for role in ('planner', 'coder', 'reviewer'):
            self.assertFalse((Path(self.roles[role]['home']) / 'skills/to-questionnaire').exists())
        self.assertFalse(any('to-questionnaire' in entry['target']
                             for entry in u.load_record(self.home)[2]['managed']))

    def test_all_asset_pin_changes_gate_same_version_without_companion_writes(self):
        """Offline helper characterization; prose companion execution stays separate."""
        self.initialize()
        setup = self.state / 'setup.md'
        setup.write_text(setup.read_text() + '\nUpstream companion update: pending; provenance unknown.\n')
        before_setup = setup.read_bytes()
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        version = manifest['version']
        external = {}
        for relative in ('coder/devteam/codex-home/agents/reviewer.toml',
                         'planner/plugins/superpowers/local.txt',
                         'coder/skills/graphify/SKILL.md'):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b'Local upstream asset; preserve edits.\n')
            external[str(target)] = target.read_bytes()
        names = ('codex-cli', 'superpowers', 'grill-me', 'hindsight', 'ponytail',
                 'find-skills', 'codex-custom-agents', 'codebase-memory', 'graphify')
        for index, name in enumerate(names):
            with self.subTest(component=name):
                item = manifest['upstream_components'][name]
                self.assertRegex(item.get('source_revision', ''), r'^[0-9a-f]{40}$')
                # Synthetic identifiers, never fetched or presented as upstream evidence.
                item['source_revision'] = f'{index + 1:040x}'
                manifest_path.write_text(json.dumps(manifest))
                self.commit('fixture change asset pin ' + name)
                plan = self.proposal()
                proposal = json.loads(plan.read_text())
                self.assertEqual(proposal['maker_version'], version)
                self.assertIn('manifest.json:upstream_components', proposal['dependencies'])
                marker = (self.state / 'installation.json').read_bytes()
                with self.assertRaises(ValueError):
                    u.apply(self.home, plan, decision='proceed', review='checked')
                self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
                result = u.apply(self.home, plan, decision='proceed', review='checked',
                                 dependency_review='Approved file-only fixture; companion remains pending')
                self.assertEqual(result['status'], 'applied')
                self.assertEqual(setup.read_bytes(), before_setup)
                managed = {x['target'] for x in u.load_record(self.home)[2]['managed']}
                for target, original in external.items():
                    self.assertNotIn(target, managed)
                    self.assertEqual(Path(target).read_bytes(), original)

    def cac_rename(self, source, destination):
        """Run the documented stock command on disposable paths."""
        recipe = (self.repo / 'references/update.md').read_text()
        commands = [line.strip() for line in recipe.splitlines() if line.lstrip().startswith('mv --no-copy ')]
        self.assertEqual(len(commands), 1, 'CAC recipe must provide a rename-only command')
        help_text = subprocess.run(['mv', '--help'], capture_output=True, text=True, timeout=10).stdout
        if '--no-copy' not in help_text:
            self.skipTest('GNU mv with --no-copy is required for the documented rename command')
        return subprocess.run(['sh', '-c', commands[0]], capture_output=True, text=True, timeout=10,
                              env=dict(os.environ, SOURCE=str(source), DESTINATION=str(destination)))

    def test_cac_quarantine_interruptions_and_coordinated_rollback(self):
        before = self.cac_revisions()
        coder = Path(self.roles['coder']['home'])
        soul = coder / 'SOUL.md'
        old_soul = soul.read_bytes()
        instruction = Path(before['confirmed_values']['CODEX_HOME']) / 'AGENTS.md'
        local = b'# Local instructions\n'
        staged = local + b'# Fixture CAC instruction\n'
        u.atomic(instruction, local, None)
        u.atomic(instruction, staged, u.digest(local))

        original = coder / 'skills/caveman'
        legacy = {'SKILL.md': (b'# Legacy writing skill\n', 0o640),
                  'legal/LICENSE': (b'License fixture\n', 0o600)}
        original.parent.mkdir(parents=True, exist_ok=True)
        original.mkdir(mode=0o750)
        for name, (data, mode) in legacy.items():
            u.atomic(original / name, data, None, mode)
        inode = original.stat().st_ino
        config = coder / 'config.yaml'
        old_config = b'skills:\n  auto_load: [local-skill, caveman, ponytail]\n'
        retired_config = b'skills:\n  auto_load: [local-skill, ponytail]\n'
        u.atomic(config, old_config, None)
        private = u.private_dir(self.state / 'cac-quarantine')
        quarantine = private / 'coder caveman'
        backup = private / 'verified backup'
        shutil.copytree(original, backup)

        result = u.apply(self.home, self.proposal(), decision='proceed', review='Fixture stage readback',
                         dependency_review='Approved CAC fixture scope')
        run = Path(result['run'])
        new_soul = soul.read_bytes()
        self.assertIn(b'Fixture legacy requirement: load caveman', old_soul)
        self.assertNotIn(b'Fixture legacy requirement: load caveman', new_soul)
        u.atomic(config, retired_config, u.digest(old_config))
        setup = self.state / 'setup.md'
        intent = (f'\nCAC pending: retire {original} into {quarantine}; '
                  f'backup {backup}; dependent file run {run}; inode {inode}.\n').encode()
        u.atomic(setup, setup.read_bytes() + intent, u.fingerprint(setup))

        # Interruption after intent, before rename. The pending source still holds the whole tree.
        self.assertIn(intent, setup.read_bytes())
        self.assertEqual(original.stat().st_ino, inode)
        self.assertFalse(os.path.lexists(quarantine))
        moved = self.cac_rename(original, quarantine)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        # Interruption after rename, before receipt. Reopen the same intent and read both paths.
        self.assertIn(intent, setup.read_bytes())
        self.assertFalse(os.path.lexists(original))
        self.assertEqual(quarantine.stat().st_ino, inode)
        self.assertEqual(quarantine.stat().st_mode & 0o777, 0o750)
        for name, (data, mode) in legacy.items():
            self.assertEqual((quarantine / name).read_bytes(), data)
            self.assertEqual(u.file_mode(quarantine / name), mode)
            self.assertEqual((backup / name).read_bytes(), data)

        # Restore the tree and autoload before the actual file-helper rollback restores its consumers.
        restoring = f'\nCAC pending: restore {quarantine} to {original}.\n'.encode()
        u.atomic(setup, setup.read_bytes() + restoring, u.fingerprint(setup))
        moved = self.cac_rename(quarantine, original)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertIn(restoring, setup.read_bytes())
        self.assertEqual(original.stat().st_ino, inode)
        self.assertFalse(os.path.lexists(quarantine))
        u.atomic(config, old_config, u.digest(retired_config))
        self.assertEqual(soul.read_bytes(), new_soul)
        self.assertEqual(instruction.read_bytes(), staged)
        self.assertEqual(u.rollback(self.home, run, decision='proceed')['status'], 'rolled-back')
        self.assertEqual(config.read_bytes(), old_config)
        self.assertEqual(soul.read_bytes(), old_soul)
        self.assertEqual(instruction.read_bytes(), staged)
        u.atomic(instruction, local, u.digest(staged))
        self.assertEqual(instruction.read_bytes(), local)
        self.assertEqual(u.load_record(self.home)[2], before)

    def test_cac_quarantine_exposes_drift_and_preserves_occupied_shared_targets(self):
        original = self.home / 'skills/caveman'
        original.mkdir()
        skill = original / 'SKILL.md'
        u.atomic(skill, b'pristine\n', None)
        pristine = u.fingerprint(skill)
        private = u.private_dir(self.state / 'cac-quarantine')
        quarantine = private / 'planner caveman'

        # A local edit and a second consumer's hard link invalidate pristine/exclusive ownership.
        other = Path(self.roles['reviewer']['home']) / 'shared-skill.md'
        os.link(skill, other)
        with self.assertRaisesRegex(ValueError, 'regular file'):
            u.fingerprint(skill)
        skill.write_bytes(b'local edit\n')
        self.assertNotEqual(u.digest(skill.read_bytes()), pristine)
        self.assertEqual(skill.stat().st_nlink, 2)
        self.assertEqual(other.read_bytes(), b'local edit\n')
        self.assertFalse(os.path.lexists(quarantine))

        # Use an independently pristine tree for retirement, then recreate the discovery path.
        original = Path(self.roles['reviewer']['home']) / 'skills/caveman-review'
        original.mkdir(parents=True)
        u.atomic(original / 'SKILL.md', b'pristine\n', None)
        moved = self.cac_rename(original, quarantine)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        (quarantine / 'SKILL.md').write_bytes(b'later quarantine edit\n')
        self.assertNotEqual(u.fingerprint(quarantine / 'SKILL.md'), pristine)
        original.mkdir()
        occupied = original.stat().st_ino
        self.cac_rename(quarantine, original)
        self.assertEqual(original.stat().st_ino, occupied)
        self.assertEqual(list(original.iterdir()), [])
        original.rmdir()
        shared = self.home / 'skills'
        original.symlink_to(shared, target_is_directory=True)
        self.cac_rename(quarantine, original)
        self.assertEqual(original.readlink(), shared)
        self.assertEqual((quarantine / 'SKILL.md').read_bytes(), b'later quarantine edit\n')
        self.assertEqual(other.read_bytes(), b'local edit\n')

    def test_cac_native_recheck_detects_new_claim_without_file_drift(self):
        import sqlite3
        try:
            from hermes_cli import kanban_db as native
        except ImportError:
            self.skipTest('Installed Hermes Python required for the native claim readback')

        board = self.root / 'fixture-board.db'
        coder = self.roles['coder']
        soul = Path(coder['home']) / 'SOUL.md'
        before = (u.fingerprint(soul), u.file_mode(soul))
        writer = sqlite3.connect(board)
        self.addCleanup(writer.close)
        with writer:
            writer.executescript(native.SCHEMA_SQL)
            writer.execute("INSERT INTO tasks(id,title,assignee,status,created_at) VALUES "
                           "('fixture-task','Fixture task',?,'ready',1)", (coder['id'],))
        reader = sqlite3.connect(board.as_uri() + '?mode=ro', uri=True)
        self.addCleanup(reader.close)
        reader.row_factory = sqlite3.Row
        with reader:
            reader.execute('BEGIN')
            self.assertIsNone(native.list_tasks(reader)[0].claim_lock)
            self.assertEqual(native.list_runs(reader, 'fixture-task'), [])
        with writer:
            writer.execute("INSERT INTO task_runs(id,task_id,profile,status,claim_lock,started_at) "
                           "VALUES (1,'fixture-task',?,'running','fixture-claim',2)", (coder['id'],))
            writer.execute("UPDATE tasks SET status='running',claim_lock='fixture-claim',current_run_id=1")
        worker = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'],
                                  env=dict(os.environ, HERMES_HOME=coder['home']))
        try:
            with reader:
                reader.execute('BEGIN')
                task, = native.list_tasks(reader)
                run, = native.list_runs(reader, task.id)
                self.assertEqual((task.current_run_id, task.claim_lock), (run.id, 'fixture-claim'))
                self.assertEqual(run.profile, coder['id'])
                self.assertIsNone(run.ended_at)
            self.assertIn(worker.pid, u.activity(self.roles)['visible_pids'])
            self.assertEqual((u.fingerprint(soul), u.file_mode(soul)), before)
        finally:
            worker.terminate()
            worker.wait(timeout=5)

    def cac_revisions(self):
        """Build synthetic old/new Maker revisions without acquiring upstream trees."""
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        components = manifest['upstream_components']
        components['caveman'] = {'source_revision': 'a' * 40, 'targets': {
            'hermes': ['planner', 'coder', 'reviewer'], 'codex': ['team-codex']}}
        components['caveman-review'] = {'source_component': 'caveman', 'targets': {'hermes': ['reviewer']}}
        manifest_path.write_text(json.dumps(manifest))
        coder = self.repo / 'templates/roles/coder.SOUL.md.template'
        coder_template = coder.read_text()
        legacy_clause = '\nFixture legacy requirement: load caveman.\n'
        coder.write_text(coder_template + legacy_clause)
        installed_coder = Path(self.roles['coder']['home']) / 'SOUL.md'
        installed_coder.write_bytes(installed_coder.read_bytes() + legacy_clause.encode())
        self.commit('fixture legacy upstream assignments')
        before = self.initialize()

        for name in ('caveman', 'caveman-review'):
            del components[name]
        source = 'templates/team-codex-AGENTS.md'
        (self.repo / source).write_text('# Fixture CAC instruction\n')
        manifest['files'] = sorted(set(manifest['files']) | {source})
        major, minor, _ = map(int, before['maker_version'].split('.'))
        manifest['version'] = f'{major}.{minor + 1}.0'
        manifest_path.write_text(json.dumps(manifest))
        skill = self.repo / 'SKILL.md'
        skill.write_text(skill.read_text().replace(f"version: {before['maker_version']}\n",
                                                  f"version: {manifest['version']}\n", 1))
        coder.write_text(coder_template)
        self.change('templates/roles/coder.SOUL.md.template', '\nUse the compact task and resume form.\n')
        return before

    def test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat(self):
        before = self.cac_revisions()
        setup = self.state / 'setup.md'
        setup.write_text(setup.read_text() + f"\nCAC migration: pending; exact base {before['maker_commit']}.\n"
                         'Fixture interruption: staged CAC; retirement and effective loading unverified.\n')
        values = u.setup_data(self.state)['confirmed_values']
        code_home = Path(values['CODEX_HOME'])
        process_home = Path(values['CODEX_PROCESS_HOME'])
        coder = Path(self.roles['coder']['home']) / 'SOUL.md'
        coder.write_text('Local rule: keep the approved resource cap.\n\n' + coder.read_text())
        external = {
            code_home / 'AGENTS.md': b'# Local rules and staged CAC\nKeep the local review boundary.\n',
            code_home / 'AGENTS.override.md': b'# Local override\nKeep the local escalation rule.\n',
            code_home / 'config.toml': b'model = "fixture-model"\n[plugins."ponytail@team-ponytail"]\nenabled = true\n',
            self.root / 'workspace/nested/AGENTS.md': b'# Project rules\nPreserve local scope.\n',
            self.root / 'workspace/.agents/skills/caveman/SKILL.md': b'# Foreign project copy\n',
            self.root / 'coder/plugins/ponytail/plugin.yaml': b'name: ponytail\n',
            process_home / '.agents/skills/caveman/SKILL.md': b'# Legacy Codex copy\n',
        }
        for role in ('planner', 'coder', 'reviewer'):
            home = Path(self.roles[role]['home'])
            external[home / 'config.yaml'] = b'skills:\n  auto_load: [local-skill, caveman]\n'
            external[home / 'skills/caveman/SKILL.md'] = b'# Legacy Hermes copy\n'
        external[self.root / 'reviewer/skills/caveman-review/SKILL.md'] = b'# Locally edited review copy\n'
        for path, contents in external.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(contents)
            path.chmod(0o640)
        saved_setup = setup.read_bytes()

        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertIn('manifest.json:upstream_components', proposal['dependencies'])
        self.assertFalse(proposal['obsolete'])
        self.assertIn(('team-codex', 'caveman'), {(item['role'], item['name']) for item in proposal['foreign']})
        with self.assertRaisesRegex(ValueError, 'Operational dependency changes'):
            u.apply(self.home, plan, decision='proceed', review='Checked fixture scope')
        result = u.apply(self.home, plan, decision='proceed', review='Checked local rule preservation',
                         dependency_review='Fixture file-only decision; companion collision remains open')
        self.assertEqual(result['status'], 'applied')
        updated = u.load_record(self.home)[2]
        self.assertNotEqual(updated['maker_version'], before['maker_version'])
        self.assertEqual(updated['maker_commit'], proposal['maker_commit'])
        self.assertFalse(coder.read_text().startswith('Local rule: keep the approved resource cap.\n'))
        self.assertIn(str(coder), {e['target'] for e in proposal['entries'] if 'local_delta' in e})
        repeat = json.loads(self.proposal().read_text())
        self.assertFalse(repeat['dependencies'] or repeat['conflicts'] or repeat['obsolete'])
        self.assertTrue(all(u.digest(u.decoded(entry['merged'])) == entry['before_hash']
                            for entry in repeat['entries']))
        self.assertEqual(setup.read_bytes(), saved_setup)
        self.assertIn('CAC migration: pending', setup.read_text())
        for path, contents in external.items():
            with self.subTest(path=path):
                self.assertNotIn(str(path), {entry['target'] for entry in updated['managed']})
                self.assertEqual(path.read_bytes(), contents)
                self.assertEqual(path.stat().st_mode & 0o777, 0o640)

    def test_cac_file_rollback_leaves_simulated_companion_changes_for_operator(self):
        """A clean Codex home starts without AGENTS.md; only fixture writes stage it."""
        before = self.cac_revisions()
        plan = self.proposal()
        code_home = Path(before['confirmed_values']['CODEX_HOME'])
        instruction = code_home / 'AGENTS.md'
        coder = Path(self.roles['coder']['home']) / 'SOUL.md'
        old_soul = coder.read_bytes()
        self.assertFalse(instruction.exists())
        self.assertEqual(u.apply(self.home, plan, decision='skip')['status'], 'skipped')
        self.assertEqual(coder.read_bytes(), old_soul)
        self.assertFalse(instruction.exists())
        code_home.mkdir(parents=True, exist_ok=True)
        instruction.write_bytes(b'# Staged CAC fixture\n')
        result = u.apply(self.home, plan, decision='proceed', review='Checked fixture SOUL change',
                         dependency_review='Approved fixture file-only scope')
        run = Path(result['run'])
        self.assertNotEqual(coder.read_bytes(), old_soul)
        self.assertEqual(instruction.read_bytes(), b'# Staged CAC fixture\n')
        instruction.write_bytes(b'# Later local work in team AGENTS.md\n')
        rolled_back = u.rollback(self.home, run, decision='proceed')
        self.assertEqual(rolled_back['status'], 'rolled-back')
        self.assertEqual(coder.read_bytes(), old_soul)
        self.assertEqual(u.load_record(self.home)[2], before)
        self.assertEqual(instruction.read_bytes(), b'# Later local work in team AGENTS.md\n')
        self.assertNotIn(str(instruction), rolled_back['retained_additions'])

    def test_obsolete_file_is_removed_and_classified(self):
        self.initialize()
        relative = 'skills/brownfield-feature-planning/references/project-retrospectives.md'
        (self.repo / relative).unlink()
        self.commit('remove source')
        plan = self.proposal()
        data = json.loads(plan.read_text())
        target = str(self.home / relative)
        record = next(item for item in data['obsolete'] if target in item['targets'])
        self.assertEqual(record['kind'], 'file')
        self.assertEqual(record['role'], 'planner')
        self.assertEqual(record['skill'], 'brownfield-feature-planning')
        self.assertEqual(record['root'], str(self.home / 'skills/brownfield-feature-planning'))
        self.assertEqual(record['state'], 'pristine')
        self.assertEqual(record['findings'], [])
        self.assertEqual([item['kind'] for item in data['removals']], ['file'])
        result = u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual(result['status'], 'applied')
        self.assertFalse((self.home / relative).exists())
        self.assertEqual(result['retained_obsolete'], [])
        self.assertEqual([item['kind'] for item in result['removed']], ['file'])
        self.assertTrue((self.home / 'skills/brownfield-feature-planning/SKILL.md').exists())

    def test_pristine_obsolete_tree_is_removed_with_complete_backup(self):
        installed = self.deassigned_reviewer_skill()
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        trees = [item for item in proposal['obsolete'] if item['kind'] == 'tree']
        self.assertEqual(len(trees), 1)
        tree = trees[0]
        self.assertEqual(tree['role'], 'reviewer')
        self.assertEqual(tree['skill'], 'screenshot-to-code')
        self.assertEqual(tree['root'], str(Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'))
        self.assertEqual(tree['targets'], sorted(installed))
        self.assertEqual(tree['state'], 'pristine')
        self.assertEqual(tree['findings'], [])
        self.assertEqual([item['root'] for item in proposal['removals']], [tree['root']])
        result = u.apply(self.home, plan, decision='proceed', review='checked pristine reviewer candidate')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual([item['root'] for item in result['removed']], [tree['root']])
        self.assertEqual(result['removed'][0]['files'], len(installed))
        self.assertEqual(result['retained_obsolete'], [])
        _, _, record = u.load_record(self.home)
        self.assertEqual(record['retained_obsolete'], [])
        self.assertFalse(Path(tree['root']).exists())
        backup = Path(result['run']) / 'removed' / '0'
        stored = sorted(path.name for path in backup.iterdir() if path.name.isdigit())
        self.assertEqual(stored, [str(index) for index in range(len(installed))])
        self.assertTrue((backup / 'receipt.json').is_file())

    def test_obsolete_classification_is_stable_across_preparations(self):
        self.deassigned_reviewer_skill()
        first = json.loads(self.proposal().read_text())['obsolete']
        second = json.loads(self.proposal().read_text())['obsolete']
        self.assertTrue(first)
        self.assertEqual(first, second)

    def test_local_edit_after_approval_invalidates_proposal(self):
        installed = self.deassigned_reviewer_skill()
        plan = self.proposal()
        target = Path(sorted(installed)[0])
        target.write_bytes(target.read_bytes() + b'\nLate local edit.\n')
        with self.assertRaisesRegex(ValueError, 'drift'):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual(Path(target).read_bytes(), installed[str(target)] + b'\nLate local edit.\n')

    def test_symlink_in_obsolete_tree_is_indeterminate(self):
        installed = self.deassigned_reviewer_skill()
        root = Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'
        (root / 'references/linked.md').symlink_to('/etc/hostname')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        tree = next(item for item in proposal['obsolete'] if item['kind'] == 'tree')
        self.assertEqual(tree['state'], 'indeterminate')
        self.assertTrue(any('linked.md' in finding for finding in tree['findings']), tree['findings'])
        self.assertEqual(proposal['removals'], [])
        result = u.apply(self.home, plan, decision='proceed', review='checked unverifiable candidate')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(result['removed'], [])
        self.assertEqual(result['retained_obsolete'], sorted(installed))
        self.assertTrue(root.exists())

    def test_partially_missing_obsolete_tree_is_locally_modified(self):
        installed = self.deassigned_reviewer_skill()
        gone = sorted(installed)[0]
        Path(gone).unlink()
        proposal = json.loads(self.proposal().read_text())
        tree = next(item for item in proposal['obsolete'] if item['kind'] == 'tree')
        self.assertEqual(tree['state'], 'locally-modified')
        self.assertIn('missing: ' + gone, tree['findings'])

    def test_obsolete_mapping_outside_skill_roots_is_refused(self):
        soul = {'role': 'reviewer', 'source': 'templates/roles/reviewer.SOUL.md.template',
                'target': str(Path(self.roles['reviewer']['home']) / 'SOUL.md'), 'installed_hash': '0' * 64}
        with self.assertRaisesRegex(ValueError, 'outside a skill tree'):
            u.skill_placement(soul, self.roles)
        stray = {'role': 'reviewer', 'source': 'skills/demo/SKILL.md',
                 'target': '/synthetic/elsewhere/SKILL.md', 'installed_hash': '0' * 64}
        with self.assertRaisesRegex(ValueError, 'outside its recorded skill root'):
            u.skill_placement(stray, self.roles)
        candidates = u.obsolete_candidates({soul['target']: soul, stray['target']: stray},
                                           [soul['target'], stray['target']], self.roles)
        self.assertEqual([item['state'] for item in candidates], ['indeterminate'] * 2)
        self.assertEqual(u.obsolete_targets(candidates), sorted([soul['target'], stray['target']]))

    def test_fully_removed_obsolete_tree_is_absent(self):
        installed = self.deassigned_reviewer_skill()
        root = Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'
        shutil.rmtree(root)
        plan = self.proposal()
        tree = next(item for item in json.loads(plan.read_text())['obsolete'] if item['kind'] == 'tree')
        self.assertEqual(tree['state'], 'absent')
        self.assertEqual(tree['targets'], sorted(installed))
        result = u.apply(self.home, plan, decision='proceed', review='checked absent candidate')
        self.assertEqual(result['status'], 'applied')
        self.assertFalse(root.exists())
        self.assertEqual([item['state'] for item in result['removed']], ['absent'])

    def test_reviewer_deassignment_removes_installed_skills(self):
        """Deassigned Maker copies leave the team; the run keeps a complete backup."""
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        names = ('minimal-change-engineering', 'screenshot-to-code')
        self.assertNotIn('project-lib-versioning', manifest['own_skills'])
        for name in names:
            manifest['own_skills'][name]['targets']['hermes'].append('reviewer')
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture old reviewer equipment')
        setup = u.setup_data(self.state)
        previous = {}
        for entry in u.desired(self.repo, 'HEAD', self.roles, setup['confirmed_values'], bindings=self.bindings):
            if entry['role'] == 'reviewer' and entry['source'].startswith('skills/'):
                target = Path(entry['target'])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(entry['content'])
                target.chmod(entry['mode'])
                previous[str(target)] = target.read_bytes()
        self.assertTrue(previous)
        self.initialize()
        # Local changes and untracked learned/reference files survive file apply.
        reviewer = Path(self.roles['reviewer']['home'])
        for name in names:
            main = reviewer / 'skills' / name / 'SKILL.md'
            main.write_bytes(main.read_bytes() + b'\nLocal adaptation.\n')
            learned = main.parent / 'references/local-learning.md'
            learned.parent.mkdir(exist_ok=True)
            learned.write_bytes(b'Learned local rule.\n')
            previous[str(main)] = main.read_bytes()
            previous[str(learned)] = learned.read_bytes()
        # These upstream trees are outside the file helper's managed mappings.
        for name in ('graphify', 'codebase-memory'):
            main = reviewer / 'skills' / name / 'SKILL.md'
            main.parent.mkdir(parents=True)
            main.write_bytes(b'Locally adapted upstream fixture.\n')
            previous[str(main)] = main.read_bytes()
        managed_previous = {
            item['target'] for item in u.load_record(self.home)[2]['managed']
            if item['role'] == 'reviewer' and any(item['source'].startswith(f'skills/{name}/') for name in names)}
        unaffected = {
            str(path): path.read_bytes()
            for role in ('planner', 'coder', 'team-codex')
            for path in (Path(self.roles[role]['home']) /
                         ('.agents/skills' if role == 'team-codex' else 'skills')).rglob('*') if path.is_file()}
        setup_path = self.state / 'setup.md'
        pending = '\nReviewer retirement 1.1.22: pending; pre-update evidence retained.\n'
        setup_path.write_text(setup_path.read_text() + pending)
        setup_before = setup_path.read_bytes()
        for name in names:
            manifest['own_skills'][name]['targets']['hermes'].remove('reviewer')
        manifest_path.write_text(json.dumps(manifest))
        self.commit('fixture deassign reviewer skills without deletion')
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        self.assertEqual(set(u.obsolete_targets(proposal['obsolete'])), managed_previous)
        trees = {item['skill']: item for item in proposal['obsolete'] if item['kind'] == 'tree'}
        self.assertEqual(set(trees), set(names))
        for name, item in trees.items():
            with self.subTest(name=name):
                self.assertEqual(item['state'], 'locally-modified')
                self.assertTrue(any(finding.startswith('modified:') for finding in item['findings']))
                self.assertTrue(any(finding.startswith('extra:') for finding in item['findings']))
        self.assertFalse(proposal['conflicts'])
        result = u.apply(self.home, plan, decision='proceed', review='Checked removed reviewer equipment')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual({item['skill'] for item in result['removed']}, set(names))
        _, _, record = u.load_record(self.home)
        self.assertEqual(record['retained_obsolete'], [])
        self.assertFalse(managed_previous & {item['target'] for item in record['managed']})
        for name in names:
            with self.subTest(name=name):
                self.assertFalse((reviewer / 'skills' / name).exists())
        for name in ('graphify', 'codebase-memory'):
            self.assertEqual((reviewer / 'skills' / name / 'SKILL.md').read_bytes(),
                             b'Locally adapted upstream fixture.\n')
        for target, content in unaffected.items():
            self.assertEqual(Path(target).read_bytes(), content)
        self.assertEqual(setup_path.read_bytes(), setup_before)
        backed_up = [path.read_bytes() for directory in (Path(result['run']) / 'removed').iterdir()
                     for path in directory.iterdir()]
        self.assertIn(b'Learned local rule.\n', backed_up)

    def test_removed_tree_is_restored_by_rollback(self):
        installed = self.deassigned_reviewer_skill()
        root = Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'
        modes = {str(path): u.file_mode(path) for path in root.rglob('*') if path.is_file()}
        plan = self.proposal()
        result = u.apply(self.home, plan, decision='proceed', review='checked removal before rollback')
        self.assertFalse(root.exists())
        rolled_back = u.rollback(self.home, result['run'], decision='proceed')
        self.assertEqual(rolled_back['status'], 'rolled-back')
        self.assertEqual(rolled_back['restored_removed'], [str(root)])
        for target, content in installed.items():
            self.assertEqual(Path(target).read_bytes(), content)
            self.assertEqual(u.file_mode(Path(target)), modes[target])

    def test_initial_record_rejects_profile_id_drift(self):
        path = self.state / 'setup.md'
        path.write_text(path.read_text().replace('"CODER_PROFILE": "fixture-coder"', '"CODER_PROFILE": "wrong-profile"'))
        with self.assertRaisesRegex(ValueError, 'profile ID'):
            self.initialize()

    def test_version_sources_must_agree(self):
        manifest = self.repo / 'manifest.json'
        data = json.loads(manifest.read_text())
        data['version'] = '9.9.9'
        manifest.write_text(json.dumps(data))
        self.commit('inconsistent release')
        with self.assertRaisesRegex(ValueError, 'version'):
            self.initialize()

    def test_renderer_change_is_withheld_not_executed(self):
        self.initialize()
        self.change('references/render_text.py')
        with self.assertRaisesRegex(ValueError, 'renderer'):
            self.proposal()

    def test_apply_rejects_tampered_payload(self):
        self.initialize()
        self.change()
        plan = self.proposal()
        data = json.loads(plan.read_text())
        before = (self.home / 'SOUL.md').read_bytes()
        old_schema = dict(data, schema=1)
        plan.write_bytes(u.json_bytes(old_schema))
        with self.assertRaisesRegex(ValueError, 'Stale or foreign proposal'):
            u.apply(self.home, plan, decision='proceed', review='checked')
        tampered = dict(data, foreign=[{'name': 'invented'}])
        plan.write_bytes(u.json_bytes(tampered))
        with self.assertRaisesRegex(ValueError, 'drift'):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertFalse((self.state / 'runs').exists())
        data['entries'][0].update(merged='RXZpbAo=', absorbed=[1])
        plan.write_bytes(u.json_bytes(data))
        result = u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.home / 'SOUL.md').read_bytes(), before)
        run = Path(result['run'])
        receipt = run / 'result.json'
        journal = json.loads(receipt.read_text())
        self.assertTrue(all(not f['absorbed'] for f in journal['files']))
        # Model a schema 1 rollback receipt and its original proposal.
        for entry in journal['files']:
            entry.pop('absorbed')
            entry['kept'] = False
        receipt.write_bytes(u.json_bytes(journal))
        plan.write_bytes(u.json_bytes(old_schema))
        self.assertEqual(u.rollback(self.home, run, decision='proceed')['status'], 'rolled-back')
        self.assertEqual(u.load_record(self.home)[2]['maker_commit'], self.base)

    def test_baseline_corruption_and_mapping_injection_stop_plan(self):
        record = self.initialize()
        baseline = self.state / 'baselines' / record['managed'][0]['baseline']
        baseline.write_bytes(b'corrupted')
        with self.assertRaisesRegex(ValueError, 'baseline'):
            self.proposal()
        installation = self.state / 'installation.json'
        record['managed'][0]['target'] = str(self.root / 'outside')
        installation.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, 'mapping'):
            self.proposal()

    def test_partial_write_failure_keeps_revision_and_can_rollback(self):
        from unittest.mock import patch
        self.initialize()
        self.change()
        self.change('skills/minimal-change-engineering/SKILL.md')
        plan = self.proposal()
        before = (self.state / 'installation.json').read_bytes()
        real_atomic = u.atomic
        first = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        failing = self.home / 'skills/minimal-change-engineering/SKILL.md'

        def disk_failure(path, *args, **kwargs):
            if Path(path) == failing:
                raise OSError('simulated disk failure at second changed target')
            return real_atomic(path, *args, **kwargs)

        with patch.object(u, 'atomic', side_effect=disk_failure):
            with self.assertRaises(OSError):
                u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        self.assertIn('New upstream instruction.', first.read_text())
        runs = list((self.state / 'runs').iterdir())
        self.assertEqual(len(runs), 1)
        result = json.loads((runs[0] / 'result.json').read_text())
        self.assertEqual(result['status'], 'failed')
        self.assertEqual((runs[0] / 'installation.before.json').read_bytes(), before)
        self.assertEqual(u.rollback(self.home, runs[0], decision='proceed')['status'], 'rolled-back')
        self.assertNotIn('New upstream instruction.', first.read_text())

    def test_additions_are_copied_but_not_deleted_on_rollback(self):
        self.initialize()
        source = self.repo / 'skills/brownfield-feature-planning/references/new.py'
        source.write_text('print("new")\n')
        self.commit('add skill script')
        plan = self.proposal()
        result = u.apply(self.home, plan, decision='proceed', review='checked')
        target = self.home / 'skills/brownfield-feature-planning/references/new.py'
        self.assertEqual(target.read_text(), 'print("new")\n')
        rollback = u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(rollback['retained_additions'], [str(target)])
        self.assertTrue(target.exists())

    def test_rollback_refuses_edits_made_after_update(self):
        self.initialize()
        self.change()
        result = u.apply(self.home, self.proposal(), decision='proceed', review='checked')
        target = self.home / 'SOUL.md'
        target.write_text('New local work\n' + target.read_text())
        with self.assertRaisesRegex(ValueError, 'changed since update'):
            u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertTrue(target.read_text().startswith('New local work'))

    def test_active_process_is_observed_without_stopping_it(self):
        import sys
        process = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'],
                                   env=dict(os.environ, HERMES_HOME=str(self.home)))
        self.addCleanup(process.wait)
        self.addCleanup(process.terminate)
        observed = u.activity(self.roles)
        self.assertEqual(observed['state'], 'active')
        self.assertIn(process.pid, observed['visible_pids'])
        self.assertIsNone(process.poll())

    def test_unknown_activity_is_not_reported_as_idle(self):
        self.assertEqual(u.activity(self.roles)['state'], 'unknown')

    def test_duplicate_homes_and_hardlinks_are_rejected(self):
        duplicated = dict(self.roles)
        duplicated['coder'] = dict(self.roles['coder'], home=str(self.home))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            u.initialize(self.repo, self.home, 'fixture-team', duplicated)
        self.initialize()
        target = self.home / 'SOUL.md'
        os.link(target, self.root / 'soul-hardlink')
        with self.assertRaisesRegex(ValueError, 'regular file'):
            self.proposal()

    def test_delivered_package_versions_agree(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / 'manifest.json').read_text())
        import re
        match = re.search(r'^version: (.+)$', (root / 'SKILL.md').read_text(), re.MULTILINE)
        assert match is not None
        version = match[1]
        self.assertRegex(version, r'^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$')
        self.assertEqual(version, manifest['version'])

    def test_documented_exact_base_keeps_existing_local_changes(self):
        target = self.home / 'SOUL.md'
        target.write_text('Existing local note\n' + target.read_text())
        self.codex_config.unlink()
        record = u.initialize(self.repo, self.home, 'fixture-team', self.roles,
                              base_commit=self.base, basis_evidence='Existing setup proves this exact commit and all own skill copies')
        self.assertEqual(record['maker_commit'], self.base)
        self.assertEqual(record['provenance'], 'documented-setup-baseline')
        self.assertFalse(record['historical_installation_verified'])
        self.assertTrue(target.read_text().startswith('Existing local note'))
        with self.assertRaises(ValueError):
            u.initialize(self.repo, self.home, 'other-team', self.roles, base_commit='HEAD')

    def test_final_receipt_failure_does_not_advance_metadata(self):
        from unittest.mock import patch
        self.initialize()
        self.change()
        plan = self.proposal()
        before = (self.state / 'installation.json').read_bytes()
        real_atomic = u.atomic
        failed = False

        def receipt_failure(path, data, *args, **kwargs):
            nonlocal failed
            if Path(path).name == 'result.json' and json.loads(data)['status'] == 'applied' and not failed:
                failed = True
                raise OSError('simulated receipt disk failure')
            return real_atomic(path, data, *args, **kwargs)

        with patch.object(u, 'atomic', side_effect=receipt_failure):
            with self.assertRaises(OSError):
                u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        run = next((self.state / 'runs').iterdir())
        self.assertEqual(json.loads((run / 'result.json').read_text())['status'], 'failed')
        self.assertEqual(u.rollback(self.home, run, decision='proceed')['status'], 'rolled-back')

    def test_cli_end_to_end_with_readback(self):
        import sys
        script = Path(__file__).with_name('update_team.py')
        roles = self.root / 'native-roles.json'
        roles.write_text(json.dumps(self.roles))

        def cli(*arguments, success=True) -> Any:
            result = subprocess.run([sys.executable, '-B', str(script), '--repo', str(self.repo), *arguments],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
            return json.loads(result.stdout) if success else result.stderr

        record = cli('init', '--home', str(self.home), '--team-id', 'cli-team', '--roles', str(roles))
        self.assertEqual(record['maker_commit'], self.base)
        self.change()
        plan = cli('plan', '--home', str(self.home))
        self.assertEqual(plan['maker_commit'], self.git('rev-parse', 'HEAD').strip())
        error = cli('apply', '--home', str(self.home), '--proposal', plan['proposal'], success=False)
        self.assertIn('explicit proceed/skip decision', error)
        result = cli('apply', '--home', str(self.home), '--proposal', plan['proposal'],
                     '--activity-decision', 'proceed', '--semantic-review', 'Agent reviewed changed skill instructions')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(json.loads((Path(result['run']) / 'result.json').read_text())['status'], 'applied')
        restored = cli('rollback', '--home', str(self.home), '--run', result['run'], '--activity-decision', 'proceed')
        self.assertEqual(restored['status'], 'rolled-back')
        self.assertEqual(json.loads((self.state / 'installation.json').read_text())['maker_commit'], self.base)
        inventory = self.root / 'native-homes.json'
        inventory.write_text(json.dumps([{'id': 'native-resolved-planner', 'home': str(self.home)}]))
        discovered = cli('discover', '--homes', str(inventory))
        self.assertEqual(discovered[0]['team_id'], 'cli-team')

    def test_missing_proposal_stops_with_clear_error(self):
        self.initialize()
        with self.assertRaisesRegex(ValueError, 'Missing required file'):
            u.apply(self.home, self.state / 'proposals/missing.json', decision='proceed', review='checked')

    def test_discovery_failure_does_not_hide_independent_team(self):
        self.initialize()
        link = self.root / 'linked-native-home'
        link.symlink_to(self.home, target_is_directory=True)
        found = u.discover([{'id': 'bad-home', 'home': str(link)}, {'id': 'actual-planner', 'home': str(self.home)}])
        self.assertEqual([item['status'] for item in found], ['failed', 'recorded'])
        self.assertEqual(found[1]['team_id'], 'fixture-team')

    def test_nested_coder_codex_home_supports_init_plan_apply(self):
        nested = Path(self.roles['coder']['home']) / 'devteam/user-home'
        self.assertEqual(self.roles['team-codex']['home'], str(nested))
        self.initialize()
        self.change('skills/screenshot-to-code/SKILL.md')
        result = u.apply(self.home, self.proposal(), decision='proceed', review='checked nested layout')
        self.assertEqual(result['status'], 'applied')
        self.assertIn('New upstream instruction.', (nested / '.agents/skills/screenshot-to-code/SKILL.md').read_text())

    def test_nested_codex_home_cannot_overlap_managed_skill_area(self):
        nested = Path(self.roles['coder']['home']) / 'skills/codex-home'
        nested.mkdir(parents=True)
        self.roles['team-codex']['home'] = str(nested)
        with self.assertRaisesRegex(ValueError, 'collid|overlap|Overlapping'):
            self.initialize()

    def test_missing_managed_files_block_apply_without_advancing_record(self):
        self.initialize()
        before = (self.state / 'installation.json').read_bytes()
        self.change('skills/minimal-change-engineering/SKILL.md')
        for relative in ('SOUL.md', 'skills/brownfield-feature-planning/SKILL.md'):
            with self.subTest(relative=relative):
                target = self.home / relative
                saved = target.read_bytes()
                target.unlink()
                plan = self.proposal()
                self.assertIn(str(target), json.loads(plan.read_text())['conflicts'])
                with self.assertRaises(ValueError):
                    u.apply(self.home, plan, decision='proceed', review='checked')
                self.assertFalse(target.exists())
                self.assertEqual((self.state / 'installation.json').read_bytes(), before)
                target.write_bytes(saved)

    def test_present_empty_file_is_replaced_as_a_local_deviation(self):
        self.initialize()
        target = self.home / 'SOUL.md'
        before = target.read_bytes()
        target.write_bytes(b'')
        self.change()
        plan = self.proposal()
        data = json.loads(plan.read_text())
        self.assertNotIn(str(target), data['conflicts'])
        self.assertIn(str(target), {e['target'] for e in data['entries'] if 'local_delta' in e})
        result = u.apply(self.home, plan, decision='proceed', review='checked deliberate empty local file')
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(u.rollback(self.home, Path(result['run']), decision='proceed')['status'], 'rolled-back')
        self.assertEqual(target.read_bytes(), b'')

    def test_updates_preserve_local_modes_and_private_state(self):
        self.initialize()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.chmod(0o640)
        self.change()
        plan = self.proposal()
        result = u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual(target.stat().st_mode & 0o7777, 0o640)
        for path in self.state.rglob('*'):
            if path.is_file() and path.name != 'setup.md':
                self.assertEqual(path.stat().st_mode & 0o7777, 0o600, str(path))
        u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.stat().st_mode & 0o7777, 0o640)
        self.assertNotIn('New upstream instruction.', target.read_text())

    def test_new_executable_helper_uses_owner_only_mode_and_runs(self):
        self.initialize()
        source = self.repo / 'skills/brownfield-feature-planning/references/new.sh'
        source.write_text('#!/bin/sh\nprintf "helper-ok\\n"\n')
        source.chmod(0o755)
        plain = source.with_name('new.txt')
        plain.write_text('plain\n')
        self.commit('add executable helper')
        result = u.apply(self.home, self.proposal(), decision='proceed', review='checked helper')
        target = self.home / source.relative_to(self.repo)
        self.assertEqual(target.stat().st_mode & 0o7777, 0o700)
        self.assertEqual(target.with_name('new.txt').stat().st_mode & 0o7777, 0o600)
        self.assertEqual(subprocess.check_output([str(target)], text=True), 'helper-ok\n')
        restored = u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertIn(str(target), restored['retained_additions'])
        self.assertEqual(target.stat().st_mode & 0o7777, 0o700)

    def test_mode_drift_after_plan_blocks_apply(self):
        self.initialize()
        self.change()
        plan = self.proposal()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.chmod(0o711)
        before = (self.state / 'installation.json').read_bytes()
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual(target.stat().st_mode & 0o7777, 0o711)
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def test_rollback_refuses_mode_changes_after_update(self):
        self.initialize()
        self.change()
        result = u.apply(self.home, self.proposal(), decision='proceed', review='checked')
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        target.chmod(0o711)
        with self.assertRaisesRegex(ValueError, 'changed since update'):
            u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.stat().st_mode & 0o7777, 0o711)

    def test_malformed_records_fail_per_home_and_discovery_continues(self):
        record = self.initialize()
        marker = self.state / 'installation.json'
        other = Path(self.roles['reviewer']['home'])
        (other / 'devteam').mkdir(mode=0o700)
        (other / 'devteam/setup.md').write_text('existing setup marker')
        invalid = [[], None, 'record', {}, dict(record, roles=[]),
                   dict(record, roles=dict(self.roles, coder=[])),
                   dict(record, roles=dict(self.roles, coder={'id': [], 'home': 7})),
                   dict(record, managed={}), dict(record, managed=[None]),
                   dict(record, managed=[dict(record['managed'][0], baseline=[])]),
                   dict(record, confirmed_values=[]), dict(record, maker_commit=[])]
        for value in invalid:
            with self.subTest(record=value):
                marker.write_text(json.dumps(value))
                found = u.discover([{'home': str(self.home)}, {'home': str(other)}])
                self.assertEqual([item['status'] for item in found], ['failed', 'unrecorded'])
                self.assertEqual(found[0]['home'], str(self.home))
                self.assertTrue(found[0]['error'])
                with self.assertRaises(ValueError):
                    u.load_record(self.home)

    def test_malformed_inventory_entries_do_not_hide_valid_team(self):
        self.initialize()
        for item in (None, [], 'home', {}, {'home': None}, {'home': []}, {'home': 7}):
            with self.subTest(item=item):
                found = u.discover([item, {'home': str(self.home)}])
                self.assertEqual([entry['status'] for entry in found], ['failed', 'recorded'])
        for inventory in (None, {}, 'homes'):
            with self.subTest(inventory=inventory), self.assertRaises(ValueError):
                u.discover(inventory)

    def test_discovery_uses_supplied_native_homes_not_names(self):
        self.initialize()
        found = u.discover([{'id': 'unexpected', 'home': str(self.home)}, {'id': 'coder', 'home': self.roles['coder']['home']}])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['team_id'], 'fixture-team')


if __name__ == '__main__':
    unittest.main()
