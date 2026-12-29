# Fujiko · independent follow-up plan review

`/home/mariko/projects/generic-devteam/docs/PLAN_8.0.0_Devenv-Pin_v4.md` SHA-256 `9d3a92570b95afc6fb9c8560e82fe6e0beb85c8fd19a4e62e7e9bba2d499389a`
`/home/mariko/projects/generic-devteam/docs/REVIEW_8.0.0_Devenv-Pin_v3.md` SHA-256 `71b9c9e116117d8fda766db54b9bf1d2c4726380d34afa7a7eb6464f41da1f5e`
`/home/mariko/projects/generic-devteam/docs/AUFTRAG_8.0.0_Devenv-Pin_Planreview_v1.md` SHA-256 `0c4ceb2dcfa3c493c36c58f757d53814385554d6b4231c1c31177e91ade802a5`

Review v4 as a whole. The v3 report is comparison evidence; the earlier brief is superseded, including its board route and output path. Work directly in this chat call. Read-only sources: local Maker and upstream Git revisions identified in the earlier brief. No live teams, private profiles, installations, test executions, tickets or implementation.

Max confirmed: “ja, wenn dies nicht schon so ist, dann soll der update genau das erreichen.” First installation belongs to the Planner. When a project installation exists, retain the existing approved companion update for the delivered scripts, preserving project choices and local adaptations. Assess whether v4 accurately describes that workflow, including failures and update order. Assess whether the proposed Codex start and resume tests isolate the TOML configuration from inherited settings. Product qualification belongs to Maker development. Check the remaining plan and adjacent contracts for regressions, not only the two edited sections.

Prior findings (do not assume closure):

| ID | Prior finding |
|---|---|
| B1 | Launcher-Aufruf und Rollen-Voreinstellung schließen sich im gepinnten Stand aus |
| B2 | Der Abnahmetest kann die ausgelieferte Konfiguration nicht von der Profil-Injektion unterscheiden |
| N1 | Die Projekt-`HERMES.md` bekommt zwei Schreiber |
| N2 | Launcher-Betreuung und Rollen-Grants sind nicht als abzulösen benannt (Prüffrage 1) |
| N3 | Der Datenvertrag für den Kontextnamen im `dev.json` fehlt (Prüffrage 4) |
| S1 | `[shell_environment_policy.set]` ergänzen, nicht ersetzen |
| S2 | Soll-ID-Bestimmung präzisieren |
| S3 | „Startkontext der Rollen“ ohne Mechanismus |

For each prior ID return erledigt / teilweise / nicht erledigt with v4 and primary-source locations. New findings start at B3, N4, S4. Distinguish blockers from implementation detail; confirm resolved findings without manufacturing replacements.

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_8.0.0_Devenv-Pin_v4.md`

First line APPROVED or CHANGES_REQUESTED, then the v4 hash, concise German verdict for Max, dispositions, new findings with evidence, impact and smallest correction, and verification limits. Return verdict and path directly.
