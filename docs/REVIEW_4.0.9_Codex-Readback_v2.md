# Review: Maker Codex readback v2

Candidate: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v2.md`
SHA-256: `52ed89abd7c90abd1427314467651d66a80179cfdafea26926f1331c0ac4512a`
Comparison: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v1.md`
SHA-256: `abf44fb07e1763b131d871fa2a45b71ae64b67a4f3d063dafde7ae71dd513e4f`
Prior review: `/home/mariko/projects/generic-devteam/REVIEW_4.0.9_Codex-Readback_v1.md`
SHA-256: `c58f2b04de53eb7cb553c08bdb6e6c26c73bba9582007851a4752f9ff43132a9`
Maker source: `/home/mariko/projects/generic-devteam` at `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`
Reviewer: Fujiko · static plan review · tracked source and the three documents only · no tests run, no implementation.

## 0 Verdict

**Verdict: not ready as written; ready after one correction (B2).**
All 16 prior findings are closed and no design change is required.
The prescribed fixture TOML breaks an unnamed existing test, so the Green gate as written cannot pass (B2, one-line fix in §3).
Three clarifications follow (S6–S8), none of them a redesign.
After B2 is folded into the plan, v2 is ready for Max's explicit approval; this review accepts no implementation.

## 1 Disposition of the v1 findings

| ID | Status | Plan anchor | Source check | Note |
|---|---|---|---|---|
| B1 | erledigt | `plan:67` | `references/test_update_team.py:1000–1008` (call at 1006), `:1969–1978` (call at 1972–1973), helper `:313–341` | The row now cites the test that runs the real legacy initialization (`initialize(legacy=True)` at 1006) and the documented path, and requires unlinking `CODEX_HOME/config.toml` before each call. The lookup-only safepoint test is explicitly excluded, so the assertion that could not fail is gone. A wrongly gated guard now fails on a missing file; the provenance and `historical_installation_verified is False` assertions make the result load-bearing. The legacy case calls `initialize`, not the `init --legacy-souls` CLI, but that is the same function the CLI branch calls (`references/update_team.py:952–954`) — adequate. |
| N1 | erledigt | `plan:9`, `plan:26`, `plan:56` | `references/update.md:7`; `references/update_team.py:7–19` | Premise corrected: a floor did exist — `references/update.md:7` states "Python 3.11 or later"; the v1 claim "nowhere in the package" was too broad. v2 cites that prerequisite, adds `import tomllib`, and adds a `python3.11` focused run with an explicit statement if the floor run is unavailable. Both actionable parts are closed. `python3.11` exists at `/home/mariko/.local/bin/python3.11`. |
| N2 | erledigt | `plan:55` | `references/setup.md:433` | Replaces only "Initialization records the baseline only." and retains "It cannot install files, replace setup readbacks or certify upstream assets." verbatim. The write-scope statement survives at `references/update.md:48`. |
| N3 | erledigt | `plan:17` | `references/update_team.py:47`, `:699–705`, `:776–777`; `references/update.md:126` | Discloses that editing `references/setup.md` becomes an operational dependency on proposals crossing the change and that the existing approve/defer review stays in force, with no TOML migration. Semantics and consequence are now both stated. The cited range `774–777` also spans the semantic-review gate at 774–775; 776–777 carries the dependency decision, so the citation is loose but correct. |
| N4 | erledigt | `plan:53` | `references/test_update_team.py:1545` (`cac_revisions`), `:1561`, `:1579`, `:1592` | Names the second writer of the checked file and pins its rewrite after baseline creation. No later `initialize` occurs in that test, so the 0640 rewrite with no effort key stays outside the gate. |
| N5 | erledigt | `plan:17`, `plan:24` | `references/update_team.py:389–390` | Intentional scope limit, now explicit: no post-`init` re-read, no worker-start check; `plan`/`apply` never read the TOML. Matches the agreed setup-only request. |
| N6 | erledigt | `plan:15` | `references/update.md:55`, `:64–76` | v2 withdraws the effectiveness claim for the historical path: "does not replay or establish the historical command line". Firefly's actual path stays unverified but is no longer asserted; that is the honest form of the finding. |
| N7 | erledigt | `plan:55`, `plan:24` | `references/update.md:42` insertion | Names the exact literal form (`model`/`model_reasoning_effort` from the confirmed strings) and the readback-and-retry step. Residual wording gap: "top-level" is missing from the remediation sentence (S7). |
| N8 | erledigt | `plan:22` | `references/render_text.py:80–82`; `references/setup.md:289`; `references/integrations.md:44` | States that `init` enforces the existing fresh-team recipe and that a relocated absolute home could have passed the old renderer. The narrowing is deliberate and Max approves it at `plan:73`. |
| N9 | erledigt | `plan:22`, `plan:65` | `references/update_team.py:152–163` | The symlink case must assert the guarded-read `Symlink rejected` file condition and no persistence, not a key mismatch. |
| N10 | erledigt | `plan:66` | `references/render_text.py:18`; `templates/roles/coder.SOUL.md.template:21` | The positive case requires `medium` default with `high` maximum and effort equal only to the default, so a check against `CODEX_REASONING_MAX` would fail it. Correct in intent; see S6 for the render consequence. |
| S1 | erledigt | `plan:24` | `references/update_team.py:963–964` | Corrected; `parser.exit(1, ...)` is at 964. |
| S2 | erledigt | `plan:53` | `references/test_update_team.py:17–69` | Correct full `setUp` range. |
| S3 | erledigt | `plan:53` | `references/test_update_team.py:65–69`; `references/update_team.py:333` | Directory creation and an explicit mode 0o600 for the asserted preservation check are now required. The fix has one unlisted side effect; see B2. |
| S4 | erledigt | `plan:56` | `AGENTS.md:6` | MINOR retained and the new refusal of incomplete fresh setups is named. The flag to Max stands; no argument needed. |
| S5 | erledigt | `plan:22`, `plan:55` | `references/update_team.py:152–158` | The no-symlink condition is now stated in the owning procedure as well as in the plan. |

## 2 Call-path and fixture trace

- Fresh path: `main` init branch `references/update_team.py:952–954` → `initialize` at 383. The guard slot between 414 and 415 is after `desired` and the byte comparison (409–414) and before `record` (415), `store_baseline` (423–426) and `atomic` (427). No earlier write exists.
- Every other fixture call site runs after `setUp` wrote `setup.md` (test:63) and rendered targets (65–69), so the TOML exists and carries the confirmed values. Excluded by the condition: legacy at 1006 and 337, documented at 339, 385, 470, 568, 836 and 1972.
- Legacy and documented rows are the real functions, not lookups: provenance at `references/update_team.py:420–421`, `historical_installation_verified` at 418.
- Fixture mutations precede their calls: values change at test:225 before `initialize` at 241; the TOML rewrite at 1592 follows 1561/1579.
- Fresh negatives reach the guard only when the mutated input is not a rendered coder field: rendered fields are `CODEX_HOME`, `CODEX_REASONING_DEFAULT`, `CODEX_REASONING_MAX` (`references/render_text.py:18–19`), not `CODEX_MODEL`. Any confirmed-value mutation of a rendered field needs a matching re-render, which the plan states only for `CODEX_HOME` (`plan:65`).
- Prerequisite and import: `references/update.md:7` is the owning floor text; `references/update_team.py:7–19` has no TOML import and no conflicting symbol, so `import tomllib` is additive.

## 3 New findings

**B2 — the new fixture TOML breaks an existing test, so the prescribed Green gate cannot pass.** `plan:53` creates `<coder home>/devteam/codex-home` in `setUp` for every test. `test_cac_file_rollback_leaves_simulated_companion_changes_for_operator` (`references/test_update_team.py:1634`) then calls `code_home.mkdir(parents=True)` at `references/test_update_team.py:1646` without `exist_ok`; `pathlib.Path.mkdir` raises `FileExistsError` when the leaf already exists, so the test fails before its first assertion. The plan names neither the test nor the fix, and both the RED run (`plan:53`) and the Green run (`plan:54`) would report a failure unrelated to the guard, which is exactly the signal the plan tells the implementer to read. Required: name `references/test_update_team.py:1634/1646` in §3 and pass `exist_ok=True` there, keeping `assertFalse(instruction.exists())` at 1642. No other fixture site depends on the directory being absent: `:1191–1192` creates the absent `agents/` leaf, `:1604` uses `exist_ok=True`, and `u.atomic` creates missing parents (`references/update_team.py:213–222`).

**S6 — the positive case cannot reach the guard as phrased, because the maximum reasoning level is rendered.** `CODEX_REASONING_MAX` is a coder render field (`references/render_text.py:18`, `templates/roles/coder.SOUL.md.template:21`), as are `CODEX_HOME` and `CODEX_REASONING_DEFAULT`. Raising the confirmed maximum to `high` (`plan:66`) after `setUp` rendered the Coder SOUL with `medium` makes `initialize` fail at `references/update_team.py:411–414` ("Initial target does not match …") before the guard runs, so the case would not prove that `CODEX_REASONING_MAX` is unchecked. `plan:65` states the re-render requirement only for `CODEX_HOME`. Required: set `CODEX_REASONING_MAX='high'` in the `setUp` values before the render loop (`references/test_update_team.py:43–46`, 65) — then every passing `init` freezes the boundary — or state the re-render step for each mutated render field, including the "wrong effort" subtest if it mutates the confirmed value rather than the TOML.

**S7 — the remediation sentence omits the key location the guard enforces.** `plan:23` and the `references/setup.md:433` replacement require top-level keys, but the `references/update.md:42` insertion says only "set `model` to the exact confirmed `CODEX_MODEL` string". An operator who wrote `[profiles.*] model = …` sees "model missing, invalid or different" (`references/update_team.py:48` shape) while a model is visibly present, and the remediation sentence does not address that case. Add "top-level" to that sentence. Touching the write recipe at `references/integrations.md:84` is the other option; leaving it unchanged keeps the diff smaller.

**S8 — the injected read error is unscoped and can fire before the guard.** `initialize` reads `installation.json` at `references/update_team.py:389` and `setup.md` (through `setup_data`, 373) before the guard. A blanket `patch.object(u, 'read', side_effect=OSError(...))` as suggested by `plan:63` therefore raises at 389, and the case proves nothing about the guard's file handling. Required: scope the patch to the config path, or assert the failing path.

## 4 Evidence limits

- Static review only: no test executed, no implementation, no live team, no board, profile or session records. B2 rests on the documented `pathlib.Path.mkdir` semantics and the call at `references/test_update_team.py:1646`, not on a run.
- Unproven until the Green run: exact error ordering, the no-persistence claims of `plan:62–64`, and that every fixture case reaches the check it names.
- Unchanged boundaries, not defects: no post-`init` drift detection (N5, `references/update_team.py:389–390`); Firefly's actual command line stays unverified (N6); no effective Codex resolution, provider access or inference (`plan:69`); a relocated or symlinked `CODEX_HOME` is refused by design (N8, N9).
- The floor run depends on `python3.11`; it is present here but not verified for the implementing environment, which `plan:56` allows to be reported as unavailable.
- That an operator corrects only the authorized setting and retries (`plan:24`, `plan:55`) is a procedure, not something the tests establish; they stop at the nonzero exit.
- This review does not accept an implementation and authorizes no work.

---
Reviewed by Fujiko. 16 of 16 v1 findings closed; B2 blocks the work order until folded into §3.
