## Repository rules

- **Before edits.** Read `dev/AGENTS.md`, `skill/README.md` and [CAC authoring](references/cac-authoring.md). Apply CAC to new and revised text within the commissioned scope. Check fidelity before delivery.
- **Language.** Use plain technical English for development communication and artifacts. Preserve exact identifiers, quotations, errors and deliberately localized product text.
- **Planning.** Keep versioned planning files under `docs/` outside ignored `docs/superpowers/`. Keep them outside the delivered manifest. Planning-only changes require no bump. Use the SemVer rules in `AGENTS.md` for delivered Maker changesets.

## Repository layout (8.0.0)

`docs/` documents, `dev/` workshop (tests, verification recipe, authoring standard, these rules), `skill/` the
delivered Maker. Tests: `python3 -B -m unittest discover -s dev/references -p 'test_*.py'`.

## Current implementation

- **Board:** `generic-devteam` — implementer Anjin (Codex CLI), reviewer Fujiko, coordinator Mariko.
- **Plan:** `docs/PLAN_6.0.0_Maker-Schnitte-Rest_v5.md`, SHA-256 `f74c3b0ce18149afa70436988a0d5a207316c74a1f2fe17aba857c30d7a786a1`. Earlier drafts `v1`–`v4` add no requirements. Max approved this version on 6 December 2026; Fujiko approved it in review round 4 (`REVIEW_6.0.0_Maker-Schnitte-Rest_v4.md`).
- **Decision S2:** Way A — the test modules stay in the repository and leave `manifest.files`, so new installations no longer carry them. Max, 6 December 2026.
- **Order:** S1 → 6.1.0, S3 → 6.2.0, S2 → 7.0.0. The plan's §6 lists S2 second; a MAJOR cut cannot be followed by a MINOR cut, and the three cuts touch disjoint files, so the sequence is reversed and the content unchanged.
- **Scope:** the three cuts of the plan on this checkout — tickets, local commits and one Fujiko review per cut.
- **Outside the scope:** push, release, installation into Hermes profiles, changes to running teams (`brann`, `elizabeth`, `jack`, `mal`) and their configuration, and cleanup of test files in existing installations.
- **Commits:** local only, one bump per cut in `SKILL.md` and `manifest.json`. A worker stages its assigned files and leaves `HERMES.md` out of the commit.
- **Result (2026-12-06, 7.0.0):** `201ad03`, `8085255`, `5c2334e` — S1 6.1.0, S3 6.2.0, S2 7.0.0. Delivery 76 → 62 manifest entries: thirteen test modules and root `AGENTS.md` leave the package; the export assertion in `test_render_reasoning.py` goes with them. `test_update_team.py` reduced to the four-state table. One Fujiko review per card, all approved in round 1, no push. Earlier changesets: `.hermes/plans/HERMES_2026-12-06_implementation-log.md`.
- **Next (2026-12-06):** `docs/PLAN_8.0.0_Repo-Struktur_v1.md`, SHA-256 `ec34a906a030f26142b3d0b20d046a0e109fa1a4746b4e08cc344fa155c3e9d3` — repo layout `docs/`, `dev/`, `skill/`, first Fujiko review started. Not approved, not implemented.
