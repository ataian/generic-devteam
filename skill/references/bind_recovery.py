"""Deterministic Maker-side recovery launcher binding (MIT). No runtime config."""
import argparse
from pathlib import Path, PureWindowsPath
import re
import shlex

SOURCE = 'skills/brownfield-feature-planning/scripts/recover-triage'
SCRIPT = 'skills/brownfield-feature-planning/scripts/recover_triage.py'
TRANSFORM = 'bound-recovery-v1'


RUNTIME = 'skills/brownfield-feature-planning/scripts/recovery_runtime.py'
PM_TRANSFORM = 'bound-recovery-v2'

# Pass the home as data, never interpolate paths or task IDs into PowerShell.
_STORE = r"""set -eu
export RECOVERY_HOME={home}
resolved=$(C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -NonInteractive -Command '
$ErrorActionPreference="Stop"
$pkg=@(Get-AppxPackage -Name NousResearchInc.HermesAgent)
if ($pkg.Count -ne 1 -or $pkg[0].PackageFamilyName -ne "NousResearchInc.HermesAgent_sznbd6dv1j3v4" -or $pkg[0].SignatureKind -ne "Store" -or $pkg[0].Status -ne "Ok") { throw "Ambiguous Hermes Store package" }
$payload=Join-Path $pkg[0].InstallLocation "app\resources\agent-payload"
$state=Get-Content -Raw -Encoding UTF8 -LiteralPath "$env:RECOVERY_HOME\gateway_state.json" | ConvertFrom-Json
$p=Get-Process -Id $state.pid
$stamp=[math]::Floor(([DateTimeOffset]$p.StartTime).ToUnixTimeMilliseconds()/10)
if ([math]::Abs($stamp-$state.start_time) -gt 1 -or $p.Path -notlike "$payload\tools\python-*\python.exe") { throw "Gateway/package mismatch" }
$base=Join-Path $env:RECOVERY_HOME ("tools\"+(Split-Path (Split-Path $p.Path) -Leaf)+"\python.exe")
if ((Get-FileHash -LiteralPath $p.Path).Hash -ne (Get-FileHash -LiteralPath $base).Hash) { throw "Python mismatch" }
$live=@($p.Modules | ForEach-Object {
    if ($_.FileName.Replace([char]92,[char]47) -match "^(.*/installs/[0-9a-f]{16}/environments/[0-9a-f]{32}/venv)/") { $Matches[1] }
} | Sort-Object -Unique)
if ($live.Count -ne 1) { throw "Missing or ambiguous gateway venv" }
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
[Console]::Write("$($p.Id):$($state.start_time)|$($live[0])|$base|$payload\hermes-agent")
') || exit 1
export RECOVERY_GATEWAY="${resolved%%|*}"
rest=${resolved#*|}
export RECOVERY_VENV="${rest%%|*}"
rest=${rest#*|}
export RECOVERY_BASE="${rest%%|*}"
source_path=${rest#*|}
"""


def render_launcher(template, binding, roles):
    if not isinstance(binding, dict):
        raise ValueError('Confirmed triage_recovery binding required')
    mode = binding.get('runtime', 'legacy')
    common = {'script', 'db', 'planner_profile'}
    extra = {'legacy': {'python'}, 'linux-pm': {'runtime', 'dispatcher_home', 'board', 'source'},
             'windows-store': {'runtime', 'dispatcher_home', 'board'}}
    if not isinstance(mode, str) or mode not in extra or set(binding) != common | extra[mode]:
        raise ValueError('Confirmed triage_recovery binding required')
    path_type = PureWindowsPath if mode == 'windows-store' else Path
    for key, value in binding.items():
        if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError('Invalid recovery binding: ' + key)
        if key not in ('planner_profile', 'runtime', 'board'):
            path = path_type(value)
            if not path.is_absolute() or '..' in path.parts or str(path) != value:
                raise ValueError('Canonical absolute recovery path required: ' + key)
    planner = roles['planner']
    home = path_type(planner['home'])
    if binding['planner_profile'] != planner['id'] or binding['script'] != str(home / SCRIPT):
        raise ValueError('Recovery binding differs from confirmed planner identity/path')
    text = template.decode()
    fields = re.findall(r'\{\{([^{}]+)\}\}', text)
    if sorted(fields) != sorted(common | {'python'}):
        raise ValueError('Recovery launcher field contract changed')
    tokens = {key: shlex.quote(value) for key, value in binding.items()}
    prefix = ''
    if mode != 'legacy':
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', binding['board']):
            raise ValueError('Invalid recovery board')
        bootstrap, source = '/usr/bin/python3', tokens.get('source')
        if mode == 'windows-store':
            prefix = _STORE.replace('{home}', tokens['dispatcher_home'])
            bootstrap, source = '"$RECOVERY_BASE"', '"$source_path"'
        tokens['python'] = ' '.join((bootstrap, '-ISB', shlex.quote(str(home / RUNTIME)),
                                     tokens['dispatcher_home'], source, tokens['board']))
    # Render once, including the prefix: never process placeholders inside path data.
    return re.sub(r'(?m)^exec (?=\{\{python\}\})|\{\{([^{}]+)\}\}',
                  lambda m: tokens[m[1]] if m[1] else prefix + 'exec ', text).encode()


def check_delivery(bindings):
    """Reject disposable pins on delivery, not when rebuilding pristine old baselines."""
    recovery = bindings.get('triage_recovery')
    if not isinstance(recovery, dict):
        raise ValueError('Confirmed triage_recovery binding required')
    path = str(recovery.get('python', '')).replace('\\', '/').lower()
    if '/windowsapps/' in path or re.search(r'/installs/[^/]+/environments/', path):
        raise ValueError('Refusing versioned recovery Python; confirm a dispatcher runtime in setup.md')
    if ('runtime' in recovery and isinstance(bindings.get('board'), str)
            and recovery.get('board') != bindings['board']):
        raise ValueError('Recovery identity differs from confirmed board')


def install(home):
    # Reuse the Maker's guarded writes and private setup parser, not a second config.
    from update_team import atomic, fingerprint, read, setup_data, state_dir
    home = Path(home)
    setup = setup_data(state_dir(home))
    bindings = setup['confirmed_bindings']
    roles = bindings['roles']
    if roles['planner']['home'] != str(home):
        raise ValueError('Planner home mismatch')
    check_delivery(bindings)
    package = Path(__file__).resolve().parents[1]
    if 'runtime' in bindings['triage_recovery'] and read(home / RUNTIME) != (package / RUNTIME).read_bytes():
        raise ValueError('Missing or changed recovery runtime')
    template = package / SOURCE
    content = render_launcher(template.read_bytes(), bindings.get('triage_recovery'), roles)
    target = home / SOURCE
    previous = read(target)
    if previous not in (None, template.read_bytes(), content):
        raise ValueError('Changed recovery launcher: reconcile before installation')
    atomic(target, content, fingerprint(target), 0o700)
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', required=True, type=Path)
    print(install(parser.parse_args().home))
