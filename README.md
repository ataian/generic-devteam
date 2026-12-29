# Generic Devteam — Maker

Repository for the Maker skill that sets up a Planner, Coder and Reviewer team inside an existing
Hermes installation. The delivered skill lives in `skill/`; everything else exists to develop it.

## Layout

| Path | Contents | Delivered |
|---|---|---|
| `skill/` | The Maker package: `SKILL.md` (entry point), `README.md` (HOWTO), `references/`, `templates/`, `skills/`, `manifest.json` | yes |
| `dev/` | Workshop: test suite, verification recipe, authoring standard, repository rules | no |
| `docs/` | Plans, commissions, reviews and handoffs, versioned per change | no |

`skill/manifest.json` lists every delivered file with its upstream pin. `docs/` and `dev/` are not part
of the package and are never copied into an installation.

## Tests

```bash
python3 -B -m unittest discover -s dev/references -p 'test_*.py'
```

Exit 0 with `OK` is the gate. A skipped test is expected: one recovery test only runs under the
delegation restriction it checks.

## Before you change anything

Read `dev/HERMES.md` (repository rules), `dev/AGENTS.md` (versioning, CAC, test discipline) and
`dev/references/cac-authoring.md` (authoring standard for agent-facing text).

- Changes to delivered files under `skill/` take a SemVer bump in `skill/manifest.json` and
  `skill/SKILL.md`. Changes confined to `docs/` or `dev/` do not.
- Planning documents stay versioned in `docs/`; finished rounds move to `docs/archive/`.
- Commit locally; do not push.

## Setting up a team

`skill/SKILL.md` is the entry point for Hermes, `skill/README.md` the operator HOWTO. Both describe
the setup; this file describes the repository.
