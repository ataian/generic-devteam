# Fujiko · final independent plan review, v6

`/home/mariko/projects/generic-devteam/docs/PLAN_8.0.0_Devenv-Pin_v6.md` SHA-256 `1c979a7e976ab70748d5d47b6de05339479518da37d543c955619d3fdf4b271a`
`/home/mariko/projects/generic-devteam/docs/REVIEW_8.0.0_Devenv-Pin_v4.md` SHA-256 `b3d2ff4161b0d4b785e0e422fe787e3e1718f2b56b5b0d04655f248f3cf2482f`
`/home/mariko/projects/generic-devteam/docs/AUFTRAG_8.0.0_Devenv-Pin_Planreview_v2.md` SHA-256 `65d5609ee198b961aabc5dea8afcdc45b4cddc1e9020b528a3e2df051e968881`

Subject: v6. The v4 report is comparison evidence; previous assignments and output routes are superseded. No board. Review the whole plan against the local Maker and upstream source revisions identified in the v4 report. Verify native Hermes semantics from the installed source; no private profile data. This is a plan review, not implementation or rollout. Do not edit plan, code, profiles, memory, or skills; no tests, services, commits or follow-up tasks.

Decisions since v4: Maker publishes the actual Docker context and binding export in project-root HERMES.md. Planner maintains its own entries and uses the binding at first project installation. Retain the five-field engine object and installed `engine.context`. Existing project launchers update through the approved companion. Replace required per-command grants with profile-scoped `approvals.mode` string `off` for the three team profiles; not the operator, host or Codex. Assess wiring, sequencing, and the remaining native floors; do not reopen these product decisions merely to prefer another policy. Verify that later implementation and its tests can be derived without imposing qualification tests on installed teams. Assess the Codex start/resume proof and any regressions introduced in v5/v6.

| ID | Prior finding |
|---|---|
| B1 | Launcher-Aufruf und Rollen-Voreinstellung: teilweise erledigt |
| B2 | Abnahmetest gegen Profil-Injektion: erledigt |
| N1 | Zwei Schreiber in der Projekt-`HERMES.md`: nicht erledigt |
| N2 | Launcher-Betreuung und Rollen-Grants: teilweise erledigt |
| N3 | Datenvertrag für den Kontextnamen im `dev.json`: nicht erledigt |
| S1 | `[shell_environment_policy.set]` ergänzen, nicht ersetzen: nicht erledigt |
| S2 | Soll-ID-Bestimmung: teilweise erledigt |
| S3 | „Startkontext der Rollen“: erledigt |
| N4 | Die Installer-Schnittstelle fehlt in der Defektliste und als Zielanforderung |
| N5 | Der Maker-eigene Engine-Helfer weist die neuen Voreinstellungen ab |
| N6 | „laut Startrezept“ trifft für den Codex-Fallback nicht zu |
| S4 | Den Testaufruf ausführbar hinstellen (kein Wiederaufschlag von B2) |

For every ID give erledigt / teilweise / nicht erledigt (including resolution by decision), source and plan lines. Only introduce new findings with concrete impact; new numbering B3/N7/S5 onward. Separate blockers for the plan decision from coding details, editorial suggestions and deliberately deferred execution evidence. Confirm resolved points. 

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_8.0.0_Devenv-Pin_v6.md`

First line APPROVED or CHANGES_REQUESTED followed by the subject SHA-256, short German verdict for Max, dispositions, actionable findings and evidence boundaries. Return verdict and path to this direct call.
