# Review: Maker deterministic Team-Codex setup readback v3

Candidate: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v3.md`
SHA-256: `138af86e4d0e72046c3122dda1d9a6d240973819176648aa1969a67022bc5300`
Comparison: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v2.md`
SHA-256: `52ed89abd7c90abd1427314467651d66a80179cfdafea26926f1331c0ac4512a`
Prior review: `/home/mariko/projects/generic-devteam/REVIEW_4.0.9_Codex-Readback_v2.md`
SHA-256: `b309d6d9a56c92a8cf4def06f420d9b699f3b40e99a23ad60ace2de524da91c5`
Maker source: `/home/mariko/projects/generic-devteam` at `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`
Reviewer: Fujiko · static plan review · tracked Maker source and the three documents only · no tests run, no implementation, no Git writes.

## 0 Verdict

**Verdict: APPROVED. v3 is ready for Max's implementation decision; no blocking finding remains.**
All four v2 findings are closed on the record: the fixture collision at `plan:53`, the re-rendered positive/retry case at `plan:66`, the top-level remediation at `plan:55`, and the config-only read error at `plan:63`.
The diff touches only those regions plus the version line and the disposition table, and it reopens none of the 16 v1 findings.
No new failure is introduced; O1 and O2 are optional clarifications for the implementer and do not gate approval.
This review accepts no implementation and authorizes no work.

## 1 Disposition of the four v2 findings

| ID | Status | Plan anchor | Source check | Verification |
|---|---|---|---|---|
| B2 | erledigt | `plan:53` | `references/test_update_team.py:1634–1647`, `:1646`, `:1642`, `:1645` | The row names the test, the range and the exact line, and replaces only `code_home.mkdir(parents=True)` with `exist_ok=True`. Both `assertFalse(instruction.exists())` calls (1642, 1645) are preserved, and the test's staging at 1647 is unchanged, so every original assertion at 1643–1644 and 1648–1659 stays reachable. The collision is real and sole: after the setUp directory exists, 1191–1192 creates the fresh `agents/` leaf, 1604 already passes `exist_ok=True`, and `atomic` creates missing parents itself (`references/update_team.py:213–219`). |
| S6 | erledigt | `plan:66`, supported by `plan:64`, `plan:65` | `references/render_text.py:18–19`; `templates/roles/coder.SOUL.md.template:21`; `references/update_team.py:409–414`; `references/test_update_team.py:43–46`, `:65` | The positive case now re-renders the Coder SOUL from the mutated setup before the first attempt and reuses that same setup and SOUL for the retry, so rendering is consistent before both attempts. The managed-file comparison at 409–414 therefore passes and the guard is reached. Saved-value mismatches change only the TOML, which is correct because `CODEX_MODEL` is not a render field (`references/render_text.py:16–20`) and `desired` filters values per role (`references/update_team.py:309–321`). N10 stays intact: default and TOML effort `medium`, confirmed maximum `high`. |
| S7 | erledigt | `plan:55` | `references/update.md:42`; `references/setup.md:433`; `plan:46–48` | The insertion point is exact: line 42 ends `…complete manifest-owned skill trees. Run:`, so the sentence lands before `Run:` in the new-team step. The remediation now reads "set the top-level keys `model` and `model_reasoning_effort`", which matches the failure the helper produces for a key that exists only inside a table (`plan:46–48` names the key and the path, never the body). |
| S8 | erledigt | `plan:63` | `references/update_team.py:166–179`, `:373`, `:389`, `:963–964` | The patch is scoped to `Path(path)` equal to the bound `config.toml`, with all other calls delegated to the original `u.read`. `required_read` calls the module-global `read` (175–179), so `patch.object(u, 'read', …)` intercepts exactly the guard's read, while the pre-guard reads of `installation.json` (389) and `setup.md` (373) keep working. `OSError` is already in the CLI handler's tuple (963), so the nonzero exit and the path-bearing message hold. |

Spot checks requested for this round:

- Rollback test: original assertions survive the one-line change — `references/test_update_team.py:1642`–`1645` (pre-staging absence and skip result) and `:1648`–`1659` (apply, later local edit, rollback, retained addition).
- Consistent rendering before both attempts: `plan:66` requires the re-render before the first `initialize` and explicit reuse for the retry; no second render is needed between the attempts because the setup does not change after the failure.
- Top-level remediation: `plan:55` states "top-level keys" in the `references/update.md:42` insertion, and `plan:55` keeps the `references/setup.md:433` replacement explicit about "saved top-level `model` and `model_reasoning_effort`".
- Config-only read error: `plan:63` scopes the injected `OSError` to the bound TOML and delegates every other read.

## 2 Carried-forward v1 findings

All 16 closed v1 findings remain closed: B1, N1–N10, S1–S5, as dispositioned in `REVIEW_4.0.9_Codex-Readback_v2.md:22–39`. The v3 diff (`plan:5`, `:53`, `:55`, `:63`, `:64`, `:66`, `:73`, `:95–98`) touches the regions of five of them, and each survives:

- N2 — `references/setup.md:433` still loses only "Initialization records the baseline only." and retains "It cannot install files, replace setup readbacks or certify upstream assets." (`plan:55`).
- N4 — the preservation fixture's TOML rewrite stays at `references/test_update_team.py:1592`, after `cac_revisions()` initializes the baseline at 1561 (called at 1579), and no later `initialize` follows it.
- N10 — the positive case keeps default `medium` with maximum `high`, and `model_reasoning_effort` equal only to the default.
- S3 — the setUp fixture keeps an explicit `0o600` for the asserted byte/mode preservation, and 1592–1606 still sets `0o640` for the preservation check.
- S5 — the no-symlink condition is stated in the owning procedure (`references/update.md:42` insertion) as well as in `plan:22` and `plan:65`.

No v1 finding is reopened by the v3 text.

## 3 v2→v3 comparison: fixture, branches, instructions

- Fixture creation is safe for adjacent uses. The new `<Coder home>/devteam/codex-home` lives at the path the fixture already records as `CODEX_HOME` (`references/test_update_team.py:54`), outside every asserted tree: the state-mode walk covers `self.state` only (310–311), the skill-tree walks cover `skills` and `.agents/skills` (1806), and 1646 was the only non-idempotent directory creation in that home.
- Every fresh `initialize` site now needs the fixture TOML, and the setUp write covers them, because they render from the same `values` dict (`references/test_update_team.py:43–69`, `:78–79`). Two sites change confirmed values before a fresh init: 225–241 (adds `CODEX_MODEL='native-model-id'`, covered by the `plan:53` rewrite) and 438–450 (`DEMO_PASSWORD` only, not a guard input). The historical helper strips `CODEX_HOME` before its calls (316–321), which is harmless because the guard is excluded on those paths.
- Fresh and historical branches are separated by the intended condition. `initialize` skips the guard when `legacy` or `base_commit` is set (`references/update_team.py:383–385`, CLI branch `:952–954`), and `plan:67` unlinks the fixture TOML before 1006 and before 1972–1973 so a wrongly gated guard would fail on a missing file rather than pass silently.
- Instructions are placed at their owning steps. The `references/update.md:42` insertion lands in the new-team step only; the two existing-team paths at `references/update.md:51–76` keep their provenance and are not gated by a TOML requirement. `references/setup.md:433` is the only replaced sentence, and `plan:55` keeps `references/update.md:48` as the write-scope statement, so the prescribed literal grep returns exactly that line after the edit.
- No newly introduced failure was found. The guard sits after the existing managed-file comparison (409–414) and before the first persistence call (`record` at 415, `store_baseline` at 426, `atomic` at 427), reads only, and leaves `plan`/`apply`/`rollback` untouched.

## 4 New findings

None blocking.

Optional, non-blocking implementation details:

- **O1** (`plan:66`) — the retry row does not name the failure that precedes the retry. "Restore the expected top-level keys in the bound file" plus "the first `initialize` attempt" and "for the retry" imply a wrong-value TOML state from the row above, and two attempts are explicit, so the case is decidable; naming the first cause (wrong `model_reasoning_effort`) would keep an implementer from writing a single-attempt variant.
- **O2** (`plan:55`) — the `references/update.md:42` insertion gives remediation for a saved-value mismatch only. The helper's second refusal, `CODEX_HOME` not equal to `<Coder home>/devteam/codex-home` (`plan:32–33`), has no remediation sentence, although the error names the expected home and `references/setup.md:289` defines the binding. One clause would close it; the message is already actionable, so this does not gate approval.

## 5 Evidence limits

- Static review only: no test executed, no implementation, no live team, no board, profile, credential or session data. All three hashes were recomputed at review time and matched the values in the header verbatim; the candidate was not modified during the review.
- B2 rests on `pathlib.Path.mkdir` raising `FileExistsError` for an existing leaf and on the call at `references/test_update_team.py:1646`, not on a run.
- Unproven until the Green run: exact error ordering, the no-persistence claims of `plan:62`–`plan:64`, and that every fixture case reaches the check it names.
- The historical command line behind the Firefly incident stays unverified by design (N6); the guard proves fresh setup only.
- No effective Codex resolution, provider access or inference is established (`plan:69`); a relocated or symlinked `CODEX_HOME` is refused by design (N8, N9).
- The floor run depends on `python3.11`; `plan:56` allows it to be reported as unavailable.
- That an operator corrects only the authorized setting and retries (`plan:24`, `plan:55`) is a procedure; the tests stop at the nonzero exit.

---
Reviewed by Fujiko. 4 of 4 v2 findings closed, 16 of 16 v1 findings carried forward, no blocking new finding; v3 is ready for Max's implementation decision.
