# Review: Maker Codex readback v1

Plan: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v1.md`
SHA-256: `abf44fb07e1763b131d871fa2a45b71ae64b67a4f3d063dafde7ae71dd513e4f`
Source: `/home/mariko/projects/generic-devteam` at HEAD `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`
Reviewer: Fujiko · read-only; plan and tracked Maker sources at the pinned commit only.

## 0 Verdict

**Verdict: ready with qualifications.**

The design is sound and implementable as written: the insertion point, the failure boundary, the read-only guarantee and the fixture impact all hold against the pinned source. No design-level blocker exists. One acceptance-signal row does not prove what it claims and must be corrected in the plan text before implementation starts (B1). One runtime precondition is asserted but neither documented nor verifiable and is missing from the mandated code shape (N1). Both are plan-text corrections, not redesigns.

Draft is **ready for Max's decision**. It is not yet ready as a work order until B1 is corrected, because that row is the only evidence offered for a required outcome and it cannot fail.

Two most consequential points, detailed below:

- The historical-path acceptance row cites a test that never invokes `init`, so it would pass even with a guard that wrongly gates the legacy path (finding B1, §2).
- `tomllib` is used but never imported, and the asserted Python 3.11+ floor is documented nowhere and unverified; the local interpreter 3.14.9 hides the defect (finding N1, §5).

Optional refinements are marked `S`; defects are marked `B` and `N`.

## 1 Coverage

Request outcome to plan location. All twelve outcomes are addressed; no gap in coverage.

| # | Requested outcome | Plan anchor | Status |
|---|---|---|---|
| O1 | A written plan for this Maker change | `plan:1-9`, `plan:11-24` | met |
| O2 | Extend the *existing fresh setup check* | `plan:9`, `plan:21` | met |
| O3 | Compare the *actual team* `config.toml` | `plan:21-23`, `plan:34-36` | met |
| O4 | Compare confirmed `CODEX_MODEL` | `plan:23`, `plan:39-40`, `plan:62-64` | met |
| O5 | Compare confirmed `CODEX_REASONING_DEFAULT` | `plan:23`, `plan:41`, `plan:63-64` | met |
| O6 | Missing setting prevents completion | `plan:7`, `plan:24`, `plan:62` | met |
| O7 | Mismatched setting prevents completion | `plan:7`, `plan:24`, `plan:63` | met |
| O8 | Deterministic (no heuristic, no defaulting) | `plan:9`, `plan:23`, `plan:56` | met |
| O9 | Read-only | `plan:9`, `plan:17`, `plan:24` | met |
| O10 | No model call | `plan:9`, `plan:69` | met |
| O11 | No worker-start check | `plan:17`, `plan:69` | met |
| O12 | Plan reviewed independently | `plan:71-73` | met |

O9 is not only a promise: the guard sits before `record = {...}` at `references/update_team.py:415` and before the only two persistence calls, `store_baseline` in the loop at `references/update_team.py:423-426` and `atomic(state / 'installation.json', ...)` at `references/update_team.py:427`. Nothing writes before that point.

O6/O7 map correctly to "completion": setup completion is gated on the baseline step at `references/setup.md:427` and `references/setup.md:433`, and `init` is the only producer of `installation.json` for a fresh team (`references/update_team.py:389-390`, `references/update_team.py:427`).

## 2 Citations

Claimed, actual, verdict. Verified in the tree at the pinned HEAD.

| Plan claim | Actual | Match |
|---|---|---|
| `references/update_team.py:369-380` reads private setup JSON | `setup_data` at 369; `return data` at 380 | match |
| `references/update_team.py:383-427` initializes, writes baselines and record | `def initialize` 383; `atomic(...)` 427; `return` 428 | match |
| "before line 415 constructs the record" (`plan:21`) | `record = {` at 415 | match |
| Guarded read at `references/update_team.py:166-179` | `read` 166-173, `required_read` 175-179 | match |
| Existing nonzero CLI error path at `references/update_team.py:963` (`plan:24`) | `parser.exit(1, ...)` at **964** | **mismatch, off by one** |
| Coder role home, `devteam/codex-home` binding (`plan:22`) | `references/setup.md:289`, `references/integrations.md:44` | match |
| Codex paths validated at render time (`plan:22`) | `references/render_text.py:80-82`; `references/render_text.py:65-66` | match |
| Native readback owns overrides (`plan:23`) | `references/integrations.md:84-86`, `references/verification.md:29` | match |
| `references/update.md:51-76` = the two existing-team paths (`plan:21`) | heading 51; paths start at 55 and 64; section body ends 76 | match |
| `init` writes baseline metadata only (`plan:55`) | `references/update.md:48` | match |
| Fresh-team step to extend (`plan:55`) | `references/update.md:42` | match |
| `references/setup.md:433` sentence to replace (`plan:55`) | verbatim at 433 | match |
| Completion wording at `references/setup.md:427` (`plan:55`) | "Team configured; setup outputs verified" clause at 427 | match |
| Completion wording at `references/verification.md:45` (`plan:55`) | same clause at 45 | match |
| Setup schema at `templates/setup-record.md:21-24` (`plan:55`) | `confirmed_values` list 21; Coder render paths 24 | match |
| Fixture at `references/test_update_team.py:43-69` (`plan:53`) | `setUp` starts at 17; 43 is the `values` dict; fixture body ends 69 | partial (see S2) |
| `references/test_update_team.py:225` changes the confirmed model (`plan:53`) | `setup['confirmed_values'].update(CODEX_MODEL='native-model-id', ...)` at 225 | match |
| `test_legacy_safepoint_reports_user_provenance_not_history` proves legacy init is not gated (`plan:67`) | exists at 706, but calls only `u.legacy_baseline(original)` at 708; never calls `init`/`initialize` | **mismatch, substantive — see B1** |
| `test_documented_exact_base_keeps_existing_local_changes` proves the documented path is not gated (`plan:67`) | exists at 1969; calls `u.initialize(..., base_commit=self.base, ...)` at 1972 | match |
| `test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat` covers file-update preservation (`plan:67`) | exists; writes `CODEX_HOME/config.toml` at `references/test_update_team.py:1592` | match, but see N4 |

B1. The historical-path evidence row at `plan:67` cannot prove its claim. It cites `test_legacy_safepoint_reports_user_provenance_not_history` (`references/test_update_team.py:706-712`), which calls only `u.legacy_baseline(original)` and never invokes `init` or `initialize`; it asserts the provenance constants of the safepoint lookup, not the result of a legacy initialization. A guard that wrongly gated `legacy=True` would therefore leave that assertion green, so the row would confirm the opposite of what it is cited for. The test that actually enters the legacy path is `test_legacy_souls_preserve_drift_and_do_not_adopt_skills` (`references/test_update_team.py:1000-1008`, `self.initialize(legacy=True)` at 1006), reached through `historical_installation(..., legacy=True)` at `references/test_update_team.py:337`. The same row also requires the fixture TOML to be absent, while `plan:53` has `setUp` write it for every test; no step removes it. Required: cite the test that runs `init --legacy-souls`, and state explicitly that the case deletes `CODEX_HOME/config.toml` before the call. Without that, the plan's own gate reproduces the Firefly failure mode: a check that exists, runs green, and catches nothing.

Also verified: neither target phrase is pinned by a test. The literal search `Initialization records the baseline only|writes baseline metadata only` over `SKILL.md README.md references templates` returns exactly `references/update.md:48` and `references/setup.md:433`; no `references/test_*.py` asserts either string. The plan's instruction at `plan:55` to re-run that grep is therefore satisfiable without collateral test edits, and I confirm no such edit is needed.

`references/setup.md` and `references/update.md` are both manifest-delivered files (`manifest.json:38`, `manifest.json:53`), so the plan edits delivered content, not scratch docs. That is correct for an owning-procedure change.

## 3 Feasibility

Entry point, traced: `main` -> `init` -> `initialize` (`references/update_team.py:952-953` -> `:383`). The `init` branch passes `args.repo`, `args.home`, `args.team_id`, optional `--roles`, `args.legacy_souls`, `args.base_commit`, `args.basis_evidence`. `initialize` then reads the record presence (389), validates the team ID (391), parses setup data (393), resolves roles and calls `check_roles` (394-395), checks profile bindings (397-400), renders `desired` (409-410) and compares every managed target byte-for-byte (411-414). A guard inserted between 414 and 415 runs after all of that and before any write. The plan's choice of position is correct.

Role and path binding: `check_roles` (`references/update_team.py:256-296`) requires `guarded(item['home'])`, `str(path) == item['home']`, `path.is_dir()`, and `st_uid == os.getuid()`. So `roles['coder']['home']` is already an absolute, canonical, symlink-free, owned directory. Deriving `Path(coder_home) / 'devteam/codex-home'` from it is therefore stable and matches `references/setup.md:289` and `references/integrations.md:44`. `check_roles` additionally guarantees `coder` is always present (line 257), so the `roles['coder']` index in `plan:21` cannot raise for either call form. `home` itself is pinned to the Planner home (line 295-296), so passing `roles['coder']['home']` rather than `home` is the necessary and correct choice.

File selection: the checked file is genuinely the one the Coder is bound to. `desired` renders `CODEX_HOME` into the Coder SOUL and the managed comparison already forces the SOUL bytes to match the confirmed value (`references/update_team.py:320-321`, `references/update_team.py:411-414`); `references/test_update_team.py:403` asserts the Coder SOUL contains `CODEX_HOME + '/config.toml'`. The guard reads that same path. `desired` also pins `CODEX_PROCESS_HOME` to the `team-codex` role home (`references/update_team.py:317-318`), so the config home and the process home cannot be silently swapped.

Persistence on failure: `store_baseline` calls `private_dir(state / 'baselines')` (`references/update_team.py:356`), which creates the directory. Because the guard raises before the loop at 423, a failure creates neither `baselines/` nor `installation.json`. The plan's "Preserve targets and prior setup progress" (`plan:24`) is therefore accurate: nothing is written, and `atomic` (`references/update_team.py:427`) is the sole record write.

Fixture impact: `desired` filters the per-role render input to the template's declared fields (`references/update_team.py:304`, `:321`) and `render_role` demands exactly that key set (`references/render_text.py:65-66`). `CODEX_MODEL` is not a render field in `ROLE_TECHNICAL_FIELDS` (`references/render_text.py:14-21`) and appears in no role template, so adding it to `confirmed_values` changes no rendered byte and no managed hash. `load_record` accepts any scalar value (`references/update_team.py:448-452`). The plan's fixture change is therefore inert for every managed target.

Callers: the fresh path is reached from `test_update_team.py:79` (helper), and directly at 241, 339, 385, 441, 450, 470, 568, 836. The non-fresh calls (339, 385, 470, 568, 836) pass `base_commit`; legacy calls (`test_update_team.py:337`, `:1006`) pass `legacy=True`. Both are excluded by `plan:21`'s `not legacy and base_commit is None`. Every remaining fresh call reads `setup.md` written by `setUp` (69) or a copy of it (437-441), so the fixture change covers them without per-test edits. The only test that mutates the confirmed model is 225, which the plan names.

Negative regression: the Firefly case at `plan:62` isolates the intended failure correctly. With the pre-change updater, `init` succeeds while the two top-level keys are absent; with the guard, it fails on `model` and persists nothing. Asserting the message names `model` distinguishes this failure from `Missing required file` (`references/update_team.py:176-177`) and from `Invalid Team-Codex TOML`, so the three failure classes stay separated as `plan:63` requires. Only the historical row is defective (B1).

Error surface: the mandated messages in `plan:33`, `:38`, `:45`, `:48` carry only the key name and the path. They do not carry the TOML body, the actual value, the expected value or the parser exception, matching `plan:24` and `plan:63`.

## 4 Conflicts

No unreconciled contradiction was found. Four surfaces were checked.

`references/setup.md:433` states "Initialization records the baseline only. It cannot install files, replace setup readbacks or certify upstream assets." The new precondition contradicts the first sentence. The plan resolves it at `plan:55` by replacing the sentence. Resolved, but the replacement deletes a standing prohibition (N2).

`references/update.md:48` states "`init` writes baseline metadata only." That is a write-scope statement and stays true: the guard adds a read, not a write. The plan keeps line 48 and adds the read precondition at the fresh-team step `references/update.md:42`. Coherent split, no conflict.

`references/integrations.md:84` requires "Preserve unrelated `CODEX_HOME/config.toml` entries" and `references/integrations.md:277` keeps the six agent TOMLs including their own `model` and `model_reasoning_effort` unchanged. A read-only top-level comparison touches neither, and the plan states the TOML stays outside inventory, baselines and rollback (`plan:17`). No conflict. Note that the guard reads only top-level keys, so `[agents.*]` tables cannot satisfy it, which `plan:64` tests.

`references/update.md:97` is the one lenient historical statement: for pre-`2.9.0` teams it transfers "the verified absolute stable entrypoint and process/config homes into ... `CODEX_HOME`" and matches only process HOME to the `team-codex` binding, without requiring `CODEX_HOME` under the Coder home. The plan is stricter (`plan:22`). This is not reachable: that migration is an existing-team path (`references/update.md:64-76`) and the plan excludes `legacy`/`base_commit` (`plan:21`). Recorded as a latent divergence, not an active conflict.

Setup order is consistent: the recipe binds and writes the Team-Codex configuration at `references/setup.md:289` and `references/integrations.md:84`, and the baseline step at `references/setup.md:433` follows delivery and readbacks, so the file exists when `init` runs. The plan's "The existing setup recipe still writes the values" (`plan:17`) is accurate; note the recipe states the keys in prose only and gives no literal write command, which is exactly the Firefly failure mode and the reason a closed gate is warranted.

## 5 Scope

N1. The change asserts "Python 3.11+ and stdlib `tomllib`" (`plan:9`) but the mandated code shape (`plan:28-49`) never imports `tomllib`, and no Python floor exists anywhere in the package: `references/update_team.py:1-15` imports no TOML library, `manifest.json` declares no interpreter constraint, and no `README.md` or `AGENTS.md` line states a minimum. The only floor evidence in the tree is incidental (`references/test_update_team.py:259` uses `Path.is_relative_to`, i.e. 3.9). Impact: an unimplemented import crashes at module load, and an unsupported interpreter would break every updater command (`plan`/`apply`/`rollback`/`discover`), not just `init`. The local interpreter is 3.14.9, so the whole test gate in `plan:56` passes while the floor stays unverified. Required: state the floor in the owning prerequisite text, and put the import in the code shape. Either is cheap; leaving both unstated is not.

N2. `plan:55` replaces the entire sentence at `references/setup.md:433`, which includes the prohibition "It cannot install files, replace setup readbacks or certify upstream assets." The proposed replacement keeps only "Keep the existing native configuration and asset readbacks." Deleting a negative scope rule is not required by the request, and it removes a guard rail an agent could otherwise cite when tempted to treat `init` as an installer. The plan's own standard at `plan:55` ("These are active preserved contracts") argues for retaining the clause. Required: replace the first sentence only, or carry the prohibition into the new text.

N3. `references/setup.md` is an OPERATIONAL file (`references/update_team.py:47`) and is byte-compared against the recorded maker commit on every proposal (`references/update_team.py:699-703`); a difference is appended to `dependencies`. Editing `references/setup.md` therefore makes that file a dependency item on the next update plan of every existing team, which the operator must decide explicitly (`references/update.md:88`). `plan:17` says the change "does not change the meaning of ... updater plan/apply/rollback" — true of semantics, but the operator-visible dependency surface does change. State it once so Max approves the consequence knowingly.

N4. The test inventory at `plan:53` names only `test_setup_record_template_preserves_update_round_trip` (`references/test_update_team.py:225`) as the other site to align. A second site rewrites the checked file: `references/test_update_team.py:1592` replaces `CODEX_HOME/config.toml` with `model = "fixture-model"` and no `model_reasoning_effort`, at mode 0640. It is safe today only because `initialize` runs earlier, inside `cac_revisions()` at `references/test_update_team.py:1579`. The plan's instruction "Inspect every other `initialize` caller that changes these fields or writes the file" covers this in principle; naming it removes the chance that an implementer reorders the fixture and then blames the guard.

S1. `plan:24` cites `references/update_team.py:963` for the CLI error path; the call is at 964. Correct the number.

S2. `plan:53` cites the fixture as `references/test_update_team.py:43-69`. `setUp` begins at 17 and the role homes are bound at 31-40; 43-69 is the values-and-delivery body. Either cite 17-69 or call it the fixture body to avoid a mis-anchored edit.

S3. `setUp` never creates `devteam/codex-home`: no `desired` entry targets it, because the `team-codex` role home is `<coder home>/devteam/user-home` (`references/test_update_team.py:37-39`, `references/update_team.py:333`). The implementation must `mkdir(parents=True)` before writing the fixture TOML, and should give the file a mode the test can assert, since `plan:66` asserts "TOML bytes/mode are unchanged."

S4. `plan:56` targets 4.1.0 as MINOR, which matches `AGENTS.md:5` ("MINOR for compatible functionality"). Borderline: the gate rejects a fresh `init` that 4.0.9 accepted, which is a new refusal for new-team operators though not an interface break. MINOR is defensible; flag it for Max rather than argue it.

S5. `plan:22` rejects a symlinked `CODEX_HOME` because `guarded` refuses symlinks at every level (`references/update_team.py:152-160`). That is consistent with the package-wide policy and with `check_roles`, but it is a new refusal path the plan mentions only implicitly. One clause in the owning procedure would make it intentional.

## 6 Gaps

N5. The gate runs only at `init`. Once `installation.json` exists, `init` refuses (`references/update_team.py:389-390`) and `apply`/`plan` never re-read the TOML. A team that passes the gate and later loses the keys stays undetected by Maker machinery. The plan states "a successful earlier initialization is not reopened by this change" (`plan:24`), so this is a conscious boundary, but it means the change does not fix recurrence, only first recording.

N6. The Firefly coverage claim assumes the incident was recorded through the fresh path. `plan:15` says the settings were confirmed and the keys were absent, but the plan never states that Firefly's `init` was fresh rather than `--base-commit` (`references/update.md:55`). If it was the documented existing-team path, this guard would not have caught it. Under the agreed context ("extend the existing fresh setup check") this does not block, but the plan should record which path the incident used, or the fix's effectiveness claim rests on an unverified premise.

N7. Exact string equality (`plan:23`, `plan:47`) fails closed on a provider-qualified value, e.g. a saved `model` of `openai/<id>` against a confirmed `CODEX_MODEL` of `<id>`. The refusal is safe, but the operator-facing consequence is a setup stop with no documented corrective step beyond "correct the setting" (`plan:24`). One sentence in the owning procedure naming the expected literal form (`model = "<CODEX_MODEL>"`, `model_reasoning_effort = "<CODEX_REASONING_DEFAULT>"`) would make the gate actionable instead of puzzling. Deliberate no-normalization is right; undocumented expected form is not.

N8. `plan:22` rejects "missing, relative, personal, process-home" `CODEX_HOME` before reading the file, so a setup with a correct but differently located config home cannot complete even though today's renderer accepts any canonical absolute path (`references/render_text.py:80-82`). Justified by `references/setup.md:289` and `references/integrations.md:44`, but it is a stricter acceptance boundary than the request's two settings, and Max should approve it as such.

N9. Symlink-opacity: `guarded` refuses symlinked ancestors, so a legitimately symlinked team path fails with `Symlink rejected` rather than the guard's own message. Fail-closed and consistent, but the failure text will not match the "names the failed key" property tested in `plan:62-64`.

N10. `CODEX_REASONING_MAX` is deliberately unchecked (`plan:17`), and no acceptance row asserts that decision. A single subtest proving a wrong `CODEX_REASONING_MAX` alone still passes would freeze the intended boundary instead of leaving it implicit.

## 7 Evidence limits

The fixture evidence proves the local Python code path and its persistence behaviour, and nothing beyond it. Concretely, after a successful green run the following remain unproven and must not be claimed:

- Native Codex resolution of `model`/`model_reasoning_effort`, including project, admin and CLI overrides (`plan:23`, `references/integrations.md:86`), provider access, and inference. The plan says this at `plan:69`; the review confirms it.
- Production rollout or release activation; no live team is touched.
- Continued correctness after setup: no post-`init` drift check exists (N5).
- Coverage of a Firefly-shaped team recorded through `--base-commit` (`references/update.md:55`), which the guard does not reach (N6).
- Behaviour on any interpreter below the undocumented floor (N1). The local run of `plan:56` cannot distinguish 3.11 from 3.14.
- That a failing operator actually corrects only the authorized setting and retries (`plan:24`); the tests stop at the nonzero exit.
- That a legitimate symlinked or relocated `CODEX_HOME` is impossible in practice; the linked-path case proves fail-closed behaviour, not absence of such setups (N8, N9).
- That TOML formatting, comments or tables round-trip unchanged after a passing `init` — `plan:66` asserts bytes are untouched, which is evidence of read-only behaviour, not of Codex accepting the file.

---
Reviewed by Fujiko. Plan design approved in substance; B1 must be corrected in the plan text before implementation, N1 before delivery. Verdict: ready with qualifications.
