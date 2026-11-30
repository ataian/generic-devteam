# Maker: deterministic Team-Codex setup readback

> Review draft. No implementation, commit, push, or rollout authorized by this document.

**Document version:** v3 — Fix the shared fixture collision and clarify the acceptance cases and remediation. Responds to `REVIEW_4.0.9_Codex-Readback_v2.md`; v1 dispositions carry forward. · **Maker basis:** 4.0.9, `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`.

**Goal:** An operator cannot complete a new team setup while the team’s saved Codex model or default reasoning differs from the confirmed selection.

**Approach:** Extend the existing fresh-team `update_team.py init` path with a read-only TOML comparison before it stores any baseline or installation record. Use stdlib `tomllib` under the existing Python 3.11+ prerequisite (`references/update.md:7`); no separate command, dependency, or model call.

## 1. Request and scope

> gut plan bitte schreiben für diese maker anpassung. und den plan von fujiko reviewen lassen.

The requested Maker change: compare `model` and `model_reasoning_effort` in the actual team configuration with the confirmed setup values; stop completion when either value is missing, invalid, or different. Sections 2–4 define the change. The motivating Firefly incident (`t_cc549fc1`) showed that matching managed files did not prove the two confirmed keys were saved. The regression reproduces the omission under fresh `init`; it does not replay or establish the historical command line.

The setup operator still writes the values through the existing recipe and verifies native configuration and access. The new check runs once at fresh baseline creation. It does not write TOML, resolve effective settings, check the provider, or detect later drift at worker start or update. It does not add a check of `CODEX_REASONING_MAX` or change historical initialization, updater plan/apply/rollback logic, or existing installations. The TOML remains unmanaged. The edit to `references/setup.md` will appear as an operational dependency for existing teams on proposals that cross this change (`references/update_team.py:47,700–705,774–777`); the current dependency review remains in force and does not trigger a TOML migration.

## 2. Input, comparison, and failure boundary

- `references/update_team.py:369–380,383–427` already reads the private setup JSON, resolves role homes, verifies the actual managed files, and then writes baseline objects and `installation.json`. Only in the fresh path (`not legacy and base_commit is None`), after the existing role and managed-file validation and before line 415 constructs the record, call `verify_team_codex_config(setup['confirmed_values'], roles['coder']['home'])`. The two explicit existing-team paths at `references/update.md:51–76` retain their current provenance and do not require a TOML file or these values.
- Input: `CODEX_HOME`, `CODEX_MODEL`, and `CODEX_REASONING_DEFAULT` from `confirmed_values` in the Planner’s private `devteam/setup.md`. Fresh setup already binds the config home to `<Coder home>/devteam/codex-home` (`references/setup.md:289`, `references/integrations.md:44`). Enforce this existing recipe at `init`; a relocated absolute home may have passed the old renderer, but does not meet the fresh-setup recipe. The two historical paths are unaffected. Do not use ambient `HOME`/`CODEX_HOME` or fall back. The managed Coder SOUL already binds the same confirmed path. Use the existing guarded file read (`references/update_team.py:152–179`): a symlink in the path or at the file is a file-condition failure, not a key mismatch.
- Parse UTF-8 TOML once. Map `CODEX_MODEL` → top-level `model`; `CODEX_REASONING_DEFAULT` → top-level `model_reasoning_effort`. Require nonblank strings and exact equality, with no normalization or defaulting. Comments, formatting, provider tables, hooks, and other keys do not enter the comparison. Existing native readback remains responsible for project/admin/CLI overrides and custom routing (`references/integrations.md:84–86`, `references/verification.md:29`). A matching saved file does not prove runtime resolution or inference.
- Failure: existing nonzero CLI error path (`references/update_team.py:963–964`). Name the path and failed key or file condition, not the TOML body, values, setup payload, or parser exception. Do not write baseline objects or `installation.json`; preserve previous setup progress. Correct only the authorized team setting through the existing setup procedure, repeat affected native readbacks, and retry the same `init`. The check does not reopen prior successful initialization.

Implementation shape in `references/update_team.py`: add `import tomllib` to the standard-library imports. Keep the existing `Path`, guarded read, and CLI error handling.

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

- [ ] **Red:** In `UpdaterTests.setUp` (`references/test_update_team.py:17–69`), set `CODEX_MODEL='fixture-model'`. Create the bound config directory with `mkdir(parents=True, exist_ok=True)`; write `config.toml` with top-level model `fixture-model`, effort `medium`, and an unrelated TOML table; set mode `0o600`. In `test_setup_record_template_preserves_update_round_trip` (line 225), rewrite the fixture TOML to match its changed model before `initialize`. Keep the TOML rewrite at line 1592 after `cac_revisions()` initializes the baseline (lines 1561, 1579), so it remains an update-only preservation case. In `test_cac_file_rollback_leaves_simulated_companion_changes_for_operator` (`references/test_update_team.py:1634–1647`), replace `code_home.mkdir(parents=True)` with `code_home.mkdir(parents=True, exist_ok=True)` before the Red run. Keep both assertions that `AGENTS.md` is absent before staging it. Add §4’s cases here. With the old updater, run the focused suite and verify the Firefly-shaped negative test fails specifically because `init` succeeds without the two keys.
- [ ] **Green:** Add the helper and fresh-path call in §2. Preserve current commit/provenance checks, managed comparisons, permissions, and historical behavior. Run focused tests from the repo root: `python3 -B -m unittest discover -s references -p 'test_update_team.py'`; expect no failures.
- [ ] **Update the owning procedure:** `references/setup.md:433` — replace only “Initialization records the baseline only.” with “For a new team, `init` checks the saved top-level `model` and `model_reasoning_effort` against the exact confirmed `CODEX_MODEL` and `CODEX_REASONING_DEFAULT` strings before recording the baseline.” Retain “It cannot install files, replace setup readbacks or certify upstream assets.” unchanged. `references/update.md:42` — after the existing text through “complete manifest-owned skill trees.”, before “Run:”, insert “The fresh-team check reads `config.toml` under the confirmed Coder home at `devteam/codex-home`, with no symbolic links in the path. If a saved value differs, correct the team configuration through the setup recipe: set the top-level keys `model` and `model_reasoning_effort` to the exact confirmed `CODEX_MODEL` and `CODEX_REASONING_DEFAULT` strings, respectively. Repeat the affected native readbacks before retrying.” Keep the write-scope sentence at line 48, the existing integration recipe, handoff criteria, setup schema, and runtime instructions. Repeat the v1 literal grep `Initialization records the baseline only|writes baseline metadata only` over `SKILL.md README.md references templates`.
- [ ] **Delivery gate:** `git diff --check` and `python3 -B -m unittest discover -s references -p 'test_*.py'`, both exit 0. Run the focused updater suite on Python 3.11 as well: `python3.11 -B -m unittest discover -s references -p 'test_update_team.py'`; record interpreter and result, or state explicitly if the floor run is unavailable. Target **4.1.0** from 4.0.9: MINOR under the Maker planning convention. The fresh path now rejects a previously accepted incomplete setup; no supported interface is replaced and historical paths are unchanged. At delivery only, bump `SKILL.md` and `manifest.json` together. No commit, push, or rollout in this plan/review task.

## 4. Acceptance evidence

| Failure mode | Evidence at implementation |
|---|---|
| Firefly-shaped TOML: valid TOML with neither top-level key, managed files already match | Fixture CLI `init` exits nonzero, names `model`, creates neither `installation.json` nor `baselines/`; the TOML and delivered files retain their bytes. Run via `sys.executable`, `-B`, `u.__file__`, `--repo`, `init`, `--home`, `--team-id`, as in the updater’s existing subprocess tests. |
| Missing file, unreadable file, invalid UTF-8, or malformed TOML | Fixture cases: remove file, in the `initialize` fixture inject a read `OSError` only when `Path(path)` equals the bound `config.toml`; delegate all other calls to the original `u.read`, and assert the exception names the config path (permissions are unreliable under elevated test users), write `b'\xff'` or `b'model = ['`. Each fails before persistence; parser input and exception text are not echoed. |
| Wrong model, wrong effort, missing effort, or matching values only inside a table | For saved-value mismatches, mutate only the TOML, not the confirmed setup or rendered SOUL. For invalid confirmed values, mutate only that setup input; assert the offending key and absence of installation metadata and baselines. Cover wrong-type actual values and missing confirmed model. For blank confirmed effort, assert `init` rejects it without writes; the existing renderer may reject it first (`references/render_text.py:31`). |
| Wrong home appears to match | Point ambient `HOME` and `CODEX_HOME` at matching decoys while the bound team TOML is wrong. Separately point confirmed `CODEX_HOME` at a matching foreign absolute path and re-render the fixture Coder SOUL so the managed comparison passes; assert the config-home error. For a symlink to valid TOML at the expected path, assert the guarded-read `Symlink rejected` file condition and no persistence. |
| Correct values, including retry after failure | Restore the expected top-level keys in the bound file; retain unrelated provider and plugin tables. For this fixture case only, set confirmed `CODEX_REASONING_MAX` to `high` and re-render the Coder SOUL from that setup before the first `initialize` attempt. Keep confirmed `CODEX_REASONING_DEFAULT` and the restored `model_reasoning_effort` at `medium`; reuse the same setup and SOUL for the retry. Assert fresh `init` succeeds, metadata and managed baselines exist, TOML bytes/mode are unchanged, and TOML is absent from `managed`. |
| Historical paths are inadvertently gated | In `test_legacy_souls_preserve_drift_and_do_not_adopt_skills` (line 1000) and `test_documented_exact_base_keeps_existing_local_changes` (line 1969), unlink fixture `CODEX_HOME/config.toml` immediately before their real initialization calls (`legacy=True` at line 1006; `base_commit=self.base` at lines 1972–1973). Assert success with `user-defined-1.0.0-safepoint` and `documented-setup-baseline`, respectively, and `historical_installation_verified is False` in both. Preserve the existing assertions and leave the lookup-only safepoint test unchanged. |

Fixture evidence exercises the actual local Python setup-baseline path and persistence checks. It does not establish production rollout, native Codex resolution, provider access, or successful inference. No live team, Codex call, or release activation is needed to prove this guard.

## 5. Independent plan review

Fujiko reviews this final candidate against the pinned Maker source and the v2 review. Check the fixture setup and rollback sequence, both historical paths, the scoped TOML read failure, and the correction wording. Confirm whether the change is ready to implement after Max’s approval. This is a plan review, not implementation acceptance.

## Review disposition

| Finding | Resolution |
|---|---|
| B1 | §4: both tests call the real historical initialization without a fixture TOML. |
| N1 | §§2–3: add `import tomllib` and a floor-runtime check; the floor is already documented at `references/update.md:7`. |
| N2 | §3: retain the existing no-install/no-certification sentence verbatim. |
| N3 | §1: disclose the existing operational dependency review on an update that crosses this change. |
| N4 | §3: pin the preservation fixture’s TOML rewrite after initial baseline creation. |
| N5 | §1: later drift detection is outside the requested setup-only change. |
| N6 | §§1, 5: separate the fresh-path regression from historical command-line attribution. |
| N7 | §3: state exact string correspondence and the correction/retry procedure in the updater recipe. |
| N8 | §2: distinguish enforcing the existing fresh-team home recipe from what the old renderer alone accepted. |
| N9 | §§2, 4: require the link rejection to be tested as a file condition, not a key failure. |
| N10 | §4: default and maximum differ; only the default matches the TOML. |
| S1 | §2: cite the handler and actual `parser.exit` line. |
| S2 | §3: cite the complete fixture range and method. |
| S3 | §3: create the config directory and set a known mode for preservation checks. |
| S4 | §3: retain the MINOR target and name the intentional rejection of invalid fresh setups. |
| S5 | §§2–3: make the no-symlink condition explicit in the fresh-team procedure. |
| B2 | §3: allow the already-created fixture directory; preserve the `AGENTS.md` absence checks. |
| S6 | §§3–4: re-render the Coder SOUL before the retry scenario; saved-value mismatch cases change only the TOML. |
| S7 | §3: corrective instructions name the top-level TOML keys. |
| S8 | §4: inject the read failure only for the bound TOML; pass all other reads through. |
