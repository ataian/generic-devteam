# Generic Devteam — Maker für Linux und Windows mit WSL2

**Optionaler Windows-Weg:** [Windows und WSL2](references/install-in-windows.md) vor Setup oder Update lesen. Hermes bleibt nativ, Entwicklungswerkzeuge laufen in WSL2. Der Helfer ermittelt die Linux-Architektur und erzeugt Vorschauen. Der POSIX-Dateiupdater unterstützt gemischte Profil- und Werkzeugpfade nicht.

Dieses Paket führt durch die Einrichtung eines eigenen Planner-, Coder- und
Reviewerprofils in einem vorhandenen Hermes. Produktive Umsetzung läuft über
Team-Codex, Koordination über natives Kanban, gemeinsames Wissen über eine neue
Hindsight-Bank und Kommunikation über den eigenen Mattermost-Bot des Planners.
Es enthält Rollen-SOUL-Vorlagen und fertige eigene Skillpakete, keine kopierten Fremdinstallationen.

Dieses Verzeichnis ist der vollständige Skillbaum: [SKILL.md](SKILL.md) ist der
Einstieg für Hermes, diese README das HOWTO. `references/`, `templates/` und
`skills/` gehören dazu. Im Maker-Repository liegt er unter `skill/`; `docs/` und
`dev/` sind Dokumente und Werkstatt und nicht Teil des Pakets.

**Delivery boundary:** This is a `setup-recipe` package. Normal setup checks available prerequisites,
performs authorized profile-local installation/configuration, reads back its outputs, and saves the versioned installation baseline.
Completion is **Team configured; setup outputs verified**. Configuration/file readbacks do not guarantee live team behavior.
Hermes/distribution skills and existing services remain operator prerequisites; Maker does not pin, install, upgrade or repair Hermes or the Hindsight service.
The manifest locks independently delivered upstream assets to exact commits; setup and team updates consume those pins without a fresh latest-version search.
First Codex/analysis runtime installation can be included in the disclosed upfront setup scope; preserve existing/shared installations unless their concrete change is explicitly approved.

## Voraussetzungen

- Eigene Linux-Umgebung, vorhandenes laufendes Hermes und bestehendes Benutzerkonto.
- Bereits erreichbare Mattermost-/Hindsight-Dienste, berechtigte Zugänge und ein
  geeigneter Modellanbieter. Hermes- und Codex-Anmeldung werden separat geprüft.
- Complete preparation decisions for project/workspace and repository boundaries, role display names,
  derived IDs/collision resolution, actual native models/providers and reasoning, exactly one analysis branch,
  Codex Git identity/access, bank/board create-or-reuse, communication permissions, and execution scope.
- Compatible Codex and chosen analysis runtime, or their disclosed approved first installation. Authorized profile-local installations, shared PM effects,
  and activation. Setup creates or verifies a dedicated user rootless Docker engine from available host prerequisites. Server and account provisioning and project toolchain qualification remain outside setup.

## Direkt aus dem Checkout verwenden

Für Setup und Updates benötigt der ausführende Agent einen schlanken Maker-Wrapper oder eine passende eigene Adaption.
Der [Bootstrap-Prompt](references/main-agent-wrapper.md) beschreibt diesen Einstieg.

Öffne den Checkout im vorhandenen Hermes und beauftrage:

> Goal: configure my new team. Load `skill/SKILL.md` from the Maker checkout and its required setup references.
> Preparation: group foreseeable choices. Present all parameters and concrete changes. Disclose deferred protected login, hook approval and `/sethome` actions.
> Gate: obtain the start decision before setup. Do not begin product work.

Dieser dateibasierte Einstieg benötigt keine vorherige Registrierung des Makers
im Skillkatalog. Für dauerhaftes Laden über den Skillnamen folgt die Installation.

## Einmal installieren, anschließend geführt aufrufen

Dies ist eine Anleitung für den künftigen Nutzer, keine Aufforderung, beim Lesen
oder Bauen des Pakets ein Setup auszuführen.

1. Obtain the package from the Maker checkout or a separately authorized archive: copy the **content** of `skill/`, so the target holds `SKILL.md` directly and not a `skill/` level. `docs/` and `dev/` are not part of the package.
   Use `manifest.json` and the exact inventory in `manifest.files`: entry, README, legal files, references, templates and complete own skills.
   Copy only the verified package paths; leave out ignored files such as bytecode.
   See [NOTICE](NOTICE.md) and [Sources](references/upstream-sources.md) for provenance and licenses.
2. Ermittle das tatsächliche Home des Hermes-Profils, in dem du den Maker aufrufen
   willst, über die vorhandene Profilkonfiguration. Prüfe vor jedem CLI-Aufruf
   mögliche Bootstrap-/PM-Wirkungen gemäß [Setup](references/setup.md).
3. Nach Freigabe kopiere diesen vollständigen Baum in dessen
   `skills/generic-devteam/`. Existiert das Ziel, vergleiche zuerst Herkunft und
   lokale Änderungen; niemals fremde Anpassungen überschreiben. Die vollständigen
   eigenen Skillbäume behalten ihre `SKILL.md`. Der Maker liefert jeden Skillbaum
   vollständig an die vorgesehenen Ziele, personalisiert die Rollenvorlagen und
   bindet den Recovery-Launcher. Alle übrigen Skilldateien bleiben unverändert.
4. Prüfe in diesem Profil native Discovery von `generic-devteam`, lade `SKILL.md`
   und `references/setup.md` ausdrücklich. Der bestehende Sitzungskatalog und ein
   neu aufgelöstes Skillpaket sind unterschiedliche Nachweise; keinen globalen
   Gatewayrestart allein zur Katalogaktualisierung auslösen.
5. Beauftrage im Ziel-Hermes beispielsweise:

   > Load generic-devteam. Goal: configure my new team and verify setup outputs.
   > Before setup writes: complete grouped preparation. Present all parameters, changes and deferred interactions for the start decision.
   > Do not begin product work.

Complete independent questions together and dependent choices within preparation.
Offer the Sol default set once: Planner fixed high; Hermes Coder fixed medium;
Reviewer and Team-Codex default medium, maximum high.
Resolve actual supported native model/provider IDs separately; never submit `sol-medium`/`sol-high` shorthand as guessed IDs.
Preserve confirmed overrides and resolve unavailable defaults before starting.
Derive new native IDs under [Setup](references/setup.md#new-profile-ids); preserve existing IDs.
Do not ask separately about valid derived IDs or add a persona.
Protected login, native hook approval and genuine DM `/sethome` may require created targets;
disclose these interactions upfront and keep secrets in protected native paths.

Projektname und kanonischer absoluter Workspace werden getrennt bestätigt; der
Pfad wird nicht aus dem Namen abgeleitet. Die Rollen prüfen die vorhandene
Projekt-/Profil-/Boardbindung, auch bei verschachtelten Checkouts. Widersprüche
werden vor Anlage geklärt; bestehende Repositories werden nicht dafür verschoben.
Das private Protokoll landet im tatsächlichen Plannerhome unter `devteam/setup.md`,
nicht im Projekt oder öffentlichen Paket. Geheimnisse gehören ausschließlich in
den geschützten Zielweg; das Protokoll speichert nur Secretort/Prüfstatus.

## Ergebnis und Wiederaufnahme

Die Rollen bekommen vollständige eigene Skillbäume, unveränderte Rollenpflichten,
personalisierte SOULs und native Modell-/Reasoning-Konfiguration. Im Ziel bezogene
Originalkomponenten werden mit Revision, Dateimenge und Lizenz nachgewiesen.
The Reviewer owns coverage and the final verdict. Its SOUL carries proportional investigation: direct review for small bounded corrections, parallel Spec and technical-quality helpers when both have substantive distinct work.
Helpers share exact code/plan binding and inherited limits; the Reviewer validates decisive evidence without an automatic third full review.
The Reviewer uses a separate fresh-context pass for material security, data-integrity, transaction, or concurrency invariants.
A technical helper can satisfy that pass only with all required HIGH-reasoning, independence, invariant-coverage and permission conditions, validated against returned evidence; otherwise a targeted pass remains required.
This requirement does not duplicate every test suite or restart the full review after each correction.
The Reviewer reuses valid evidence and reruns affected checks while retaining required independent and final-state acceptance checks.
Planner, Reviewer and Team-Codex receive the selected complete Graphify/CBM integration, including native configuration and discovery readbacks.
Reviewer retains conditional library-version/consumer and independent visual acceptance checks without the three implementation-oriented skill bundles.
Package changes do not activate these rules in existing teams; use the separately authorized team-update procedure.
The Coder coordinates execution: it delegates the ticket to Team-Codex with the binding references and limits, keeps one Codex session per ticket, and hands the candidate to the independent Reviewer without reviewing the code, re-running tests or producing a second technical brief.
The Coder owns decisions Codex cannot take within the accepted goal and binding constraints.
Reviewer findings and customer-decision questions return to the Coder first; only the Coder escalates a missing customer decision through needs-input to the Planner.
The Planner checks actual blockers and coordinates sufficient customer answers in Mattermost.
Technical interruptions preserve unfinished review; approval completes the exact reviewed commit directly to DONE.
Work continues while a justified next approach remains, within explicit customer limits, provider quotas, operational permissions, and native safeguards.
After the last required ticket reaches DONE, the Planner sends a short customer report from existing results and independent verdicts, without a closing ticket or another technical review.
The file helper classifies obsolete copies, backs up and removes the deassigned ones during application, and restores them on rollback. See [skill removal on update](references/update.md#skill-removal-on-update).
The Planner receives Matt Pocock's original `grill-me`, `grilling`, `domain-modeling`, and `to-questionnaire` skills at the same pinned revision.
Its SOUL requires `grilling` for requirements and conditionally loads domain modelling during that interview.
Glossaries capture vocabulary; requirements and phase gates remain in the accepted plan. Unaccepted ADRs remain proposed.
The Reviewer consumes relevant accepted definitions through existing routing; role authority and native dispatch remain unchanged.
Interview, design, and explicit plan acceptance remain separate. Acquisition and readbacks use the [integration recipe](references/integrations.md#grill-me).
Use `to-questionnaire` on request to draft a Markdown questionnaire for one external expert; creation does not authorize sending or accepting new scope.
The Planner decomposes work by actor, behaviour, benefit, and independently verifiable outcomes, not technical layers.
Necessary foundations trace to enabled stories; stories, phases, and tickets need not map one-to-one.
Put the user story in the title once. The body adds context, observable criteria, technical constraints, verification, dependencies and exact plan/phase/commit binding.
Cards remain understandable alone, aligned with the authoritative accepted plan, and subject to Coder implementation discretion.
Plans and ticket text use glossary vocabulary and relevant accepted ADRs, including without active domain modelling.
Plan synthesis states the user's problem and user-visible solution, concrete test seams and analogous tests, meaningful scope boundaries, and decisions clarified by actual prototypes.
The Planner receives the owned [prototype skill](skills/prototype/SKILL.md) to clarify wishes and uncertainty during grilling.
It writes small throwaway HTML aids itself in its planning `docs/` beside the plan, outside the product directory.
These aids use no Coder/Codex pipeline, tickets, automated tests, independent review, extra approval rounds, or mandatory commits/branches/reports.
Open and use the aid directly; carry the learned decision into planning. Later product work retains its normal gates.
Broad mechanical changes use conditional Expand–Migrate–Contract planning with working, verified intermediate states and existing native dependency/review gates.
The planning guidance adapts parts of Matt Pocock's `to-spec` and `to-tickets` within the existing tracker and approval workflow. Setup installs neither skill.
Team-Codex receives the owned [diagnosing-bugs](skills/diagnosing-bugs/README.md) adaptation; Team-Codex explicitly invokes it and validates original evidence without repeating full diagnosis.
Concrete symptom/cause evidence and an exact reproducible check preserve the direct-fix path for clear bugs.
Unclear or competing causes, intermittent/state-dependent failures, performance isolation, or an unresolved/recurring apparent fix trigger the full method, including regressions emerging during ordinary implementation.
Existing Planner routing, risk-sensitive verification, and independent review remain unchanged; complete-tree setup/update and native discovery checks do not prove live behavior.
Relevant module/interface choices use caller-contract, complexity-encapsulation, abstraction-removal, and present-variability checks within existing design work.
Planner, Coder and Reviewer receive the pinned [dev-environment](https://github.com/ataian/dev-environment) skill 0.5.0 at `30f78b1684def7fef048b8b887d7eb3e86e1a89a` for containerized build, check and test commands on the current checkout.
Tool containers provide the project toolchain without host installations; developers build, run selected tests and can start the app from source.
The installer discovers nested checkouts, native commands and selected services and writes `<project>/dev/AGENTS.md` plus a resolving pointer in each selected checkout's `AGENTS.md`; the single checkout mounts at `/workspace` and the writable cache at `/opt/project-cache`.
The Maker publishes the verified team context and private binding path in project-root `HERMES.md`. On project request the Planner installs the environment using that binding. For an existing launcher, the Maker updates and verifies it before activating the role and Team-Codex Docker defaults. Direct Docker calls remain available. Hermes roles use the profile-wide `approvals.mode` string `off`. Existing deny rules and native stops remain effective, and existing allowlist entries are preserved. Deployment follows separate project procedures.
The new pin supports source workflows. Existing projects relying on retired package-test or service-test settings need explicit reconciliation before launcher replacement. See the [integration recipe](references/integrations.md#dev-environment).
The Planner also receives the owned [retro skill](skills/retro/README.md), adapted from Matt Pocock with full-process token economy.
Request it with `/retro`, “Machen wir eine Retro zum letzten Lauf”, or a named historical session, ticket, or project.
It proposes source-backed process/environment improvements, not product acceptance; it changes nothing automatically and remains separate from `/refine`.
Setup and updates check native name/command collisions and load the complete skill tree without running a retrospective.
Bei Unterbrechung den Maker mit dem privaten Setuprecord wieder aufrufen; er liest
native Profile, Board und Dienstobjekte erneut und setzt am ersten offenen Gate
fort. Kein blindes Wiederholen von Create, Login, Bank- oder Kanalanlage.

Updates zunächst außerhalb aktiver Discovery prüfen, mit installierten Revisionen
und eigenen Anpassungen vergleichen und den gezielten Änderungsumfang genehmigen
lassen. Vorherige eigene Dateistände geschützt aufbewahren. Rückbau betrifft nur
protokollierte eigene Objekte/Einträge; Datenlöschung braucht eine eigene Freigabe.

## Update existing teams

To request a file update, ask: “Check the Maker for changes and apply them to my local teams.”
Read [Team updates](references/update.md) before changing any team files.
The updater uses existing setup values, per-team installation evidence, and pristine personalized baselines.
One private plan reports each affected target's `local_delta` with local paragraph candidates, potential losses with both texts, and the installed Maker version. It also lists foreign skills and leaves them untouched.
Review the proposal once. Use `apply --absorb 'TARGET#ID'` only for operator-approved project- or team-specific additions. Repeat `--absorb` for additional IDs and omit it when none are approved. All other text comes from the new Maker output.
Resolve unknown ownership before replacement. Missing managed targets or drift block application. Semantic review and an explicit activity decision remain required.
The updater reports absorbed IDs and the original Maker version, retains backups, and provides guarded rollback.
The file helper does not install runtime components, stop workers, or restart sessions.
The mandatory prose companion path compares all assigned upstream assets on every update, even at the same Maker version.
Restore missing selected Reviewer analysis assets and bindings through that approved path, including previously retired assets and already-current installation metadata.
Any full plugin update and any CBM/Graphify runtime or Team-Codex CLI change requires advance explicit approval of actual targets, versions and shared effects.
Pins do not grant that permission; deferred required companion work leaves the team update incomplete.
For the incompatible `2.0.0` routing change, use [Workflow migration](references/update.md#workflow-migration-200) before applying authority changes.
Settle active old-contract work, distinguish an active Planner review return from parked-card recovery, and preserve same-card history and unrelated local customizations.
Verify subsequent-context loading separately from saved files; a clean merge or newer package version does not prove migration completion.
Report skipped and failed teams separately.

## Setup output verification

Use [Verification](references/verification.md) for ordinary setup output readbacks and baseline completion.
The Maker checks that the complete instructions load before deliberately activating the adapter,
setting Home with `/sethome`, or starting task work. If the gateway already admitted the Planner
when the profile was created, the Maker records that event and checks the current routing and context.
Reuse evidence from each step; do not add synthetic memory, helper, communication, coding/review, or indexing trials.
Report real incomplete bindings precisely. Excluded behavior tests are outside scope, not pending gates.
The completion statement requires the private installation marker and pristine personalized baselines.

## Maker development and review

For instruction changes and reviews, use the CAC authoring standard in the Maker repository under `dev/references/cac-authoring.md`; it is workshop material and not part of the delivered package. The rendered role instructions and team-local Codex instructions carry the writing rules where each agent works.

For explicitly requested authoring/review or separately commissioned behavioral qualification,
use the development verification recipe in the Maker repository (`dev/references/development-verification.md`).
Its package, renderer, updater and recovery regressions are development checks, not per-team setup duties.
Package tests do not prove live behavior, runtime reload, or independent review.
