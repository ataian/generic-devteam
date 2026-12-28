"""Maker binding and installed launcher contracts in isolated file fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
SOURCE = 'skills/brownfield-feature-planning/scripts/recover-triage'


class BoundRecoveryTests(unittest.TestCase):
    def test_maker_installs_callable_binding_without_runtime_setup(self):
        # Catch missing generation, unsafe shell quoting and runtime setup reads.
        self.assertTrue((ROOT / 'references/bind_recovery.py').is_file(), 'Maker binder missing')
        import bind_recovery as b
        with tempfile.TemporaryDirectory(prefix="bound ' fixture ") as directory:
            root = Path(directory)
            home = root / 'planner home'
            state = home / 'devteam'
            state.mkdir(parents=True, mode=0o700)
            script = home / 'skills/brownfield-feature-planning/scripts/recover_triage.py'
            script.parent.mkdir(parents=True)
            # An argv recorder isolates launcher execution from native mutations.
            script.write_text('import json,sys\nprint(json.dumps(sys.argv[1:]))\n')
            interpreter = root / "python ' executable"
            interpreter.symlink_to(sys.executable)
            binding = {'python': str(interpreter), 'script': str(script),
                       'db': str(root / "board ' ; $(false).db"), 'planner_profile': 'fixture-planner'}
            record = {'confirmed_values': {}, 'confirmed_bindings': {
                'roles': {'planner': {'id': 'fixture-planner', 'home': str(home)}},
                'triage_recovery': binding}}
            setup = state / 'setup.md'
            setup.write_text('```json\n' + json.dumps(record) + '\n```\n')
            setup.chmod(0o600)
            for pinned in ['/mnt/c/Program Files/WindowsApps/Hermes_1/python.exe',
                           '/home/x/installs/key/environments/gen/venv/bin/python']:
                binding['python'] = pinned
                setup.write_text('```json\n' + json.dumps(record) + '\n```\n')
                with self.assertRaisesRegex(ValueError, 'versioned'):
                    b.install(home)
            binding['python'] = str(interpreter)
            setup.write_text('```json\n' + json.dumps(record) + '\n```\n')
            launcher = b.install(home)
            self.assertEqual(launcher, home / SOURCE)
            self.assertEqual(launcher.stat().st_mode & 0o777, 0o700)
            setup.rename(state / 'audit-only.md')
            for task in ['exact task ID', "-x'; $(touch NEVER)"]:
                result = subprocess.run([str(launcher), task], cwd=root, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), ['--db', binding['db'],
                    '--planner-profile', 'fixture-planner', '--task-id=' + task])
            for args in [[], ['one', 'two'], ['']]:
                result = subprocess.run([str(launcher), *args], cwd=root, text=True, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / 'NEVER').exists())

    def test_follow_pm_generation_without_rebinding(self):
        import hashlib
        import os
        import shutil
        import bind_recovery as b
        with tempfile.TemporaryDirectory(prefix="PM ' $(false) ") as tmp:
            root = Path(tmp)
            home = root / 'planner'
            source = root / 'checkout'
            module = source / 'hermes_cli'
            module.mkdir(parents=True)
            (module / '__init__.py').touch()
            (module / 'kanban_db.py').write_text(
                'from pathlib import Path\n'
                'def board_dir(board): return Path(__file__).parents[2] / board\n'
                'def kanban_db_path(board): return board_dir(board) / "kanban.db"\n'
                'def specify_triage_task(conn, task_id, *, title=None, body=None, assignee=None, author=None): pass\n')
            db = root / 'alpha' / 'kanban.db'
            db.parent.mkdir()
            db.touch()
            script = home / b.SCRIPT
            script.parent.mkdir(parents=True)
            runtime = script.with_name('recovery_runtime.py')
            shutil.copy(ROOT / b.RUNTIME, runtime)
            script.write_text('import sys,json,os\n'
                              'assert os.environ["HERMES_KANBAN_DB"] == sys.argv[2]\n'
                              'print(json.dumps([sys.prefix, *sys.argv[1:]]))\n')
            binding = dict(runtime='linux-pm', dispatcher_home=str(root), source=str(source),
                           board='alpha', script=str(script), db=str(db), planner_profile='planner')
            roles = {'planner': {'id': 'planner', 'home': str(home)}}
            launcher = home / SOURCE
            setup = home / 'devteam/setup.md'
            setup.parent.mkdir(mode=0o700)
            record = {'confirmed_values': {}, 'confirmed_bindings': {
                'roles': roles, 'board': 'alpha', 'triage_recovery': binding}}
            setup.write_text('```json\n' + json.dumps(record) + '\n```\n')
            setup.chmod(0o600)
            self.assertEqual(b.install(home), launcher)
            content = launcher.read_bytes()
            setup.unlink()
            install = root / 'installs' / hashlib.sha256(str(source).encode()).hexdigest()[:16]
            state = root / 'gateway_state.json'
            task = "id'; $(touch NEVER)"

            def run(*args, **env):
                return subprocess.run([launcher, *args], cwd=root,
                                      env={**os.environ, 'HERMES_KANBAN_DB': str(db), **env},
                                      text=True, capture_output=True, timeout=10)

            for gen in ('a' * 32, 'b' * 32):
                venv = install / 'environments' / gen / 'venv'
                (venv / 'bin').mkdir(parents=True)
                (venv / 'pyvenv.cfg').write_text('home = ' + str(Path(sys.executable).parent) + '\n')
                exe = venv / 'bin/python'
                exe.symlink_to(sys.executable)
                facts = install / 'facts.json'
                facts.write_text(json.dumps({'packages': {'venv': {'environment': str(venv)}}}))
                with subprocess.Popen([exe, '-I', '-c', 'import sys; sys.stdin.read()', 'gateway'],
                                      stdin=subprocess.PIPE) as proc:
                    try:
                        start = int(Path(f'/proc/{proc.pid}/stat').read_text().rsplit(')', 1)[1].split()[19])
                        live = dict(pid=proc.pid, start_time=start, kind='hermes-gateway',
                                    gateway_state='running', hermes_home=str(root))
                        state.write_text(json.dumps(live))
                        check = run('--check')
                        self.assertEqual(check.returncode, 0, check.stderr)
                        self.assertEqual(json.loads(check.stdout)['db'], str(db))
                        saved_db = db.rename(db.with_suffix('.saved'))
                        try:
                            db.mkdir()
                            self.assertNotEqual(run('--check').returncode, 0)
                        finally:
                            if db.is_dir():
                                db.rmdir()
                            saved_db.rename(db)
                        missing = script.rename(script.with_suffix('.missing'))
                        self.assertNotEqual(run('--check').returncode, 0)
                        missing.rename(script)
                        result = run(task)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), [str(venv), '--db', str(db),
                                         '--planner-profile', 'planner', '--task-id=' + task])
                        self.assertFalse((root / 'NEVER').exists())
                        self.assertEqual(launcher.read_bytes(), content)
                        self.assertNotIn(gen.encode(), content)
                        self.assertNotEqual(run(task, HERMES_KANBAN_DB=str(root / 'other')).returncode, 0)
                        state.write_text(json.dumps(dict(live, start_time=start + 1)))
                        self.assertNotEqual(run(task).returncode, 0)
                        state.write_text(json.dumps(live))
                        facts.write_text('{}')
                        self.assertNotEqual(run(task).returncode, 0)
                    finally:
                        proc.stdin.close()
                shutil.rmtree(venv.parent)

    def test_store_gateway_requires_live_venv_and_pid(self):
        import os
        import runpy
        from unittest.mock import patch
        import bind_recovery as b
        gateway = runpy.run_path(str(ROOT / b.RUNTIME))['gateway']
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            state = dict(pid=123, start_time=100, kind='hermes-gateway', gateway_state='running', hermes_home=tmp)
            (home / 'gateway_state.json').write_text(json.dumps(state))
            generations = home / 'installs' / ('a' * 16) / 'environments'
            live = generations / ('b' * 32) / 'venv'
            selected = generations / ('c' * 32) / 'venv'
            live.mkdir(parents=True)
            selected.mkdir(parents=True)
            evidence = dict(RECOVERY_GATEWAY='123:100', RECOVERY_VENV=live.as_posix())
            with patch.object(sys, 'platform', 'win32'), patch.dict(os.environ, evidence):
                self.assertEqual(gateway(home, live), 123)
                with self.assertRaises(SystemExit):
                    gateway(home, selected)
                (home / 'gateway_state.json').write_text(json.dumps(dict(state, start_time=101)))
                with self.assertRaises(SystemExit):
                    gateway(home, live)
                (home / 'gateway_state.json').write_text(json.dumps(state))
                os.environ['RECOVERY_GATEWAY'] = '124:100'
                with self.assertRaises(SystemExit):
                    gateway(home, live)

    def test_store_launcher_has_no_version_or_task_interpolation(self):
        import bind_recovery as b
        home = r"C:\Users\O'Brien $(false)\Planner"
        roles = {'planner': dict(home=home, id='fixture')}
        binding = dict(runtime='windows-store', dispatcher_home=r'C:\Data Root',
                       board='sample', script=str(b.PureWindowsPath(home) / b.SCRIPT),
                       db=r'C:\Data Root\board.db', planner_profile='fixture')
        launcher = b.render_launcher((ROOT / SOURCE).read_bytes(), binding, roles).decode()
        self.assertIn('Get-AppxPackage', launcher)
        self.assertNotIn('WindowsApps', launcher)
        self.assertNotRegex(launcher, r'(?i)environments[\\/][0-9a-f]{32}')
        self.assertIn('$p.Modules', launcher)
        self.assertIn('Sort-Object -Unique', launcher)
        self.assertIn('$live.Count -ne 1', launcher)
        self.assertIn('$($p.Id):$($state.start_time)|$($live[0])|$base|', launcher)
        self.assertIn('export RECOVERY_VENV="${rest%%|*}"', launcher)
        self.assertNotIn('$1', launcher.split('-Command ', 1)[1].split(') || exit', 1)[0])
        subprocess.run(['/bin/sh', '-n'], input=launcher, text=True, check=True)

    def test_binding_rejects_wrong_profile_and_script(self):
        self.assertTrue((ROOT / 'references/bind_recovery.py').is_file(), 'Maker binder missing')
        import bind_recovery as b
        roles = {'planner': {'id': 'fixture-planner', 'home': '/synthetic/planner'}}
        binding = {'python': '/synthetic/python', 'db': '/synthetic/board.db',
                   'script': '/synthetic/planner/skills/brownfield-feature-planning/scripts/recover_triage.py',
                   'planner_profile': 'fixture-planner'}
        template = (ROOT / SOURCE).read_bytes()
        for bad in [dict(binding, planner_profile='other-team'), dict(binding, script='/other/script'),
                    dict(binding, python='relative'), dict(binding, db='/bad\npath')]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                b.render_launcher(template, bad, roles)


if __name__ == '__main__':
    unittest.main()
