"""Offline Windows delivery tests: no profile, service or WSL instance required."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / 'skill'
HELPER = ROOT / 'references/windows_wsl.py'
sys.path.insert(0, str(HELPER.parent))
try:
    import windows_wsl as w
finally:
    sys.path.pop(0)


class WindowsTests(unittest.TestCase):
    def test_exact_delivery_and_external_scope(self):
        manifest = json.loads((ROOT / 'manifest.json').read_bytes())
        self.assertIn('references/install-in-windows.md', manifest['files'])
        self.assertIn('references/windows_wsl.py', manifest['files'])
        expected = {'planner': ['brownfield-feature-planning', 'devteam-cleanup',
                                'plan-versioning-semver'], 'reviewer': ['build-evidence']}
        for role, skills in expected.items():
            for skill in skills:
                before = (ROOT / 'skills' / skill / 'SKILL.md').read_bytes()
                after = w.render_skill(role, skill)
                self.assertIn(b'platforms: [linux, windows]', after)
                self.assertEqual(after.replace(b'[linux, windows]', b'[linux]'), before)
        before = b'---\r\nplatforms: [linux]\r\n---\r\nexample platforms: [linux]\r\n'
        for role in ('planner', 'coder', 'reviewer'):
            after = w.render_skill(role, 'dev-environment', before)
            self.assertEqual(after, before.replace(b'[linux]', b'[linux, windows]', 1))
        for role, skill in [('team-codex', 'build-evidence'), ('coder', 'build-evidence'),
                            ('planner', 'retro'), ('planner', '../other')]:
            with self.assertRaises(ValueError):
                w.render_skill(role, skill)
        for data in [before[5:], before.replace(b'---\r\nexample', b'platforms: [linux]\r\n---\r\nexample'),
                     before.replace(b'[linux]', b'[linux, windows]')]:
            with self.assertRaises(ValueError):
                w.render_skill('planner', 'dev-environment', data)

    def test_probe_uses_target_os_and_unexpanded_paths(self):
        project = r'C:\Some Dir\$(example)'
        mount = '/mnt/c/Some Dir/$(example)'
        for machine, arch in [('aarch64', 'arm64'), ('x86_64', 'amd64')]:
            with patch.object(w, 'query', side_effect=['1001', machine, mount, mount, '41ed', project]) as q:
                report = w.probe('Linux Test', 'operator', project, 'wsl.exe')
                self.assertEqual(report['linux_arch'], arch)
                self.assertEqual(report['linux_path'], mount)
                self.assertIn(project, q.call_args_list[2].args)
                self.assertEqual(q.call_args_list[0].args[0][1:5], ['-d', 'Linux Test', '-u', 'operator'])
        for values in [['0'], ['1001', 'unknown'],
                       ['1001', 'x86_64', mount, mount, '81a4', project],  # regular file
                       ['1001', 'x86_64', mount, mount, '41ed', r'D:\other']]:
            with self.assertRaises(ValueError), patch.object(w, 'query', side_effect=values):
                w.probe('Linux Test', 'operator', project, 'wsl.exe')

    def test_probe_rejects_parent_segments_and_propagates_wsl_failure(self):
        with patch.object(w, 'query', side_effect=subprocess.CalledProcessError(1, 'wsl.exe')) as q:
            with self.assertRaises(ValueError):
                w.probe('Linux', 'operator', r'C:\old\..\new', 'wsl.exe')
            q.assert_not_called()
            with self.assertRaises(subprocess.CalledProcessError):
                w.probe('Linux', 'operator', r'C:\new', 'wsl.exe')

    def test_store_cli(self):
        home = r'C:\Team\Planner'
        bindings = dict(roles={'planner': dict(home=home, id='p')}, board='alpha',
                        triage_recovery=dict(runtime='windows-store', board='alpha',
                        dispatcher_home=r'C:\Data', db=r'C:\Data\kanban.db', planner_profile='p',
                        script=home + r'\skills\brownfield-feature-planning\scripts\recover_triage.py'))
        def render():
            return subprocess.run([sys.executable, '-B', HELPER, 'recovery'],
                                  input=json.dumps(bindings).encode(), capture_output=True)
        result = render()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith(b'#!/bin/sh\n'))
        self.assertIn(b'RECOVERY_GATEWAY', result.stdout)
        bindings['board'] = 'other'
        self.assertNotEqual(render().returncode, 0)
