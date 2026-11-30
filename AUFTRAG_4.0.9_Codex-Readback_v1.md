# AUFTRAG — Maker Codex readback v1

Role: Fujiko, independent plan reviewer. Review the proposed contract, not an implemented change.

## Review inputs

- Plan: `/home/mariko/projects/generic-devteam/docs/PLAN_4.0.9_Codex-Readback_v1.md`, SHA-256 `abf44fb07e1763b131d871fa2a45b71ae64b67a4f3d063dafde7ae71dd513e4f`. Repeat path and hash verbatim in the report header.
- Source: `/home/mariko/projects/generic-devteam`, HEAD `09d3bf19df88b59861a095a9e8fe8a7b9cc034c7`. Read tracked Maker sources at this commit only; do not read other plans, reviews, live profiles, setup records, boards, credentials, or session history.
- The only allowed file write is the result file below. No source changes, tests, installation, deployment, board changes, commits, or further delegation.

## Original request (verbatim)

> gut plan bitte schreiben für diese maker anpassung. und den plan von fujiko reviewen lassen.

Agreed context: extend the existing fresh setup check. Compare the actual team `config.toml` with the confirmed `CODEX_MODEL` and `CODEX_REASONING_DEFAULT`. Missing or mismatched settings must prevent completion. Deterministic, read-only, no model call, no worker-start check.

## Review questions

1. Coverage: map each requested outcome to `plan:line`.
2. Citations: check the source anchors at pinned HEAD; give claimed → actual → match as needed.
3. Feasibility: trace the real new-team entry point, role/path binding, record writes, and affected test fixtures and callers. Check whether the negative regression isolates the intended failure.
4. Conflicts: check historical and normal updater paths, setup order, and conflicting or pinned text. Cite both sides of any conflict.
5. Scope: identify any new behavior that the request does not require.
6. Gaps: identify what could keep the plan from fixing the real failure, and what the planned evidence will not prove.
7. Verdict: ready / not ready / ready with qualifications. Name the two most consequential points if applicable. Distinguish optional refinements from defects.

## Output

Write exactly `/home/mariko/projects/generic-devteam/REVIEW_4.0.9_Codex-Readback_v1.md`, with sections 0 Verdict, 1 Coverage, 2 Citations, 3 Feasibility, 4 Conflicts, 5 Scope, 6 Gaps, 7 Evidence limits. Use `plan:line` and `file:line` on substantive claims. Start each finding on its own line with a unique `B<n>.` (blocking), `N<n>.` (nonblocking), or `S<n>.` (suggestion). State whether the draft is ready for Max’s decision. After saving, return only the path and verdict.
