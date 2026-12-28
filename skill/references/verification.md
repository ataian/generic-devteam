# Setup-output verification

Prerequisites: authorized setup delivery and configuration. Reuse confirmed values and exact step evidence. Read only the selected analysis branch. Do not repeat successful steps.

## Evidence output

Follow the [tool output contract](../SKILL.md#tool-output). Compare full inventories, bytes, mappings and native-loaded content using documented native text normalization. Keep full comparisons privately. Omit full successful payloads from output.

- Skills: actual consumer context, resolved source, discovery/loading result and required reference coverage.
- SOULs: full-content comparison result and concrete differences.
- Baselines: file count, source revision and every missing/mismatched target.
- Configuration/access: required nonsecret values and effective management sources.
- Unverified items: report separately from successful checks.

## Required outputs

Verify complete accepted role/skill files, native bindings and effective instruction loading before intentional adapter activation, `/sethome` or task work. Use the [hot-admission path](setup.md#3-fresh-profiles-confirmed-models) if creation already admitted the Planner.

- Profiles: match native IDs, ownership, canonical homes and workspace/board bindings to confirmed data. Compare personalized SOUL bytes with rendered output. Verify full SOUL loading via the established native interface. File existence alone is insufficient.
- Skills/components: compare complete assigned trees, companions, legal files and bytes against recorded sources/revisions. Verify native discovery/loading through established interfaces. Reject multiple active paths for the same skill even with identical bytes and successful loading. Preserve own skill bytes except the bound recovery launcher.
- Upstream pins: resolve manifest `source_revision` or inherited `source_component` per independent component. Compare complete original file sets and bytes, including hidden manifests, plugin packages, companions, six VoltAgent TOMLs and legal files. Record required and observed revisions separately. A version label or successful install cannot establish the pin match.
- Planner domain modelling: verify complete original `domain-modeling` tree, companions and legal files via [its recipe](integrations.md#grill-me). After role delivery read back conditional load and planning-document authority. Reviewer consumes accepted definitions only.
- Planner questionnaire: compare complete original `to-questionnaire` tree, `agents/openai.yaml` and root MIT license against pin. Verify unambiguous native discovery and full loading [by recipe](integrations.md#grill-me). Do not generate or send a questionnaire.
- Planner prototypes: verify complete Planner-only owned tree, branch/legal bytes, native discovery/loading and direct clarification exception [by recipe](integrations.md#prototype). Verify delivery only. Do not generate a demo.
- Runtime boundary: record actual CBM/Graphify and Team-Codex binary paths, versions, shared consumers, compatibility/reuse decisions and approved changes separately from asset hashes. Preserve existing runtimes when asset pins differ unless a concrete change is approved. Pins grant no authority. Keep Hermes/distribution skills native-managed and Hindsight service untouched.
- Compact instructions: compare all three personalized SOULs and complete effective loading. Check compact exchanges, audience and review boundaries, and Coder propagation to tasks, resumes and fresh delegation.
- Team-Codex instructions: in the confirmed config home, process HOME and relevant cwd, verify saved bytes/mode and ordered effective sources via the [instruction recipe](integrations.md#team-codex-instructions). Check precedence, overrides, limits, complete template reach, unrelated text and any CBM pointer. Saved bytes or prompt inspection alone cannot establish effective loading or live behavior. Report blocked loading explicitly.
- Models: read native model/provider IDs, fixed Planner/Hermes-Coder reasoning, Reviewer/Team-Codex main-process default/max policy and effective overrides. Compare six VoltAgent TOMLs byte-for-byte with manifest revision, including original model/reasoning. Verify discovery without same-name shadowing and verify supported levels/access without model calls. No silent model/provider switch.
- Docker: verify [engine, published binding and defaults](integrations.md#team-docker-defaults). For an existing launcher require the installed bytes, modes and complete engine object before activation. Verify both Team-Codex start and resume bindings by configuration readback.
- Role approvals: read back effective [`approvals.mode` string `off`](setup.md#role-command-approvals) per actual role, with existing restrictions and lists preserved.
- Team-Codex: read actual binary, separate process HOME and CODEX_HOME, config/skill roots, protected access status and Ponytail binding. Verify own regular mode-0600 `.gitconfig`, source and effective author/committer identity in the bound environment via [Team-Codex](integrations.md#team-codex). Create no artifacts or commits.
- Reviewer investigation: read back the lens-count exception, dependency tracing, distinguishing evidence, direct/parallel selection, sole coverage/verdict ownership, exact helper binding and limits, and conditional HIGH critical-invariant pass credit under [Role bindings](native-workflow.md#2-personalize-role-souls). Preserve original native `sdlc-review` loading. Verify delivered policy and full loading. No helper-behavior or model experiments.
- Diagnosis: verify complete Team-Codex-only `diagnosing-bugs` tree, legal/reference bytes, unambiguous native discovery/loading and Team-Codex's own task/resume invocation and result validation via [its recipe](integrations.md#diagnosing-bugs). Distinguish saved bytes, discovery, explicit call policy and actual behavior. No setup bug experiment.
- Hindsight: read existing service availability, confirmed bank identity/ownership, effective provider, per-role profile JSON, tags/match semantics and override sources via [Hindsight](integrations.md#hindsight). No synthetic memories or consolidation tests.
- Analysis: read back exactly one complete integration for Planner, Reviewer and Team-Codex via [Code analysis](code-analysis.md). CBM: all native subagents and account cache literal in TOML `env` before hook approval. Graphify: both complete supporting reference bundles. Verify established connection/configuration status. No index/query/update experiments.
- Communication: read Planner-only bot/team/channel membership, exact human/channel/DM IDs, effective permissions and activation/adapter owner via [Mattermost](integrations.md#mattermost). After the instruction gate and adapter routing checks, perform disclosed genuine DM `/sethome`. Read back the exact DM Home without an extra Home thread. No reply or authorization-event matrices.
- Board: compare actual board ID/default workspace/DB and dispatcher/notifier ownership. Verify effective `kanban.auto_decompose=false` via the [known resolver](kanban-block-triage-escalation.md) using the active gateway PM interpreter. Reuse a correct central value. Preserve the later subscription recipe. No graph repairs, test cards or subscriptions for invented tasks.
- Protection: verify effective `security.protected_instruction_files=false` and management source per selected role. Accept a correct central value without adding an override. Report restrictions. Never bypass them.
- Planner skill maintenance: read back effective `skills.creation_nudge_interval=0` in the Planner profile.
- Planner Kanban tools: require `kanban` enabled in native `tools list` for `cli`, `mattermost` and `api_server` via [the recipe](setup.md#planner-kanban-tools). Check `agent.disabled_toolsets`, stripping warnings and context overrides. Compare unrelated enabled/disabled selections with pre-change inventory. This checks configuration only. Do not create tasks or make model calls to test adoption by running conversations.
- Recovery: compare both Python files with source and launcher bytes with `bind_recovery.render_launcher`. Verify mode 0700, script and Planner ID. For managed bindings run the installed launcher with `--check` from the Planner context. Match interpreter, module, board and DB to the running dispatcher. Stop on mismatch. The probe checks call compatibility, not transition semantics. Invoke no recovery transition.

## Baseline and completion

1. After all required outputs, including effective Team-Codex instructions, recovery binding and the [verified team engine](setup.md#team-docker-engine), pass, follow [Record a new team](update.md#record-a-new-team).
2. Read back and validate private single setup JSON, `installation.json`, full managed mappings, transforms and pristine personalized `baselines/<sha256>` bytes locally. Use the [tool output contract](../SKILL.md#tool-output). Record baseline provenance, actual role homes (process HOME for `team-codex`), package SemVer and exact Maker commit separately. Keep directories 0700 and files 0600. Keep proposals, backups and journals when the update requires them.
3. Use **Team configured; setup outputs verified** only after required outputs and baseline pass. Otherwise give the exact incomplete binding, preserved progress, next action and required authorization. For shared prerequisites, use only disclosed first-installation or separately approved [change scope](integrations.md).
4. On resume, reconcile saved data with relevant native objects, correct stale prose and continue the incomplete step. Do not repeat confirmed choices or successful creates.

Setup verifies configuration, availability and delivery. Exclude live behavior, project readiness, source/SDK research, behavioral experiments and general timeout/retry/rate-limit investigations from setup gates.

For a requested file update follow the [update contract](update.md): semantic review, activity/dependency decisions, local-edit preservation, legacy unknown baselines, journals and guarded rollback. Report `applied`, `skipped`, `failed` and retained files per team. Runtime reload needs separate evidence.

For every requested team update, read back the [mandatory upstream companion status](update.md#required-upstream-companion-update), including at the same Maker version. Deferred required assets or effective loading keep the team update incomplete. Report them separately from successful file application.
