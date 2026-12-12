# Handoff: `dev-environment` pin compatibility

## Assignment for the new session

Decide with Max how the Maker should adopt `dev-environment` 0.4.3 without silently losing team-engine isolation or safe launcher updates. This is planning input, not a decision to change the pin, modify upstream, or update installed teams. Retain the current pin until the replacement contract is agreed and verified.

## Verified baseline — 2026-12-11

| Source | Revision and state |
|---|---|
| Maker: `/home/mariko/projects/generic-devteam` | Branch `schlank`, commit `e1ce957ba09bc526acf0641045b9e55d72410481`, package `8.0.0` under `skill/`. The dependency remains unchanged. |
| Current `dev-environment` pin | `0.3.1`, `e3c436b845e092cd28070dff27ae1fa5dad9d1b3`; `skill/manifest.json:438–453` assigns the selected files to Planner, Coder and Reviewer. |
| Candidate: `/home/mariko/projects/demo_and_dev/dev-environment` | `0.4.3`, `72dfb4451456a27b8af9ad3d2e7ffbfbb068665e`; the exact commit matched GitHub’s `develop` HEAD. |

## The break is in the installer and the launcher

- **First install and update:** Maker `skill/references/integrations.md:169–201` calls `install.py --project "$PROJECT" --engine "$BINDING"`; existing installs also pass `--before "$APPROVED_BEFORE"`. The 0.3.1 parser accepts both (`scripts/install.py:338–342`). The 0.4.3 parser accepts only `--project` and `--rendered` (`scripts/install.py:297–305`). The existing commands cannot be retained with a pin-only change.
- **Removing the flags is not a fix.** The 0.4.3 installer drops `engine`, `package_test` and `test_services` from `dev.json` (`scripts/install.py:191–192`; `references/install.md:23–29`). Its launcher uses the caller’s Docker CLI configuration (`scripts/dev-runner.py:2,137–141,172–181,213–221`). Without an equivalent explicit binding at install **and** runtime, commands can reach a different daemon. No such run was attempted. Also decide the disposition of the old built-in package-test verbs: they exist in 0.3.1 and are absent from the 0.4.3 built-in list (`scripts/dev-runner.py`, lines 29–31 vs. line 20 at the respective pins).
- **An installer exit is not the whole Maker contract.** 0.4.3 still runs staged preflight and checks that `dev.json` did not change during staging (`scripts/install.py:272–294`). That does not consume Maker’s approved prior binding and digest snapshot. Maker requires approved before-state, retained backup, staged preflight, installed readback and recoverable pending state (`skill/references/update.md:170–175`). A green preflight against the caller’s daemon cannot prove the dedicated engine was used.

## Where to start the decision

1. Decide which requirements must survive: dedicated engine and explicit binding (`context`, `endpoint`, `daemon_id`, `rootless`, `builder`), drift protection for existing launchers, and the disposition of any old package-test configuration. Distinguish what must be kept from what Max explicitly retires. Do not assign new host rights or change the global Docker context as a shortcut.
2. Compare two locations for the compatibility work: an upstream supported binding/update interface, or a separately qualified Maker integration that preserves upstream bytes and enforces the binding for every installer and launcher call. Keeping 0.3.1 is the safe interim. Neither migration option is approved or tested.
3. Trace **fresh team setup**, **first project install by Planner** (`skill/templates/roles/planner.SOUL.md.template:45`), **existing-team companion update** (`skill/references/update.md:140–175`), and the installed launcher as invoked by the roles and Team-Codex. A fix in the operator’s shell does not establish those other execution contexts.
4. After the decision, update the exact pin, version carriers and companion instructions together: `skill/manifest.json`, `skill/SKILL.md`, `skill/README.md:137`, `skill/NOTICE.md:29`, `skill/references/upstream-sources.md:100`, and the integration/test references above. Review `dev/references/test_dev_environment.py`, `test_team_engine.py` (launcher snapshot) and `test_update_team.py:870` (changed asset pin requires a companion decision). Select the Maker SemVer class after deciding compatibility (`dev/AGENTS.md:5–7`).

**Verification to plan:** In disposable fixtures, exercise fresh install, existing update with preserved project customization, and refusal on wrong/missing binding or stale before-state without publishing. Show that both installer preflight and actual launcher commands stay on the intended engine. Check package-test handling if retained or migrated. Run the existing Maker suite; keep actual Docker qualification and live team rollout separately scoped. See `dev/references/development-verification.md:6–22,25–112` for the established checks; its launcher-switch example describes the old interface.

**Readback:** `git -C /home/mariko/projects/generic-devteam status --short --branch`; `git -C /home/mariko/projects/demo_and_dev/dev-environment show <exact-revision>:scripts/install.py`; `git ls-remote --symref https://github.com/ataian/dev-environment.git HEAD`. Evidence here is Git/source inspection and parsed CLI declarations. No installer, Docker workflow or live-team update was run. The separate local Maker entrypoint is fixed and is not part of this decision.
