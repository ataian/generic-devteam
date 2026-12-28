"""Isolated updater contracts. No live Hermes calls or profile writes."""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "references"))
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
        original = Path(__file__).resolve().parents[2] / 'skill'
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

    def test_codex_config_refusal_leaves_team_uninitialized(self):
        good = self.codex_config.read_bytes()
        delivered = {Path(e['target']): Path(e['target']).read_bytes() for e in
                     u.desired(self.repo, self.base, self.roles,
                               u.setup_data(self.state)['confirmed_values'], bindings=self.bindings)}
        for config in (None, b'[plugins.fixture]\nenabled = true\n', b'\xff',
                       b'model = [', good.replace(b'fixture-model', b'other-model'),
                       good.replace(b'"medium"', b'"high"'),
                       good.replace(b'model_reasoning_effort = "medium"\n', b''),
                       b'[profiles.fixture]\n' + good, good.replace(b'"fixture-model"', b'123')):
            with self.subTest(config=config):
                if config is None:
                    self.codex_config.unlink()
                else:
                    self.codex_config.write_bytes(config)
                result = subprocess.run([sys.executable, '-B', u.__file__, '--repo', str(self.repo),
                                         'init', '--home', str(self.home), '--team-id', 'fixture-team'],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                self.assert_no_installation_baseline()
                self.assertEqual(
                    self.codex_config.read_bytes() if self.codex_config.exists() else None, config)
                self.assertEqual({path: path.read_bytes() for path in delivered}, delivered)

    def test_missing_confirmed_codex_settings_leave_team_uninitialized(self):
        original_setup = (self.state / 'setup.md').read_bytes()
        config = self.codex_config.read_bytes()
        for key, value in (('CODEX_MODEL', None), ('CODEX_REASONING_DEFAULT', ' ')):
            with self.subTest(key=key):
                (self.state / 'setup.md').write_bytes(original_setup)
                self.change_codex_setup_value(key, value)
                with self.assertRaises(ValueError):
                    self.initialize()
                self.assert_no_installation_baseline()
                self.assertEqual(self.codex_config.read_bytes(), config)

    def test_codex_readback_ignores_ambient_config_homes(self):
        ambient = self.root / 'ambient'
        alternate_homes = (ambient, ambient / '.codex', Path(self.roles['team-codex']['home']))
        valid = self.codex_config.read_bytes()
        for home in alternate_homes:
            home.mkdir(exist_ok=True)
            (home / 'config.toml').write_bytes(valid)
        invalid = b'model = "wrong-model"\nmodel_reasoning_effort = "medium"\n'
        self.codex_config.write_bytes(invalid)
        with patch.dict(os.environ, {'HOME': str(ambient), 'CODEX_HOME': str(ambient)}):
            with self.assertRaises(ValueError):
                self.initialize()
        self.assert_no_installation_baseline()
        self.assertEqual(self.codex_config.read_bytes(), invalid)
        for home in alternate_homes:
            self.assertEqual((home / 'config.toml').read_bytes(), valid)

    def test_codex_readback_rejects_relocated_and_symlinked_config(self):
        foreign = self.root / 'other-codex-home'
        foreign.mkdir()
        (foreign / 'config.toml').write_bytes(self.codex_config.read_bytes())
        self.change_codex_setup_value('CODEX_HOME', str(foreign), render_coder=True)
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()
        self.change_codex_setup_value('CODEX_HOME', str(self.codex_config.parent), render_coder=True)
        self.codex_config.unlink()
        self.codex_config.symlink_to(foreign / 'config.toml')
        with self.assertRaises(ValueError):
            self.initialize()
        self.assertEqual(self.codex_config.readlink(), foreign / 'config.toml')
        self.assert_no_installation_baseline()

    def test_codex_readback_retry_preserves_unmanaged_config(self):
        self.change_codex_setup_value('CODEX_REASONING_MAX', 'high', render_coder=True)
        correct = (self.codex_config.read_bytes() +
                   b'[model_providers.fixture]\nname = "fixture"\n')
        self.codex_config.write_bytes(correct.replace(b'"medium"', b'"high"'))
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()
        self.codex_config.write_bytes(correct)
        self.initialize()
        self.assertTrue((self.state / 'installation.json').is_file())
        self.assertTrue((self.state / 'baselines').is_dir())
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

    def test_absorb_rejects_unknown_id(self):
        target, _ = self.paragraph_fixture()
        local = b'Alpha\r\n\r\nSite note.\r\n\r\nBeta\r\n\r\nOmega\r\n'
        target.write_bytes(local)
        plan = self.proposal()
        proposal_bytes = plan.read_bytes()
        marker = self.state / 'installation.json'
        before = marker.read_bytes()

        with self.assertRaises(ValueError):
            u.apply(self.home, plan, 'proceed', 'Reviewed site note', absorb=[f'{target}#1', f'{target}#99'])
        self.assertEqual(target.read_bytes(), local)
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'runs').exists())
        self.assertEqual(plan.read_bytes(), proposal_bytes)
        u.apply(self.home, plan, 'proceed', 'Reviewed site note', absorb=[f'{target}#1'])
        self.assertEqual(target.read_bytes(), local)


    def test_changed_paragraph_is_reported_as_loss_with_both_texts(self):
        target, _ = self.paragraph_fixture()
        local = b'Alpha\r\n\r\nLocal rewrite.\r\n\r\nOmega\r\n'
        target.write_bytes(local)
        replacement = b'Alpha\r\n\r\nMaker rewrite.\r\n\r\nOmega\r\n'
        (self.repo / target.relative_to(self.home)).write_bytes(replacement)
        self.commit('fixture paragraph replacement')

        plan = self.proposal()
        proposal = json.loads(plan.read_bytes())
        entry = next(entry for entry in proposal['entries'] if entry['target'] == str(target))
        loss = next(item for item in entry['local_delta']['changed'] if item['alt'] == 'Local rewrite.')
        self.assertEqual(loss['neu'], 'Maker rewrite.')
        self.assertEqual(target.read_bytes(), local)
        u.apply(self.home, plan, 'proceed', 'Accepted the reported replacement')
        self.assertEqual(target.read_bytes(), replacement)

    def test_absorb_plan_apply_and_followup(self):
        self.initialize()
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
        self.assertEqual(skill.read_bytes(), local)
        entry = next(e for e in proposal['entries'] if e['target'] == str(skill))
        candidates = {item['text']: item['id'] for item in entry['local_delta']['added']}
        soul_entry = next(e for e in proposal['entries'] if e['target'] == str(soul))
        soul_note = next(item['id'] for item in soul_entry['local_delta']['added']
                         if item['text'] == 'Local team rule.')
        cli('apply', '--home', str(self.home), '--proposal', proposal['proposal'],
            '--activity-decision', 'proceed', '--semantic-review', 'Approved site rules',
            '--absorb', f"{skill}#{candidates['Tail']}", '--absorb', f'{soul}#{soul_note}',
            '--absorb', f"{skill}#{candidates['Second']}", '--absorb', f"{skill}#{candidates['First']}")
        self.assertEqual(skill.read_bytes(), local.removeprefix(b'Head\r\n\r\n'))
        self.assertEqual(soul.read_bytes(), soul_base + b'\nLocal team rule.\n')
        following = self.proposal()
        u.apply(self.home, following, decision='proceed', review='Use Maker paragraphs')
        self.assertEqual(skill.read_bytes(), pristine)
        self.assertEqual(soul.read_bytes(), soul_base)

    def deassigned_reviewer_skill(self):
        """Install one Maker skill into the Reviewer home, then deassign it."""
        name = 'screenshot-to-code'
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

    def test_settings_required_only_in_target_manifest(self):
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        manifest.pop('settings')
        path.write_text(json.dumps(manifest))
        self.commit('old manifest without settings')
        self.initialize()
        marker = self.state / 'installation.json'
        before = marker.read_bytes()
        with self.assertRaises(ValueError):
            self.proposal()
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'proposals').exists())
        manifest['settings'] = {'planner': {'kanban.auto_subscribe_on_create': False}}
        path.write_text(json.dumps(manifest))
        self.commit('target settings')
        self.assertEqual(json.loads(self.proposal().read_text())['settings'], manifest['settings'])

    def historical_installation(self, commit, legacy=False):
        original = Path(__file__).resolve().parents[2]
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

    def test_codex_process_home_conflict_is_rejected(self):
        self.change_codex_setup_value('CODEX_PROCESS_HOME', '/other/home')
        config = self.codex_config.read_bytes()
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()
        self.assertEqual(self.codex_config.read_bytes(), config)

    OLD_311 = '4e2fe1e29c2050b8835fdb4a268e0ed14f29d410'

    def environment_311_installation(self):
        """Exact 3.1.1 source fixture, including the old owned demo/environment trees."""
        original = Path(__file__).resolve().parents[2]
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
        self.environment_311_installation()
        old = 'Synthetic-Demo-Passphrase-9'
        script = Path(__file__).resolve().parents[2] / 'skill/references/update_team.py'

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
        marker = self.state / 'installation.json'
        before = (soul.read_bytes(), marker.read_bytes())
        failure = subprocess.run(
            [sys.executable, '-B', str(script), '--repo', str(self.repo), 'apply', '--home', str(self.home),
             '--proposal', proposal['proposal'], '--activity-decision', 'proceed',
             '--semantic-review', 'Checked', '--dependency-decision', 'Checked', '--absorb', f'{soul}#{old}'],
            text=True, capture_output=True)
        self.assertEqual(failure.returncode, 1)
        self.assertNotIn(old, failure.stdout + failure.stderr)
        self.assertEqual((soul.read_bytes(), marker.read_bytes()), before)
        self.assertFalse((self.state / 'runs').exists())
        self.assertIn(str(Path(self.roles['coder']['home']) / 'skills/demo-handover/SKILL.md'),
                      u.obsolete_targets(stored['obsolete']))
        self.assertIn(str(self.home / 'skills/dev-environment/references/requested-demo.md'),
                      u.obsolete_targets(stored['obsolete']))

        result = u.apply(self.home, proposal['proposal'], decision='proceed',
                         review='Checked the rendered roles and the retired demo policy',
                         dependency_review='Reviewed one-off 4.0.0 adoption; no live team touched')
        self.assertEqual(result['status'], 'applied')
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

    def test_old_installation_missing_path_binding_stops_without_writes(self):
        setup = self.historical_installation('da11a12710aace9a0522c88fd8fb3ef378711d0c')
        marker = (self.state / 'installation.json').read_bytes()
        before = (self.home / 'SOUL.md').read_bytes()
        for field in ('PROJECT_DIR', 'REPOSITORY_ROOTS'):
            values = dict(setup['confirmed_values'])
            del values[field]
            (self.state / 'setup.md').write_text('```json\n' + json.dumps(dict(setup, confirmed_values=values)) + '\n```\n')
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.proposal()
            self.assertEqual((self.home / 'SOUL.md').read_bytes(), before)
            self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        with self.assertRaises(ValueError):
            self.proposal()
        self.assertEqual((self.home / 'SOUL.md').read_bytes(), before)
        self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
        self.assertFalse((self.state / 'runs').exists())

    def confirm_pm(self, **changes):
        setup = u.setup_data(self.state)
        recovery = setup['confirmed_bindings']['triage_recovery']
        recovery.pop('python', None)
        recovery.update(runtime='linux-pm', board='sample', dispatcher_home=str(self.root),
                        source=str(self.root / 'checkout'))
        recovery.update(changes)
        (self.state / 'setup.md').write_text('```json\n' + json.dumps(setup) + '\n```\n')

    def test_pm_migration(self):
        self.initialize()
        self.confirm_pm()
        target = self.home / u.RECOVERY_LAUNCHER
        original = target.read_bytes()
        plan = self.proposal()
        self.assertEqual(target.read_bytes(), original)
        result = u.apply(self.home, plan, decision='proceed', review='Checked recovery migration')
        self.assertEqual(result['status'], 'applied')
        self.assertIn('recovery_runtime.py', target.read_text())
        self.assertNotIn('/synthetic/python', target.read_text())
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        next_plan = json.loads(self.proposal().read_text())
        entry = next(item for item in next_plan['entries'] if item['target'] == str(target))
        self.assertEqual(entry['transform'], 'bound-recovery-v2')
        self.assertEqual(entry['before_hash'], entry['baseline'])
        u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.read_bytes(), original)

    def test_pm_invalid_migration(self):
        self.initialize()
        self.confirm_pm(db='/different.db')
        with self.assertRaisesRegex(ValueError, 'Recovery identity'):
            self.proposal()
        self.confirm_pm(db=self.bindings['triage_recovery']['db'])
        (self.home / u.RECOVERY_LAUNCHER).write_text('local adapter')
        with self.assertRaisesRegex(ValueError, 'Changed recovery launcher'):
            self.proposal()

    def test_bound_launcher_is_regenerated_and_binding_survives_updates(self):
        source = 'skills/brownfield-feature-planning/scripts/recover-triage'
        target = self.home / source
        self.initialize()
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        self.change(source, '\n# New launcher revision\n')
        plan = self.proposal()
        self.assertFalse(json.loads(plan.read_text())['conflicts'])
        result = u.apply(self.home, plan, decision='proceed', review='Checked bound launcher')
        self.assertEqual(result['status'], 'applied')
        self.assertTrue(target.read_text().endswith('# New launcher revision\n'))
        self.assertIn('/synthetic/python', target.read_text())
        self.assertEqual(u.file_mode(target), 0o700)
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
        self.assertIn('/synthetic/python', (self.home / source).read_text())
        self.assertEqual((self.home / source).stat().st_mode & 0o777, 0o700)
        (self.state / 'setup.md').rename(self.state / 'audit-only.md')
        self.assertFalse(json.loads(self.proposal().read_text())['conflicts'])

    def test_foreign_skill_drift_blocks_apply_and_foreign_files_survive(self):
        self.initialize()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        installed = target.read_bytes()
        self.change()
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
        self.assertEqual({item['root'] for item in json.loads(plan.read_text())['foreign']},
                         {str(outside), str(foreign)})
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'runs').exists())
        extra = foreign / 'unreviewed'
        extra.write_bytes(b'changed inventory')
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, 'proceed', 'Foreign paths reviewed')
        self.assertEqual(extra.read_bytes(), b'changed inventory')
        self.assertEqual(target.read_bytes(), installed)
        self.assertEqual(marker.read_bytes(), before)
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
        installed = {path: path.read_bytes() for path in root.rglob('*') if path.is_file()}
        repeat = json.loads(self.proposal().read_text())
        self.assertEqual([item['root'] for item in repeat['obsolete'] if item['kind'] == 'tree'], [])

        # Rollback refuses to overwrite the pinned install that took the path.
        marker = self.state / 'installation.json'
        before = marker.read_bytes()
        with self.assertRaises(ValueError):
            u.rollback(self.home, result['run'], decision='proceed')
        self.assertEqual({path: path.read_bytes() for path in root.rglob('*') if path.is_file()}, installed)
        self.assertEqual(marker.read_bytes(), before)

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
        entries = [e for e in proposal['entries'] if e['source'] in files]
        self.assertEqual({e['source'] for e in entries}, set(files))
        collision = next(e for e in entries if e['target'] == str(main))
        self.assertTrue(collision['local_delta']['changed'])
        self.assertEqual(main.read_bytes(), b'Unrelated local skill.\n')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        result = u.apply(self.home, plan, decision='proceed', review='Fixture prototype addition reviewed')
        for e in entries:
            self.assertEqual(Path(e['target']).read_bytes(), files[e['source']])
        deployed = main.read_bytes()
        main.write_bytes(deployed + b'Later local edit\n')
        marker = self.state / 'installation.json'
        applied = marker.read_bytes()
        with self.assertRaises(ValueError):
            u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(main.read_bytes(), deployed + b'Later local edit\n')
        self.assertEqual(marker.read_bytes(), applied)
        main.write_bytes(deployed)
        restored = u.rollback(self.home, Path(result['run']), decision='proceed')
        additions = {self.home / source for source in files} - {main}
        self.assertEqual(set(restored['retained_additions']), {str(path) for path in additions})
        for path in additions:
            self.assertEqual(path.read_bytes(), files[path.relative_to(self.home).as_posix()])
        self.assertEqual(main.read_bytes(), b'Unrelated local skill.\n')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def diagnosis_added_to_existing_team(self):
        """Synthetic prior install without this owned skill; no live discovery."""
        path = self.repo / 'manifest.json'
        manifest = json.loads(path.read_text())
        source = self.repo / 'skills/diagnosing-bugs'
        files = {p.relative_to(self.repo).as_posix(): p.read_bytes() for p in source.rglob('*') if p.is_file()}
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
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='Fixture static review')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        self.assertFalse(target.exists())
        self.assertFalse((self.state / 'runs').exists())
        result = u.apply(self.home, plan, decision='proceed', review='Fixture static review',
                         dependency_review='Approved synthetic file-only scope; no native activation')
        self.assertEqual(result['status'], 'applied')
        for source, content in files.items():
            installed = target / Path(source).relative_to('skills/diagnosing-bugs')
            self.assertEqual(installed.read_bytes(), content)
        for p, content in unaffected.items():
            self.assertEqual(Path(p).read_bytes(), content)
        restored = u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(set(restored['retained_additions']), {e['target'] for e in entries})
        for source, content in files.items():
            self.assertEqual((target / Path(source).relative_to('skills/diagnosing-bugs')).read_bytes(), content)
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def test_reviewer_investigation_local_text_is_reported_and_replaced(self):
        self.initialize()
        marker = self.state / 'installation.json'
        before = marker.read_bytes()
        source = self.repo / 'templates/roles/reviewer.SOUL.md.template'
        target = Path(self.roles['reviewer']['home']) / 'SOUL.md'
        section = source.read_text().split('## Proportional investigation\n\n', 1)[1]
        clause = section.split('\n\n', 1)[0]
        target.write_text(target.read_text().replace(clause, 'Locally amended small-correction policy', 1))
        local = target.read_bytes()
        source.write_text(source.read_text().replace(clause, 'Revised upstream small-correction policy', 1))
        self.commit('synthetic reviewer policy revision')
        proposal = self.proposal()
        data = json.loads(proposal.read_text())
        self.assertEqual(target.read_bytes(), local)
        self.assertEqual(marker.read_bytes(), before)
        entry = next(e for e in data['entries'] if e['target'] == str(target))
        changed = entry['local_delta']['changed']
        pair = next(item for item in changed if 'Locally amended small-correction policy' in item['alt'])
        self.assertIn('Revised upstream small-correction policy', pair['neu'])
        result = u.apply(self.home, proposal, decision='proceed',
                         review='Reported local policy replacement')
        self.assertIn('Revised upstream small-correction policy', target.read_text())
        self.assertNotIn('Locally amended small-correction policy', target.read_text())
        u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.read_bytes(), local)
        self.assertEqual(marker.read_bytes(), before)

    def test_activity_and_semantic_review_gates_and_skip(self):
        self.initialize()
        self.change()
        target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
        marker = self.state / 'installation.json'
        before = (target.read_bytes(), marker.read_bytes())
        plan = self.proposal()
        for options in ({'review': 'checked'}, {'decision': 'proceed'}):
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    u.apply(self.home, plan, **options)
                self.assertEqual((target.read_bytes(), marker.read_bytes()), before)
                self.assertFalse((self.state / 'runs').exists())
        self.assertEqual(u.apply(self.home, plan, decision='skip')['status'], 'skipped')
        self.assertEqual((target.read_bytes(), marker.read_bytes()), before)
        self.assertFalse((self.state / 'runs').exists())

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
        self.assertFalse((self.state / 'runs').exists())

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
        self.assertFalse((self.state / 'runs').exists())

    def test_all_asset_pin_changes_gate_same_version_without_companion_writes(self):
        """Offline helper characterization; prose companion execution stays separate."""
        self.initialize()
        setup = self.state / 'setup.md'
        setup.write_text(setup.read_text() + '\nUpstream companion update: pending; provenance unknown.\n')
        before_setup = setup.read_bytes()
        manifest_path = self.repo / 'manifest.json'
        manifest = json.loads(manifest_path.read_text())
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
                # Synthetic identifiers, never fetched or presented as upstream evidence.
                item['source_revision'] = f'{index + 1:040x}'
                manifest_path.write_text(json.dumps(manifest))
                self.commit('fixture change asset pin ' + name)
                plan = self.proposal()
                proposal = json.loads(plan.read_text())
                self.assertIn('manifest.json:upstream_components', proposal['dependencies'])
                marker = (self.state / 'installation.json').read_bytes()
                runs = set((self.state / 'runs').glob('*'))
                with self.assertRaises(ValueError):
                    u.apply(self.home, plan, decision='proceed', review='checked')
                self.assertEqual((self.state / 'installation.json').read_bytes(), marker)
                self.assertEqual(setup.read_bytes(), before_setup)
                self.assertEqual(set((self.state / 'runs').glob('*')), runs)
                self.assertEqual({path: Path(path).read_bytes() for path in external}, external)
                result = u.apply(self.home, plan, decision='proceed', review='checked',
                                 dependency_review='Approved file-only fixture; companion remains pending')
                self.assertEqual(result['status'], 'applied')
                self.assertEqual(setup.read_bytes(), before_setup)
                for target, original in external.items():
                    self.assertEqual(Path(target).read_bytes(), original)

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
        self.assertIn(('team-codex', 'caveman'), {(item['role'], item['name']) for item in proposal['foreign']})
        marker = self.state / 'installation.json'
        state_before = marker.read_bytes()
        coder_before = coder.read_bytes()
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='Checked fixture scope')
        self.assertEqual(marker.read_bytes(), state_before)
        self.assertEqual(coder.read_bytes(), coder_before)
        self.assertFalse((self.state / 'runs').exists())
        u.apply(self.home, plan, decision='proceed', review='Checked local rule preservation',
                dependency_review='Fixture file-only decision; companion collision remains open')
        repeat = json.loads(self.proposal().read_text())
        self.assertFalse(repeat['dependencies'] or repeat['conflicts'] or repeat['obsolete'])
        self.assertEqual(setup.read_bytes(), saved_setup)
        for path, contents in external.items():
            with self.subTest(path=path):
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
        marker = self.state / 'installation.json'
        state_before = marker.read_bytes()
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
        self.assertEqual(marker.read_bytes(), state_before)
        self.assertEqual(instruction.read_bytes(), b'# Later local work in team AGENTS.md\n')

    def test_update_states(self):
        cases = (
            ('pristine', True, True),
            ('locally-modified', True, True),
            ('extra-files', False, False),
            ('absent', True, False),
        )
        for state, planned_removal, removes_tree in cases:
            with self.subTest(state=state):
                # Each row starts with the same disposable installation and Git history.
                self.restore_fixture()
                for name in ('planner', 'coder', 'reviewer'):
                    shutil.copytree(self.image / name, self.root / name)
                installed = self.deassigned_reviewer_skill()
                root = Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'
                target = self.home / 'skills/brownfield-feature-planning/SKILL.md'
                marker = self.state / 'installation.json'
                before = marker.read_bytes()
                installed_target = target.read_bytes()
                self.change()
                candidate = (self.repo / target.relative_to(self.home)).read_bytes()
                if state == 'locally-modified':
                    main = root / 'SKILL.md'
                    main.write_bytes(main.read_bytes() + b'\nLocal adaptation.\n')
                    main.chmod(0o640)
                    installed_target += b'\nLocal planner note.\n'
                    target.write_bytes(installed_target)
                elif state == 'extra-files':
                    (root / 'local.md').write_bytes(b'Operator-owned note.\n')
                elif state == 'absent':
                    shutil.rmtree(root)

                def tree():
                    return {path: (path.read_bytes(), u.file_mode(path))
                            for path in root.rglob('*') if path.is_file()}

                before_tree = tree()
                plan = self.proposal()
                proposal = json.loads(plan.read_text())
                obsolete = next(item for item in proposal['obsolete'] if item['root'] == str(root))
                entry = next(item for item in proposal['entries'] if item['target'] == str(target))
                self.assertEqual(obsolete['state'], state)
                self.assertEqual('local_delta' in entry, state == 'locally-modified')
                self.assertEqual(set(obsolete['targets']), set(installed))
                self.assertEqual(str(root) in {item['root'] for item in proposal['removals']},
                                 planned_removal)
                self.assertEqual(tree(), before_tree)
                self.assertEqual(marker.read_bytes(), before)
                self.assertFalse((self.state / 'runs').exists())
                if state == 'absent':
                    for relative in ('SOUL.md', 'skills/minimal-change-engineering/SKILL.md'):
                        with self.subTest(missing=relative):
                            missing = self.home / relative
                            content, mode = missing.read_bytes(), u.file_mode(missing)
                            missing.unlink()
                            blocked = self.proposal()
                            self.assertIn(str(missing), json.loads(blocked.read_text())['conflicts'])
                            with self.assertRaises(ValueError):
                                u.apply(self.home, blocked, decision='proceed', review='Checked missing file')
                            self.assertFalse(missing.exists())
                            self.assertFalse(root.exists())
                            self.assertEqual(target.read_bytes(), installed_target)
                            self.assertEqual(marker.read_bytes(), before)
                            # The refused apply leaves no run to roll back.
                            self.assertFalse((self.state / 'runs').exists())
                            missing.write_bytes(content)
                            missing.chmod(mode)

                self.assertEqual(target.read_bytes(), installed_target)
                result = u.apply(self.home, plan, decision='proceed', review='Checked deassigned tree')
                self.assertEqual(target.read_bytes(), candidate)
                self.assertEqual(root.exists(), state == 'extra-files')
                self.assertEqual(tree(), {} if removes_tree else before_tree)
                self.assertEqual(set(result['retained_obsolete']),
                                 set(installed) if state == 'extra-files' else set())
                if state == 'absent':
                    self.assertEqual([item['state'] for item in result['removed']], ['absent'])

                u.rollback(self.home, Path(result['run']), decision='proceed')
                self.assertEqual(target.read_bytes(), installed_target)
                self.assertEqual(root.exists(), state != 'absent')
                self.assertEqual(tree(), before_tree)
                self.assertEqual(marker.read_bytes(), before)

    def test_obsolete_file_is_removed_and_restored(self):
        self.initialize()
        relative = 'skills/brownfield-feature-planning/references/project-retrospectives.md'
        target = self.home / relative
        original = target.read_bytes()
        (self.repo / relative).unlink()
        self.commit('remove source')
        plan = self.proposal()
        removal = next(item for item in json.loads(plan.read_text())['removals']
                       if str(target) in item['targets'])
        self.assertEqual(removal['kind'], 'file')
        result = u.apply(self.home, plan, decision='proceed', review='Checked obsolete file')
        self.assertFalse(target.exists())
        self.assertTrue(target.parent.parent.joinpath('SKILL.md').is_file())
        u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.read_bytes(), original)

    def test_local_edit_after_approval_invalidates_proposal(self):
        installed = self.deassigned_reviewer_skill()
        marker = self.state / 'installation.json'
        before = marker.read_bytes()
        plan = self.proposal()
        target = Path(sorted(installed)[0])
        local = installed[str(target)] + b'\nLate local edit.\n'
        target.write_bytes(local)
        with self.assertRaises(ValueError):
            u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual(Path(target).read_bytes(), local)
        self.assertEqual(marker.read_bytes(), before)
        self.assertFalse((self.state / 'runs').exists())

    def test_symlink_in_obsolete_tree_is_indeterminate(self):
        installed = self.deassigned_reviewer_skill()
        root = Path(self.roles['reviewer']['home']) / 'skills/screenshot-to-code'
        outside = self.root / 'local.md'
        outside.write_bytes(b'Local content.\n')
        link = root / 'references/linked.md'
        link.symlink_to(outside)
        plan = self.proposal()
        proposal = json.loads(plan.read_text())
        tree = next(item for item in proposal['obsolete'] if item['root'] == str(root))
        self.assertEqual(tree['state'], 'indeterminate')
        self.assertTrue(any('linked.md' in finding for finding in tree['findings']), tree['findings'])
        self.assertEqual(proposal['removals'], [])
        result = u.apply(self.home, plan, decision='proceed', review='checked unverifiable candidate')
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(result['removed'], [])
        self.assertEqual(result['retained_obsolete'], sorted(installed))
        self.assertEqual(link.readlink(), outside)
        self.assertEqual(outside.read_bytes(), b'Local content.\n')
        self.assertEqual({path: Path(path).read_bytes() for path in installed}, installed)

    def test_initial_record_rejects_profile_id_drift(self):
        path = self.state / 'setup.md'
        path.write_text(path.read_text().replace('"CODER_PROFILE": "fixture-coder"', '"CODER_PROFILE": "wrong-profile"'))
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()

    def test_version_sources_must_agree(self):
        manifest = self.repo / 'manifest.json'
        data = json.loads(manifest.read_text())
        data['version'] = '9.9.9'
        manifest.write_text(json.dumps(data))
        self.commit('inconsistent release')
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()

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
        installed = first.read_bytes()

        def disk_failure(path, *args, **kwargs):
            if Path(path) == failing:
                raise OSError('simulated disk failure at second changed target')
            return real_atomic(path, *args, **kwargs)

        with patch.object(u, 'atomic', side_effect=disk_failure):
            with self.assertRaises(OSError):
                u.apply(self.home, plan, decision='proceed', review='checked')
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)
        self.assertEqual(first.read_bytes(), (self.repo / first.relative_to(self.home)).read_bytes())
        run, = (self.state / 'runs').iterdir()
        u.rollback(self.home, run, decision='proceed')
        self.assertEqual(first.read_bytes(), installed)
        self.assertEqual((self.state / 'installation.json').read_bytes(), before)

    def test_duplicate_homes_and_hardlinks_are_rejected(self):
        duplicated = dict(self.roles)
        duplicated['coder'] = dict(self.roles['coder'], home=str(self.home))
        with self.assertRaises(ValueError):
            u.initialize(self.repo, self.home, 'fixture-team', duplicated)
        self.assert_no_installation_baseline()
        self.initialize()
        target = self.home / 'SOUL.md'
        hardlink = self.root / 'soul-hardlink'
        os.link(target, hardlink)
        marker = self.state / 'installation.json'
        before = (target.read_bytes(), marker.read_bytes())
        with self.assertRaises(ValueError):
            self.proposal()
        self.assertEqual((target.read_bytes(), marker.read_bytes()), before)
        self.assertTrue(hardlink.samefile(target))
        self.assertFalse((self.state / 'runs').exists())

    def test_delivered_package_versions_agree(self):
        root = Path(__file__).resolve().parents[2] / 'skill'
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
        before = target.read_bytes()
        u.initialize(self.repo, self.home, 'fixture-team', self.roles,
                     base_commit=self.base, basis_evidence='Existing setup proves this exact commit and all own skill copies')
        self.assertEqual(target.read_bytes(), before)
        marker = self.state / 'installation.json'
        adopted = marker.read_bytes()
        with self.assertRaises(ValueError):
            u.initialize(self.repo, self.home, 'other-team', self.roles, base_commit='HEAD')
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(marker.read_bytes(), adopted)

    def test_discovery_failure_does_not_hide_independent_team(self):
        self.initialize()
        link = self.root / 'linked-native-home'
        link.symlink_to(self.home, target_is_directory=True)
        found = u.discover([{'id': 'bad-home', 'home': str(link)}, {'id': 'actual-planner', 'home': str(self.home)}])
        self.assertEqual([item['status'] for item in found], ['failed', 'recorded'])
        self.assertEqual(found[1]['team_id'], 'fixture-team')

    def test_nested_coder_codex_home_supports_init_plan_apply(self):
        nested = Path(self.roles['coder']['home']) / 'devteam/user-home'
        self.initialize()
        relative = Path('skills/screenshot-to-code/SKILL.md')
        target = nested / '.agents' / relative
        original = target.read_bytes()
        config = self.codex_config.read_bytes()
        self.change(str(relative))
        result = u.apply(self.home, self.proposal(), decision='proceed', review='Checked nested layout')
        self.assertEqual(target.read_bytes(), (self.repo / relative).read_bytes())
        self.assertEqual(self.codex_config.read_bytes(), config)
        u.rollback(self.home, Path(result['run']), decision='proceed')
        self.assertEqual(target.read_bytes(), original)
        self.assertEqual(self.codex_config.read_bytes(), config)

    def test_nested_codex_home_cannot_overlap_managed_skill_area(self):
        nested = Path(self.roles['coder']['home']) / 'skills/codex-home'
        nested.mkdir(parents=True)
        self.roles['team-codex']['home'] = str(nested)
        with self.assertRaises(ValueError):
            self.initialize()
        self.assert_no_installation_baseline()
        self.assertFalse((nested / '.agents').exists())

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

    def test_discovery_uses_supplied_native_homes_not_names(self):
        self.initialize()
        found = u.discover([{'id': 'unexpected', 'home': str(self.home)}, {'id': 'coder', 'home': self.roles['coder']['home']}])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['team_id'], 'fixture-team')


if __name__ == '__main__':
    unittest.main()
