"""Read-only WSL mapping probe and Windows delivery previews (MIT)."""
import argparse
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OWN = {'brownfield-feature-planning', 'devteam-cleanup', 'plan-versioning-semver', 'build-evidence'}
EXTERNAL = 'dev-environment'


def render_skill(role, name, external=None):
    """Use only assigned Windows profile copies; verify external provenance before input."""
    manifest = json.loads((ROOT / 'manifest.json').read_bytes())
    if name not in OWN and name != EXTERNAL:
        raise ValueError('Not a Windows transport target')
    group = 'own_skills' if name in OWN else 'upstream_components'
    if role not in manifest[group][name]['targets']['hermes']:
        raise ValueError('Not assigned to this Hermes role')
    if name in OWN:
        data = (ROOT / 'skills' / name / 'SKILL.md').read_bytes()
    else:
        data = external
    if not data or not data.startswith((b'---\n', b'---\r\n')):
        raise ValueError('Missing frontmatter')
    end = re.search(rb'(?m)^---\r?$', data[4:])
    if not end:
        raise ValueError('Unterminated frontmatter')
    header = data[:4 + end.start()]
    keys = re.findall(rb'(?m)^[ \t]*platforms[ \t]*:[^\r\n]*', header)
    if keys != [b'platforms: [linux]']:
        raise ValueError('Unexpected platforms; reconcile source before delivery')
    return re.sub(rb'(?m)^platforms: \[linux\](?=\r?$)', b'platforms: [linux, windows]', data, count=1)


def query(prefix, *argv):
    result = subprocess.run([*prefix, *argv], check=True, stdout=subprocess.PIPE,
                            encoding='utf-8', timeout=20)
    value = result.stdout.rstrip('\r\n')
    if not value or '\n' in value or '\r' in value:
        raise ValueError('Expected one WSL result')
    return value


def probe(distro, user, project, wsl):
    """Use only after checking WSL2 registration and approval to start if stopped."""
    if not all(re.fullmatch(r'[\w][\w .-]*', arg) for arg in (distro, user)):
        raise ValueError('Invalid distribution or user')
    path = PureWindowsPath(project)
    if not path.is_absolute() or not re.fullmatch('[a-zA-Z]:', path.drive) or '..' in path.parts:
        raise ValueError('Expected absolute Windows drive path')
    prefix = [wsl, '-d', distro, '-u', user, '--cd', '/', '--exec']
    uid = int(query(prefix, '/usr/bin/id', '-u'))
    if uid <= 0:
        raise ValueError('A non-root account is required')
    machine = query(prefix, '/usr/bin/uname', '-m')
    arch = {'aarch64': 'arm64', 'x86_64': 'amd64'}.get(machine)
    if not arch:
        raise ValueError('Unsupported Linux architecture')
    mount = query(prefix, '/usr/bin/wslpath', '-u', str(path))
    if not mount.startswith('/') or query(prefix, '/usr/bin/realpath', '-e', '--', mount) != mount:
        raise ValueError('Expected existing canonical project directory')
    if not stat.S_ISDIR(int(query(prefix, '/usr/bin/stat', '-Lc', '%f', '--', mount), 16)):
        raise ValueError('Project path is not a directory')
    if PureWindowsPath(query(prefix, '/usr/bin/wslpath', '-w', mount)) != path:
        raise ValueError('Project path does not round-trip')
    return dict(distro=distro, user=user, uid=uid, linux_machine=machine, linux_arch=arch,
                windows_path=str(path), linux_path=mount)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    mapping = sub.add_parser('probe', help='May start the selected WSL distribution')
    for key in ('distro', 'user', 'project'):
        mapping.add_argument('--' + key, required=True)
    skill = sub.add_parser('skill', help='For dev-environment feed verified SKILL.md on stdin')
    skill.add_argument('role', choices=['planner', 'coder', 'reviewer'])
    skill.add_argument('name', choices=sorted(OWN | {EXTERNAL}))
    sub.add_parser('recovery', help='Read confirmed_bindings JSON on stdin')
    args = parser.parse_args()
    if args.action == 'probe':
        if sys.platform != 'win32':
            parser.error('Run probe from native Windows Python')
        wsl = Path(os.environ['SystemRoot']) / 'System32/wsl.exe'
        if not wsl.is_absolute() or not wsl.is_file():
            parser.error('Windows system WSL client not found')
        print(json.dumps(probe(args.distro, args.user, args.project, str(wsl))))
    elif args.action == 'skill':
        external = sys.stdin.buffer.read() if args.name == EXTERNAL else None
        sys.stdout.buffer.write(render_skill(args.role, args.name, external))
    else:
        import bind_recovery as binder
        bindings = json.load(sys.stdin.buffer)
        binder.check_delivery(bindings)
        binding = bindings['triage_recovery']
        if binding.get('runtime') != 'windows-store' or bindings.get('board') != binding.get('board'):
            raise ValueError('Expected Store binding and confirmed board slug')
        template = (ROOT / binder.SOURCE).read_bytes()
        sys.stdout.buffer.write(binder.render_launcher(template, binding, bindings['roles']))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f'Windows preview refused ({type(error).__name__}); verify inputs and WSL mapping')
