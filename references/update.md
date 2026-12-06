# User-triggered team file updates

## Scope and boundaries

- **Trigger:** The user asks to check and apply Maker changes to existing teams. Do not repeat setup, run a new setup or pipeline test card, or recreate a team.
- **Inputs:** Use the single JSON block in each private `devteam/setup.md` as the sole raw-value source for `confirmed_values` and `confirmed_bindings`. Descriptive sections hold evidence references. Resolve missing or contradictory required bindings and actual target drift before affected writes. Correct stale prose from readbacks without repeating confirmed choices or successful creates. Do not rewrite private records just to adopt the simplified template.
- **Source:** Python 3.11 or later, local Git, and the Maker repository with history. Use package SemVer for the release and the exact Git commit for the source revision. Installation records and rollback evidence from schema 1 remain usable. Application requires a schema 2 proposal. Create a fresh proposal if the previous helper produced it. An exported skill tree without Git history cannot resolve old revisions for comparison or rollback.
- **Authority:** The file helper changes managed files only. It does not change models, plugins, integrations, configuration, or external services. Use approved companion steps for [Team engine and launcher](#team-engine-and-launcher), [Planner Kanban binding](#planner-kanban-tools), [upstream companion update](#required-upstream-companion-update), [CAC migration](#cac-migration), and [skill retirement](#required-skill-retirement). The settings reconciliation in Activity and application is a mandatory step of this procedure, not a separate approved step.
- **Limits:** No cron job, watcher, worker stop, or session restart.
- **Order:** Discover → record if needed → recover interrupted work → inspect companions and migration → propose and inspect retirement → approve scope and activity → satisfy prerequisites → apply files → retire the recorded demo password from the setup record when adopting 4.0.0 → ask the fresh demo setting → retire old targets → install and verify pinned trees → reconcile the approved team engine and any existing launcher → verify per team.

## Discover teams

- **Prerequisite:** Check your own wrapper or a local adaptation under [Maker wrapper](main-agent-wrapper.md).

1. **Resolve homes.** Check installed CLI help before invoking a native inventory command. Inspect native profiles and actual resolved homes.
2. **Save inventory.** Write a private JSON array of `{"id": "actual-id", "home": "/actual/profile/home"}` objects. Include all native profile homes, including custom and default homes.
3. **Discover and resolve.** Run:

   ```sh
   python3 -B references/update_team.py discover --homes /private/native-homes.json
   ```

   The helper checks `devteam/installation.json` and `devteam/setup.md` in supplied homes, without deriving paths from profile names. It reports invalid records per home so other teams can proceed. For an unmarked team with a separately known setup record, inspect that record and its native role bindings before claiming discovery. Keep no central registry.

## Record a new team

- **Prerequisites:** Completed setup delivery and configuration/file readbacks. Generate the bound recovery launcher through `references/bind_recovery.py` before `init`.

1. **Confirm role mappings.** Save actual role IDs and canonical homes under `confirmed_bindings.roles` in the setup JSON. Use keys `planner`, `coder`, `reviewer`, and `team-codex` with fields `id` and `home`. Keep IDs distinct from display names. For `team-codex`, bind the actual process HOME separately from `CODEX_HOME`. Owned Codex skills map to `<process HOME>/.agents/skills/`; Hermes skills map to `<role home>/skills/`.

   ```json
   {
     "planner": {"id": "planner-id", "home": "/actual/planner-home"},
     "coder": {"id": "coder-id", "home": "/actual/coder-home"},
     "reviewer": {"id": "reviewer-id", "home": "/actual/reviewer-home"},
     "team-codex": {"id": "team-codex-id", "home": "/actual/codex-process-home"}
   }
   ```

   This object is the value of `confirmed_bindings.roles`. If existing setup uses another binding layout, pass the same verified object through `--roles /private/roles.json`. Keep secrets out of updater arguments; `DEMO_PASSWORD` is stored only in private team state and never printed by the helper.
2. **Bind the revision.** Inspect `git status --porcelain` before selecting the source. Require a clean, reviewed Maker checkout. Use its committed `HEAD` and exact target readbacks of all personalized SOULs and complete manifest-owned skill trees. The fresh-team check reads `config.toml` under the confirmed Coder home at `devteam/codex-home`, with no symbolic links in the path. If the config-home binding is wrong, reconcile it using the fresh setup recipe before retrying. If either saved value is missing, invalid or different, set the top-level keys `model` and `model_reasoning_effort` to the exact confirmed `CODEX_MODEL` and `CODEX_REASONING_DEFAULT` strings, respectively. Repeat the affected native readbacks before retrying. Run:

   ```sh
   python3 -B references/update_team.py init --home /actual/planner-home --team-id actual-team-id
   ```

3. **Read the baseline.** `init` writes baseline metadata only. Check `installation.json` for package version, full commit, role IDs/homes, nonsecret setup values (including a historical `DEMO_PASSWORD` that only an old record retains), explicit mappings, transform names, baseline hashes, and installed hashes. Pristine personalized Maker output lives separately in `baselines/<sha256>`; local target edits never become the Maker baseline.
4. **Check modes.** Private directories use mode 0700. Private records, proposals, baselines, and backups use mode 0600. Content updates preserve existing local target modes. New regular targets use mode 0600. New skill helpers with Git mode `100755` use mode 0700, without group or other access. Application and rollback verify proposal-bound bytes and modes before advancing the record.

## Record an existing team

- **Prerequisite:** Read the existing setup evidence before choosing a baseline.

1. **Documented full-tree baseline.** If setup proves an exact source revision and covers all managed skill copies, use that commit and cite the evidence. A package version alone cannot prove an exact revision. If skill coverage is missing, withhold this path.

   ```sh
   python3 -B references/update_team.py init --home /actual/planner-home --team-id actual-team-id \
     --base-commit FULL_40_CHARACTER_COMMIT \
     --basis-evidence 'Setup record section and original copy/hash evidence for all managed files'
   ```

   This path records provenance as `documented-setup-baseline`. The helper records the evidence without authenticating the historical claim; review local managed-file text under the same paragraph rule as a verified installation.
2. **Unrecorded legacy team.** For a team without a version or installation record, use the explicit user-defined SOUL safepoint:

   - Package release: `1.0.0`.
   - Source revision: `21cae6551c03b6ab84d004f41fc81c921e3e9837` (28 October 2026).
   - Provenance: `user-defined-1.0.0-safepoint`.
   - Historical installation verification: `false`.

   ```sh
   python3 -B references/update_team.py legacy-baseline
   python3 -B references/update_team.py init --home /actual/planner-home --team-id actual-team-id --legacy-souls
   ```

   Use this safepoint even if the updater's introduction commit differs. The legacy path manages only the three SOULs; review their local edits under [Prepare and review one team](#prepare-and-review-one-team). It reports old skills as `baseline unknown; withheld` on every update. Keep them outside automatic updates until their own source evidence or a specific reconciliation is approved.

## Prepare and review one team

- **Prerequisites:** Confirm team bindings and an exact target. Check recorded pending work first. On an interrupted run, use [Failure and rollback](#failure-and-rollback) before preparing another update. A verified file result can remain in place while pending companions resume.

1. **Inspect the full scope.**
   - Inspect all assigned assets under [Required upstream companion update](#required-upstream-companion-update). Inspect [Planner Kanban tools](#planner-kanban-tools) and [Team engine and launcher](#team-engine-and-launcher) before approval. Compare even for a same-version or no-op file proposal.
   - For CAC targets, inspect [CAC migration](#cac-migration), including pending work. When [Workflow migration](#workflow-migration-200) applies, include its card inspection in scope. Settle old-contract work, parked cards, and local authority within the approved migration before changing workflow authority.
   - For Planner-only `prototype`, use [its delivery recipe](integrations.md#prototype) for collisions, complete-tree loading, dependent SOUL clauses, and local-rule reconciliation.
   - For `diagnosing-bugs`, inspect collisions through [the owned-skill recipe](integrations.md#diagnosing-bugs) before the normal proposal. Include its complete tree and dependent Team-Codex call clause in the same approval. Resolve missing bindings or local conflicts before application. The legacy SOUL-only path still withholds unknown-baseline skills. Reconcile required diagnosis delivery in scope before applying dependent policy. Withhold dependent outputs until delivery and native loading are verified, even if metadata advanced. Read back its complete saved tree, unambiguous Codex discovery, and the Team-Codex explicit call policy separately. Saved files and discovery do not establish actual diagnosis behavior.
   - On every update, including a file no-op or resume, compare each role's native `command_allowlist` with its verified list in the private setup JSON (`confirmed_bindings.command_allowlists`). Load the function definitions from the [setup grant recipe](setup.md#project-command-grants) and use `dev_grants preview` with the verified project state and profile bindings. Treat a baseline missing any required Docker entry as obsolete, including a verified 3.1.0 baseline. Use the rows below for legacy reconstruction and verified obsolete launcher entries. Never adopt the live list as its own baseline. Report the exact additions, removals and unrelated local grants before approval. Record each approved role's current, add-only and final arrays. Withhold affected reconciliation if a binding, current list or proposed change is unresolved. A role does not extend its own list.
   - Note the settings for every profile of this team from `manifest.json → settings`; they are reconciled in Activity and application and need no scope decision.
   - For a target that removes the owned `demo-handover`/`dev-environment` trees, inspect [environment skill adoption](#environment-skill-adoption-400), including the exact existing targets, same-name staging and the fresh password question, before approval.
2. **Resolve missing legacy bindings before planning.** The Maker/operator uses confirmed evidence, without repeating setup. Withhold the affected proposal if required evidence remains missing.

   | Trigger | Confirmed values and guards |
   |---|---|
   | Pre-`2.14.0` command grants or missing/obsolete role baseline | Use the [setup grant recipe](setup.md#project-command-grants) with the verified installations and guides. Use its shared dev operation and reconstruct only authorized exact demo entries. Keep verified project entries. Propose replacing redundant Docker entries with the four Docker entries in the setup recipe; do not narrow the wildcard grants to specific verbs. Do not reconstruct retired launcher forms such as `build *` or `retire *`. Use the next row for guarded launcher removal. If a path, demo verb or unrelated grant cannot be confirmed, keep it unresolved for the operator; do not write configuration or mark the migration complete. |
   | Obsolete Maker-owned launcher entries, including `4.0.0` pinned-environment adoption and pending resume | The launcher baseline can be obsolete even though it contains all four Docker entries. Verify Maker ownership against the recorded baseline and `git show BASELINE:references/setup.md`. Remove only obsolete Maker-owned dev entries being replaced by the shared operation for the verified installed launcher. During `4.0.0` adoption, keep the existing demo migration: derive exact role entries from the installed demo guide and [setup role table](setup.md#project-command-grants), add only authorized verbs, and remove only verified obsolete Maker-owned demo entries outside that set. Add no demo wildcard. Keep every unrelated, local and existing Docker entry; this row changes launcher entries only. If ownership, path or applicable demo verb is unconfirmed, keep the entry and the reconciliation `pending` for the operator. |
   | Pre-`1.1.4` role fields | Transfer the confirmed workspace and repository boundaries into `confirmed_values.PROJECT_DIR` and `confirmed_values.REPOSITORY_ROOTS` in the existing setup JSON. Keep planning and implementation assignments separate in its single-line text. Preserve multiple repositories and nested checkouts. Record confirmed absence if no repository exists. Never derive paths from project name or current working directory. Report unresolved bindings to the operator. Do not assign reconciliation to the Planner or Coder. |
   | Pre-`2.9.0` Codex paths | Transfer the verified absolute stable entrypoint and process/config homes into `CODEX_BINARY`, `CODEX_PROCESS_HOME`, and `CODEX_HOME` in `confirmed_values`. Use existing setup evidence and configuration readbacks. Keep the stable entrypoint even when it resolves to a version-specific release target. Match process HOME to `confirmed_bindings.roles.team-codex.home`. Resolve missing or conflicting paths before planning. |
   | Missing recovery binding | Resolve from confirmed setup and dispatcher evidence. Save `confirmed_bindings.triage_recovery` in the existing private setup JSON and keep `confirmed_bindings.roles` equal to the recorded roles. Do not assign this to the Planner or replace unknown local launcher edits with a generic copy. The helper adopts the missing binding into the proposal and installation record. With a recorded binding, it preserves it without reading `setup.md`. |
   | Pre-`4.0.0` recorded demonstration password | Do not ask for, import, suggest or reuse the old shared password. The 4.0.0 adoption's operator step removes `DEMO_PASSWORD` from the active private setup record's `confirmed_values` and `confirmed_bindings`; the helper independently drops it from the installation proposal and `installation.json` when the new role templates do not declare the field. Historical reports and backups are not active configuration. For a 4.0.0 target the helper's operator output carries neither the old value nor a `{{DEMO_PASSWORD}}` placeholder. Then ask once as at new team creation ([Setup §2](setup.md#project-demo-password-choice)) and write only the fresh decision to `<project>/demo/settings.json`; skip writes no `password` key. Preserve unrelated values and local project settings. |

   Role-value adoption fills only missing fields from the setup JSON. The updater reuses the recorded Planner ID when `PLANNER_PROFILE` is absent and rejects a conflicting ID. It preserves recorded values, saves adopted ones only after successful target verification, and uses them on later updates without reading `setup.md`. A retired `DEMO_PASSWORD` is never adopted into a newer team: the helper removes it from the installation proposal when the target templates no longer declare it, and the fresh project settings choice is recorded only in `<project>/demo/settings.json`.
3. **Generate the inspection proposal.**

   ```sh
   python3 -B references/update_team.py plan --home /actual/planner-home --target HEAD
   ```

   - **Comparison.** The helper saves a private proposal and prints a redacted view. Planning leaves target files unchanged. Compare the old pristine baseline, current target, and new personalized Maker text. For a managed file that differs from its pristine baseline or a local file at a newly managed path, inspect the target and its `local_delta`. `local_delta.version` records the installed Maker version. `added` gives each local-only paragraph's ID, text and zero-based insertion index. `changed` gives the local (`alt`) and new (`neu`) text. A missing managed target remains a conflict and blocks application.
   - **Foreign inventory.** Review `foreign` for directories outside the target manifest's assignments, based on owned and upstream targets for each role. It reports role, name, directory, regular file count and bytes under Hermes `skills/` and Team-Codex `.agents/skills/` without following links. The helper leaves those directories untouched. Use recorded ownership and separate retirement checks for any entry also listed as obsolete.
   - **Mappings:** New files in managed trees enter automatically. New owned skills use the same existing whole-tree mapping from `own_skills.targets`, including Team-Codex's process-HOME `.agents/skills/`. The helper does not manage upstream Graphify/CBM integrations, MCP configuration, hooks, or indices.
   - **Launcher:** The manifest's `recovery_launcher` uses `bound-recovery-v1` instead of `copy-v1`. The updater renders both baselines with recorded `confirmed_bindings.triage_recovery`, keeps it on template renewal, and compares local changes to the bound baseline.
   - **Renderer:** Accept the exact reviewed pre-1.1.4 renderer by source hash. It adds role fields without changing old substitutions. The helper still verifies each old personalized baseline against stored bytes. It also accepts the exact reviewed pre-2.9.0 renderer, with shell quoting limited to new Codex path fields, and the reviewed pre-2.14.0 renderer, which adds `DEMO_PASSWORD` as a literal field and leaves every older substitution byte-identical. Withhold other renderer changes pending transform compatibility review.
   - **Obsolete:** The helper lists removed source files and deassigned managed skill copies as `obsolete` with role, identity, resolved root, and local state. It deletes nothing. Inspect and scope [required skill retirement](#required-skill-retirement) before applying, then finish it afterward. Retain obsolete files that are not managed skill copies and preserve locally edited obsolete trees; removing either needs a separate decision. Review deviations at current managed targets under the paragraph rule below.
4. **Review semantics.**
   - Read the proposal and changed SOULs and skills alongside neighboring instructions and local rules. Decode `new_base` and `merged` as base64 for programmatic byte checks. Record a concrete semantic review finding. A clean text comparison cannot establish compatibility.
   - Review each deviation once. Compare local bytes with the old pristine baseline if available so that Maker removals or moved paragraphs do not masquerade as local additions. For a new-path collision, resolve ownership and replacement with the operator before application. Unknown legacy skills remain withheld.
   - Show changed paragraphs as possible losses with both texts. Identify formatting-only, redundant and contradictory edits and use Maker text for them. Ask the operator once about each eligible addition that contains project- or team-specific knowledge the Maker cannot supply. Record the approved IDs against their exact targets. The new Maker text supplies every other paragraph. Keep historic passwords out of decisions and reports.
   - For Reviewer proportional investigation, inspect direct/parallel selection, helper limits, exact code/plan binding, and conditional critical-invariant pass credit in the rendered SOUL. Preserve confirmed native model/reasoning and resource configuration. This method adds no skill tree, helper profile, runtime setting, or companion installation. Preserve native `sdlc-review` management and preload. After application, read back the full SOUL and subsequent-context loading under [Verification](verification.md). Saved files cannot establish live helper behavior.
   - On a missing managed target, unresolved ownership or semantic conflict, withhold application and preserve the proposal. Resolve the issue against exact source revisions within the approved mandate. If the inspected state changes, prepare and review a new proposal. Never edit the proposal to bypass a guard.
5. **Record scope decisions.**
   - Pass the reviewed proposal and approved paragraph IDs directly to `apply`. A second planning or review pass is unnecessary for those decisions.
   - If operational recipes or upstream component metadata changed, tell the user the effect and recommendation. Obtain their approve/defer decision for dependent files. Withhold the whole team proposal until recorded. Use `--dependency-decision` only to record that decision. Runtime configuration and integration changes need their applicable authorization, except the settings reconciliation: it is a mandatory step of this procedure, runs with the executing agent's permissions, and stays `pending` when the runtime refuses.
   - For Planner skill maintenance, report the separate configuration step in [Setup](setup.md#3-fresh-profiles-confirmed-models). The updater delivers the Planner template change. Obtain separate authorization to set and read back `skills.creation_nudge_interval=0` in the existing Planner profile.

## Planner Kanban tools

- **Trigger:** Check availability on every requested team update, including same-version and no-op file updates.
- **Interface:** Use native scope, commands and complete readbacks in [Planner Kanban tools](setup.md#planner-kanban-tools). The file helper does not enable tools or change native configuration. Installation metadata cannot certify the binding.

1. **Inspect and approve.** Include missing Planner tool selections in the complete update scope before approval. Obtain authorization before changing native configuration. `--dependency-decision` alone does not grant it.
2. **Back up and enable.** Back up the affected configuration and native tool selections in the existing private update area. Preserve unrelated enabled and disabled tools, global suppression entries, and MCP bindings under the setup recipe. Recheck for concurrent drift before enabling only the missing authorized selections through the native commands.
3. **Verify and record.** Read back all three platform selections and compare preservation against captured state. Save and read back completion evidence in the existing private setup/update record. Keep the binding `pending` if authorization, availability, or preservation remains unresolved, even after the Maker version advances. Report `files updated; team update incomplete` while it remains pending. Configuration readbacks cannot establish adoption by running sessions.

## Required upstream companion update

- **Trigger:** Compare every assigned upstream asset on every requested team update, even when the Maker version is unchanged.
- **Inventory:** Independently delivered skills (including the assigned pinned `disposable-demo` and `dev-environment` trees), all six VoltAgent TOMLs, complete plugins, and selected analysis assets. Include Superpowers, grill-me/grilling/domain-modeling/to-questionnaire, Hindsight adapter, Ponytail registration in the Team-Codex context, find-skills, and the selected CBM or Graphify integration. A Coder-side Ponytail plugin registration from an older Maker version is an obsolete target: retire it through the installed native plugin interface within the approved update scope. Assess Team-Codex CLI target/reuse separately from asset replacement.
- **Source:** Read `source_revision` or inherited `source_component`, `subpaths`, legal files, mappings, and hashes from the target Maker manifest. Use exact commits without a fresh latest-version search. For the Planner's domain tree include `GLOSSARY-FORMAT.md`, `ADR-FORMAT.md`, `agents/openai.yaml`, and all legal files. Include the complete original `to-questionnaire` tree, its `agents/openai.yaml`, and root MIT license. Use the Planner-only [complete-tree recipe](integrations.md#grill-me) for both.
- **Authority:** Pins are source targets, not operational permission. Keep Hermes core and its distribution skills native-managed and outside Maker updates. Keep the Hindsight service untouched. Role templates and `own_skills` use the file helper. Route existing-team Team-Codex instruction writes and legacy Caveman reconciliation through [CAC migration](#cac-migration), including approval and activity checks. Use the integration recipe there for delivery and readback.
- **Record:** Use pending/completed evidence in the team's existing private `devteam/setup.md` progress/update sections. Keep no separate registry or helper schema.

1. **Inspect:**
   - **Consumers:** Resolve every assigned consumer, native registration/discovery root, and actual source and target before any write. For the selected CBM or Graphify branch, inspect Planner, Reviewer and Team-Codex even when installation metadata is already current. Include previously retired Reviewer analysis assets and missing MCP/CLI, cache, CWD, hook or discovery bindings in the concrete companion scope. Preserve the confirmed alternative and nonselected assets; do not silently re-select.
   - **Assets:** Compare installed assets to exact required commits and complete file/byte inventories, including hidden files, companions, legal files, and local additions. Neither name, version nor earlier review establishes a match. Check native loading, duplicate/shadowed paths, ownership, modes, symlinks, and shared consumers.
   - **Runtime:** Read CBM/Graphify runtime and Team-Codex binary paths, versions, and shared use separately. Preserve compatible runtimes and avoid automatic version changes to enforce pins. Do not blindly upgrade or downgrade a reused matching/newer CLI. If a capability is unavailable, name the runtime/asset mismatch and required update/defer decision.
   - **Evidence:** Record missing historical provenance as unknown; never invent an installed revision or pristine baseline. Verified current bytes can serve as a pre-change backup. Before file application, record pre-update Maker version/commit and per-component required/observed sources, differences, proposed actions, and `pending`. Preserve earlier pending evidence if metadata advanced.
2. **Approve:**
   - Present full file and companion scope with concrete paths, source/target versions, local-edit decisions, and native binding changes. Obtain advance explicit approval once for the complete concrete plugin/runtime/CLI change set.
   - Include any full Superpowers, Ponytail, or Hindsight-adapter update even for apparently profile/team-local changes. Disclose dependency resolution, shared Hermes PM generations, and other affected consumers. Include proposed CBM/Graphify runtime and Team-Codex CLI changes with actual paths, versions and shared effects, plus required autoload, hooks, MCP, and old team-owned registration replacements.
   - Preserve local edits unless exact reconciliation is approved. One approval covers the approved batch. Record approval or deferral before mutations. `--dependency-decision` records the dependent-file decision only.
3. **Back up:**
   - Save complete affected installed trees and native bindings outside all discovery roots. Preserve bytes/hashes, inventories, ownership, modes, link metadata and original provenance evidence, and track runtime state separately. Compare complete backup inventories and bytes to inspected targets. Record verified backup paths and supported restoration route before replacement.
4. **Apply:**
   - Recheck targets and bindings for concurrent drift immediately before writes. Stop on any difference. Apply only approved changes via [Integrations](integrations.md) and the selected [analysis recipe](code-analysis.md).
   - Restore missing selected Reviewer assets and native bindings through the selected analysis recipe within the approved companion scope. Keep complete upstream bytes unchanged, including model/reasoning fields, plugin manifests, and skill instructions. Limit shared runtime/PM mutations to the concrete approved scope. Do not bootstrap or repair Hermes as a prerequisite.
   - Complete required assets and native loading before applying dependent role/skill file changes. If an asset, approval or compatible runtime is unavailable, withhold dependent outputs and keep the companion `pending`. After file application, read back personalized scope/use clauses through existing recipes.
5. **Verify:**
   - Compare every delivered source/target path and byte to the required commit, including complete file sets and legal files. Read back native registration, actual loaded source paths, required main/reference content, and affected configuration/hooks for each consumer. Verify unaffected roles/shared consumers against the pre-change inventory.
   - **Plugin resolution after a re-pin.** A plugin replaced or re-pinned here resolves in the serving process only after a re-discovery: run the [resolution readback](integrations.md#superpowers) for the Planner home and keep the companion `pending` when it exits non-zero. Its printed status names whether a hosting process still needs a restart, and an interactive role without a discovered backend stays pending. Stored files and an `enabled` plugin are not resolution.
   - Distinguish exact asset matches, compatible runtime reuse, unresolved provenance, and unverified running-context loading. Mark each companion `complete` only after required readbacks pass. Save and read back the evidence. Keep selected-analysis work pending until required Reviewer assets, configuration and native discovery readbacks pass.
   - Resume from the backup, prior pending evidence, and actual native state even after the Maker version advances. Report `files updated; team update incomplete` while required companion work is pending or deferred.
6. **Rollback:**
   - The file-helper rollback does not restore companion assets or native bindings. Obtain restoration scope and inspect current bytes/bindings for later edits before restoring from the verified backup. Restore only recorded affected trees, modes and native registrations/configuration. Preserve later work and shared assets. Restore runtime or PM generations only through supported routes with explicit shared-effect approval.
   - Read back restored files, native registration/loading and unaffected consumers separately from helper rollback. Record restoration and renewed `pending`. Deletion and service/session restarts require separate authorization.

### Team engine and launcher

1. **Inspect before file application.** Use the [engine proposal](integrations.md#team-engine-handoff) and [launcher inspection](integrations.md#project-launcher-handoff). Identify operator, dedicated create/reuse/conflict, installed launcher provenance, local launcher changes, prior binding or absence, proposed installer pin and all affected files and pointers. Check every update, including a file no-op and current Maker metadata. Stop affected writes on prior-bind, ownership or target drift. Preserve CLI defaults, grants, existing engines, contexts, containers, images, volumes and local customizations. No automatic data migration.
2. **Approve and record.** Include exact engine and project targets, restoration paths and preservation decisions in the same advance approval as the complete update. Before file application, record approved before-state and expected output, retained backup, progress and planned readbacks in the existing private update record. Use existing activity checks for each affected write. No second approval or engine-specific inactivity gate.
3. **Apply.** Verify pinned skill delivery, including the binding-aware installer for an existing launcher. Recheck approved before-state and activity, then apply the approved engine proposal. Save and read back `confirmed_bindings.team_engine`. For an existing installation, run the pinned installer with the approved prior binding and digests. Require staged preflight before publication. With no existing install, retain the verified engine for first project installation.
4. **Verify or resume.** Require live engine readback, the saved five-field binding and, where installed, launcher bytes, modes, installed preflight, preserved launcher customizations and the installed `dev.json` binding. A file no-op or a finished launcher publication still needs readback. On staging failure keep the prior launcher and record the precise pending step. Resume the same approved step after prerequisite recovery, even when Maker metadata already matches. Verify exact approved after-state if publication already succeeded. Stop on mixed state or unexplained drift and reconcile from the retained backup. Report `files updated; team update incomplete` while a required readback is pending.

### Environment skill adoption (4.0.0)

- **Trigger:** A 4.0.0 target whose manifest no longer maps the owned `demo-handover` and `dev-environment` trees but adds the pinned components. Inspect on every such update and whenever the private record shows environment adoption `pending`, including its [role grant reconciliation](#prepare-and-review-one-team).
- **Inventory:** Record the exact existing Coder `skills/demo-handover/SKILL.md` and Planner `skills/dev-environment/` files with bytes, modes and ownership, plus each role's actual discovery roots. The new targets are `disposable-demo` in Planner, Coder and Reviewer, and `dev-environment` in Planner, Coder and Reviewer.
- **Stage and back up:** Copy the pinned trees from the exact [disposable-demo](integrations.md#disposable-demo) and [dev-environment](integrations.md#dev-environment) recipes into a staging directory outside every native discovery root. Keep the old trees and their complete backups outside discovery. Do not merge a pinned tree over the old same-name tree, and do not leave `references/requested-demo.md` in the new tree or at the old path.
- **Inactivity across the switch:** The switch is not atomic. Under the team's recorded activity decision in [Activity and application](#activity-and-application), keep every affected Hermes role and Team-Codex context inactive from the first file write until file application, setup-record retirement, the fresh question, old-target retirement and pinned installation verify, or their rollback completes. Extend that same window through role grant readbacks. Do not release a card, claim, handoff or new session work to those contexts during that window; let existing work finish, and recheck activity and claims immediately before each mutating step or defer the adoption. Do not stop services or restart sessions to create inactivity, and do not record inactivity you cannot observe. An interruption keeps the window open; on resume, recheck activity before continuing and keep the roles inactive until verification or rollback completes.
- **Order:** Apply the approved file proposal first; it removes the obsolete active mappings and renders the new role instructions but deletes nothing. Then complete the setup-record retirement below. Ask the fresh demo setting once ([Setup §2](setup.md#project-demo-password-choice)); the old value never seeds it and `skip` writes no `password` key. Then retire the exact old `demo-handover` tree and the exact old Planner `dev-environment` tree under [required skill retirement](#required-skill-retirement), before installing the same-name pinned `dev-environment` tree. Never retire a same-name target after its replacement is installed.
- **Retire the recorded value (once per team):** Only after the helper reports the approved file proposal applied with its targets verified, and before the fresh question, edit the active private `devteam/setup.md` within the approved and authorized update scope. Back up the pre-edit record to the existing private update area and retain that copy and all earlier backups as inactive history; do not prune them. Parse the single JSON block, remove only the `DEMO_PASSWORD` key from `confirmed_values` and, if present, from `confirmed_bindings`, and leave every other key, value, type and order, all surrounding prose, and the file's mode and ownership unchanged. Rewrite only that JSON block in the existing bytes, replace the file atomically from a sibling temporary file with the record's existing mode and ownership, and read back the parsed block: `DEMO_PASSWORD` is absent and the other parsed values are unchanged. Never print, echo or otherwise output the removed value; the retained pre-edit backup is the intended historical copy. The file helper does not perform this step: its field drop changes only the installation proposal and `installation.json`. An absent key is a successful no-op, and an interrupted adoption re-runs only this check before the remaining steps. Setup §6's preserve-existing-keys rule ([Setup](setup.md#6-own-skills-roles-and-text-personalization)) covers ordinary setup and resume, not this version-scoped step: ordinary setup must preserve the current record and must not reintroduce a key this 4.0.0 adoption removed, and no other step retires `DEMO_PASSWORD` from the setup record.
- **Install and read back:** Copy the staged trees to their targets, compare bytes and executable modes with the pins, and read back native discovery and the required references in each role. Mark the adoption `complete` only after file application, retirement, installation, [role grant application](#activity-and-application) and these loading readbacks pass; a manifest row or a successful copy alone is not a loading check.
- **Resume:** Keep `pending` with the last completed step in the private record. On interruption, resume the missing step under the same inactivity window, including a pending role grant reconciliation, even when the recorded Maker version already matches; do not repeat an already verified retirement, setup-record retirement or installation.
- **Rollback:** Restore both the file-helper targets and the backed-up companion trees and bindings, keeping the affected roles inactive until the restoration and its readbacks verify. Do not overwrite a later project settings choice; preserve later local edits and report drift instead of overwriting them. Keep the retained pre-edit setup record as inactive history; do not reconstruct or print the removed value.

### VoltAgent original files

- **Prerequisites:** Use [the original-file recipe](integrations.md#codex-agents). Read the target Maker manifest's `codex-custom-agents.source_revision`, `subpaths`, and `legal_files` for the inventory. The file updater does not manage the six upstream TOMLs.

1. **Compare and approve.** Compare all six installed files with the required revision at every update. Include replacement of old Maker model/reasoning overrides with unchanged originals in explicit team-update approval. Resolve other local edits or conflicting customer rules before replacement. Preserve unresolved files. If required runtime capability is absent, defer the dependent proposal.
2. **Back up and replace.** Back up all six installed files and record their paths, bytes/hashes, modes, and source provenance before authorized replacement. Recheck drift before writing and preserve ownership and modes.
3. **Verify or resume.** Keep the companion update pending until all six files match the pinned originals and native discovery/access readbacks pass. Record revision, matching hashes, and completion in the existing private update record. Resume pending work on later updates.
4. **Restore if authorized.** Check drift, restore the verified backup, and read back restored files.

### Historical Caveman targets

- **Trigger:** Only an explicitly selected pre-CAC Maker target whose manifest assigns legacy Caveman skills. For CAC targets, use [CAC migration](#cac-migration).

1. **Inspect and approve.** Check each assigned consumer using the `caveman` anchor in the exact historical target's `references/integrations.md`. Include exact skill targets, source revision, autoload changes, backups, and readbacks in explicit team-update authorization. Use the companion guards above. Preserve local customizations and historical tickets.
2. **Deliver and verify.** Use that historical recipe outside the file helper. Defer dependent SOUL changes until required skills and loading bindings are verified. After application, read back each delivered scope clause and the Coder's per-task propagation. Record subsequent-context loading separately. Do not restart sessions or claim that running contexts adopted the change.

## CAC migration

- **Trigger:** A target that delivers CAC. Check every requested update, including same-version and no-op file proposals.
- **Authority:** Use the approved team-update scope for CAC delivery and legacy retirement. The file updater does not install Caveman skills, change `skills.auto_load`, write Codex home instructions, or retire external trees. Use the approved companion route for those actions.
- **Fresh activity evidence:** Use an established read-only projection of the confirmed board and dispatcher. Read actual runs and claims, including `current_run_id`, `claim_lock`, run profile and `ended_at`. If needed and permitted, check the installed `hermes_cli.kanban_db.list_tasks` and `list_runs` read path for side effects before using it in one read transaction on the bound SQLite DB opened with `mode=ro`. The CLI `kanban list` can recompute readiness.
- **Activity guard:** Check actual worker, dispatcher, and session activity for all affected roles and Team-Codex contexts, including work outside the board. Record board, runs, claims, contexts, and observation times. If a context still needs the affected contract, a new claim has unresolved ownership or loading, or material activity evidence is unresolved, defer affected writes and keep them pending. A missing projection, inaccessible state, or no visible PID cannot establish inactivity. Approval-time evidence expires before each mutation. Readbacks cannot lock the dispatcher or other writers.

1. **Inspect**
   - **Bindings:** Confirm Planner, Coder, Reviewer, `CODEX_HOME`, and separate `CODEX_PROCESS_HOME` bindings. Resolve discrepancies before writes. Read the private setup/update record.
   - **Legacy ownership:** For detected bindings or pending retirement, use the exact pre-update manifest for each legacy source revision and assigned path. Establish team ownership and a pristine baseline from recorded installation evidence and complete source comparisons. The absence from the target manifest proves neither.
   - **Legacy inventory:** Check `skills/caveman/` in all three Hermes homes, `skills/caveman-review/` in the Reviewer home, and `.agents/skills/caveman/` in Codex process HOME. Inventory autoload, instruction and prompt bindings, links, unmanaged contents, and shadow copies in other effective roots.
   - **Codex reach:** Use the [Team-Codex instruction recipe](integrations.md#team-codex-instructions) to inspect `$CODEX_HOME/AGENTS.md`, `AGENTS.override.md`, inherited sources, and ancestor and nested project instructions for each affected working directory. Check precedence and truncation. Record conflicts and missing evidence before approval.
2. **Approve and back up**
   - **Approval:** Include exact instruction, autoload entries, original/quarantine paths, and restoration scope in the existing team-update approval. Generic upstream approval alone does not authorize CAC writes. Use the Team-Codex recipe after this approval, including entry through the generic companion link. Review candidate SOULs and local rules, inspect native activity, and record the existing team activity decision. A `skip` leaves the affected team unchanged.
   - **Evidence and backup:** Record exact homes, base and target Maker versions and commits, approval, pre-existing configuration, complete inventories, hashes, ownership, modes, links, and actual source paths. Save and verify restorable backups outside all discovery roots. Record originally absent targets and backup paths.
   - **Quarantine:** Choose an unused path in a protected owner-only directory on the original tree's filesystem, outside every native discovery root including inherited and project roots. Check canonical paths and parents for links or shared access. Keep the backup separate.
   - **Write-ahead record:** For every companion action, persist and read back `pending`, step, exact before and approved after states, and restoration evidence in the existing private `devteam/setup.md` update record before the write. Replace the record atomically and flush the record and its parent directory. On resume preserve original base, historical tickets, and prior evidence.
3. **Stage CAC**
   - **Guard:** Journal the approved write and check inspected targets and bindings for drift. Recheck native activity and claims immediately before staging.
   - **Write:** Use `templates/team-codex-AGENTS.md` and the approved Team-Codex recipe at the confirmed team-specific `$CODEX_HOME/AGENTS.md`. Follow the approved reconciliation to preserve local text, including any CBM pointer.
   - **Verify:** Read back saved bytes and mode. Resolve effective loading through the bound CLI without a model call. If an override, project instruction, truncation, or unresolved edit prevents safe delivery or effective reach, report the specific blocker and withhold dependent file application. Preserve customer files and precedence. Keep the old bindings until CAC is staged and verified.
4. **Apply files, then retire legacy bindings**
   - **Files:** Use the reviewed file proposal and approved retirement scope. Verify the staged instruction and affected bindings, journal the exact proposal, then recheck native activity and claims immediately before dependent file application. After successful file application, record its run and read back all three personalized SOULs. Verify the Reviewer's findings rule, the Coder's CAC task and resume requirements, and absence of any requirement for legacy writing skills.
   - **Retirement guard:** Recheck backed-up trees and native bindings for concurrent drift. Stop affected changes on any difference. Validate the journaled intent against current paths and bindings, then recheck native activity and claims immediately before each retirement mutation, including every autoload write and rename.
   - **Autoload:** For Planner, Coder, and Reviewer, reconcile `skills.auto_load` through the native config interface. Read with `hermes -p "$PROFILE" config get skills.auto_load`. Remove only entries linked to approved obsolete team bindings. Preserve unrelated entries and their order. If changed, apply with `hermes -p "$PROFILE" config set skills.auto_load "$AUTO_LOAD_JSON"` and read back the whole list.
   - **Native grants and waits:** Confirm reconciliation completed under [Activity and application](#activity-and-application). Keep `approvals.single_query_mode`, `unattended_mode` and `cron_mode` at `deny`; a grant is not a bypass. Note the limit in the record: a compound command line or `$` expansion inside double quotes never matches a grant, and a leading variable assignment changes the command text away from the bare entry.
   - **Eligibility:** Retire only proven, pristine, authorized team-owned trees at inventoried paths. Compare the complete tree with the verified inventory and backup, including directory and file modes, ownership, links, hidden entries and legal files. Stop for symlinks, multiply linked files, mount points, or shared consumers. Report foreign, shared, edited, or unproven copies and remaining bindings without deleting, masking, or overwriting them. Keep unresolved retirement pending. An originally absent target needs no move after native discovery confirms absence.
   - **Rename intent:** Persist and read back the intent for each tree. Record original/quarantine paths, tree and both parent device/inode identities, verified inventory, expected destination absence, backup reference, and file run. Recheck identities, inventory, destination absence including dangling links, same filesystem, and applicable bindings before the fresh activity check.
   - **Move and verify:** Rename the entire tree atomically into quarantine. Set `SOURCE` and `DESTINATION` to the journaled paths. On GNU `mv` with the required options, use:

     ```sh
     mv --no-copy --no-clobber --no-target-directory -- "$SOURCE" "$DESTINATION"
     ```

     Keep the step pending if a supported same-filesystem rename is unavailable or fails. There is no copy/delete fallback. Check both paths regardless of exit status. Verify the exact tree at quarantine and absence at the original path, flush both parent directories, and record the readback before continuing. Retain quarantine and backup for recovery.
5. **Verify and resume**
   - **Readbacks:** Check saved instructions, tree inventories, autoload lists, fresh native discovery and source resolution, and Coder task and resume prompts. Verify actual bound HOME and `CODEX_HOME`, Ponytail registration in the Team-Codex context, `PONYTAIL_DEFAULT_MODE=full`, and preservation of unrelated settings and local text against the pre-change record. Confirm that no Hermes role keeps an enabled Ponytail registration.
   - **Completion:** Save file run/revision, exact readbacks, and blockers. Mark `complete` only after CAC loading, legacy retirement and preservation checks pass. Read back the private record. Distinguish saved files and fresh readbacks from running-context loading. Do not restart workers or sessions to force adoption.
   - **Failure:** Report what changed, what still loads, and the next action. Keep unfinished work `pending`. If files applied, report `files updated; team update incomplete`. On resume use original pre-change evidence, backup, journal, and current native state even after installation metadata advances. Match each interrupted action to its recorded before state or approved result. Continue only unfinished approved work. Stop on drift.
   - **Interrupted retirement rename:** With the exact recorded tree and unchanged parent identities, original present and quarantine absent means the rename has yet to run. Original absent and quarantine present means it ran. In the latter case, flush pending rename metadata, record the verified result, and check fresh native discovery without renaming again. Both paths present, both paths absent, a partial or edited tree, changed parent, or unexpected link means drift. Preserve both paths as found and report the blocker. An unjournaled partial removal needs separate reconciliation.
   - **Interrupted file application:** Identify the exact helper run from the journaled proposal and team. Inspect its receipt, metadata, and target readbacks under [Failure and rollback](#failure-and-rollback). Recover a partial batch before retirement and keep the original run for rollback. Do not reapply a verified file result to resume the companion. Repeat the file proposal and companion checks. Report a complete no-op only if neither path needs changes and required readbacks pass.
6. **Roll back**
   - **Preflight both sides:** Require approved restoration scope and the existing activity decision. File-helper rollback restores managed files only. Check both managed and companion state for later edits against recorded before/after states before restoring either. Include original/quarantine trees, verified backups, autoload, instruction state, the helper run's installation record, targets/backups, and dependent consumers. On drift, withhold the affected restoration sequence and report the blocker.
   - **Before each write:** Restore only recorded, authorized changes. Journal each inverse companion change before writing. Recheck relevant state and native activity and claims immediately before each rollback mutation. Resume in the following order:
     1. Restore required legacy trees by inverse journaled rename to absent original paths with step 4's identity, inventory, filesystem, no-clobber and flush guards. In a resumed inverse rename, exact tree at quarantine with original absent is the before state. Exact tree at original with quarantine absent is the restored state. Verify and record a completed restore without replay. Read back restored trees and native discovery before advancing.
     2. Restore only affected autoload entries in their recorded positions, and verify the complete lists.
     3. Once legacy prerequisites are verified, run the file-helper rollback if dependent application started. Use the exact run and read back the SOULs. If a rollback was interrupted, check that run's rollback receipt and restored targets against recorded hashes and modes before advancing. If application never started, verify the original SOULs.
     4. Restore the prior Codex home instruction after reverting dependent SOULs, using the verified backup. Remove a newly added instruction only if its bytes and mode still match the record and removal is authorized. Preserve unrelated entries, local text, ownership, modes, and Ponytail. Stop on ambiguous state or drift. Leave the staged CAC instruction in place while any dependent SOUL still requires it.
   - **Verify and record:** Compare restored files, bindings, and preserved settings with native readbacks separately from the file-helper receipt. Record restoration and renewed `pending` in the same private record. Keep interrupted restoration open and report actual files and effective sources.

## Workflow migration (2.0.0)

- **Trigger:** Explicitly authorized update from a pre-update version below `2.0.0` to a target at or above `2.0.0`.
- **Resume:** Resume an unfinished migration even after installation metadata advances. Resolve unknown legacy provenance instead of assuming completion.
- **Record:** Use the existing private setup/update record. The file helper does not migrate cards or certify loaded instructions.

1. **Inspect before authority changes:**
   - **Readbacks:** Affected cards, actual phase/assignment, current runs and claims, latest `review_requested` provenance, blockers, decisions, and parent gates.
   - **Record:** Pre-update version, exact Maker commit, affected card IDs, and unfinished steps.
2. **Settle active old-contract work:**
   - Let active workers finish under their existing contract or obtain a separately scoped transition decision. Do not mix old and new loaded roles on one active handoff.
   - For an active legacy Planner review run, let that owner use the established native `kanban_request_changes` return to its original Coder. This is a migration-only completion, not the route for new questions. A wake session cannot take over that run or reopen an active card.
3. **Resolve parked legacy cards:**
   - Require no active run or competing claim. Resolve the actual blocker and use ordinary unblock or guarded triage recovery to restore its source phase first.
   - If clarification is complete and Coder continuation is required, use the guarded review-reopen procedure in [Review-provenance special case](../skills/brownfield-feature-planning/references/kanban-triage-recovery.md#review-provenance-special-case). Inspect installed public help and native source semantics first. Preserve pending independent review and unresolved `CHANGES_REQUESTED` findings. Do not reopen pending review indiscriminately.
4. **Reconcile local authority:**
   - Reconcile old Planner-review clarification routes and fixed discretionary retry approvals within the approved update mandate.
   - Preserve explicit customer financial/resource caps held outside managed files, operational permissions, native guards, and unrelated unmanaged files. Do not silently transfer or enlarge a separate customer-approved mandate. Obtain a customer decision only for genuinely conflicting explicit mandates.
5. **Review and apply files:**
   - Prepare the normal file proposal and review neighboring local rules. Recheck current runs and claims immediately before application; defer if the settled state changed.
   - Use the existing activity decision, semantic review, backups, and exact-target verification below. Complete [required skill retirement](#required-skill-retirement) independently of workflow migration.
6. **Read back the same cards:**
   - Verify card identity, decisions, implementation owner, review provenance, counters, parent gates, and actual phase. Keep the same card and its history.
   - Update contradictory active instructions and affected baseline bindings through supported operations within approved scope. For the next Coder handoff, bind the independent Reviewer explicitly; retain historical Planner provenance.
   - **New customer questions:** Reviewer → Coder → needs-input → Planner/Mattermost → Coder → Reviewer.
7. **Verify subsequent instruction loading:**
   - Verify effective loading in subsequent execution contexts separately from saved file bytes. Confirm the applicable plan and role baseline before the next handoff. Do not restart a gateway or session merely because files changed.
   - Report file application, card migration, and effective loading separately. Keep unresolved steps open regardless of package version or queued runs.

## Activity and application

- **Decision:** The helper requires explicit `proceed` or `skip` for application and rollback. It scans visible process environments for exact bound role homes. A match yields `active`; no match yields `unknown`. Inspect native board, worker, dispatcher, and session evidence. The helper cannot prove dispatcher or session inactivity from `/proc`. If active or still unknown, warn the user. Obtain and record their decision per team. Do not fabricate inactivity. An environment-adoption decision covers the whole non-atomic switch in [Environment skill adoption](#environment-skill-adoption-400), not only the helper run; keep affected roles inactive until that switch verifies or rolls back.
- **Approved scope:** Review the exact proposal and dependent-file decision. Before file application, complete the pre-apply record and approval steps in [required skill retirement](#required-skill-retirement). Before applying workflow authority changes, complete steps 1–4 of [Workflow migration](#workflow-migration-200). Complete approved asset/loading requirements in [Required upstream companion update](#required-upstream-companion-update) before dependent files. For a CAC target, complete steps 1–3 of [CAC migration](#cac-migration) and perform step 4's immediate native activity and claims check before dependent application.
- **Skip:** Use `--activity-decision skip` to leave the team unchanged. Record it as skipped and open. Do not reconcile settings or write a run report. Do not schedule a later retry. Continue other independent teams if one skips or fails.

1. **Apply the reviewed proposal.** With the guards satisfied and decision `proceed`, run:

   ```sh
   python3 -B references/update_team.py apply --home /actual/planner-home \
     --proposal /actual/planner-home/devteam/proposals/PROPOSAL.json \
     --activity-decision proceed \
     --semantic-review 'Reviewed changed files and neighboring role rules; no unresolved semantic conflict'
   ```

   Add `--absorb '/absolute/target#1'` for each approved paragraph. Repeat the flag for additional IDs and omit it when none were approved. The helper checks each target and ID against the reviewed proposal, then prepares again in memory with those IDs without saving a second proposal. Before writing, it checks that the fresh proposal facts match the reviewed facts, excluding live activity and the per-entry `merged` and `absorbed` fields.

   If the proposal reports dependencies, add the concrete user decision:

   ```sh
   python3 -B references/update_team.py apply --home /actual/planner-home \
     --proposal /actual/planner-home/devteam/proposals/PROPOSAL.json \
     --activity-decision proceed \
     --semantic-review 'Reviewed changed files and neighboring role rules' \
     --dependency-decision 'User approved the file-only scope; required runtime capability already verified at the cited setup evidence'
   ```

2. **Check the file transaction.** The helper rebuilds the proposal from its exact Git revision and rechecks target hashes/modes, installation metadata, and visible activity. It rejects drift and backs up each existing target, including new-path collisions, and the old installation record before the first target write. It verifies exact target bytes and modes before advancing metadata. Replacement is atomic per file only. External writers can race between checks and replacement. Private team state is trusted operator input and cannot isolate hostile same-UID processes.
3. **Continue by result.** Inspect the run under [Failure and rollback](#failure-and-rollback). After success, reconcile grants before the CAC step 4 native grants check. Finish applicable CAC steps 4–5, required skill retirement, team engine and launcher companion, and workflow readbacks before claiming completion. Report each team's actual result.
   - **Role grants:** After approval and with the activity guards satisfied, run `dev_grants apply` from the [setup grant recipe](setup.md#project-command-grants) on every update, including file no-ops and resumed companions. During environment adoption, run it after the pinned installation step and before marking adoption complete. Recheck the bound project state and native arrays against the approved scope immediately before application. On resume, use recorded readbacks and the approved before and after arrays to identify completed steps. Stop on unexplained drift and return to preparation.
   - Apply only the separately approved legacy Docker and exact demo changes and guarded obsolete-entry removals from preparation. Before a migration write, require the native list to match the approved input for that step. If a change remains, write the approved merged array with native `config set command_allowlist`. Preserve unrelated entries and their order. Compare each whole native JSON readback with the approved final array, including unchanged profiles. Save matching arrays under the role keys in `confirmed_bindings.command_allowlists` only after verification. A failed read, write or comparison leaves reconciliation `pending`; the file-helper rollback does not restore grants.
4. **Reconcile the profile settings.** Only after `--activity-decision proceed`, use the reviewed proposal's `settings`. For each role resolve its bound profile ID. For every key:
   - Read `hermes -p "$PROFILE" config get "$KEY"`. Compare the scalar output and desired value as trimmed text; compare booleans case-insensitively (`true` / `false`).
   - If they differ, note the old value for the report, then run `hermes -p "$PROFILE" config set "$KEY" "$VALUE"` with the desired value. Leave matches unchanged.
   - Read back every key, including matches. Record the readbacks in the private setup record. For a missing profile, failed read, non-scalar value, refused write or mismatched readback, record the reason as `pending`; do not guess a value or claim completion. Report `files updated; team update incomplete` while pending.
5. **Write the run report.** Under the Planner's private `devteam/`, write `runs/<run-id>/report.md` and copy it to `reports/update-<YYYY-MMDD>-<maker-version>-<run-id>.md` (directories `0700`, both files `0600`). Mask any current or historic `DEMO_PASSWORD` value as `<DEMO_PASSWORD>` before writing either copy. Include five sections:
   1. Run: team, date, old → new Maker version and exact commits.
   2. Targets: each journal path with approved `absorbed` IDs, before/after hash result, and any reviewed paragraph losses. Include the foreign inventory and its disposition.
   3. Learnings: for each path with absorbed paragraphs, give its original pre-update Maker version and the diff from its old pristine baseline to the backed-up bytes, or record the absence of a baseline for a new-path collision. Use `installation.before.json` for the original version and baseline, including on resume.
   4. Settings: for each profile/key, actual → desired, whether set, and the reason for any `pending` result.
   5. Obsolete: list each `obsolete` path with its local state. Record empty lists explicitly.

## Required skill retirement

- **Trigger:** The reviewed proposal lists `obsolete` skill copies the target no longer produces, or the private record shows pending retirement. Run once per team update. Preserve local work unless the user explicitly approves its reconciliation.
- **Scope:** `update_team.py` deletes nothing. It reports every candidate in the reviewed proposal with its role, identity, resolved root, managed targets, and local state. A skill the team created itself is never a candidate, and neither is a file the Maker does not manage. A candidate is one retired skill tree, or one retired file inside a tree that stays assigned. Use separate [CAC migration](#cac-migration) ownership evidence for external Caveman copies.
- **Evidence:** Resolve each identity against the [manifest](../manifest.json) or its recorded source mapping when the target manifest omits it. A retired identity without a managed installation baseline stays unknown. Retain it, report it, and never remove it from a guess.
- **History:** The retirement introduced in `1.1.22` for `minimal-change-engineering` and `screenshot-to-code` in Reviewer homes is the first instance of this rule, not a separate mechanism; a pending one resumes as an ordinary candidate.
- **Preservation:** Keep the native `sdlc-review` skill and its automatic integration unchanged. Preserve CBM/Graphify skills and bindings; restore the selected Reviewer integration through the approved upstream companion update. Keep every other adaptation and every Planner, Coder and Team-Codex asset. Preserve shared runtimes, caches, indices, MCP entries, hooks, and unrelated integrations; do not copy retired methods into SOUL or other skills.
- **Inactivity:** For the 4.0.0 environment adoption's same-name switch, retirement runs inside the inactive window in [Environment skill adoption](#environment-skill-adoption-400). The recorded activity decision and its rechecks cover the retirement and pinned installation, not only the helper run. Keep affected roles inactive through verification or rollback, including across an interruption.

| State | Evidence | Approved handling |
|---|---|---|
| `pristine` | Every managed file matches its installation hash and the tree contains no unmanaged file | back up outside all native discovery roots, then remove |
| `locally-modified` | A managed file differs or part of the tree is missing | retain and report findings; removal needs a separate decision for that exact candidate |
| `extra-files` | The tree contains an unmanaged file | retain and report findings; removal needs a separate decision for that exact tree |
| `indeterminate` | Unsafe resolution: symlink, hard link, shared source, unreadable path, or outside recorded skill roots | retain and report the blocker |
| `absent` | All managed files are gone | successful no-op after native readback |

1. **Before file application:**
   - Read the private setup/update record and pending retirement evidence. Before invoking `apply`, capture the installed package version and exact Maker commit from the installation record and available setup evidence.
   - Save the pre-update version, target release/commit, and retirement status `pending` in existing private `devteam/setup.md` progress/update sections. Preserve original pre-update evidence on resume even if installation metadata advanced. Record missing provenance against the exact candidate. Read back this private record before file application. Keep no central registry or helper schema change.
2. **Read-only discovery:**
   - Read the proposal's obsolete entries and resolve each candidate's root, managed targets, state, and findings against confirmed role homes and native profile inventory. Keep this discovery strictly read-only. Do not remove trees or change exclusions or bindings during discovery.
   - Inspect all native discovery roots and resolved sources for ownership, aliases, symlinks, and shared/external sources. Record every unmanaged file in a candidate tree and every candidate the record does not manage. Do not follow links into shared assets.
   - If a shared or external source serves other roles, determine the supported role-specific exclusion or unbinding from the installed interface without applying it. If no supported isolation is available, stop this reconciliation with a concrete blocker.
   - Report each concrete retained instruction or autoload reference that would recreate or require a retired skill. Record the concrete role-specific obsolete bindings for scope approval. Leave unrelated bindings and general MCP/hooks outside scope.
3. **Approve the full update scope once:**
   - Include the exact `pristine` candidates, their resolved paths and backup destinations, retained candidates and findings, and inspected role-specific exclusions/unbindings. Include the complete-tree backups, native readbacks, and the concrete role-specific obsolete bindings from that inventory.
   - For missing provenance, add the approved exact reconciliation scope to the existing private record before file application. This authoring procedure grants no live deletion permission. Within that approved update, retiring every `pristine` candidate is mandatory, not an optional second choice. Retained `locally-modified`, `extra-files`, `indeterminate`, and unknown-baseline candidates are reported. Any additional reconciliation needs separate authority. If scope is withheld, record the incomplete step.
4. **After successful file application:**
   - Run the pending retirement after successful file application and before reporting a complete team update.
   - Save every candidate's complete local tree and affected role-specific bindings to a protected external backup outside all native discovery roots, including inherited and project roots. Preserve modes, link metadata, and full inventory without dereferencing links into shared assets. Compare the complete backup inventory and file bytes/hashes with the source before removal. Save backup location, source inventory, verification, and unaffected-role inventories in the existing private record.
   - Continue only if file application, the complete backup, and backup comparison succeeded.
   - Recheck the inspected source bytes and bindings immediately before any removal, exclusion, or binding change; stop on concurrent drift.
     Remove only the verified `pristine` candidates, without following links or deleting shared sources. Apply only the inspected, supported role-specific exclusions/unbindings for shared sources and obsolete references. Reconcile only the inventoried role-specific obsolete bindings within the approved update scope. Treat already absent skills as successful no-ops after native readback.
5. **Verify and persist the result:**
   - Verify absence of every removed candidate through native discovery and source resolution. Use established fresh discovery/readback. Stale session catalogs and missing files alone cannot establish absence. Verify preservation of unaffected roles and assets against the pre-removal inventory. Read back affected role-specific bindings and the preserved native `sdlc-review` source/integration.
   - Mark retirement `complete` only after these readbacks pass. Save exact paths, backup evidence, and file-update run/revision. Read back saved evidence. A `pristine` candidate still present or an `absent` candidate without native readback keeps retirement incomplete.
   - Keep failed or interrupted retirement `pending`, with the concrete blocker and next action. If retirement is withheld or fails, report `files updated; team update incomplete`. On resume read pending state, backup, journal, and actual discovery before continuing only unfinished work.

The file-updater rollback does not restore this prose poststep's removed trees or bindings.

- **Restoration gate:** Obtain authorization, check current targets for later edits, and review saved backup and binding scope.
- **Restore:** Restore complete trees, modes, and role-specific bindings from the external backup without overwriting later work or shared assets.
- **Verify:** Verify restored bytes and native discovery separately from guarded file-helper rollback. Record restoration and renewed `pending` in the existing private record. Do not restart workers or sessions or claim that running contexts unloaded these skills.

## Failure and rollback

- **Prerequisites:** Exact team, proposal, run, installation record, journal, and retained backup. Inspect and recover interrupted work before preparing another update. For started CAC companion writes, use step 6 of [CAC migration](#cac-migration) to coordinate the file rollback. Other approved companion or retirement restoration uses its own procedure.
- **Limits:** File operations and metadata replacements are atomic per file. Successful per-file `fsync` cannot guarantee whole-update power-loss durability. Preserve original journal and backup.

1. **Identify and read the run.** Inspect `<planner home>/devteam/runs/<run>/result.json` after application. Match team, home, proposal and run. Read `status`, review evidence, recorded hashes/modes, and retained-file lists. Compare the installation record, targets, and backups to the recorded states. If a process or power failure interrupts the run, inspect its `prepared` journal before continuing.
2. **Choose the recovery path.**
   - **Verified application:** If the journal reports `applied`, verify the recorded after metadata and every target. If the final receipt was interrupted at `prepared` but exact recorded after metadata and all target hashes/modes match, record that verified result with the interrupted receipt still identified. Keep the exact run for rollback. Resume only pending companion steps. Do not write a new successful helper receipt or reapply verified files.
   - **Failed or partial:** A failed target write leaves the installation revision at the previous verified state, but some files can already contain new bytes. Do not report the team as updated. If the record and targets each match a recorded before or after state and application failed or remains partial, use guarded rollback before new application or dependent retirement. Recheck dependencies and companion recovery after rollback.
   - **Unresolved:** If a run cannot be authenticated, a backup is corrupt, state matches neither recorded side, or evidence is otherwise ambiguous, stop affected writes and report the discrepancy. If no journal was reached, establish from verified evidence that no managed write began before resuming preparation.
3. **Run guarded file rollback.** Confirm authorized restoration, exact run and activity decision under [Activity and application](#activity-and-application). For CAC use this command only at the file-rollback step of coordinated restoration.

   ```sh
   python3 -B references/update_team.py rollback --home /actual/planner-home \
     --run /actual/planner-home/devteam/runs/RUN --activity-decision proceed
   ```

   The helper checks recorded before/after hashes and modes, rejects later work, restores backed-up bytes and modes, and reads restored targets back before restoring the old installation record. It retains newly added files as `retained_additions`. Restored metadata does not claim those additions. Obtain separate deletion approval if needed. Never prune backups or obsolete files automatically.
4. **Verify or resume rollback.** Check `rollback.json`, the restored installation record, hashes and modes, and any retained additions against the same run. If the receipt and readbacks verify rollback, record it without replay. If no receipt exists, rerun guarded rollback for the same run only if its backups, targets, metadata, scope and activity still pass preflight. Stop on drift or contradictory evidence. A receipt proves file restoration only. Verify native bindings and later instruction loading separately.

## Verify and hand off

- **Scope:** Package regression belongs to explicit Maker development/review. Do not repeat removed behavioral experiments or treat them as pending setup gates. Operational dependency decisions still apply when recipes or component metadata change, including changes that remove tests.

1. **Verify saved state.** Read back the exact installation record, result journal, and changed targets. Report package version and commit separately. Confirm each changed instruction from its exact installed passage. For a file with approved absorbed IDs, compare the installed bytes with the pristine Maker output plus the recorded paragraph insertions. Report unexplained differences as drift and keep them out of the claimed role state.
2. **Verify prerequisites and companions.** Read back [Planner Kanban tools](#planner-kanban-tools), including unchanged-version checks and preservation evidence, and all required upstream companion statuses and native evidence, including unchanged-version comparisons. For a CAC target, read back [CAC migration](#cac-migration) evidence for instruction loading and legacy retirement. For affected teams, read back required skill retirement and workflow migration progress, native evidence, and subsequent-context loading. Require private engine and, for an existing installation, installed launcher and engine binding readbacks under [Team engine and launcher](#team-engine-and-launcher). Missing evidence keeps the relevant step open.
3. **Report per team.** Include `applied`, `skipped`, or `failed`, unknown legacy skill baselines, retained files, remaining runtime checks and any open companion or migration work. Distinguish saved files, native readbacks, and running-context adoption. Do not claim that running sessions loaded the new context or restart them to obtain that claim.
