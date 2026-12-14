# Maker · Reviewer investigation — Implementation Plan

> **For workers:** Review draft only until explicitly approved. Preserve the project's established planner/worker/reviewer routing; this document does not authorize execution, ticket creation or deployment.
> **For agentic workers:** After authorization, use `superpowers:executing-plans` or the agreed `superpowers:subagent-driven-development` route within those boundaries. Track the checkboxes outside this frozen plan.

**Goal:** A Reviewer should start with the right lens and detect consequential behavior that passing tests can miss, without adding routine review rounds.

**Architecture:** Keep the original Hermes `sdlc-review` and its preload. Only the rendered Reviewer SOUL refines the lens count and technical investigation. Existing verification recipes check delivery; they do not instruct the Reviewer.

**Tech Stack:** Hermes Kanban, Markdown role templates, existing Python renderer, manifest and unittest fixtures.

**Spec:** Max, 2026-12-14: “bei den maker anpassungen beachten, dass der sldc-review skill von hermes stammt und bei updates überschreiben würde. daher müssen wir damit leben, dass wenn der schwächen hat, wir die wohl nur per soul-texte overrulen können.” The actual identifier is `sdlc-review`. “die pläne sollen in neuen getrennten sessions dann die implementierung anleiten.” This file is self-contained. Background only: `/home/mariko/projects/devteam-analysen/devhotel-489/Reviewanalyse.md`, section 2.

**Document:** v1 · proposed, not released. **Root:** `/home/mariko/projects/generic-devteam` · `develop` · `cd71d2f0acd5ed19848833d0eddb146040c63e96` · Maker `9.0.1` → proposed **9.1.0** (MINOR: compatible new review rules; no role, key or interface removed). Planning does not bump the package. No dependency on a live-team change.

## Global constraints

- [ ] At session start load `generic-devteam` and its `references/plan-umsetzung.md`, `hermes-agent`, `cac`, `/home/mariko/projects/cac/SKILL.md` with all references. Read `AGENTS.md`, `dev/HERMES.md`, `dev/AGENTS.md`, `dev/references/cac-authoring.md`, `skill/README.md` and `skill/SKILL.md`. Previous project authorizations do not carry over.
- [ ] Record this plan's SHA-256, `git status --short --branch`, `git rev-parse HEAD` and the diff from the recorded base. If package or workshop inputs moved, reconcile before editing; preserve unrelated changes. Verify each ALT block occurs exactly once in the original file. Line numbers refer to the base. Apply by content, not by shifted line numbers. Do not duplicate an already adopted clause.
- Scope: one changeset in the regular checkout, only the paths named in M1–M3. No new fields, dependencies, grants, timers, helper profiles, installations, updates of existing teams, board mutations or service changes under this document. Keep Planner, Coder, `build-evidence`, project-specific guidance and review metadata intact. No staging, commit or push under this draft.

Hermes observation, not a dependency pin: `0d1146454c1f98757ec420f14ab480c29dc8367e`, `/home/mariko/.hermes/hermes-agent/skills/devops/sdlc-review/SKILL.md` (SHA-256 `ce90e8a3e145cce69c62880dc85921700110879f9290952d6cec28218503155f`). Read “How to Run”, “Review Lenses” and “Procedure” together, especially the native count at line 61. The skill starts with `kanban_show`, requests the handoff, counts every earlier `changes_requested` and asks for a cold Artifact read. The startup context may already expose the handoff. Distinguish checking identity from accepting an explanation; never claim an already exposed context was blind.

`/home/mariko/.hermes/hermes-agent/tools/kanban_tools.py:716-721` returns comments and runs separately from capped events and the worker summary. Use the complete history of the card under review. If the installed contract has changed, compare the affected rules before applying the proposed text. If upstream now covers the exception, flag it for reconciliation before editing. Surface material conflicts; keep the approved plan frozen. Never repair, pin, shadow, disable or copy the native skill.

The review lane adds the skill name (`/home/mariko/.hermes/hermes-agent/gateway/session_kanban.py:44-47`); the worker assembles skill and task context in the same prompt (`/home/mariko/.hermes/hermes-agent/gateway/session_kanban.py:434-440`). Native sync can **skip** locally modified copies rather than overwrite them (`/home/mariko/.hermes/hermes-agent/tools/skills_sync.py:361-380`). Neither retention nor overwrite is an integration strategy. The SOUL sets a scoped instruction priority; it does not rewrite the injected text or technically enforce model behavior.

## Review focus — expected decisions, not recorded test results

| Case | Expected outcome | Evidence |
|---|---|---|
| A · Only a clarification before assessment, including a legacy Planner return | Artifact first; keep the answer binding. | M1, static history walk |
| B · A question follows a substantive review, then a correction and a retry | Count the reviewed return once. Keep open issues; retry adds no round. | M1, mixed history |
| C · New presentation value calls an expensive supplier repeatedly | Follow the supplier and isolate the incremental work, even if a source-string check passes. | M2, paired examples |
| D · A retained object survives a partial update but not a replacement | Inspect the unchanged replacement path and the next use. | M2, control vs replacement |
| E · A helper reports success without effective HIGH or independent inputs | No separate-pass credit. Qualified evidence is reusable. | M2–M3, disqualifying cases and delivery fixtures |

---

## M1 · As Reviewer, distinguish a clarification from a product review

**Reason:** A return status does not establish what was assessed. In `se-datenhotel` runs 134 and 139, the Planner explicitly recorded clarification only; reviews 136 and 141 nevertheless opened with Execution. This is a regression example, not a claim about a new Maker team. New customer questions already go Reviewer → Coder → Planner; the former Planner return is migration-only (`skill/references/update.md:263`). This changes only lens selection, not native transitions, escalation, correction budgets or the two-round test-harness rule.

**Input:** the current task's history, requirements and candidate. **Output:** the first inspection emphasis, not an additional run. **Effort:** small, one owning clause.

- [ ] Before editing, walk A against native counting: one clarification-only return would select Execution. Confirm that the current template delegates lens selection to that rule.
- [ ] Replace the following clause; retain the automatic integration and routing lines immediately below it.

**`skill/templates/roles/reviewer.SOUL.md.template:15` · ALT → NEU**

```text
Use the installed original `sdlc-review` for review entry, sequencing, per-round lenses, baseline duties, and native outcomes, with the team-specific routing refinement below.
```

```text
Use the installed original `sdlc-review` for entry, sequence, lenses, baseline duties and native outcomes, subject to the team routing below and this lens rule.
For lens selection only, this rule overrides the skill's raw count. Start at round 1. In `kanban_show.runs`, count each prior `changes_requested` on this task once if it records an independent assessment of the implementation. Check the actor, handoff, reason and comments. Count substantive reviews even when they also ask a question. Exclude clarification-only returns and retain binding decisions. Resolve ambiguous history from the record or seek clarification; never infer a review from status alone.
For Artifact, confirm scope and candidate identity first. Form your assessment from the diff before weighing the implementation narrative, even if it is already visible.
```

- [ ] Walk the proposed text with full histories, not just recent attempts: no returns → Artifact; clarification → Artifact; assessment plus question → Execution; clarification between two assessed returns → Contract. A changed commit on the same card does not reset the count. An interrupted attempt or a separate pass adds nothing. With an unclear reason, inspect the linked comments and clarify only if still unresolved. Retain all earlier requests and baseline checks. Distinguish a missing history from zero returns.

## M2 · As Reviewer, follow changed behavior past the diff

**Reason:** Correct output can conceal added work. A successful ordinary update does not establish behavior after replacement. Source snapshots cannot decide either case. **Input:** actual change, relevant dependencies, contracts and evidence. **Output:** decisive evidence or an explicit limit. **Effort:** focused edit and scenario review.

- [ ] On the old text, identify which instruction actually requires checking the work behind the value and the first use after invalidation. Generic caller inspection alone leaves those endpoints implicit.
- [ ] Replace step 3 for both direct and delegated technical work; keep its glossary/ADR continuation. Pass the applicable risk through the existing technical brief without seeding a verdict.

**`skill/templates/roles/reviewer.SOUL.md.template:24` · ALT → NEU**

```text
3. Form your own assessment from the diff, surrounding code, callers, tests, and relevant project contracts.
```

```text
3. Form your own assessment from the diff, surrounding code, callers, tests and relevant project contracts. In direct and delegated technical checks, trace new or repeated calls to the work and side effects they cause. Follow retained state through relevant replacement or invalidation paths to its next use, including unchanged code. For a material uncertainty, identify a plausible failure compatible with passing checks. Use the smallest permitted comparison that distinguishes it from correct behavior. Reuse decisive evidence.
```

- [ ] Refine the existing conditional independent pass in place. Preserve its trigger, configured reasoning placeholders, isolation, limits, reuse, disagreement resolution and unavailable-capability path.

**`skill/templates/roles/reviewer.SOUL.md.template:65` · ALT → NEU**

```text
- Have the separate pass check concrete failure paths and affected dependencies. Verify new findings and resolve contradictions before the verdict.
```

```text
- Have the separate pass check concrete failure paths and affected dependencies against the invariants. Ask which failure could escape existing checks and what evidence distinguishes it. Verify the run, effective reasoning, candidate, coverage and decisive evidence before crediting it. Verify new findings and resolve contradictions before the verdict.
```

- [ ] Walk C and D on the proposed direct and technical-helper paths: compare a cheap stored identifier with repeated full retrieval; compare a child refresh with owner replacement followed by use, without a reload. A bounded wording change stays direct. No risk means no invented defect or extra work. A reviewer probe does not enlarge the right to demand new Coder tests (template lines 94–95).
- [ ] Walk E: for material security, data-integrity, transaction or concurrency invariants, a fresh technical helper meeting **all** existing conditions can satisfy the pass. A default-effort, biased, mismatched or incomplete result cannot. Obtain the missing targeted pass; if required verification is technically unavailable, preserve the capability block without a verdict. A normal UI issue alone does not trigger this pass. Keep the existing command-restriction route distinct. Check corrections against the delta and reuse still-valid evidence. Never add an automatic third full review.

## M3 · As maintainer, verify delivery without freezing the prose

**Reason:** The current development recipe assigns scenario and mutation coverage to an export test. The test only checks transport, lack of an additional `code-review` skill and equal rendering. **Input:** M1–M2 together. **Output:** consistent setup/update readback and accurate test claims. **Effort:** documentation, one version step and existing suite.

- [ ] Update the existing readback, not the setup procedure. Update already points to this verification; keep `skill/references/update.md:119` and `skill/references/native-workflow.md:38` as callers. Preserve local deviations and the owner's explicit per-file decision.

**`skill/references/verification.md:32` · ALT → NEU**

```text
- Reviewer investigation: read back direct/parallel selection, sole coverage/verdict ownership, exact helper binding and limits, and conditional HIGH critical-invariant pass credit under [Role bindings](native-workflow.md#2-personalize-role-souls). Preserve original native `sdlc-review` loading. Verify delivered policy and full loading. No helper-behavior or model experiments.
```

```text
- Reviewer investigation: read back the lens-count exception, dependency tracing, distinguishing evidence, direct/parallel selection, sole coverage/verdict ownership, exact helper binding and limits, and conditional HIGH critical-invariant pass credit under [Role bindings](native-workflow.md#2-personalize-role-souls). Preserve original native `sdlc-review` loading. Verify delivered policy and full loading. No helper-behavior or model experiments.
```

- [ ] Keep operational decisions only in the template. Correct the maintainer recipe and the test's overstated description; leave the test body and existing fixture safeguards intact.

**`dev/references/development-verification.md:119` · ALT → NEU**

```text
- **Investigation.** The Reviewer SOUL owns direct small corrections or distinct parallel Spec and technical-quality reviews, followed by decisive-evidence validation and gap closure. Skip an automatic third full review. In the Maker checkout, use `test_review_investigation.py` for rendered/exported scenarios and operative-body/qualification mutations. Use the updater fixtures for actual SOUL delivery, preserved local rules, collisions, pristine baselines and rollback. Compare ordinary, missing-plan, correction, qualified/unqualified HIGH helper and unavailable-capability cases against the same coverage and native outcomes.
```

```text
- **Investigation.** The Reviewer owns coverage and the verdict. Use `test_review_investigation.py` for manifest transport and render parity, and updater fixtures for local differences, approved replacement and rollback. Separately inspect the rendered SOUL with the installed native skill: walk clarification-only and mixed returns, direct and parallel checks, repeated work, invalidated state, missing plans, corrections, qualified and unqualified HIGH helpers and unavailable capabilities. Compare outcomes, permissions and evidence. This walkthrough is not an automated behavior test.
```

**`dev/references/test_review_investigation.py:1-6` · ALT → NEU**

```text
"""Static rendered instruction/mutation contracts, not executed agent behavior.

Catch loss of proportionality, orphaned correctness, biased helpers, unchecked
aggregation, duplicate investigation, and unqualified critical-pass credit.
Exercise the shipped SOUL through the real renderer and manifest export.
"""
```

```text
"""Check Reviewer SOUL transport and rendering parity through manifest export, not live review behavior."""
```

- [ ] Once per release, replace `9.0.1` with `9.1.0` only at `skill/SKILL.md:4`, `skill/manifest.json:3` and the matching current-version statement at `dev/AGENTS.md:5`. If another release landed, re-evaluate the base and next compatible version first. No inventory change. No new prose pins, shadow rules or simulated counting implementation.

## Acceptance and handover

- [ ] **Static:** independently inspect the frozen diff and rendered role against A–E. Check a missing approved plan still takes the existing clarification route. Check the evidence limits, trigger and routing in the full role, not just the replacements. Compare `git diff --check`, `git status --short` and `git diff --stat` with the allowed paths. Keep unrelated work out of the review. The only test-module edit is its docstring.
- [ ] **Fixture execution, at implementation only:** from the repository root run `python3 -B -m unittest discover -s dev/references -p 'test_*.py'`. Freeze inputs until completion. Require exit 0 and the concluding unittest result; report skips with reasons. Confirm discovery covers `dev/references/test_review_investigation.py:29-41` (export), `dev/references/test_render_reasoning.py:277-278` and `dev/references/test_render_reasoning.py:336-343` (native binding and absence of pins), `dev/references/test_update_team.py:779-804` (local delta, approved replacement, rollback). These checks cannot decide A–E by themselves.
- [ ] **Independent review:** present the plan, frozen changeset, scenario decisions and original test output to the assigned reviewer. Resolve substantive findings against that state. Report base, actual version, paths, review verdict and unverified items. On failure keep the candidate unshipped; undo only this change against the saved base if needed, preserving intervening edits. No history reset.

**Outside this plan:** team rollout, changing upstream, new infrastructure, changing other roles, live efficacy claims or a blind benchmark. After a future Hermes update, the compatibility check is the same comparison of the active skill and rendered role, not a patch reapplication.
