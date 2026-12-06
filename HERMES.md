## Repository rules

- **Before edits.** Read `AGENTS.md`, `README.md` and [CAC authoring](references/cac-authoring.md). Apply CAC to new and revised text within the commissioned scope. Check fidelity before delivery.
- **Language.** Use plain technical English for development communication and artifacts. Preserve exact identifiers, quotations, errors and deliberately localized product text.
- **Planning.** Keep versioned planning files under `docs/` outside ignored `docs/superpowers/`. Keep them outside the delivered manifest. Planning-only changes require no bump. Use the SemVer rules in `AGENTS.md` for delivered Maker changesets.

## Current implementation

- **Board:** `generic-devteam` — implementer Anjin (Codex CLI), reviewer Fujiko, coordinator Mariko.
- **Plan:** `docs/PLAN_4.4.0_Maker-Schlank_v3.md`, SHA-256 `cfb74a9aa8ed99e24dcf0f6d459ab93c2619afae0c71dcc65ddf0f137614727b`. Earlier drafts (`v1`, `v2`) add no requirements. Max approved this version on 6 December 2026.
- **Scope:** the three parts of the plan on this checkout — suite reduction, the single-pass update, its new tests and the 5.0.0 version sources. Tickets, local commits and Fujiko review are authorized.
- **Outside the scope:** push, release, installation into Hermes profiles, changes to running teams (`brann`, `elizabeth`, `jack`, `mal`) and to their configuration.
- **Commits:** local only. A worker stages its assigned files and leaves `HERMES.md` out of the commit.
- **Result (2026-12-06):** `b1d7849`, `16f2c20`, `c013d99`, `c5c8647` — 5.0.0, suite 347 → 189 tests (183 after the cuts plus six new), 454.6 s → 389.5 s, one review round per card, all approved, no push.
