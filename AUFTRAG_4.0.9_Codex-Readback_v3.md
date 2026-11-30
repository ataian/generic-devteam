# AUFTRAG — Maker Codex readback v3 · final plan review

Role: Fujiko, independent reviewer. Review the plan contract only.

- Candidate: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v3.md`, SHA-256 `138af86e4d0e72046c3122dda1d9a6d240973819176648aa1969a67022bc5300`. Repeat path and hash verbatim in the report header.
- Comparison: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v2.md`, SHA-256 `52ed89abd7c90abd1427314467651d66a80179cfdafea26926f1331c0ac4512a`.
- Prior review: `/home/mariko/projects/generic-devteam/REVIEW_4.0.9_Codex-Readback_v2.md`, SHA-256 `b309d6d9a56c92a8cf4def06f420d9b699f3b40e99a23ad60ace2de524da91c5`.
- Source: `/home/mariko/projects/generic-devteam`, pinned commit `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`. Read only tracked Maker source at that commit and the three linked documents. No other plans, profiles, boards, credentials, live setup data, or session history.
- Only allowed write: `/home/mariko/projects/generic-devteam/REVIEW_4.0.9_Codex-Readback_v3.md`. No tests, implementation, deployment, Git writes, or delegation.

## Owner request (verbatim)

> plan anpassen und finales review durch Fujiko bitte

Scope unchanged: a read-only, deterministic comparison of the two confirmed settings with the saved team TOML at fresh setup completion. No model call, worker-start hook, existing-team migration, or implementation now.

## Prior findings

| ID | Source | Finding title |
|---|---|---|
| B2 | v2-review:52 | the new fixture TOML breaks an existing test, so the prescribed Green gate cannot pass. |
| S6 | v2-review:54 | the positive case cannot reach the guard as phrased, because the maximum reasoning level is rendered. |
| S7 | v2-review:56 | the remediation sentence omits the key location the guard enforces. |
| S8 | v2-review:58 | the injected read error is unscoped and can fire before the guard. |

## Review

1. Verify each disposition independently, including the rollback test reaching its original assertions, consistent rendering before both initialization attempts, top-level remediation, and the config-only read error. Give exactly one row per prior ID: `erledigt` / `teilweise` / `nicht erledigt`, with plan and source lines. Carry forward the 16 closed v1 findings unless the v3 diff reopens one. Confirm closed items; do not invent findings to fill space.
2. Compare v2 and v3. Check adjacent fixture uses, setup and update instructions, fresh and historical branches, and any newly introduced failure. Distinguish blockers from optional implementation details. Do not require actual test results in a plan review.
3. Write one report to the output path: section 0 verdict first (at most five sentences), then findings table, new findings, and evidence limits. State whether v3 is ready for Max’s implementation decision. Cite `plan:line` and `file:line`. Give new findings unique IDs; do not reuse prior IDs. Return only path and verdict after saving.
