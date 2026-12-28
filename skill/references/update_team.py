"""User-triggered Maker file updates. Standard library + local Git only (MIT).

No Hermes bootstrap, networking, worker control or configuration writes.
Deassigned Maker skill copies are removed with a complete backup and a verified
readback; weakening activity evidence stays out of scope: absence of visible
processes does not establish an idle dispatcher, so the operator must resolve
unknown activity.
"""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import tomllib
import uuid
from datetime import datetime, timezone
from difflib import SequenceMatcher

from render_text import ROLE_NAMES, render_role, role_fields
from bind_recovery import (SOURCE as RECOVERY_LAUNCHER, TRANSFORM as RECOVERY_TRANSFORM,
                           PM_TRANSFORM, RUNTIME, check_delivery, render_launcher)

LEGACY_COMMIT = '21cae6551c03b6ab84d004f41fc81c921e3e9837'
LEGACY_VERSION = '1.0.0'
SCHEMA = 2
INSTALLATION_SCHEMA = 1
# Reviewed pre-1.1.4 renderer: identical substitution/validation for old fields.
ROLE_BINDING_PREDECESSOR = '051cf4e1e693534cd8ecd75f3fc55e8f8baf9c975f4bf7bd358acd19e6602117'
# Reviewed pre-2.9.0 renderer: new quoting applies only to new Codex path fields.
CODEX_BINDING_PREDECESSOR = 'f0e6c906dcda4cb5e600345866589086c3e29363810b8b60bc44d1082613e190'
# Reviewed pre-2.14.0 renderer: DEMO_PASSWORD is a new literal field; all older
# substitutions are byte-identical, so an older team's baseline still verifies.
DEMO_PASSWORD_PREDECESSOR = '8d4eaefbb34a3f04ab23ad2ed8e013296e17bcf2cd2350c3cf8792fb712594b6'
# Reviewed 3.1.1 renderer at the pinned Maker baseline. Byte-identical to the
# current renderer; admitted so a later accepted renderer change can still
# update a 3.1.1 team that renders DEMO_PASSWORD from its own template list.
THREE_ONE_ONE_PREDECESSOR = '034d96e0624097ce1baea19d1498f591d4aa8697a340a392139ad11f04e926c6'
REVIEWED_RENDERERS = {ROLE_BINDING_PREDECESSOR, CODEX_BINDING_PREDECESSOR, DEMO_PASSWORD_PREDECESSOR,
                      THREE_ONE_ONE_PREDECESSOR}
ROLE_BINDING_FIELDS = {'PROJECT_DIR', 'REPOSITORY_ROOTS', 'PLANNER_PROFILE',
                       'CODEX_BINARY', 'CODEX_PROCESS_HOME', 'CODEX_HOME', 'DEMO_PASSWORD'}
# Stored once in the private setup JSON and installation record; never printed.
SECRET_FIELDS = {'DEMO_PASSWORD'}
SECRET_PLACEHOLDER = '{{DEMO_PASSWORD}}'
PAYLOAD_FIELDS = {'new_base', 'merged'}
WITHHELD = '<redacted: DEMO_PASSWORD appears outside the rendered literal>'
RETIRED_SECRET = '<redacted: retired demonstration password>'
PARAGRAPH_BREAK = re.compile(rb'(\r?\n(?:[ \t]*\r?\n)+)')
OPERATIONAL = ('references/integrations.md', 'references/setup.md',
               'references/code-analysis.md', 'references/native-workflow.md',
               'references/kanban-block-triage-escalation.md', 'references/render_text.py')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return base64.b64encode(data).decode('ascii')


def decoded(data):
    return base64.b64decode(data, validate=True)


def redacted(value, secret, *, retired=False):
    """Printable copy: mask the secret and the payloads that carry it.

    Applies to CLI output only. The private proposal and installation record
    keep the exact bytes the helper applies and verifies.
    """
    if not isinstance(secret, str) or not secret:
        return value
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in SECRET_FIELDS:
                result[key] = SECRET_PLACEHOLDER
            elif key in PAYLOAD_FIELDS and isinstance(item, str):
                try:
                    content = base64.b64decode(item, validate=True)
                except ValueError:
                    result[key] = redacted(item, secret, retired=retired)
                else:
                    if retired and secret.encode() in content:
                        result[key] = RETIRED_SECRET
                    else:
                        result[key] = _masked_payload(content, secret, item)
            else:
                safe_key = redacted(key, secret, retired=retired)
                result[safe_key] = redacted(item, secret, retired=retired)
        return result
    if isinstance(value, list):
        return [redacted(item, secret, retired=retired) for item in value]
    if isinstance(value, str) and secret in value:
        if retired:
            return RETIRED_SECRET
        masked = value.replace(f'`{secret}`', f'`{SECRET_PLACEHOLDER}`')
        return WITHHELD if secret in masked else masked
    return value


def _masked_payload(content, secret, original):
    """Swap only the rendered `` `secret` `` literal; withhold ambiguous payloads."""
    token = secret.encode()
    if token not in content:
        return original
    masked = content.replace(b'`' + token + b'`', b'`' + SECRET_PLACEHOLDER.encode() + b'`')
    if token in masked:
        return WITHHELD
    return base64.b64encode(masked).decode('ascii')


def _printable(output, installed_secret=None):
    """CLI view of a record or proposal: mask the stored demonstration password."""
    values = output.get('confirmed_values') if isinstance(output, dict) else None
    target_secret = values.get('DEMO_PASSWORD') if isinstance(values, dict) else None
    result = redacted(output, target_secret)
    if installed_secret != target_secret:
        result = redacted(result, installed_secret, retired=True)
    return result


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=True, indent=2, sort_keys=True) + '\n').encode()


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], stderr=subprocess.PIPE)


def revision(repo, ref):
    if not isinstance(ref, str) or ref.startswith('-'):
        raise ValueError('Invalid revision')
    return git(repo, 'rev-parse', '--verify', ref + '^{commit}').decode().strip()


def package_version(repo, commit):
    """Use existing package SemVer; the schema is only a record format."""
    version = json.loads(blob(repo, commit, 'manifest.json'))['version']
    frontmatter = blob(repo, commit, 'SKILL.md').decode().split('---', 2)[1]
    match = re.search(r'^version: ([^\n]+)$', frontmatter, re.MULTILINE)
    if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version) or not match or match[1] != version:
        raise ValueError('Package version must be matching SemVer in SKILL.md and manifest.json')
    return version


def legacy_baseline(repo):
    commit = revision(repo, LEGACY_COMMIT)
    if package_version(repo, commit) != LEGACY_VERSION:
        raise ValueError('User-defined legacy safepoint version mismatch')
    return {'maker_commit': commit, 'maker_version': LEGACY_VERSION,
            'provenance': 'user-defined-1.0.0-safepoint',
            'historical_installation_verified': False,
            'scope': 'SOULs only; legacy skill baseline remains unknown'}


def safe_relative(value):
    if not isinstance(value, str):
        raise ValueError('Expected relative path string')
    path = PurePosixPath(value)
    if not value or path.is_absolute() or any(x in ('', '.', '..') for x in value.split('/')) or '\\' in value:
        raise ValueError('Unsafe relative path: ' + str(value))
    return path


def guarded(path):
    path = Path(path)
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Expected absolute canonical path: ' + str(path))
    for parent in [*reversed(path.parents), path]:
        if parent.is_symlink():
            raise ValueError('Symlink rejected: ' + str(parent))
        if parent.exists() and parent != path and not parent.is_dir():
            raise ValueError('Non-directory ancestor: ' + str(parent))
    if path.exists() and not (path.is_file() or path.is_dir()):
        raise ValueError('Non-regular path: ' + str(path))
    return path


def read(path):
    path = guarded(path)
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError('Expected unlinked regular file: ' + str(path))
    return path.read_bytes()


def required_read(path):
    data = read(path)
    if data is None:
        raise ValueError('Missing required file: ' + str(path))
    return data


def fingerprint(path):
    data = read(path)
    return digest(data) if data is not None else None


def file_mode(path):
    path = guarded(path)
    return stat.S_IMODE(path.stat().st_mode) if path.exists() else None


def private_dir(path):
    path = guarded(path)
    if not path.exists():
        private_dir(path.parent)
        path.mkdir(mode=0o700)
        path.chmod(0o700)
    if not path.is_dir() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
        raise ValueError('Private owner-only directory required: ' + str(path))
    return path


def state_dir(home):
    home = guarded(home)
    if not home.is_dir() or home.stat().st_uid != os.getuid():
        raise ValueError('Existing owned profile home required')
    return private_dir(home / 'devteam')


def atomic(path, data, expected, mode=0o600):
    """Recheck before replace; not a lock against an active external writer."""
    path = guarded(path)
    if not path.parent.exists():
        # Only create directories within an already validated profile mapping.
        missing = []
        parent = path.parent
        while not parent.exists():
            missing.append(parent)
            parent = parent.parent
        for directory in reversed(missing):
            guarded(directory).mkdir(mode=0o700)
            directory.chmod(0o700)
    if fingerprint(path) != expected:
        raise ValueError('Concurrent change: ' + str(path))
    fd, temporary = tempfile.mkstemp(prefix='.maker-', dir=path.parent)
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        guarded(path)
        if fingerprint(path) != expected:
            raise ValueError('Concurrent change: ' + str(path))
        os.replace(temporary, path)
        if read(path) != data or stat.S_IMODE(path.stat().st_mode) != mode:
            raise ValueError('Exact readback failed: ' + str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)  # Only this invocation's temporary file.


def package_prefix(repo, commit):
    """Where the shipped package sits in a commit: 8.0.0 moved it under skill/.

    The prefix applies to reading from the commit only. Install targets and stored
    source values stay package-relative, so an update from either layout lands in the
    same places and an old record keeps verifying.
    """
    for prefix in ('', 'skill/'):
        probe = subprocess.run(['git', '-C', str(repo), 'cat-file', '-e',
                                commit + ':' + prefix + 'manifest.json'], capture_output=True)
        if probe.returncode == 0:
            return prefix
    raise ValueError('No package manifest in commit ' + commit)


def source_mode(repo, commit, source):
    safe_relative(source)
    mode = git(repo, 'ls-tree', commit, '--', package_prefix(repo, commit) + source).decode().split(' ', 1)[0]
    if mode not in ('100644', '100755'):
        raise ValueError('Source is missing, symlink or non-regular: ' + source)
    return 0o700 if mode == '100755' else 0o600


def blob(repo, commit, source):
    source_mode(repo, commit, source)
    return git(repo, 'show', commit + ':' + package_prefix(repo, commit) + source)


def check_roles(roles, home=None):
    if not isinstance(roles, dict) or not {'planner', 'coder', 'reviewer'} <= set(roles) or set(roles) - {'planner', 'coder', 'reviewer', 'team-codex'}:
        raise ValueError('Expected actual role IDs and homes')
    homes, ids = set(), set()
    for role, item in roles.items():
        if (not isinstance(item, dict) or set(item) != {'id', 'home'}
                or not isinstance(item['id'], str) or not isinstance(item['home'], str)
                or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', item['id'])):
            raise ValueError('Invalid role binding: ' + role)
        path = guarded(item['home'])
        if str(path) != item['home'] or not path.is_dir() or path.stat().st_uid != os.getuid():
            raise ValueError('Actual canonical owned home required: ' + role)
        if path in homes or item['id'] in ids:
            raise ValueError('Duplicate role ID/home')
        homes.add(path)
        ids.add(item['id'])
    for role, item in roles.items():
        a = Path(item['home'])
        for other, binding in roles.items():
            b = Path(binding['home'])
            if a in b.parents and (role, other) != ('coder', 'team-codex'):
                raise ValueError('Overlapping role homes')
    # The regular Codex HOME is inside coder/devteam/user-home. Compare
    # managed areas, not the whole homes, before allowing that nesting.
    areas = []
    for role, item in roles.items():
        root = Path(item['home'])
        areas.extend([root / '.agents/skills'] if role == 'team-codex'
                     else [root / 'SOUL.md', root / 'skills'])
    for index, a in enumerate(areas):
        for b in areas[index + 1:]:
            if a == b or a in b.parents or b in a.parents:
                raise ValueError('Managed target areas collide/overlap')
    if home is not None and str(home) != roles['planner']['home']:
        raise ValueError('Planner home mismatch')


def declared_role_fields(repo, commit):
    """Role fields declared by the templates at an exact commit."""
    manifest = json.loads(blob(repo, commit, 'manifest.json'))
    return set().union(*(role_fields(blob(repo, commit, item['template_path']).decode(), role)
                         for role, item in manifest['role_templates'].items()))


def desired(repo, commit, roles, values, souls_only=False, bindings=None):
    check_roles(roles)
    manifest = json.loads(blob(repo, commit, 'manifest.json'))
    result = []
    for role in ROLE_NAMES:
        source = manifest['role_templates'][role]['template_path']
        if source != f'templates/roles/{role}.SOUL.md.template':
            raise ValueError('Unsupported role template mapping')
        template = blob(repo, commit, source).decode()
        fields = role_fields(template, role)
        raw = dict(values, ROLE_NAME=values[ROLE_NAMES[role]])
        if 'PLANNER_PROFILE' in fields:
            raw.setdefault('PLANNER_PROFILE', roles['planner']['id'])
            if raw['PLANNER_PROFILE'] != roles['planner']['id']:
                raise ValueError('Confirmed profile ID differs from actual role binding: planner')
        missing = fields - raw.keys()
        if missing:
            raise ValueError('Missing confirmed role bindings: ' + ', '.join(sorted(missing)) +
                             '; operator must resolve existing setup evidence before rendering')
        if 'CODEX_PROCESS_HOME' in fields and raw['CODEX_PROCESS_HOME'] != roles['team-codex']['home']:
            raise ValueError('Codex process HOME differs from actual team-codex role binding')
        content = render_role(template, {key: raw[key] for key in fields}, role).encode()
        result.append({'role': role, 'source': source, 'target': str(Path(roles[role]['home']) / 'SOUL.md'),
                       'transform': 'render-role-v1', 'content': content, 'mode': 0o600})
    if not souls_only:
        for name, skill in manifest['own_skills'].items():
            safe_relative(name)
            if '/' in name or skill['skill_path'] != f'skills/{name}/SKILL.md':
                raise ValueError('Unsupported skill root')
            root = f'skills/{name}/'
            prefix = package_prefix(repo, commit)
            sources = [line[len(prefix):] for line in
                       git(repo, 'ls-tree', '-r', '--name-only', commit, '--', prefix + root).decode().splitlines()]
            if root + 'SKILL.md' not in sources:
                raise ValueError('Skill has no entry point: ' + name)
            for harness, targets in skill['targets'].items():
                for role in targets:
                    if role not in roles or (harness == 'codex' and role != 'team-codex'):
                        raise ValueError('Missing actual skill target home: ' + role)
                    for source in sources:
                        target = Path(roles[role]['home']) / ('.agents' if harness == 'codex' else '') / source
                        content = blob(repo, commit, source)
                        transform = 'copy-v1'
                        mode = source_mode(repo, commit, source)
                        if source == manifest.get('recovery_launcher'):
                            if source != RECOVERY_LAUNCHER or role != 'planner' or harness != 'hermes':
                                raise ValueError('Unsupported recovery launcher mapping')
                            recovery = (bindings or {}).get('triage_recovery')
                            content = render_launcher(content, recovery, roles)
                            transform = PM_TRANSFORM if 'runtime' in recovery else RECOVERY_TRANSFORM
                            if transform == PM_TRANSFORM and (RUNTIME not in sources or RUNTIME not in manifest['files']):
                                raise ValueError('Target lacks recovery runtime')
                            mode = 0o700
                        result.append({'role': role, 'source': source, 'target': str(target),
                                       'transform': transform, 'content': content, 'mode': mode})
    # Deploy the runtime before any launcher that depends on it.
    result.sort(key=lambda entry: entry['transform'] == PM_TRANSFORM)
    targets = [entry['target'] for entry in result]
    if len(targets) != len(set(targets)):
        raise ValueError('Duplicate managed target')
    for entry in result:
        guarded(entry['target'])
    return result


def store_baseline(state, content):
    directory = private_dir(state / 'baselines')
    name = digest(content)
    path = directory / name
    previous = read(path)
    if previous is not None and previous != content:
        raise ValueError('Corrupt baseline')
    if previous is None:
        atomic(path, content, None)
    return name


def setup_data(state):
    path = state / 'setup.md'
    if path.stat().st_mode & 0o077:
        raise ValueError('setup.md must be private (0600)')
    text = required_read(path).decode()
    if text.count('```json\n') != 1:
        raise ValueError('Expected one setup JSON block')
    data = json.loads(text.split('```json\n', 1)[1].split('\n```', 1)[0])
    if (not isinstance(data, dict) or not isinstance(data.get('confirmed_values'), dict)
            or not isinstance(data.get('confirmed_bindings'), dict)):
        raise ValueError('Missing confirmed setup data')
    return data


def verify_team_codex_config(values, coder_home):
    expected_home = Path(coder_home) / 'devteam/codex-home'
    home = values.get('CODEX_HOME')
    if not isinstance(home, str) or not Path(home).is_absolute() or Path(home) != expected_home:
        raise ValueError(f'CODEX_HOME must match the team config home: {expected_home}')
    path = expected_home / 'config.toml'
    try:
        config = tomllib.loads(required_read(path).decode('utf-8'))
    except (UnicodeError, tomllib.TOMLDecodeError):
        raise ValueError(f'Invalid Team-Codex TOML: {path}') from None
    for setup_key, config_key in (
        ('CODEX_MODEL', 'model'),
        ('CODEX_REASONING_DEFAULT', 'model_reasoning_effort'),
    ):
        expected = values.get(setup_key)
        if not isinstance(expected, str) or not expected.strip():
            raise ValueError(f'Missing or invalid confirmed {setup_key}: {path}')
        actual = config.get(config_key)
        if not isinstance(actual, str) or actual != expected:
            raise ValueError(f'Team-Codex {config_key} missing, invalid or different: {path}')


def initialize(repo, home, team_id, roles=None, legacy=False, base_commit=None, basis_evidence=None):
    if base_commit is not None and (legacy or not re.fullmatch(r'[0-9a-f]{40}', base_commit) or not basis_evidence):
        raise ValueError('Documented full base commit and evidence required; do not combine with legacy safepoint')
    if basis_evidence and base_commit is None:
        raise ValueError('Evidence needs an exact base commit')
    state = state_dir(home)
    if read(state / 'installation.json') is not None:
        raise ValueError('Installation record already exists; do not overwrite')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}', team_id):
        raise ValueError('Invalid team ID')
    setup = setup_data(state)
    roles = roles if roles is not None else setup['confirmed_bindings']['roles']
    check_roles(roles, home)
    # The setup record remains the input authority. Do not save secrets here.
    for role in ROLE_NAMES:
        key = role.upper() + '_PROFILE'
        if key in setup['confirmed_values'] and setup['confirmed_values'][key] != roles[role]['id']:
            raise ValueError('Confirmed profile ID differs from actual role binding: ' + role)
    commit = legacy_baseline(repo)['maker_commit'] if legacy else revision(repo, base_commit or 'HEAD')
    version = package_version(repo, commit)
    # 4.0.0 retires DEMO_PASSWORD from new role instructions. A record for a
    # target whose templates no longer declare it keeps no active copy of the
    # retired value; historical commits that still declare it keep it.
    if 'DEMO_PASSWORD' not in declared_role_fields(repo, commit):
        setup['confirmed_values'].pop('DEMO_PASSWORD', None)
        setup['confirmed_bindings'].pop('DEMO_PASSWORD', None)
    entries = desired(repo, commit, roles, setup['confirmed_values'], souls_only=legacy,
                      bindings=setup['confirmed_bindings'])
    if base_commit is None and any(entry['source'] == RECOVERY_LAUNCHER and
                                   entry['transform'] != 'copy-v1' for entry in entries):
        check_delivery(setup['confirmed_bindings'])
    for entry in entries:
        actual = read(entry['target'])
        if actual is None or (not legacy and base_commit is None and actual != entry['content']):
            raise ValueError('Initial target does not match verified Maker output: ' + entry['target'])
    if not legacy and base_commit is None:
        verify_team_codex_config(setup['confirmed_values'], roles['coder']['home'])
    record = {'schema': INSTALLATION_SCHEMA, 'team_id': team_id, 'maker_commit': commit,
              'maker_version': version,
              'roles': roles, **setup, 'legacy_skills_unknown': legacy,
              'historical_installation_verified': not legacy and base_commit is None,
              'basis_evidence': basis_evidence,
              'provenance': ('user-defined-1.0.0-safepoint' if legacy else
                             'documented-setup-baseline' if base_commit else 'verified-initial-file-readback'),
              'managed': []}
    for entry in entries:
        content = entry.pop('content')
        entry.pop('mode')  # Delivery policy is not the installed local mode.
        record['managed'].append(dict(entry, baseline=store_baseline(state, content), installed_hash=fingerprint(entry['target'])))
    atomic(state / 'installation.json', json_bytes(record), None)
    return record


def load_record(home):
    state = state_dir(home)
    path = state / 'installation.json'
    raw = read(path)
    if raw is None or path.stat().st_mode & 0o077:
        raise ValueError('Private installation record required')
    record = json.loads(raw)
    if not isinstance(record, dict):
        raise ValueError('Installation record must be an object')
    if type(record.get('schema')) is not int or record['schema'] != INSTALLATION_SCHEMA:
        raise ValueError('Unsupported installation schema')
    for key, pattern in (('team_id', r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}'),
                         ('maker_commit', r'[0-9a-f]{40}'),
                         ('maker_version', r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)')):
        if not isinstance(record.get(key), str) or not re.fullmatch(pattern, record[key]):
            raise ValueError('Invalid installation field: ' + key)
    check_roles(record.get('roles'), home)
    if (not isinstance(record.get('confirmed_values'), dict)
            or not all(isinstance(value, (str, bool, int, float, type(None)))
                       and (not isinstance(value, float) or math.isfinite(value))
                       for value in record['confirmed_values'].values())
            or not isinstance(record.get('confirmed_bindings'), dict)
            or type(record.get('legacy_skills_unknown')) is not bool):
        raise ValueError('Invalid installation setup data')
    if not isinstance(record.get('managed'), list):
        raise ValueError('Invalid managed inventory: expected array')
    for entry in record['managed']:
        fields = ('role', 'source', 'target', 'transform', 'baseline', 'installed_hash')
        if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str) for key in fields):
            raise ValueError('Invalid managed inventory entry')
        if (entry['role'] not in record['roles'] or entry['transform'] not in ('render-role-v1', 'copy-v1', RECOVERY_TRANSFORM, PM_TRANSFORM)
                or not re.fullmatch(r'[0-9a-f]{64}', entry['baseline'])
                or not re.fullmatch(r'[0-9a-f]{64}', entry['installed_hash'])):
            raise ValueError('Invalid managed inventory binding/hash')
        safe_relative(entry['source'])
        guarded(entry['target'])
    return state, raw, record


def discover(native_homes):
    """Consume native profile-home output, never infer a home from an ID."""
    if not isinstance(native_homes, list):
        raise ValueError('Native home inventory must be an array')
    results, seen = [], set()
    for item in native_homes:
        try:
            if not isinstance(item, dict) or not isinstance(item.get('home'), str):
                raise ValueError('Native home entry must be an object with a home string')
            home = guarded(item['home'])
        except (ValueError, KeyError, OSError) as error:
            results.append({'home': item.get('home') if isinstance(item, dict) else None,
                            'status': 'failed', 'error': str(error)})
            continue
        marker = home / 'devteam/installation.json'
        if home in seen:
            continue
        seen.add(home)
        if marker.exists() or marker.is_symlink():
            try:
                _, _, record = load_record(home)
                results.append({'home': str(home), 'team_id': record['team_id'], 'maker_commit': record['maker_commit'], 'status': 'recorded'})
            except (ValueError, KeyError, OSError) as error:
                results.append({'home': str(home), 'status': 'failed', 'error': str(error)})
        elif (home / 'devteam/setup.md').exists():
            results.append({'home': str(home), 'status': 'unrecorded', 'action': 'inspect setup role bindings; use explicit user-defined 1.0.0 SOUL safepoint, not verified history'})
    return results


def activity(roles):
    """Visible relevant processes are active; invisible activity remains unknown."""
    matches = []
    homes = {item['home'].encode() for item in roles.values()}
    try:
        for process in Path('/proc').iterdir():
            if not process.name.isdigit() or int(process.name) == os.getpid():
                continue
            try:
                env = (process / 'environ').read_bytes().split(b'\0')
                bound = any(field.split(b'=', 1)[-1] in homes for field in env
                            if field.startswith((b'HERMES_HOME=', b'CODEX_HOME=', b'HOME=')))
                if bound:
                    matches.append(int(process.name))
            except (OSError, ProcessLookupError):
                continue
    except OSError:
        pass
    return {'state': 'active' if matches else 'unknown', 'visible_pids': matches,
            'observed_at': datetime.now(timezone.utc).isoformat(),
            'limit': 'No process match does not prove an idle team; dispatcher/session activity may be invisible.'}


def skill_placement(entry, roles):
    """Resolve the skill identity and root of one stored mapping. Never guesses."""
    source = PurePosixPath(entry['source'])
    parts = source.parts
    if len(parts) < 3 or parts[0] != 'skills' or parts[1] in ('', '.', '..'):
        raise ValueError('Managed source outside a skill tree: ' + entry['source'])
    home = Path(roles[entry['role']]['home'])
    for prefix in (Path('skills'), Path('.agents') / 'skills'):
        root = home / prefix / parts[1]
        if str(root / Path(*parts[2:])) == entry['target']:
            return entry['role'], parts[1], root
    raise ValueError('Managed target outside its recorded skill root: ' + entry['target'])


def tree_entries(root):
    """Yield (path, kind) below root without following links."""
    stack = [Path(root)]
    while stack:
        with os.scandir(stack.pop()) as items:
            for item in sorted(items, key=lambda entry: entry.name):
                path = Path(item.path)
                if item.is_symlink():
                    yield path, 'symlink'
                elif item.is_dir(follow_symlinks=False):
                    yield path, 'dir'
                    stack.append(path)
                elif item.is_file(follow_symlinks=False):
                    yield path, 'file'
                else:
                    yield path, 'other'


def candidate_state(kind, root, hashes):
    """Classify one candidate against its recorded installation hashes."""
    findings, blocked = [], False
    present = 0
    try:
        root = guarded(Path(root))
    except (ValueError, OSError) as error:
        return 'indeterminate', ['blocked: ' + str(error)]
    if kind == 'tree' and root.exists():
        try:
            for path, entry_kind in tree_entries(root):
                if entry_kind == 'file':
                    if str(path) not in hashes:
                        findings.append('extra: ' + str(path))
                elif entry_kind in ('symlink', 'other'):
                    findings.append('blocked: ' + str(path) + ' (' + entry_kind + ')')
                    blocked = True
        except OSError as error:
            return 'indeterminate', ['blocked: ' + str(error)]
    for target, installed in sorted(hashes.items()):
        try:
            data = read(Path(target))
        except (ValueError, OSError) as error:
            findings.append('blocked: ' + str(error))
            blocked = True
            continue
        if data is None:
            findings.append('missing: ' + target)
        elif digest(data) != installed:
            findings.append('modified: ' + target)
        else:
            present += 1
    findings = sorted(set(findings))
    if blocked:
        return 'indeterminate', findings
    changed = [item for item in findings if item.startswith(('modified:', 'missing:'))]
    if any(item.startswith('modified:') for item in changed) or (changed and present):
        return 'locally-modified', findings
    if any(item.startswith('extra:') for item in findings):
        return 'extra-files', findings
    if changed:
        return 'absent', findings
    return 'pristine', findings


def obsolete_candidates(stored, obsolete, roles):
    """Describe every deassigned managed copy with identity, root, and local state."""
    placed, unplaced = {}, []
    obsolete = set(obsolete)
    for target, entry in sorted(stored.items()):
        try:
            role, skill, root = skill_placement(entry, roles)
        except (ValueError, OSError) as error:
            if target in obsolete:
                unplaced.append({'kind': 'file', 'role': entry['role'], 'skill': None, 'root': None,
                                 'targets': [target], 'state': 'indeterminate',
                                 'findings': ['blocked: ' + str(error)]})
            continue
        placed[target] = (role, skill, root)
    managed = {}
    for target, placement in placed.items():
        managed.setdefault(placement, set()).add(target)
    groups = {}
    for target in obsolete:
        placement = placed.get(target)
        if placement is not None:
            groups.setdefault(placement, set()).add(target)
    candidates = list(unplaced)
    for (role, skill, root), targets in sorted(groups.items()):
        complete = managed[(role, skill, root)]
        if targets == complete:
            hashes = {target: stored[target]['installed_hash'] for target in sorted(targets)}
            state, findings = candidate_state('tree', root, hashes)
            candidates.append({'kind': 'tree', 'role': role, 'skill': skill, 'root': str(root),
                               'targets': sorted(targets), 'state': state, 'findings': findings})
        else:
            for target in sorted(targets):
                state, findings = candidate_state('file', root, {target: stored[target]['installed_hash']})
                candidates.append({'kind': 'file', 'role': role, 'skill': skill, 'root': str(root),
                                   'targets': [target], 'state': state, 'findings': findings})
    return sorted(candidates, key=lambda item: (item['role'], item['skill'] or '', item['kind'],
                                                item['root'] or '', item['targets']))


def obsolete_targets(candidates):
    """Flatten candidates back to the recorded list of retained target paths."""
    return sorted(target for record in candidates for target in record['targets'])


def removal_plan(candidates):
    """Describe the obsolete copies apply removes.

    `extra-files` and `indeterminate` stay: a tree holding a file the Maker never
    wrote is no longer provably ours, and deleting it could destroy an operator's
    same-name replacement or the team's own work.
    """
    removable = ('pristine', 'locally-modified', 'absent')
    return [{'kind': item['kind'], 'role': item['role'], 'skill': item['skill'], 'root': item['root'],
             'targets': item['targets'], 'state': item['state'], 'findings': item['findings']}
            for item in candidates if item['state'] in removable]


def removal_files(item):
    """Return (files, dirs) of one removal candidate as (path, relative, mode) triples."""
    root = guarded(Path(item['root']))
    if item['kind'] == 'file':
        target = guarded(Path(item['targets'][0]))
        return [(target, target.name, file_mode(target))], []
    files, dirs = [], []
    if not root.exists():
        return files, dirs
    for path, entry_kind in tree_entries(root):
        relative = path.relative_to(root).as_posix()
        safe_relative(relative)
        if entry_kind == 'file':
            files.append((path, relative, file_mode(path)))
        elif entry_kind == 'dir':
            dirs.append((path, relative, stat.S_IMODE(path.stat().st_mode)))
        else:
            raise ValueError('Candidate changed to an unverifiable entry: ' + str(path))
    return sorted(files), sorted(dirs)


def remove_candidate(item, backup_dir, candidate_index):
    """Back up one candidate completely, receipt it, then delete and read back."""
    files, dirs = removal_files(item)
    root = Path(item['root'])
    root_mode = stat.S_IMODE(root.stat().st_mode) if item['kind'] == 'tree' and root.exists() else None
    records = []
    for index, (path, relative, mode) in enumerate(files):
        data = required_read(path)
        atomic(backup_dir / str(index), data, None, mode or 0o600)
        records.append({'relative': relative, 'hash': digest(data), 'mode': mode, 'backup': str(index)})
    record = {'kind': item['kind'], 'role': item['role'], 'skill': item['skill'], 'root': item['root'],
              'targets': item['targets'], 'state': item['state'], 'files': records,
              'backup_dir': str(candidate_index), 'root_mode': root_mode,
              'dirs': [{'relative': relative, 'mode': mode} for _, relative, mode in dirs]}
    # The receipt makes a half-finished removal restorable without the journal.
    atomic(backup_dir / 'receipt.json', json_bytes(record), None)
    for path, _, _ in files:
        path.unlink()
    for path, _, _ in sorted(dirs, key=lambda entry: len(entry[0].parts), reverse=True):
        try:
            path.rmdir()
        except OSError:
            raise ValueError('Removal left a non-empty directory: ' + str(path))
    if item['kind'] == 'tree' and root.exists():
        try:
            root.rmdir()
        except OSError:
            raise ValueError('Removal left a non-empty root: ' + str(root))
    if item['kind'] == 'tree' and root.exists():
        raise ValueError('Removal readback found the root still present: ' + item['root'])
    for entry in records:
        target = root / entry['relative'] if item['kind'] == 'tree' else Path(item['targets'][0])
        if target.exists():
            raise ValueError('Removal readback found a target still present: ' + str(target))
    return record


def restore_candidate(item, backup_dir):
    """Put one removed candidate back exactly, refusing to overwrite foreign bytes."""
    root = Path(item['root'])
    for record in item['files']:
        target = root / record['relative'] if item['kind'] == 'tree' else Path(item['targets'][0])
        data = required_read(backup_dir / item['backup_dir'] / record['backup'])
        if digest(data) != record['hash']:
            raise ValueError('Corrupt removal backup: ' + str(target))
        current = fingerprint(target)
        if current not in (None, record['hash']):
            raise ValueError('Removed target changed since update: ' + str(target))
        if current is None:
            atomic(target, data, None, record['mode'] or 0o600)
        elif file_mode(target) != record['mode']:
            target.chmod(record['mode'])
    for directory in sorted(item['dirs'], key=lambda entry: len(entry['relative'].split('/'))):
        path = root / directory['relative']
        if not path.exists():
            guarded(path).mkdir(mode=directory['mode'] or 0o700)
        path.chmod(directory['mode'] or 0o700)
    for record in item['files']:
        target = root / record['relative'] if item['kind'] == 'tree' else Path(item['targets'][0])
        if fingerprint(target) != record['hash']:
            raise ValueError('Restore readback failed: ' + str(target))
    if item['kind'] == 'tree' and item.get('root_mode') is not None:
        root.chmod(item['root_mode'])
    return item['root']


def role_skill_inventory(manifest, roles):
    """Report unassigned skill directories, counting only regular files."""
    def unreadable(error):
        raise error

    assigned = set()
    for collection in ('own_skills', 'upstream_components'):
        for component, item in manifest.get(collection, {}).items():
            names = {component}
            if collection == 'upstream_components':
                paths = [PurePosixPath(path) for path in item.get('subpaths', [])]
                names = {path.name for path in paths if len(path.parts) > 1 and path.parts[0] == 'skills'
                         and path.name != '..' and not path.name.upper().startswith(('LICENSE', 'LICENCE', 'COPYING'))} or names
            for harness, targets in item.get('targets', {}).items():
                assigned.update((harness, role, name) for role in targets for name in names)
    foreign = []
    for role, binding in sorted(roles.items()):
        harness = 'codex' if role == 'team-codex' else 'hermes'
        root = Path(binding['home']) / ('.agents/skills' if harness == 'codex' else 'skills')
        if root.parent.is_symlink() or root.is_symlink() or not root.is_dir():
            continue
        for skill in sorted(root.iterdir()):
            if (harness, role, skill.name) in assigned or skill.is_symlink() or not skill.is_dir():
                continue
            files = size = 0
            for _, _, filenames, directory in os.fwalk(skill, onerror=unreadable, follow_symlinks=False):
                for filename in filenames:
                    info = os.stat(filename, dir_fd=directory, follow_symlinks=False)
                    if stat.S_ISREG(info.st_mode):
                        files += 1
                        size += info.st_size
            foreign.append({'role': role, 'name': skill.name, 'root': str(skill),
                            'files': files, 'bytes': size})
    return foreign


def paragraphs(content):
    """Return paragraph start offsets and exact text, without separator lines."""
    result, offset = [], 0
    for index, part in enumerate(PARAGRAPH_BREAK.split(content)):
        if index % 2 == 0 and part.strip():
            text = part.strip(b'\r\n')
            start = offset + len(part) - len(part.lstrip(b'\r\n'))
            result.append((start, text.decode('utf-8', errors='surrogateescape')))
        offset += len(part)
    return result


def local_delta(local, new, version):
    before = [text for _, text in paragraphs(local)]
    after = [text for _, text in paragraphs(new)]
    added, changed = [], []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
        if tag == 'delete':
            for text in before[i1:i2]:
                added.append({'id': len(added) + 1, 'text': text, 'index': j1})
        elif tag == 'replace':
            changed.append({'alt': '\n\n'.join(before[i1:i2]), 'neu': '\n\n'.join(after[j1:j2])})
    return {'version': version, 'added': added, 'changed': changed}


def prepare(repo, home, ref='HEAD', *, absorb=(), persist=True):
    """Prepare an update, returning its saved path or the in-memory proposal."""
    state, raw, old = load_record(home)
    commit = revision(repo, ref)
    version = package_version(repo, commit)
    if old['maker_version'] != package_version(repo, old['maker_commit']):
        raise ValueError('Recorded package version mismatch')
    renderer = Path(__file__).with_name('render_text.py').read_bytes()
    old_renderer = blob(repo, old['maker_commit'], 'references/render_text.py')
    if (blob(repo, commit, 'references/render_text.py') != renderer or
            (old_renderer != renderer and digest(old_renderer) not in REVIEWED_RENDERERS)):
        raise ValueError('Changed renderer: withhold rendered files and review transform compatibility before migration')
    old_entries = desired(repo, old['maker_commit'], old['roles'], old['confirmed_values'], old['legacy_skills_unknown'],
                          bindings=old['confirmed_bindings'])
    expected = {entry['target']: entry for entry in old_entries}
    stored = {entry['target']: entry for entry in old['managed']}
    if len(stored) != len(old['managed']) or set(stored) != set(expected):
        raise ValueError('Invalid recorded mapping set')
    for target, entry in stored.items():
        origin = expected[target]
        if any(entry[key] != origin[key] for key in ('role', 'source', 'transform')) or entry['baseline'] != digest(origin['content']):
            raise ValueError('Mapping/baseline does not match exact old Maker source: ' + target)
        baseline = read(state / 'baselines' / entry['baseline'])
        if baseline != origin['content']:
            raise ValueError('Missing or corrupt pristine baseline')
    bindings = dict(old['confirmed_bindings'])
    new_manifest = json.loads(blob(repo, commit, 'manifest.json'))
    if 'settings' not in new_manifest:
        raise ValueError('Target manifest missing settings')
    if (not old['legacy_skills_unknown'] and new_manifest.get('recovery_launcher')
            and 'triage_recovery' not in bindings):
        setup = setup_data(state)['confirmed_bindings']
        if setup.get('roles') != old['roles']:
            raise ValueError('Maker setup roles differ from recorded team')
        bindings['triage_recovery'] = setup.get('triage_recovery')
    if (not old['legacy_skills_unknown'] and new_manifest.get('recovery_launcher')
            and RUNTIME in new_manifest.get('files', [])):
        previous = bindings.get('triage_recovery')
        if isinstance(previous, dict) and 'python' in previous and read(state / 'setup.md') is not None:
            setup = setup_data(state)['confirmed_bindings']
            candidate = setup.get('triage_recovery')
            if isinstance(candidate, dict) and 'runtime' in candidate:
                if setup.get('roles') != old['roles'] or any(candidate.get(key) != previous[key]
                        for key in ('script', 'db', 'planner_profile')):
                    raise ValueError('Recovery identity differs from recorded team')
                target = str(Path(home) / RECOVERY_LAUNCHER)
                if target not in expected or read(target) != expected[target]['content']:
                    raise ValueError('Changed recovery launcher: reconcile before migration')
                bindings['triage_recovery'] = candidate
        check_delivery(bindings)
    values = dict(old['confirmed_values'])
    needed = declared_role_fields(repo, commit)
    if 'DEMO_PASSWORD' not in needed:
        values.pop('DEMO_PASSWORD', None)
        bindings.pop('DEMO_PASSWORD', None)
    missing = (needed & ROLE_BINDING_FIELDS) - values.keys()
    if missing - {'PLANNER_PROFILE'}:
        if read(state / 'setup.md') is None:
            raise ValueError('Missing confirmed role bindings: ' + ', '.join(sorted(missing)) +
                             '; operator must supply confirmed setup evidence')
        setup = setup_data(state)
        if setup['confirmed_bindings'].get('roles') != old['roles']:
            raise ValueError('Maker setup roles differ from recorded team')
        for field in missing:
            if field in setup['confirmed_values']:
                values[field] = setup['confirmed_values'][field]
    if 'PLANNER_PROFILE' in needed:
        values.setdefault('PLANNER_PROFILE', old['roles']['planner']['id'])
    new_entries = desired(repo, commit, old['roles'], values, old['legacy_skills_unknown'],
                          bindings=bindings)
    new_targets = {entry['target'] for entry in new_entries}
    dependencies = []
    for source in OPERATIONAL:
        try:
            if blob(repo, old['maker_commit'], source) != blob(repo, commit, source):
                dependencies.append(source)
        except ValueError:
            dependencies.append(source)
    old_manifest = json.loads(blob(repo, old['maker_commit'], 'manifest.json'))
    if old_manifest.get('upstream_components') != new_manifest.get('upstream_components'):
        dependencies.append('manifest.json:upstream_components')
    entries, conflicts = [], []
    for entry in new_entries:
        target = entry['target']
        previous = stored.get(target)
        base = read(state / 'baselines' / previous['baseline']) if previous else None
        local = read(target)
        before_mode = file_mode(target)
        if before_mode is not None:
            entry['mode'] = before_mode
        new = entry.pop('content')
        # A missing managed target is damage, not authored text.
        conflict = previous is not None and local is None
        if conflict:
            conflicts.append(target)
        if local is not None and (previous is None or local != base):
            entry['local_delta'] = local_delta(local, new, old['maker_version'])
        entries.append(dict(entry, before_hash=digest(local) if local is not None else None, before_mode=before_mode,
                            baseline=digest(new), new_base=encoded(new), merged=encoded(new), conflict=conflict))
    requested = set(absorb)
    if requested or not persist:
        validate_absorptions(entries, requested)
        for entry in entries:
            selected = [item for item in entry.get('local_delta', {}).get('added', [])
                        if f"{entry['target']}#{item['id']}" in requested]
            entry['absorbed'] = [item['id'] for item in selected]
            if selected:
                entry['merged'] = encoded(insert_paragraphs(decoded(entry['new_base']), selected))
    obsolete = obsolete_candidates(stored, sorted(set(stored) - new_targets), old['roles'])
    retained = obsolete_targets([item for item in obsolete if item['state'] in ('indeterminate', 'extra-files')])
    proposal = {'schema': SCHEMA, 'team_id': old['team_id'], 'home': str(home), 'repo': str(Path(repo).resolve()),
                'record_hash': digest(raw), 'maker_commit': commit, 'maker_version': version,
                'confirmed_bindings': bindings, 'confirmed_values': values,
                'settings': new_manifest['settings'], 'entries': entries, 'obsolete': obsolete,
                'removals': removal_plan(obsolete), 'retained': retained,
                'foreign': role_skill_inventory(new_manifest, old['roles']),
                'conflicts': conflicts, 'dependencies': dependencies,
                'notices': ['legacy skills: baseline unknown; withheld'] if old['legacy_skills_unknown'] else [],
                'activity': activity(old['roles']), 'semantic_review_required': True}
    return save_proposal(state, proposal) if persist else proposal


def save_proposal(state, proposal):
    directory = private_dir(state / 'proposals')
    path = directory / (uuid.uuid4().hex + '.json')
    atomic(path, json_bytes(proposal), None)
    return path


def require_decision(roles, decision):
    observed = activity(roles)  # Fresh observation immediately before writes.
    if decision not in ('proceed', 'skip'):
        raise ValueError('Team activity ' + observed['state'] + ': warn user and record explicit proceed/skip decision')
    return observed


def proposal_facts(proposal):
    return {key: value for key, value in proposal.items() if key != 'activity'} | {
        'entries': [{key: value for key, value in entry.items() if key not in ('merged', 'absorbed')}
                    for entry in proposal['entries']]
    }


def validate_absorptions(entries, requested):
    candidates = {f"{entry['target']}#{item['id']}"
                  for entry in entries for item in entry.get('local_delta', {}).get('added', [])}
    if requested - candidates:
        raise ValueError('Unknown absorb target or paragraph ID')


def insert_paragraphs(new, selected):
    if not selected:
        return new
    offsets = [offset for offset, _ in paragraphs(new)]
    newline = b'\r\n' if b'\r\n' in new else b'\n'
    separator = newline * 2
    ordered = sorted(selected, key=lambda item: (item['index'], item['id']))
    if not offsets:
        text = separator.join(item['text'].encode('utf-8', errors='surrogateescape') for item in ordered)
        if new and not new.startswith((b'\n', b'\r\n')):
            return text + newline + new
        return text + new
    end = len(new.rstrip(b'\r\n'))
    for item in reversed(ordered):
        index = item['index']
        text = item['text'].encode('utf-8', errors='surrogateescape')
        offset, addition = (end, separator + text) if index == len(offsets) else (offsets[index], text + separator)
        new = new[:offset] + addition + new[offset:]
    return new


def apply(home, proposal_path, decision=None, review=None, dependency_review=None, *, absorb=()):
    state, raw, old = load_record(home)
    path = guarded(proposal_path)
    if path.parent != state / 'proposals':
        raise ValueError('Proposal must belong to this team')
    proposal_raw = required_read(path)
    proposal = json.loads(proposal_raw)
    if (type(proposal['schema']) is not int or proposal['schema'] != SCHEMA or proposal['home'] != str(home)
            or proposal['team_id'] != old['team_id'] or proposal['record_hash'] != digest(raw)):
        raise ValueError('Stale or foreign proposal')
    observed = require_decision(old['roles'], decision)
    if decision == 'skip':
        return {'status': 'skipped', 'team_id': old['team_id'], 'activity': observed}
    if proposal['conflicts'] or any(x['conflict'] for x in proposal['entries']):
        raise ValueError('Text conflicts: obtain concrete agent decision and create a new proposal; do not edit the proposal')
    if not isinstance(review, str) or not review.strip():
        raise ValueError('Agent semantic review of SOULs/skills required; text merge cannot prove semantic compatibility')
    if proposal['dependencies'] and (not isinstance(dependency_review, str) or not dependency_review.strip()):
        raise ValueError('Operational dependency changes: report effect/recommendation, obtain user decision, withhold dependent files')
    requested = set(absorb)
    validate_absorptions(proposal['entries'], requested)
    # Rebuild from exact Git commits and current files. Never trust proposal target
    # paths or merged bytes as an arbitrary write payload.
    fresh = prepare(proposal['repo'], home, proposal['maker_commit'], absorb=requested, persist=False)
    if json_bytes(proposal_facts(fresh)) != json_bytes(proposal_facts(proposal)):
        raise ValueError('Proposal/source/target drift; prepare and review again')
    if fingerprint(state / 'installation.json') != proposal['record_hash'] or read(path) != proposal_raw:
        raise ValueError('Metadata/proposal changed during preflight')
    proposal = fresh
    run = private_dir(private_dir(state / 'runs') / uuid.uuid4().hex)
    backup = private_dir(run / 'backup')
    journal = {'schema': INSTALLATION_SCHEMA, 'status': 'prepared', 'team_id': old['team_id'], 'home': str(home),
               'record_before': encoded(raw), 'record_after': None, 'activity': observed,
               'decision': decision, 'semantic_review': review, 'dependency_review': dependency_review,
               'proposal': str(path), 'files': [], 'removed': [],
               'retained_obsolete': proposal['retained']}
    # Back up all targets before the first target write. Back up metadata too.
    atomic(run / 'installation.before.json', raw, None)
    for index, entry in enumerate(proposal['entries']):
        before = read(entry['target'])
        if ((digest(before) if before is not None else None) != entry['before_hash']
                or file_mode(entry['target']) != entry['before_mode']):
            raise ValueError('Target changed during backup: ' + entry['target'])
        if before is not None:
            atomic(backup / str(index), before, None)
        journal['files'].append({'target': entry['target'], 'before_hash': entry['before_hash'],
                                 'after_hash': digest(decoded(entry['merged'])), 'backup': str(index),
                                 'mode': entry['before_mode'], 'after_mode': entry['mode'],
                                 'absorbed': entry['absorbed']})
    atomic(run / 'result.json', json_bytes(journal), None)
    try:
        observed = require_decision(old['roles'], decision)
        journal['activity_before_write'] = observed
        if fingerprint(state / 'installation.json') != proposal['record_hash']:
            raise ValueError('Installation changed before write')
        for entry in proposal['entries']:
            if fingerprint(entry['target']) != entry['before_hash'] or file_mode(entry['target']) != entry['before_mode']:
                raise ValueError('Target changed before write: ' + entry['target'])
        managed = []
        for entry in proposal['entries']:
            merged, new = decoded(entry['merged']), decoded(entry['new_base'])
            if digest(new) != entry['baseline']:
                raise ValueError('New baseline checksum mismatch')
            if digest(merged) != entry['before_hash']:
                if file_mode(entry['target']) != entry['before_mode']:
                    raise ValueError('Target mode changed before replacement: ' + entry['target'])
                atomic(entry['target'], merged, entry['before_hash'], entry['mode'])
            baseline = store_baseline(state, new)
            managed.append({key: entry[key] for key in ('role', 'source', 'target', 'transform')} |
                           {'baseline': baseline, 'installed_hash': digest(new)})
        for entry in proposal['entries']:
            if fingerprint(entry['target']) != digest(decoded(entry['merged'])) or file_mode(entry['target']) != entry['mode']:
                raise ValueError('Final target readback mismatch: ' + entry['target'])
        # Deassigned Maker copies are removed inside the approved scope: backed up
        # completely first, deleted, then read back. Unverifiable ones stay.
        removal_backup = private_dir(run / 'removed')
        for index, item in enumerate(proposal['removals']):
            journal['removed'].append(remove_candidate(item, private_dir(removal_backup / str(index)), index))
        updated = dict(old, maker_commit=proposal['maker_commit'], maker_version=proposal['maker_version'],
                       confirmed_bindings=proposal['confirmed_bindings'], confirmed_values=proposal['confirmed_values'],
                       managed=managed, last_run=str(run), retained_obsolete=proposal['retained'])
        updated_raw = json_bytes(updated)
        journal['record_after'] = encoded(updated_raw)
        # Persist recovery information before the metadata commit point.
        atomic(run / 'result.json', json_bytes(journal), fingerprint(run / 'result.json'))
        atomic(state / 'installation.json', updated_raw, proposal['record_hash'])
        journal['status'] = 'applied'
        atomic(run / 'result.json', json_bytes(journal), fingerprint(run / 'result.json'))
    except Exception as error:
        journal['status'] = 'failed'
        journal['error'] = str(error)
        # If the metadata replace occurred but verification failed, restore only
        # our exact candidate, never overwrite another writer's record.
        current = read(state / 'installation.json')
        if journal['record_after'] is not None and current == decoded(journal['record_after']):
            atomic(state / 'installation.json', raw, digest(current))
        try:
            atomic(run / 'result.json', json_bytes(journal), fingerprint(run / 'result.json'))
        except OSError as receipt_error:
            error.add_note('Could not persist failure receipt: ' + str(receipt_error))
        error.args = (str(error) + '; recovery run: ' + str(run),)
        raise
    return {'status': 'applied', 'team_id': old['team_id'], 'run': str(run),
            'installed_maker_version': old['maker_version'],
            'absorbed': {entry['target']: entry['absorbed'] for entry in proposal['entries'] if entry['absorbed']},
            'removed': [{'root': item['root'], 'kind': item['kind'], 'role': item['role'], 'skill': item['skill'],
                         'state': item['state'], 'files': len(item['files'])} for item in journal['removed']],
            'retained_obsolete': proposal['retained'], 'notices': proposal['notices']}


def rollback(home, run, decision=None):
    state, current_raw, current = load_record(home)
    run = guarded(run)
    if run.parent != state / 'runs':
        raise ValueError('Rollback run must belong to this team')
    journal = json.loads(required_read(run / 'result.json'))
    if journal['home'] != str(home) or journal['team_id'] != current['team_id'] or journal['status'] not in ('applied', 'failed', 'prepared'):
        raise ValueError('Invalid rollback journal')
    before = decoded(journal['record_before'])
    after = decoded(journal['record_after']) if journal['record_after'] else None
    if current_raw not in (before, after):
        raise ValueError('Installation changed since this run')
    observed = require_decision(current['roles'], decision)
    if decision == 'skip':
        return {'status': 'skipped', 'team_id': current['team_id']}
    # Validate journal targets against the immutable proposal, not arbitrary paths.
    proposal = json.loads(required_read(guarded(journal['proposal'])))
    allowed = {entry['target']: entry for entry in proposal['entries']}
    if len(allowed) != len(journal['files']) or {entry['target'] for entry in journal['files']} != set(allowed):
        raise ValueError('Rollback mapping mismatch')
    retained = []
    for entry in journal['files']:
        target = entry['target']
        role = allowed[target]['role']
        root = Path(current['roles'][role]['home'])
        relative = Path(target).relative_to(root).as_posix()
        safe_relative(relative)
        allowed_root = '.agents/skills/' if role == 'team-codex' else 'skills/'
        if not (relative == 'SOUL.md' and role != 'team-codex') and not relative.startswith(allowed_root):
            raise ValueError('Invalid rollback target')
        safe_relative(entry['backup'])
        actual = fingerprint(target)
        if (actual, file_mode(target)) not in ((entry['before_hash'], entry['mode'] if entry['before_hash'] is not None else None),
                                             (entry['after_hash'], entry.get('after_mode', entry['mode']))):
            raise ValueError('Target changed since update: ' + target)
        if entry['before_hash'] is not None and fingerprint(run / 'backup' / entry['backup']) != entry['before_hash']:
            raise ValueError('Corrupt rollback backup')
    if read(state / 'installation.json') != current_raw:
        raise ValueError('Installation changed during rollback preflight')
    require_decision(current['roles'], decision)
    for entry in journal['files']:
        target = entry['target']
        actual = fingerprint(target)
        if (actual, file_mode(target)) not in ((entry['before_hash'], entry['mode'] if entry['before_hash'] is not None else None),
                                             (entry['after_hash'], entry.get('after_mode', entry['mode']))):
            raise ValueError('Target changed before rollback: ' + target)
        if entry['before_hash'] is None:
            if actual is not None:
                retained.append(target)  # Do not delete additions without separate approval.
        elif actual != entry['before_hash'] or file_mode(target) != entry['mode']:
            atomic(target, read(run / 'backup' / entry['backup']), actual, entry['mode'])
        if entry['before_hash'] is not None and (fingerprint(target) != entry['before_hash'] or file_mode(target) != entry['mode']):
            raise ValueError('Rollback readback failed: ' + target)
    restored = []
    removed_dir = run / 'removed'
    if removed_dir.is_dir():
        for candidate_dir in sorted(removed_dir.iterdir()):
            receipt = candidate_dir / 'receipt.json'
            if receipt.is_file():
                restored.append(restore_candidate(json.loads(required_read(receipt)), removed_dir))
    atomic(state / 'installation.json', before, digest(current_raw))
    result = {'status': 'rolled-back', 'team_id': current['team_id'], 'retained_additions': retained,
              'restored_removed': restored, 'activity': observed}
    atomic(run / 'rollback.json', json_bytes(result), None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('legacy-baseline')
    discovery = commands.add_parser('discover')
    discovery.add_argument('--homes', type=Path, required=True, help='JSON array of native {id, home} results')
    init = commands.add_parser('init')
    init.add_argument('--home', type=Path, required=True)
    init.add_argument('--team-id', required=True)
    init.add_argument('--roles', type=Path, help='Verified role/home JSON; default: setup confirmed_bindings.roles')
    init.add_argument('--legacy-souls', action='store_true')
    init.add_argument('--base-commit', help='Exact documented 40-character setup revision; all managed files need evidence')
    init.add_argument('--basis-evidence', help='Nonsecret provenance for the exact old baseline and mapping coverage')
    plan = commands.add_parser('plan')
    plan.add_argument('--home', type=Path, required=True)
    plan.add_argument('--target', default='HEAD')
    for name, option in [('apply', '--proposal'), ('rollback', '--run')]:
        command = commands.add_parser(name)
        command.add_argument('--home', type=Path, required=True)
        command.add_argument(option, type=Path, required=True)
        command.add_argument('--activity-decision', choices=['proceed', 'skip'])
        if name == 'apply':
            command.add_argument('--absorb', action='append', default=[], metavar='TARGET#ID',
                                 help='Insert one approved local paragraph (repeat as needed)')
            command.add_argument('--semantic-review', help='Agent finding after reading all changed SOULs/skills')
            command.add_argument('--dependency-decision', help='User decision with scope/effect; never authorization to change runtime')
    args = parser.parse_args()
    installed_secret = None
    try:
        if args.command in ('plan', 'apply', 'rollback'):
            _, _, old = load_record(args.home)
            installed_secret = old['confirmed_values'].get('DEMO_PASSWORD')
        if args.command == 'legacy-baseline':
            output = legacy_baseline(args.repo)
        elif args.command == 'discover':
            output = discover(json.loads(required_read(args.homes)))
            for item in output:
                if item['status'] == 'unrecorded':
                    item['legacy_baseline'] = legacy_baseline(args.repo)
        elif args.command == 'init':
            output = initialize(args.repo, args.home, args.team_id,
                                json.loads(required_read(args.roles)) if args.roles else None, args.legacy_souls,
                                args.base_commit, args.basis_evidence)
        elif args.command == 'plan':
            path = prepare(args.repo, args.home, args.target)
            output = {'proposal': str(path), **json.loads(required_read(path))}
        elif args.command == 'apply':
            output = apply(args.home, args.proposal, args.activity_decision, args.semantic_review,
                           args.dependency_decision, absorb=args.absorb)
        else:
            output = rollback(args.home, args.run, args.activity_decision)
        print(json.dumps(_printable(output, installed_secret), ensure_ascii=True, indent=2))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        message = str(error)
        if isinstance(installed_secret, str) and installed_secret:
            message = message.replace(installed_secret, '<redacted>')
        parser.exit(1, 'Updater stopped: ' + message + '\n')


if __name__ == '__main__':
    main()
