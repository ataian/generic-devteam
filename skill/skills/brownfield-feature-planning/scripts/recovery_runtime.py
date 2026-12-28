"""Planner PM resolver (MIT)."""
import hashlib
import inspect
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys


def check(condition, message):
    if not condition:
        raise SystemExit('Refused: ' + message)


def pm(home, source):
    # pm.environments.install_key
    key = hashlib.sha256(str(source).encode()).hexdigest()[:16]
    install = home / 'installs' / key
    facts = json.loads((install / 'facts.json').read_bytes())
    venv = Path(facts['packages']['venv']['environment'])
    gen = venv.parent.name
    check(re.fullmatch('[0-9a-f]{32}', gen) and
          venv == install / 'environments' / gen / 'venv' and
          venv.resolve(strict=True) == venv and not (venv.parent / '.build-incomplete').exists(),
          'invalid PM venv')
    return venv


def gateway(home, venv):
    state = json.loads((home / 'gateway_state.json').read_bytes())
    pid = state['pid']
    check(state['kind'] == 'hermes-gateway' and state['gateway_state'] == 'running' and
          Path(state['hermes_home']).samefile(home) and type(pid) is int and pid > 0,
          'wrong dispatcher')
    if sys.platform == 'linux':
        proc = Path('/proc') / str(pid)
        exe = Path(os.fsdecode((proc / 'cmdline').read_bytes().split(b'\0', 1)[0]))
        start = int((proc / 'stat').read_bytes().rsplit(b')', 1)[1].split()[19])
        check(start == state['start_time'] and exe.parent == venv / 'bin' and
              (proc / 'exe').samefile(venv / 'bin/python'), 'wrong gateway')
    else:
        check(sys.platform == 'win32' and str(pid) == os.environ.get('RECOVERY_PID') and
              Path(os.environ['RECOVERY_VENV']) == venv, 'Store gateway changed')
    return pid


def main():
    home, source, board, script, *args = sys.argv[1:]
    home = Path(home).resolve(strict=True)
    source = Path(source).resolve(strict=True)
    check(Path(script).is_file() and Path(script) == Path(__file__).with_name('recover_triage.py') and
          len(args) == 5 and args[0] == '--db' and args[2] == '--planner-profile' and
          args[4].startswith('--task-id=') and args[4][10:].strip(), 'invalid invocation')
    db = Path(args[1])
    override = os.environ.get('HERMES_KANBAN_DB')
    check(db.is_file() and (not override or Path(override).samefile(db)), 'invalid DB')
    venv = pm(home, source)
    pid = gateway(home, venv)
    python = venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if sys.flags.no_site:
        return subprocess.run([str(python), '-IB', __file__, *sys.argv[1:]]).returncode
    check(Path(sys.prefix).samefile(venv) and Path(sys.executable).samefile(python),
          'interpreter mismatch')
    if os.name == 'nt':
        check(Path(sys._base_executable).samefile(os.environ['RECOVERY_BASE']),
              'wrong Store Python')
    sys.path.insert(0, str(source))
    from hermes_cli import kanban_db as kb
    check(Path(kb.__file__).samefile(source / 'hermes_cli/kanban_db.py') and
          kb.kanban_db_path(board).samefile(db), 'wrong module or board')
    if override:
        # Check independently; preserve the delegation pin.
        root = kb.kanban_home() if board == 'default' else kb.board_dir(board)
        check((root / 'kanban.db').samefile(db), 'wrong pinned board')
    check(pm(home, source) == venv and gateway(home, venv) == pid, 'dispatcher changed')
    if args[4] == '--task-id=--check':
        inspect.signature(kb.specify_triage_task).bind(None, 'check', author=args[3])
        print(json.dumps(dict(python=sys.executable, module=kb.__file__, board=board, db=str(db))))
        return 0
    sys.argv = [script, *args]
    runpy.run_path(script, run_name='__main__')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, KeyError, ValueError, TypeError, ImportError) as error:
        sys.exit(f'Recovery stopped ({type(error).__name__}); recheck runtime and card before retry')
