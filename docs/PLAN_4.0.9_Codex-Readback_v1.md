# Maker: deterministic Team-Codex setup readback

> Review draft. No implementation, commit, push, or rollout authorized by this document.

**Document version:** v1 · **Maker basis:** 4.0.9, `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`.

**Goal:** An operator cannot complete a new team setup while the team’s saved Codex model or default reasoning differs from the confirmed selection.

**Approach:** Extend the existing fresh-team `update_team.py init` path with a read-only TOML comparison before it stores any baseline or installation record. Python 3.11+ and stdlib `tomllib`; no separate command, dependency, or model call.

## 1. Request and scope

> gut plan bitte schreiben für diese maker anpassung. und den plan von fujiko reviewen lassen.

The requested Maker change is the preceding proposal: compare `model` and `model_reasoning_effort` in the actual team configuration with the confirmed setup values; stop completion on mismatch. Sections 2–4 define that change. Section 5 defines Fujiko’s independent plan review. The incident motivating it is Firefly `t_cc549fc1`: the settings were confirmed, but the two keys were absent; the managed-file comparison did not catch that.

The existing setup recipe still writes the values and checks native configuration resolution and access. This check is not a writer, a provider check, an effective-settings resolver, or a worker-start hook. It does not change the meaning of `CODEX_REASONING_MAX`, legacy or historical baseline recording, updater plan/apply/rollback, or current team installations. The TOML remains outside managed-file inventory, baselines, and rollback.

## 2. Input, comparison, and failure boundary

- `references/update_team.py:369–380,383–427` already reads the private setup JSON, resolves role homes, verifies the actual managed files, and then writes baseline objects and `installation.json`. Only in the fresh path (`not legacy and base_commit is None`), after the existing role and managed-file validation and before line 415 constructs the record, call `verify_team_codex_config(setup['confirmed_values'], roles['coder']['home'])`. The two explicit existing-team paths at `references/update.md:51–76` retain their current provenance and do not require a TOML file or these values.
- Input authority: `confirmed_values` from Planner `devteam/setup.md`; use `CODEX_HOME`, `CODEX_MODEL`, `CODEX_REASONING_DEFAULT` from that single object. Compare `CODEX_HOME` as an absolute path to the configured Coder role’s canonical `devteam/codex-home` (`references/setup.md:289`, `references/integrations.md:44`). Reject missing, relative, personal, process-home, or otherwise conflicting paths. Do not consult ambient `HOME`/`CODEX_HOME` or fall back to another path. Use the existing guarded file read (`references/update_team.py:166–179`); do not resolve away links before the guard. The verified Coder SOUL is already compared with output rendered using the same confirmed values.
- Parse UTF-8 TOML once. Map `CODEX_MODEL` → top-level `model`; `CODEX_REASONING_DEFAULT` → top-level `model_reasoning_effort`. Require nonblank strings and exact equality, with no normalization or defaulting. Comments, formatting, provider tables, hooks, and other keys do not enter the comparison. Existing native readback remains responsible for project/admin/CLI overrides and custom routing (`references/integrations.md:84–86`, `references/verification.md:29`). A matching saved file does not prove runtime resolution or inference.
- Failure: existing nonzero CLI error path (`references/update_team.py:963`). Name the path and failed key or file condition, not the TOML body, actual values, setup payload, or parser exception text. No baseline objects and no new `installation.json`; do not report setup complete. Preserve targets and prior setup progress. Correct only the authorized team-owned setting through the existing setup procedure, repeat affected native readbacks, and retry the same `init`; a successful earlier initialization is not reopened by this change.

Implementation shape in `references/update_team.py` (use the existing guarded read and error handling):

```python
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
```

## 3. Implementation order after approval

- [ ] **Red:** Extend `references/test_update_team.py:43–69`’s `UpdaterTests` fixture: set `CODEX_MODEL='fixture-model'` and write a valid configuration at its already bound `CODEX_HOME` (model `fixture-model`; effort `medium`; an unrelated TOML table). Align the fixture in `test_setup_record_template_preserves_update_round_trip` at line 225 after it changes its confirmed model, so it still tests its own data. Inspect every other `initialize` caller that changes these fields or writes the file. Add the §4 cases in this test file; prove that the Firefly-shaped negative case fails on the baseline because `init` succeeds without the two keys.
- [ ] **Green:** Add the helper and fresh-path call in §2. Preserve current commit/provenance checks, managed comparisons, permissions, and historical behavior. Run focused tests from the repo root: `python3 -B -m unittest discover -s references -p 'test_update_team.py'`; expect no failures.
- [ ] **Update the owning procedure:** At `references/setup.md:433`, replace “Initialization records the baseline only. It cannot install files, replace setup readbacks or certify upstream assets.” with “For a new team, `init` compares the two saved Team-Codex model settings with the confirmed setup values before it records the baseline. Keep the existing native configuration and asset readbacks.” At `references/update.md:48`, keep “`init` writes baseline metadata only.” (write scope); add the read precondition in the fresh-team step at line 42. No change to the write recipe in `references/integrations.md:84–86`, the completion wording in `references/setup.md:427` and `references/verification.md:45`, the setup schema in `templates/setup-record.md:21–24`, or Coder runtime instructions. These are active preserved contracts, not copies of the new validation. Retain old setup history. Re-run the literal grep for `Initialization records the baseline only|writes baseline metadata only` over `SKILL.md README.md references templates` and check contract assertions before replacing any pinned text.
- [ ] **Delivery gate:** `git diff --check` and `python3 -B -m unittest discover -s references -p 'test_*.py'`, both exit 0. Target **4.1.0** if delivered from 4.0.9: the Maker planning convention classifies the new deterministic setup gate as a MINOR change; it does not replace an interface. Bump `SKILL.md` and `manifest.json` together at delivery only. No commit, push, or rollout in the plan/review task.

## 4. Acceptance evidence

| Failure mode | Evidence at implementation |
|---|---|
| Firefly-shaped TOML: valid TOML with neither top-level key, managed files already match | Fixture CLI `init` exits nonzero, names `model`, creates neither `installation.json` nor `baselines/`; the TOML and delivered files retain their bytes. Run via `sys.executable`, `-B`, `u.__file__`, `--repo`, `init`, `--home`, `--team-id`, as in the updater’s existing subprocess tests. |
| Missing file, unreadable file, invalid UTF-8, or malformed TOML | Fixture cases: remove file, inject a read `OSError` (permissions unreliable under elevated test users), write `b'\xff'` or `b'model = ['`. Each fails before persistence; parser input and exception text are not echoed. |
| Wrong model, wrong effort, missing effort, or matching values only inside a table | Fixture subtests mutate one input at a time; assert the offending key and no new installation metadata or baselines. Include wrong-type actual values, missing confirmed model, and blank confirmed effort. |
| Wrong home appears to match | Put a valid TOML in fixture process or fake ambient home; make the bound team config fail, then set confirmed `CODEX_HOME` to a foreign folder, in separate cases. Neither passes. Cover a linked config path using the existing guarded read. |
| Correct values, including retry after failure | Restore the expected top-level keys in the bound file; use valid TOML with unrelated custom provider and plugin tables; assert fresh `init` succeeds, metadata and managed baselines exist, TOML bytes/mode are unchanged, and TOML is absent from `managed`. |
| Historical paths are inadvertently gated | Reuse `test_legacy_safepoint_reports_user_provenance_not_history` and `test_documented_exact_base_keeps_existing_local_changes` with no TOML present; assert their existing provenance and verification flag. Existing file-update preservation remains covered by `test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat`. |

Fixture evidence exercises the actual local Python setup-baseline path and persistence checks. It does not establish production rollout, native Codex resolution, provider access, or successful inference. No live team, Codex call, or release activation is needed to prove this guard.

## 5. Independent plan review

Fujiko reviews this exact draft and the pinned Maker source, not an implementation. Check that the new-team path cannot record completion with missing or wrong values; that the path selects the file used by the Coder; that the two historical paths remain unaffected; and that the test setup would have caught Firefly’s omission. Record blockers separately from optional improvements. Max decides whether to implement after review.
