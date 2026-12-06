# Maker development verification

Use for explicit Maker authoring, review or separately commissioned qualification. Ordinary setup and file updates have their own checks.
Cover the changed contract in the existing suite. Keep native delegation guards and the existing test framework.

## Package and helper regression

From the Maker checkout root, run the focused renderer suite before the aggregate suite:

```sh
python3 -B -m unittest discover -s dev/references -p 'test_render_reasoning.py' -v
python3 -B -m unittest discover -s dev/references -p 'test_*.py' -v
git diff --check
```

Keep development fixtures outside installed role skill trees. Use the following checks where affected.

- **Package.** Check manifest paths, sorted uniqueness, version equality, links and anchors. Compare assignments, transforms, role fields, full owned skill bytes, helpers and legal files with the approved baseline. Check affected JSON/TOML/YAML and shell/Python syntax. Render synthetic values through the existing renderer and compare nonplaceholder bytes.
- **Instruction fidelity.** Use [CAC authoring](cac-authoring.md) to compare old and new decisions, evidence and required loads, including negative and exception cases. Follow setup references through missing dependencies, collisions, resume, defaults/overrides, model availability and update dependency decisions. Check migration order, old-contract workers, local authority reconciliation and the difference between saved files and effective loading.
- **Update fixtures.** Cover template parsing, initialization, pristine and unknown legacy baselines, paragraph comparison and absorption, local losses, missing managed targets, partial writes and rollback. Exercise three-role pinned environment delivery, same-name adoption order, the retired password field and Team-Codex diagnosis tree additions, dependency decisions, new-path collisions, foreign-skill inventory, drift refusal and retained additions on rollback. These fixtures need no Docker, PostgreSQL or live agents.
- **Recovery.** In the Maker checkout, use `test_bound_recovery.py` for binding, shell quoting, modes and setup-independent invocation. Run the checkout's `test_triage_recovery.py` with the installed Hermes interpreter and synthetic databases. Cover legacy active Planner-review returns and parked clarification recovery/reopen. Preserve pending independent review, same-card history, original implementer provenance, counters and parent gates. Record skipped or denied transitions as missing evidence and keep the guard.
- **Skill contracts.** In the Maker checkout, use `test_diagnosing_bugs.py` for proportional paths, method pointer, delivery/legal and explicit Team-Codex invocation. Use `test_prototype.py` for Planner-only clarification authority, branch/legal coverage, delivery and updates. Keep throwaway demos outside package review gates. Use `test_dev_environment.py` and renderer checks for pinned `dev-environment` delivery, checkout-based tooling, guide scope, developer-workflow acceptance and deployment boundaries. Use `test_delivery_residue.py` for the delivered file set and the manifest against a retired delivery mechanism. Treat these as static contracts.
- **Native Codex loading.** Use the isolated [Team-Codex prompt check](../../skill/references/integrations.md#team-codex-instructions) for the selected CLI. Cover separate homes, existing home text, home override, nested project instructions and truncation. Compare the assembled instructions and include a failed shadowing expectation. Record the exact CLI version and fixture context separately from the manifest pin and actual team adoption.

## Team engine disposable verification

The [production companion](../../skill/references/integrations.md#team-engine-handoff) uses the approved team account, private record and exact manifest pin. Run the recipe below only in the separately authorized disposable Linux integration environment, as its non-root owner with working user systemd. The disposable environment itself owns the service, files and cleanup. No real team, profile, global default, package installation, linger change or existing engine is in scope. Missing prerequisites block the real check. Retain the actual failure and stop before smoke; do not substitute a shared daemon.

From the repository root, run `python3 -B -m unittest discover -s dev/references -p 'test_team_engine.py' -v`. The fake create/reuse/conflict and continuation cases and static setup/update assertions need no systemd or Docker. The Skill's recording installer fixture supplies offline failed-preflight evidence. Its stub logs are separate from the real checks below.

### Provision and reuse

In the authorized disposable environment, set `ENGINE_HELPER` to the Maker candidate's absolute `skill/references/team_engine.py` (in older checkouts: `references/team_engine.py`). Set `SKILL` to the exact reviewed Skill candidate, `SKILL_HASHES` to its absolute frozen SHA-256 manifest, and choose one fresh stable `TEAM_KEY` for the disposable owner. This candidate-byte exception is only for maintainer verification before pinning. Use the same Skill bytes throughout; do not change the Maker manifest pin for this recipe. Use an operator-approved, private scratch location outside both source trees.

```sh
set -eu
umask 077
(cd "$SKILL" && sha256sum -c "$SKILL_HASHES")
RUN=$(mktemp -d)
printf '{}\n' > "$RUN/assignments.json"
docker context show > "$RUN/default.before"
python3 -B "$ENGINE_HELPER" propose --team "$TEAM_KEY" --assignments "$RUN/assignments.json" > "$RUN/create.json"
python3 -B "$ENGINE_HELPER" apply --proposal "$RUN/create.json" \
  --assignments "$RUN/assignments.json" > "$RUN/created.json"
BINDING="$RUN/binding.json"
python3 -B -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))["engine"]))' "$RUN/created.json" > "$BINDING"
python3 -B "$ENGINE_HELPER" propose --team "$TEAM_KEY" --reuse "$BINDING" \
  --assignments "$RUN/assignments.json" > "$RUN/reuse.json"
python3 -B "$ENGINE_HELPER" apply --proposal "$RUN/reuse.json" \
  --assignments "$RUN/assignments.json" --expect "$BINDING" > "$RUN/reused.json"
python3 -B "$ENGINE_HELPER" readback --proposal "$RUN/reuse.json" \
  --assignments "$RUN/assignments.json" --expect "$BINDING" > "$RUN/engine-readback.json"
docker context show > "$RUN/default.after"
cmp "$RUN/default.before" "$RUN/default.after"
```

Expect create then explicit reuse with matching socket, daemon ID and actual builder, preserved CLI defaults and same team service. Inspect the proposal before apply within the disposable authorization. Record linger as observed. The package test runs as the project owner against the bound engine; no namespace readback applies.

### Existing launcher switch

Create an empty starter in the disposable workspace using the same installer. Seed a synthetic previous binding and local guide customization to exercise a binding switch without provisioning a second engine or starting a project.

```sh
PROJECT="$RUN/existing"
mkdir "$PROJECT"
python3 -B "$SKILL/scripts/install.py" --project "$PROJECT" --engine "$BINDING"
python3 -B - "$PROJECT/dev" <<'PYTHON'
import json
from pathlib import Path
import sys

dev = Path(sys.argv[1])
config = dev / "dev.json"
data = json.loads(config.read_text())
data["engine"] = {
    "context": "synthetic-prior", "endpoint": "unix:///synthetic-prior/docker.sock",
    "daemon_id": "synthetic-prior", "rootless": True, "builder": "synthetic-prior",
}
config.write_text(json.dumps(data, indent=2) + "\n")
with (dev / "AGENTS.md").open("a") as guide:
    guide.write("\nRetain this local guide note.\n")
PYTHON
python3 -B "$ENGINE_HELPER" launcher --project "$PROJECT" > "$RUN/launcher-before.json"
cp -a "$PROJECT/dev" "$RUN/prior-dev"
diff -r "$PROJECT/dev" "$RUN/prior-dev"
python3 -B -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))["before"]))' \
  "$RUN/launcher-before.json" > "$RUN/approved-before.json"
python3 -B "$ENGINE_HELPER" launcher --project "$PROJECT" > "$RUN/launcher-recheck.json"
cmp "$RUN/launcher-before.json" "$RUN/launcher-recheck.json"
python3 -B "$SKILL/scripts/install.py" --project "$PROJECT" --engine "$BINDING" --before "$RUN/approved-before.json"
"$PROJECT/dev/dev.sh" preflight
cmp "$SKILL/scripts/dev.sh" "$PROJECT/dev/dev.sh"
cmp "$SKILL/scripts/dev-runner.py" "$PROJECT/dev/helpers/dev-runner.py"
cmp "$SKILL/scripts/run-in-tools.sh" "$PROJECT/dev/helpers/run-in-tools.sh"
python3 -B - "$PROJECT/dev" "$BINDING" "$RUN/prior-dev" <<'PYTHON'
import json
from pathlib import Path
import sys

dev, binding, prior = map(Path, sys.argv[1:])
old, new = (json.loads((root / "dev.json").read_text()) for root in (prior, dev))
assert old["engine"] != new["engine"] == json.loads(binding.read_text())
assert {k: v for k, v in old.items() if k != "engine"} == {k: v for k, v in new.items() if k != "engine"}
assert (dev / "AGENTS.md").read_bytes() == (prior / "AGENTS.md").read_bytes()
for name in ("Dockerfile", "Dockerfile.dockerignore", "compose.yaml"):
    assert (dev / name).read_bytes() == (prior / name).read_bytes()
PYTHON
python3 -B "$ENGINE_HELPER" launcher --project "$PROJECT" > "$RUN/launcher-after.json"
(cd "$SKILL" && sha256sum -c "$SKILL_HASHES")
```

Expect successful staged publish and installed preflight, exact pinned script bytes, verified binding, and preserved project customizations. Failed staging leaves the prior install and companion pending. Prove that failure path with the reviewed recording installer fixture, not a second live recipe. If the launcher already matches the approved after-state, use installed readback without rewriting or replaying the old binding. Save the original logs and statuses for both scopes.

Reuse `$BINDING` and the same Skill source for its `tests/smoke.md` preparations and named real `--docker`, `--update`, `--package` modes. The fixed package scenario owns the private namespace, route, host preview and cleanup proofs. An optional browser case requires the already prepared isolated fixture. After smoke, dispose of the authorized environment through its owner and keep verification logs. No global prune or removal of another engine or its data.

## Reviewer method and team routing

- **Routing.** Upstream `sdlc-review` sends human decisions through `kanban_block` and defects through request-changes. The Maker Reviewer returns customer questions to Coder through `kanban_request_changes` without inventing a defect. Only Coder escalates unresolved decisions through Planner. Technical interruptions block and recover unfinished review with provenance. Preserve upstream method, lenses, baseline checks, preload, native guards, independent critical-invariant passes and exact-commit approval.
- **Investigation.** The Reviewer SOUL owns direct small corrections or distinct parallel Spec and technical-quality reviews, followed by decisive-evidence validation and gap closure. Skip an automatic third full review. In the Maker checkout, use `test_review_investigation.py` for rendered/exported scenarios and operative-body/qualification mutations. Use the updater fixtures for actual SOUL delivery, preserved local rules, collisions, pristine baselines and rollback. Compare ordinary, missing-plan, correction, qualified/unqualified HIGH helper and unavailable-capability cases against the same coverage and native outcomes.
- **Helper qualification.** Inspect native schema and effective model/provider/reasoning before crediting evidence. The inspected built-in schema supports parallel `tasks` with separate `goal`/`context` and lacks generic per-task model/reasoning fields. Native configuration can override inheritance. Verify HIGH on the actual route. Use an existing permitted compatible route and keep profile settings and guards intact.
- **Compatibility.** Qualify this team-specific routing against the installed skill and transitions. Report concrete drift. Keep upstream unpatched, unshadowed and enabled. Preserve the existing read-order tension between startup handoff-first and the artifact lens's cold read. Static contracts do not establish live compliance or general upstream compatibility.
- **Acceptance.** Map integrated acceptance to the existing implementation phase and its independent Reviewer. Add no closing ticket or Planner technical re-review. Verify the final Planner report uses existing ticket results and verdicts and identifies pending publication.

## Separately commissioned behavioral qualification

Require a concrete target, protected access, data/write scope, and activation authorization before live checks.
Do not turn this section into a pending setup checklist.
Select only checks needed by the commissioned question:

- Hindsight: inspect adapter/SDK forwarding if needed; use authorized synthetic role/shared/untagged data to distinguish retain, recall, reflect, prefetch, and consolidation. Preserve `per_tag`, `any_strict`, and tag semantics.
- Codex: check main-process model/reasoning requests, HIGH/HIGH selection, retries/resumes, bounded review escalation, unchanged VoltAgent pins at the manifest revision, and persistent Ponytail behavior and effective team-local writing instructions. Verify that main-process selections do not override these six specialists. Run individual helpers only when commissioned.
- Git: if commit behavior is in scope, use an isolated repository without local identity and compare author/committer on its actual commit with the confirmed team identity.
- Analysis: in an authorized scratch repository, index `probe_entry` calling `probe_leaf`, query that relationship, add `probe_added`, and verify the native update path. For CBM distinguish MCP, hooks, cache binding, subagents, and watcher behavior.
- Communication: distinguish mention, free response, DM, unauthorized-user/channel rejection, and actual subscription delivery. Use synthetic ingress without model calls for rejection checks where supported.
- Planning/pipeline: if commissioned, use a harmless scratch brief with independent and dependent questions, explicit plan acceptance, blocked-first complete chain and subscription, Codex artifact, independent same-card review, and actual Planner report.
- Platform diagnosis: inspect parser/source/loader behavior or timeout/retry/rate-limit handling only for a concrete development question. Do not install or repair shared dependencies without separate authority.
- Board diagnosis: inspect existing graph/events only for an authorized incident. Preserve history and claims; use the installed Planner recovery recipe. Do not experiment with fan-out or patch the kernel during setup.

Report static checks, executed runtime checks, skips, denials, failures, and unperformed live evidence separately.
A package pass does not prove that a live team loaded the files or behaves correctly.
