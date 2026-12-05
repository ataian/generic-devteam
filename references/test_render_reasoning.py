"""Offline regression checks; run: python3 -B references/test_render_reasoning.py."""
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

from render_text import render_role, role_fields

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "manifest.json").read_text())
REASONING_FIELDS = {
    "planner": set(),
    "coder": {"CODEX_REASONING_DEFAULT", "CODEX_REASONING_MAX"},
    "reviewer": {"ROLE_REASONING_DEFAULT", "ROLE_REASONING_HIGH"},
}


class CacPortabilityTests(unittest.TestCase):
    """The exported package owns both authoring and native Codex texts."""

    def check_source_contract(self, root):
        manifest = json.loads((root / "manifest.json").read_text())
        for legacy in ("tas", "caveman", "caveman-review"):
            self.assertNotIn(legacy, manifest["upstream_components"])
        for relative in ("references/cac-authoring.md", "templates/team-codex-AGENTS.md"):
            self.assertIn(relative, manifest["files"])
            self.assertTrue((root / relative).is_file())
        for relative in ("AGENTS.md", "README.md", "references/development-verification.md", "HERMES.md"):
            path = root / relative
            if relative != "HERMES.md" or path.exists():  # repository-only Hermes entrypoint
                self.assertIn("cac-authoring.md", path.read_text())

    def test_authoring_contract_is_project_owned(self):
        self.check_source_contract(ROOT)

    def test_manifest_export_contains_authoring_and_codex_texts(self):
        with tempfile.TemporaryDirectory(prefix="maker-cac-") as directory:
            export = Path(directory)
            for relative in MANIFEST["files"] + ["manifest.json"]:
                source = ROOT / relative
                target = export / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            self.assertTrue((export / "AGENTS.md").is_file(), "Ship the package authoring instructions")
            self.check_source_contract(export)


class ReasoningContractTests(unittest.TestCase):
    def template(self, role):
        return (ROOT / MANIFEST["role_templates"][role]["template_path"]).read_text()

    def values(self, role, default="medium", maximum="high"):
        values = {key: "Example" for key in role_fields(self.template(role), role)}
        for key in values:
            if key.endswith("_PROFILE"):
                values[key] = "example-role"
            elif key == "PROJECT_DIR":
                values[key] = "/work/project"
            elif key in {"CODEX_BINARY", "CODEX_PROCESS_HOME", "CODEX_HOME"}:
                values[key] = "/work/" + key.lower()
            elif key == "REPOSITORY_ROOTS":
                values[key] = "Planning: /work/plans; implementation: /work/project/code"
            elif key.endswith("_REASONING_DEFAULT"):
                values[key] = default
            elif key.endswith(("_REASONING_MAX", "_REASONING_HIGH")):
                values[key] = maximum
        return values

    def test_role_fields_and_manifest_match(self):
        for role, required in REASONING_FIELDS.items():
            with self.subTest(role=role):
                fields = role_fields(self.template(role), role)
                self.assertEqual({f for f in fields if "REASONING" in f}, required)
                self.assertEqual(fields, set(MANIFEST["role_templates"][role]["render_fields"]))

    def test_rendered_coder_names_the_bundled_codex_skill(self):
        rendered = render_role(self.template("coder"), self.values("coder"), "coder")
        skill_names = re.findall(r"Native `([^`]+)` skill", rendered)
        self.assertEqual(skill_names, ["codex"])

    def test_rendered_development_authority_agrees_and_keeps_role_boundaries(self):
        """Rendered instruction contract, not an agent/runtime behavior test."""
        rendered = {role: render_role(self.template(role), self.values(role), role)
                    for role in ("planner", "coder", "reviewer")}
        paragraphs = []
        for role, text in rendered.items():
            with self.subTest(role=role):
                matches = [line for line in text.splitlines()
                           if line.startswith("- When the project has an assigned development environment or a demonstration runtime,")]
                self.assertEqual(len(matches), 1)
                paragraphs.extend(matches)
                for clause in ("it is yours to operate",
                               "read the project agent guide and use its commands",
                               "Start, stop, restart, rebuild, recreation, synthetic data generation and reset of disposable state",
                               "source ownership, operational data, host administration, shared infrastructure and external effects",
                               "Running the app from source grants no deployment authority."):
                    self.assertIn(clause, matches[0])
                self.assertNotIn("HOWTO-human.md", text)
        self.assertEqual(len(set(paragraphs)), 1)
        self.assertIn("You do not implement product code.", rendered["planner"])
        self.assertIn("For other resources, do not infer permission to mutate them from permission to inspect them.", rendered["planner"])
        self.assertIn("only Codex CLI writes productive project code", rendered["coder"])
        self.assertIn("Outside that development scope, a coding ticket alone does not grant operational approval.", rendered["coder"])
        self.assertIn("Tool and system prohibitions remain binding.", rendered["coder"])
        self.assertIn("You must not change project code or repair findings yourself.", rendered["reviewer"])
        self.assertIn("Do not push, deploy, operate unrelated services, or change host configuration from a review task.", rendered["reviewer"])

    def test_rendered_environment_invocation_and_conditional_ticket_guide(self):
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        trigger = 'skill_view(name="dev-environment")'
        self.assertIn(trigger, planner)
        self.assertIn("apply its installer to the actual project root", planner)
        self.assertIn("reuse a suitable existing environment instead of recreating it per ticket", planner)
        self.assertLess(planner.index("Use these checks within existing design work"), planner.index(trigger))
        self.assertLess(planner.index(trigger), planner.index('3. Use "Project binding" paths.'))
        self.assertNotIn("requested-demo", planner)
        tickets = planner.split("7. Create small implementation tickets", 1)[1].split("8. Create dependent", 1)[0]
        self.assertNotIn("agent-guide path in each relevant ticket", tickets)
        self.assertIn("one final `Demo handover` card", tickets)
        self.assertIn("dependent on the last reviewed implementation", tickets)
        self.assertIn("Keep the card blocked and not eligible for automatic promotion.", tickets)
        for obsolete in ("retire a running demonstration runtime", "teardown verb", "compose"):
            self.assertNotIn(obsolete, tickets)
        self.assertIn("For a completed demo handover, state the reviewed commit, the verified browser URL", planner)
        for role in ("coder", "reviewer"):
            self.assertNotIn(trigger, self.template(role))

    def test_rendered_runtime_authority_reaches_codex_and_review_helpers(self):
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        reviewer = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        delegate = coder.split("## Delegate\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("If a development environment is installed, pass the project agent-guide path to Codex", delegate)
        self.assertIn("Use only its documented launcher verbs for those steps, including demo builds; bind Codex to them.", delegate)
        helpers = reviewer.split("## Proportional investigation", 1)[1].split("## Independent review", 1)[0]
        self.assertIn("Require read-only product-source investigation", helpers)
        self.assertIn("Helpers may operate assigned test runtimes within your development authority; coordinate their runtime changes.", helpers)
        self.assertIn("Helpers must not implement, issue Kanban transitions, or enlarge scope or permissions.", helpers)

    def test_missing_reasoning_values_are_rejected(self):
        for role, required in REASONING_FIELDS.items():
            for field in required:
                values = self.values(role)
                values.pop(field, None)
                with self.subTest(role=role, field=field), self.assertRaises(ValueError):
                    render_role(self.template(role), values, role)

    def test_demo_handover_is_planned_released_and_checked_by_the_named_role(self):
        """Static rendered instruction contract; no runtime or demo is exercised."""
        rendered = {role: render_role(self.template(role), self.values(role), role)
                    for role in ("planner", "coder", "reviewer")}
        planner, coder, reviewer = rendered["planner"], rendered["coder"], rendered["reviewer"]

        # Planner: ask once, retire the previous demo on both answers, stop on unknown ownership.
        self.assertIn("announce that the previous skill-managed project demo will be removed", planner)
        self.assertIn("ask whether the customer wants a new demonstration", planner)
        self.assertIn("Retire the previous demo on both answers without another permission request.", planner)
        self.assertIn("Unknown ownership or an unreachable engine: stop and report", planner)
        self.assertIn("No plus verified absence: proceed to step 6 with no demo ticket", planner)
        self.assertNotIn("requested-demo", planner)
        self.assertNotIn("retire a running demonstration runtime", planner)
        self.assertNotIn("teardown verb", planner)
        self.assertIn("one final `Demo handover` card", planner)
        self.assertNotIn("`docker_host`", planner)

        # Planning release binds the exact reviewed commit and fails closed.
        self.assertIn("read the completed dependency's Reviewer verdict", planner)
        self.assertIn("write the exact reviewed commit on the card, read it back, then release it", planner)
        self.assertIn("A missing or conflicting revision blocks release and build", planner)
        self.assertIn("branch HEAD is not a substitute", planner)

        # Coder: build from the reviewed revision, provision, and fail without substituting state.
        self.assertIn("build the required application images from the recorded reviewed revision", coder)
        self.assertIn("Build failure stops the card.", coder)
        self.assertIn("Use the installed `disposable-demo` skill", coder)
        self.assertIn("provision required accounts and roles through the project's authentication mechanism", coder)
        self.assertNotIn("`docker_daemon_id`", coder)
        self.assertIn("No demo build verb", coder)
        self.assertIn("do not substitute stale images, silently purge or hand over a partial demo", coder)
        self.assertIn("put its path, never the passwords, on the card", coder)
        self.assertNotIn("demo.sh retire", coder)
        self.assertNotIn("demo.sh user", coder)
        self.assertNotIn("teardown verb", coder)

        # Reviewer: compare observed runtime state; do not replay the customer route.
        self.assertIn("compare running service image IDs, readiness, the responding loopback URL", reviewer)
        self.assertIn("Report each failed criterion.", reviewer)
        self.assertIn("Do not restart the playbook, rerun Cypress or replay the customer's walkthrough.", reviewer)
        self.assertNotIn("retiring the previous one", reviewer)
        self.assertNotIn("teardown verb", reviewer)

        # No demo password literal survives in new role text; the card stays credential-free.
        self.assertIn("Never write demo credentials on a card.", planner)
        self.assertIn("do not repeat the interview", coder)
        for role, text in rendered.items():
            with self.subTest(role=role):
                self.assertNotIn("DEMO_PASSWORD", text)
        self.assertIn("send a short Mattermost customer report", planner)
        for role, text in rendered.items():
            with self.subTest(role=role):
                self.assertNotIn("{{", text)

    def test_new_role_templates_carry_no_demonstration_password_field(self):
        """4.0.0 retires the field for new teams; the project settings file owns the value."""
        for role in REASONING_FIELDS:
            with self.subTest(role=role):
                self.assertNotIn("DEMO_PASSWORD", role_fields(self.template(role), role))
                self.assertNotIn("DEMO_PASSWORD", self.template(role))

    def test_historical_demo_password_render_keeps_literal_semantics(self):
        """Old manifests keep their field list and literal substitution (§5 upgrade path)."""
        legacy = "{{ROLE_NAME}} reports.\n\nThe password is `{{DEMO_PASSWORD}}`; never write it on a card.\n"
        password = "Demo*Pass_w0rd#1!"
        text = render_role(legacy, {"ROLE_NAME": "Example", "DEMO_PASSWORD": password}, "coder")
        self.assertEqual(text.count("`" + password + "`"), 1)
        self.assertNotIn("{{DEMO_PASSWORD}}", text)
        self.assertIn("The password is `" + password + "`; never write it on a card.", text)
        for bad in ("", " ", " leading", "trailing ", "line\nbreak", "tick`break", "back\\slash",
                    "tilde~value", "{{DEMO_PASSWORD}}", "\u2028separator"):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                render_role(legacy, {"ROLE_NAME": "Example", "DEMO_PASSWORD": bad}, "coder")
        with self.assertRaises(ValueError):
            render_role(legacy, {"ROLE_NAME": "Example"}, "coder")

    def test_codex_routing_and_cli_use_concrete_values(self):
        result = render_role(self.template("coder"), self.values("coder", "low", "high"), "coder")
        for text in [
            "Reasoning `low`; with HIGH complexity or impact you may raise it up to `high`, and if both are HIGH, use `high`.",
            "read `model` from `/work/codex_home/config.toml` and keep it",
            "Limits bind retries and resumes; only the customer may raise them.",
            'model_reasoning_effort=\'"REASONING"\'',
            "`background=true`, `pty=true`",
            "Record `thread_id` from the `thread.started` line",
        ]:
            self.assertTrue(text in result, text)
        self.assertNotIn("28800", result)
        self.assertNotIn("do not wait again", result)
        self.assertNotIn("if the worker guard prohibits them", result)
        self.assertNotIn("{{", result)

    def test_codex_session_lifecycle_resumes_the_same_task(self):
        result = render_role(self.template("coder"), self.values("coder"), "coder")
        for clause in (
            "One session per ticket.",
            "Record `thread_id` from the `thread.started` line and resume it for corrections, failures and Reviewer returns",
            "a new session needs a continuity failure recorded on the card",
            "Never run concurrent turns.",
        ):
            self.assertIn(clause, result)
        self.assertNotIn("Retain Kanban workflow, authority, escalation, Git verification, review handoff", result)
        self.assertNotIn("Evaluate results at task-level boundaries, not after individual patches.", result)

    def test_codex_path_fields_are_required_and_absolute(self):
        fields = {"CODEX_BINARY", "CODEX_PROCESS_HOME", "CODEX_HOME"}
        self.assertTrue(fields <= role_fields(self.template("coder"), "coder"))
        for field in fields:
            values = self.values("coder")
            values.pop(field)
            with self.subTest(missing=field), self.assertRaises(ValueError):
                render_role(self.template("coder"), values, "coder")
            for bad in ("codex", "~/codex", "/work/../codex", "/work//codex", "/work/codex/"):
                with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                    render_role(self.template("coder"), dict(self.values("coder"), **{field: bad}), "coder")

    def test_rendered_codex_command_preserves_paths_arguments_and_stdin(self):
        """Execute the rendered shell recipe with a local argv recorder, not Codex."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / "codex with 'quote' $(false);&"
            binary.write_text("#!" + sys.executable + "\nimport json, os, sys\n"
                              "print(json.dumps({'argv': sys.argv[1:], 'stdin': sys.stdin.read(), "
                              "'home': os.environ['HOME'], 'codex_home': os.environ['CODEX_HOME'], "
                              "'ponytail': os.environ['PONYTAIL_DEFAULT_MODE'], 'cwd': os.getcwd()}))\n")
            binary.chmod(0o700)
            prompt = root / "prompt with 'quote'.txt"
            prompt.write_text("Fixture prompt; literal $diagnosing-bugs\n")
            result_file = root / "result.txt"
            values = self.values("coder")
            values.update(CODEX_BINARY=str(binary), CODEX_PROCESS_HOME=str(root / "process '$(false)'"),
                          CODEX_HOME=str(root / "config '$(false)'"))
            rendered = render_role(self.template("coder"), values, "coder")
            self.assertIn("`" + values["CODEX_HOME"] + "/config.toml`", rendered)
            match = re.search(r"   ```sh\n(.*?)   ```", rendered, re.S)
            self.assertIsNotNone(match)
            assert match is not None
            command = textwrap.dedent(match[1]).replace("MODEL_ID", "fixture-model").replace("REASONING", "high")
            command = command.replace("RESULT_FILE", shlex.quote(str(result_file)))
            command = command.replace("PROMPT_FILE", shlex.quote(str(prompt)))
            result = subprocess.run(["sh", "-c", command], cwd=root, text=True, capture_output=True, check=True)
            data = json.loads(result.stdout)
            self.assertEqual(data, {"argv": ["exec", "--model", "fixture-model", "--sandbox", "danger-full-access",
                                            "-c", 'model_reasoning_effort="high"', "--json", "-o", str(result_file), "-"],
                                    "stdin": prompt.read_text(), "home": values["CODEX_PROCESS_HOME"],
                                    "codex_home": values["CODEX_HOME"], "ponytail": "full", "cwd": str(root)})

    def test_rendered_codex_resume_uses_recorded_session_and_followup_prompt(self):
        """Execute the rendered resume recipe with a local argv recorder, not Codex."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / "codex"
            binary.write_text("#!" + sys.executable + "\nimport json, sys\n"
                              "print(json.dumps({'argv': sys.argv[1:], 'stdin': sys.stdin.read()}))\n")
            binary.chmod(0o700)
            prompt = root / "followup.md"
            prompt.write_text("Fixture follow-up; same file, same failure.\n")
            result_file = root / "result.txt"
            values = self.values("coder")
            values.update(CODEX_BINARY=str(binary), CODEX_PROCESS_HOME=str(root / "process"),
                          CODEX_HOME=str(root / "config"))
            rendered = render_role(self.template("coder"), values, "coder")
            commands = re.findall(r"   ```sh\n(.*?)   ```", rendered, re.S)
            self.assertEqual(len(commands), 2)
            session = "01a201d6-1c4b-71a0-8b18-1e2930ab4ab4"
            command = textwrap.dedent(commands[1]).replace("MODEL_ID", "fixture-model").replace("REASONING", "high")
            command = command.replace("RESULT_FILE", shlex.quote(str(result_file)))
            command = command.replace("FOLLOWUP_PROMPT_FILE", shlex.quote(str(prompt)))
            command = command.replace("SESSION_ID", session)
            result = subprocess.run(["sh", "-c", command], cwd=root, text=True, capture_output=True, check=True)
            data = json.loads(result.stdout)
            self.assertEqual(data["argv"], ["exec", "resume", "--model", "fixture-model",
                                            "-c", 'sandbox_mode="danger-full-access"',
                                            "-c", 'model_reasoning_effort="high"', "--json", "-o",
                                            str(result_file), session, "-"])
            self.assertEqual(data["stdin"], prompt.read_text())

    def test_coder_retains_worker_guard_and_removes_only_duplicate_model_sentence(self):
        text = self.template("coder")
        self.assertNotIn("Write the model ID as a literal argument.", text)
        self.assertIn("No code through inline `-c`/`-e` or a heredoc: the worker guard blocks both and no approval "
                      "is available. Write a script file.", text)
        for obsolete in ("Take the binary, model ID, and provider from that configuration", "Reasoning matrix:"):
            self.assertNotIn(obsolete, text)

    def test_coder_contract_drops_engineering_duties_and_keeps_guard_literals(self):
        """Static 3.0.0 checks: removed duties, required literals and the size contract."""
        values = self.values("coder")
        rendered = render_role(self.template("coder"), values, "coder")
        for removed in ("Inspect the actual diff", "build-evidence", "$diagnosing-bugs", "six VoltAgent",
                        "Maintain the project changelog", "analysis integration", "consumer per changed symbol",
                        "harness repair", "Hindsight bank", "Stage only",
                        "a demonstration runtime is not permanent"):
            with self.subTest(removed=removed):
                self.assertNotIn(removed, rendered)
        self.assertEqual(rendered.count("The customer owns product scope"), 1)
        self.assertIn("--sandbox danger-full-access", rendered)
        self.assertIn("-c sandbox_mode='\"danger-full-access\"'", rendered)
        for literal in ("background=true", "pty=true", "workdir", "thread.started",
                        "the event stream is not the result", 'kind="capability"', 'kind="transient"'):
            with self.subTest(literal=literal):
                self.assertIn(literal, rendered)
        self.assertEqual(rendered.count("`disposable-demo`"), 1)
        self.assertNotIn("demo-handover", rendered)
        self.assertNotIn("DEMO_PASSWORD", rendered)
        fixture = render_role(self.template("coder"), self.values("coder"), "coder")
        self.assertEqual(len(fixture.encode()), 9507)
        self.assertEqual(len(fixture.splitlines()), 70)

    def test_voltagent_specialists_keep_original_settings_outside_parent_matrix(self):
        """Rendered instruction contract; no live Codex execution."""
        result = render_role(self.template("coder"), self.values("coder", "low", "medium"), "coder")
        self.assertIn("Reasoning `low`; with HIGH complexity or impact you may raise it up to `medium`, and if both are HIGH, use `medium`.", result)
        self.assertIn("read `model` from `/work/codex_home/config.toml` and keep it", result)
        self.assertIn("Preserve explicit customer financial and resource caps", result)
        self.assertNotIn("Use their installed original model and reasoning settings without prompt overrides.", result)
        self.assertNotIn("Pass this distinction to Codex in each task and resume.", result)
        self.assertNotIn("Keep write scopes and model pins within policy.", result)

    def test_voltagent_source_contract_is_pinned_and_unchanged(self):
        """Static delivery contract, not proof of native agent selection."""
        component = MANIFEST["upstream_components"]["codex-custom-agents"]
        self.assertRegex(component.get("source_revision", ""), r"^[0-9a-f]{40}$")
        self.assertEqual(component.get("legal_files"), ["LICENSE"])
        self.assertEqual(len(component["subpaths"]), 6)
        recipe = (ROOT / "references/integrations.md").read_text().split('<a id="codex-agents"></a>', 1)[1].split('<a id="hindsight"></a>', 1)[0]
        self.assertIn("codex-custom-agents.source_revision", recipe)
        self.assertIn("Compare complete installed bytes with the pinned originals, including model and reasoning fields.", recipe)
        self.assertIn("Resolve unavailable original models, unsupported reasoning, or conflicting customer limits during preparation.", recipe)
        for obsolete in ("Set `model` to `CODEX_MODEL`", "capped by `CODEX_REASONING_MAX`",
                         "only the two assigned fields differ"):
            self.assertNotIn(obsolete, recipe)

    def test_voltagent_update_reads_version_inventory_without_parent_rebinding(self):
        text = (ROOT / "references/update.md").read_text()
        self.assertIn("Read the target Maker manifest's `codex-custom-agents.source_revision`, `subpaths`, and `legal_files`", text)
        self.assertIn("Back up all six installed files and record their paths, bytes/hashes, modes, and source provenance", text)
        self.assertIn("Keep the companion update pending until all six files match the pinned originals", text)
        self.assertNotIn("report the required Team-Codex model and helper reasoning assignments", text)
        self.assertNotIn("before adapting installed helper files", text)

    def test_reviewer_renders_risk_escalation_and_separate_critical_pass(self):
        """Static rendered instruction contract, not measured agent behavior."""
        result = render_role(self.template("reviewer"), self.values("reviewer", "low", "medium"), "reviewer")
        for text in [
            "Use the configured default reasoning `low` for normal changes.",
            "You can upgrade to `medium` at any time.",
            "If HIGH risk is known before review, start at `medium`.",
            "If you discover a serious risk during normal review, recheck affected areas and prior conclusions at `medium` before the verdict.",
            "Keep the configured model and provider unchanged.",
            "If the change affects material security, data-integrity, transaction, or concurrency invariants, obtain a separate pass before the verdict even when the main review finds no defect.",
            "Use a fresh context at `medium` through an existing permitted review path.",
            "Omit the Coder's narrative and the main review's findings until this pass forms its own assessment.",
            "Apply the same model/provider, reasoning, access, approval, and read-only limits to this pass.",
            "Verify new findings and resolve contradictions before the verdict.",
            "Repeat the independent pass for affected material security, data-integrity, transaction, or concurrency invariants when its previous evidence is no longer valid.",
            "Reuse its evidence only while the checked inputs and relevant dependencies, configuration, and test conditions remain valid.",
            "A new commit alone does not invalidate every prior result.",
            "Do not add another full review or duplicate a test suite solely because a task is HIGH risk.",
            "If required high-reasoning verification or a permitted fresh context is unavailable, report the capability blocker.",
            "Keep high-risk checks and separate-pass coverage in the original review evidence.",
            "Do not manufacture extra rounds or postpone baseline duties for a round's emphasis.",
            "The separate pass is not another correction round.",
            "Perform the checks that this change requires before you deliver the verdict.",
        ]:
            self.assertIn(text, result)
        self.assertNotIn("{{", result)
        self.assertNotIn("Reasoning Stufe", result)

    def test_reviewer_uses_original_sdlc_sequencing(self):
        """Static SOUL contract; upstream's read-order tension is not repaired here."""
        result = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        for text in [
            "Use the installed original `sdlc-review` for review entry, sequencing, per-round lenses, baseline duties, and native outcomes, with the team-specific routing refinement below.",
            "Keep its automatic dispatcher integration unchanged.",
            "Apply all baseline duties before every verdict, including acceptance evidence, relevant checks, and all prior requested changes.",
            "Treat the narrative as a claim, not evidence.",
            "Form your own assessment from the diff, surrounding code, callers, tests, and relevant project contracts.",
            "Resolve a conflict with the approved model or reasoning settings before relying on the affected verification.",
            "Preserve confirmed local overrides; do not change model or provider to repair a stale instruction.",
        ]:
            self.assertIn(text, result)
        self.assertNotIn("Read the task and latest handoff through", result)
        self.assertNotIn("as review lenses", result)
        for key in ('"review_outcome":"approved"', '"reviewer_checks":["<actual-check>"]',
                    '"reviewed_commit":"<exact-commit>"'):
            self.assertIn(key, result)
        self.assertIn("`kanban_comment`, then call `kanban_request_changes", result)
        self.assertIn('kanban_block(kind="capability"', result)

    def test_reviewer_customer_decision_route_refines_upstream_without_waiving_guards(self):
        """Rendered policy contract, not proof of upstream or live-agent compliance."""
        text = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        procedure = text.split("## Review procedure\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "For customer-decision questions, the team's Reviewer → Coder → Planner route takes precedence over conflicting upstream escalation guidance.",
            "Return the question to the Coder first through `kanban_request_changes`; only the Coder escalates it through the Planner.",
            "Keep genuine technical interruptions blocked until their cause is resolved, then recover unfinished review with its provenance.",
            "This routing refinement grants no permission to bypass runtime safeguards or required review checks.",
        ):
            self.assertIn(clause, procedure)
        self.assertIn("Keep its automatic dispatcher integration unchanged.", procedure)
        self.assertIn('kanban_block(kind="capability", reason=...)', text)
        self.assertIn('"reviewed_commit":"<exact-commit>"', text)

    def test_reviewer_avoids_failed_retries_and_redundant_evidence_work(self):
        """Static contract retains verification while removing proven waste paths."""
        result = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        for text in [
            "Inspect existing validation commands for included test and build phases before selecting checks.",
            "Rerun a check only when your own valid evidence does not already cover the change; a clearer summary is no reason to repeat it.",
            "Check existing runtime paths, inputs, and permitted access before starting a custom probe or review helper.",
            "After a deterministic argument or permission error, correct the call or use an existing permitted path before retrying.",
            "Do not repeat an unchanged failed call or bypass a native guard.",
            "Read complete large task records and logs locally; return only decision-relevant fields and necessary evidence to context.",
            "Preserve requirements, prior decisions, open findings, errors, and warnings.",
            "Run checks affected by changes or insufficient evidence; retain required independent checks and explicit final-state acceptance tests.",
        ]:
            self.assertIn(text, result)

    def test_card_output_contract_reaches_each_rendered_role(self):
        """Persistent card text stays concise without unsafe truncation."""
        for role in ("planner", "coder", "reviewer"):
            text = render_role(self.template(role), self.values(role), role)
            with self.subTest(role=role):
                self.assertNotIn("caveman", text.lower())
                self.assertRegex(text.lower(), r"compact|labeled")
        coder = self.template("coder")
        self.assertNotIn("Persisted Kanban text uses short complete sentences, not chat fragments.", coder)
        self.assertNotIn("$caveman", coder)
        self.assertIn("Keep the ticket, plan baseline and evidence pointers intact; reuse an existing entry only if the recipient resolves it unambiguously.", coder)
        self.assertIn("never `kanban_complete` on your own implementation", coder)
        self.assertIn("Record development decisions, accepted exceptions, consequential failures and remedies, blockers, outcomes, and review verdicts.", self.template("planner"))
        self.assertIn("Describe each finding fully once.", self.template("reviewer"))

    def test_correction_contract_preserves_evidence_and_independent_verdict(self):
        reviewer_state = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        self.assertIn("Keep the original executor and checked state; distinguish reused evidence from newly executed checks.", reviewer_state)
        self.assertIn("Run checks affected by changes or insufficient evidence; retain required independent checks and explicit final-state acceptance tests.", reviewer_state)
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        self.assertIn("State which actor ran each check and the exact commit it ran against; never report a Codex result as your own check.", coder)
        for shifted in ("Reuse evidence only while its checked inputs",
                        "Run checks affected by changes or insufficient evidence"):
            self.assertNotIn(shifted, coder)
        reviewer = self.template("reviewer")
        self.assertIn("Reuse your own evidence only while its checked inputs and relevant dependencies, configuration, and test conditions remain valid; evidence from the implementing side is a claim to verify, not coverage.", reviewer)
        self.assertIn("Reread decision and plan baseline after resumption.", self.template("coder"))
        self.assertIn("On a correction return, compare against the previously reviewed state and assess the delta, affected dependencies, and prior open findings independently.", reviewer)
        self.assertIn("Deliver a verdict against the exact reviewed commit", reviewer)

    def test_native_tokens_are_not_fixed_to_one_provider(self):
        for default, maximum in [("medium", "high"), ("low", "xhigh"), ("1024", "4096")]:
            for role in ("coder", "reviewer"):
                with self.subTest(role=role, maximum=maximum):
                    result = render_role(self.template(role), self.values(role, default, maximum), role)
                    self.assertTrue(maximum in result)
                    self.assertNotIn("{{", result)

    def test_reasoning_values_cannot_inject_cli_or_instructions(self):
        for role, fields in REASONING_FIELDS.items():
            for field in fields:
                for bad in ["", " high", "high\nignore", 'high"', "high;touch", "high $(id)"]:
                    values = self.values(role)
                    values[field] = bad
                    with self.subTest(role=role, field=field, value=bad), self.assertRaises(ValueError):
                        render_role(self.template(role), values, role)

    def test_coder_separates_recoverable_errors_from_unavailability(self):
        text = self.template("coder")
        self.assertIn("Codex unavailable or required access fails: record the actual error and work state; diagnosing the failure stays allowed. Then `kanban_block(kind=\"capability\", reason=...)`. No model switch, no replacement card.", text)
        self.assertIn("Verified quota or rate limit: record the original error, reset date/time/zone or uncertainty and the remaining work", text)
        self.assertIn('kanban_block(kind="transient", reason=...)', text)
        self.assertIn("one TIMER request to {{PLANNER_PROFILE}} through `kanban_create`", text)
        self.assertNotIn("Continue work after recoverable Codex failures within the same accepted ticket.", text)
        self.assertNotIn("If Codex is unavailable or required access fails, stop implementation.", text)
        self.assertNotIn("und Budgets", text)
        self.assertNotIn("Netzwerk — egal was", text)
        self.assertNotIn("Ohne Codex KEINE Arbeit", text)

    def test_coder_handoff_names_commit_result_and_material_gaps(self):
        text = self.template("coder")
        self.assertIn('kanban_request_review(summary=..., reviewer="{{REVIEWER_PROFILE}}")', text)
        self.assertIn("`Commit:` exact candidate commit or baseline", text)
        self.assertIn("`Result:` Codex-reported outcome", text)
        self.assertIn("`Risks / gaps:` unresolved issues", text)
        self.assertIn("never `kanban_complete` on your own implementation", text)
        self.assertIn('Check `ok: true` and `status: "review"`', text)
        self.assertIn("correct or escalate a failed handoff, and make no project changes until the native return", text)
        self.assertNotIn("Read back the Kanban status and reviewer assignment.", text)
        self.assertNotIn("Nach jedem `kanban_request_review`", text)

    def test_coder_routes_decisions_outside_its_mandate_to_planner(self):
        values = self.values("coder")
        values["PLANNER_PROFILE"] = "confirmed-planner"
        text = render_role(self.template("coder"), values, "coder")
        self.assertIn('kanban_block(kind="needs_input", reason=...)', text)
        self.assertIn("`kanban_comment` with `Question:`, `Why it matters:` and the paused work", text)
        self.assertIn("confirm the existing subscription wakes `confirmed-planner`", text)
        self.assertNotIn("through native `kanban_request_review`", text)
        self.assertIn("one TIMER request to confirmed-planner through `kanban_create`", text)
        self.assertNotIn("against the native profile registration", text)
        self.assertNotIn("setup record", text)
        self.assertIn("Reread decision and plan baseline after resumption.", text)
        missing = dict(values)
        del missing["PLANNER_PROFILE"]
        with self.assertRaises(ValueError):
            render_role(self.template("coder"), missing, "coder")
        for bad in ("Display Name", "other/profile", "wrong\nprofile"):
            with self.subTest(profile=bad), self.assertRaises(ValueError):
                render_role(self.template("coder"), dict(values, PLANNER_PROFILE=bad), "coder")
        self.assertNotIn("Budgetfragen", text)
        self.assertNotIn("Budgetfreigaben", text)

    def test_planner_renders_confirmed_workspace_and_separate_repository_roots(self):
        values = self.values("planner")
        values.update(PROJECT_DIR="/work/client's project",
                      REPOSITORY_ROOTS="Planning: /work/plans; implementation: /work/client's project/backend, /work/frontend")
        text = render_role(self.template("planner"), values, "planner")
        self.assertIn("`/work/client's project`", text)
        self.assertIn("`Planning: /work/plans; implementation: /work/client's project/backend, /work/frontend`", text)
        self.assertNotIn("setup record", text)
        self.assertIn("actual Git root", text)
        self.assertIn("`terminal.cwd`, board, and ticket bindings", text)
        for field in ("PROJECT_DIR", "REPOSITORY_ROOTS"):
            missing = dict(values)
            del missing[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                render_role(self.template("planner"), missing, "planner")
        for bad in ("relative/path", "~/work", "/work/../other", "/work//code", "/work/."):
            with self.subTest(path=bad), self.assertRaises(ValueError):
                render_role(self.template("planner"), dict(values, PROJECT_DIR=bad), "planner")

    def test_planner_preserves_scope_safeguards_without_budget_counter(self):
        text = self.template("planner")
        for obsolete in ("drei konservative Erweiterungen", "Budgeterweiterung", "Budgetausnahme", "ungenutztes Budget"):
            self.assertNotIn(obsolete, text)
        for preserved in (
            "Limit changes to the accepted goal.",
            "Do not derive requirements from merely hypothetical risks.",
            "Do not mute escalation or review messages to keep the project channel quiet.",
            "Do not reinitialize or nest Git in an existing repository.",
            "`grilling` takes precedence for requirement clarification.",
            "Board: `{{KANBAN_BOARD_NAME}}`",
        ):
            self.assertIn(preserved, text)

    def test_planner_renders_platform_repair_authorization_boundary(self):
        """Static rendered instruction contract, not a live agent-behavior test."""
        text = render_role(self.template("planner"), self.values("planner"), "planner")
        scope = text.split("## Evidence and scope\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn(
            "Agent platform or shared toolchain repairs require explicit customer inclusion in the approved assignment "
            "before planning, task creation or delegation.", scope)
        self.assertNotIn("You can resolve minor, locally correctable implementation details", text)
        self.assertIn(
            "Use only an authorized native one-time resume mechanism.", text)

    def test_planner_renders_safe_continuation_without_optional_platform_gate(self):
        """Static rendered instruction contract, not a live agent-behavior test."""
        text = render_role(self.template("planner"), self.values("planner"), "planner")
        scope = text.split("## Evidence and scope\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn(
            "If an existing authorized procedure allows safe continuation, do not make optional platform improvements prerequisites.", scope)
        self.assertIn("Never waive required safety or verification gates to save cost.", scope)
        self.assertIn("Start successors only after independent review reaches `done`.", text)

    def test_coder_checks_reported_obstacles_before_escalating(self):
        """The obstacle self-check belongs to Codex; the Coder routes the reported fact."""
        paragraph = "Check each obstacle that Codex reports against the concrete flow yourself. Separate a confirmed finding, an open verifiable question, and a hypothetical possibility."
        source = self.template("coder")
        self.assertEqual(source.count(paragraph), 0)
        rendered = render_role(source, self.values("coder"), "coder")
        self.assertEqual(rendered.count(paragraph), 0)
        self.assertIn("Question inside the approved implementation: send the fact back to Codex", rendered)

    def test_planner_checks_blocker_premises_before_adding_requirements(self):
        paragraph = "Check an actual Coder escalation for an overlooked in-scope solution before involving the customer."
        source = self.template("planner")
        self.assertEqual(source.count(paragraph), 1)
        rendered = render_role(source, self.values("planner"), "planner")
        self.assertEqual(rendered.count(paragraph), 1)

    def test_coder_owns_in_scope_decisions_and_shared_path_fixes(self):
        """Static rendered authority contract; not live decision-making evidence."""
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        for clause in (
            "Decide only what Codex cannot: accepted goal and contracts, interoperability, security, privacy, data integrity, permissions and cost.",
            "Several small decisions MUST NOT accumulate into an unapproved redesign.",
            "Apply existing requirements and customer decisions without asking again.",
            "give reasons and scope boundaries for declined findings",
        ):
            self.assertIn(clause, coder)
        for shifted in (
            "Resolve technical implementation questions within the accepted goal and constraints.",
            "Fix the cause within the assignment, including a shared code path when necessary.",
            "Treat suggested implementations and expected file lists as guidance unless explicitly binding.",
        ):
            self.assertNotIn(shifted, coder)
        self.assertNotIn("resolves missing requirements and architectural decisions", coder)

    def test_coder_codex_assignment_and_positive_documentation_replace_write_bans(self):
        text = render_role(self.template("coder"), self.values("coder"), "coder")
        for clause in (
            "Codex implements; only Codex CLI writes productive project code. You make the work proceed.",
            "record it on the card and resume Codex with it",
            "record the actual error and work state",
        ):
            self.assertIn(clause, text)
        for shifted in (
            "Maintain the project changelog.",
            "Use the project's established changelog convention and version grouping.",
            "Implement the ticket requirements with Codex.",
        ):
            self.assertNotIn(shifted, text)
        for obsolete in ("alone changes project files", "must not implement or patch project files yourself",
                         "Do not use another coding agent or direct Hermes edits as a fallback for Codex",
                         "including tests, scripts, configuration, and documentation"):
            self.assertNotIn(obsolete, text)

    def test_coder_progress_is_not_a_discretionary_attempt_or_timeout_budget(self):
        text = self.template("coder")
        self.assertIn("Do not repeat a failed approach unchanged", text)
        self.assertIn("Preserve explicit customer financial and resource caps, configured limits, provider quotas, operational permissions and native failure-loop guards.", text)
        for removed in (
            "Work until the acceptance criteria are met.",
            "Correct recoverable failures independently.",
            "Escalate the concrete obstacle when no justified next approach remains.",
            "Stop when the accepted result and required checks are complete.",
            "A corrected call, necessary follow-up, or valid resume needs no new start approval.",
            "Distinguish the foreground wait window from process termination and native stuck-worker protection.",
        ):
            self.assertNotIn(removed, text)
        self.assertNotIn("After three substantive", text)
        self.assertNotIn("State the same limit to Codex", text)
        self.assertNotIn("1800", text)

    def test_coder_harness_brake_keeps_scoped_test_execution_with_its_author(self):
        """Static contract: harness defects stop in a bounded stage, not a product rewrite."""
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        for clause in (
            "brief under 4 KB, pointing to the exact plan revision",
            "a failing harness is a setup defect, so direct Codex to fix its cause once",
            "After two rounds of harness-only findings, `kanban_block(kind=\"capability\", reason=...)` and record the defect, the command and the smallest next step.",
            "you create no cards",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, coder)
        for shifted in (
            "When the test is the deliverable, the executor that writes it runs it against the running page",
            "A prompt that forbids the test run produces blind test code.",
            "the reference owns selector derivation and the isolation-checker limit",
            "use a Hermes subagent only when the work needs Hermes tools",
            "When harness work occurred, add `Harness:`",
        ):
            self.assertNotIn(shifted, coder)
        self.assertIn("only Codex CLI writes productive project code", coder)
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        self.assertIn("When a ticket's environment is itself under construction, cut a separate card for it; a product card never carries an open environment defect.", planner)

    def test_wait_window_matches_the_configured_terminal_timeout(self):
        """Contract: the role text carries the profile's exact wait window.

        The Maker renders the SOUL and writes `terminal.timeout` in the same run; a pointer
        ("the configured window") is not resolvable by the role. Lauf 10 showed both roles
        polling in 45–900 s windows despite the profile value.
        """
        setup = (ROOT / "references/setup.md").read_text()
        windows = re.findall(r"config set terminal\.timeout (\d+)", setup)
        self.assertEqual(len(windows), 1, "setup.md must set exactly one terminal.timeout value")
        settings = MANIFEST.get("settings", {})
        self.assertEqual(set(settings), {"planner", "coder", "reviewer"})
        for role, values in settings.items():
            expected_keys = {"kanban.auto_subscribe_on_create"}
            if role != "planner":
                expected_keys.update(("terminal.timeout", "timeouts.tools.sequential_call", "timeouts.tools.concurrent_batch"))
            self.assertEqual(set(values), expected_keys)
            for key, value in values.items():
                self.assertRegex(setup, rf'(?m)^hermes -p "\$PROFILE" config set {re.escape(key)} {json.dumps(value)}$')
            self.assertIs(values["kanban.auto_subscribe_on_create"], False)
        window = windows[0]
        for role in ("coder", "reviewer"):
            text = render_role(self.template(role), self.values(role), role)
            with self.subTest(role=role):
                self.assertIn(f"`timeout={window}`", text)
                self.assertIn("A `timeout` status reports an elapsed window; the run continues.", text)
                self.assertNotIn("15000", text)
                self.assertNotIn("28800", text)
        reviewer = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        self.assertEqual(len(reviewer.encode()), 19982)
        self.assertEqual(len(reviewer.splitlines()), 120)

    def test_worker_wait_cap_and_card_hang_cap_are_recipe_level(self):
        setup = (ROOT / "references/setup.md").read_text()
        self.assertIn("For the Coder and Reviewer profiles only, set the wait window and the tool-call deadline as configuration", setup)
        self.assertIn('hermes -p "$PROFILE" config set terminal.timeout 14400', setup)
        self.assertIn('hermes -p "$PROFILE" config set timeouts.tools.sequential_call 15000', setup)
        self.assertIn('hermes -p "$PROFILE" config set timeouts.tools.concurrent_batch 15000', setup)
        self.assertIn('hermes -p "$PROFILE" config get terminal.timeout', setup)
        self.assertIn('hermes -p "$PROFILE" config get timeouts.tools.sequential_call', setup)
        self.assertIn('hermes -p "$PROFILE" config get timeouts.tools.concurrent_batch', setup)
        self.assertIn("the tool deadline MUST exceed the wait window", setup)
        self.assertIn("A `wait` returns the moment the process exits, so the window is an upper bound, never a sleep.", setup)
        self.assertIn("read at runtime from `TERMINAL_TIMEOUT` in the worker process, which falls back to 180 s", setup)
        self.assertIn("the Coder card's 8 h `--max-runtime` is what makes a 14400 s wait effective", setup)
        self.assertNotIn("15000", render_role(self.template("coder"), self.values("coder"), "coder"))
        update = (ROOT / "references/update.md").read_text()
        apply_section = update.split("## Activity and application", 1)[1]
        self.assertIn("Reconcile the profile settings", apply_section)
        self.assertLess(apply_section.index("Apply the reviewed proposal"),
                        apply_section.index("Reconcile the profile settings"))
        inspect_section = update.split("## Prepare and review one team", 1)[1].split("## Planner Kanban tools", 1)[0]
        self.assertNotIn("Reconcile `terminal.timeout`", inspect_section)
        release = (ROOT / "skills/brownfield-feature-planning/references/kanban-phase-release.md").read_text()
        self.assertIn("Give every Coder card `--max-runtime 8h`; it caps the whole worker run for dispatcher recovery, not the work budget.", release)
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        self.assertIn("Create and release the cards through Brownfield's phase release procedure; it owns the worker-run hang cap and the native runtime fields.", planner)
        self.assertNotIn("Give every Coder card `--max-runtime 8h`", planner)

    def test_full_suite_runs_once_on_the_final_candidate(self):
        """Test strategy belongs to Codex; the Planner still names the verification target."""
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        self.assertNotIn("Interim candidates get `check` and the selected test only.", coder)
        self.assertNotIn("Run the full suite once, on the final candidate", coder)
        self.assertIn("no test replay", coder)
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        self.assertIn("Name the final candidate commit as the verification target, not an interim state.", planner)

    def test_project_binding_owns_hermes_md_and_isolates_local_inputs(self):
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        for clause in (
            "The project's `HERMES.md` describes only the local installation.",
            "It is yours: compare its board and workspace entries with the card binding, rewrite it whenever they differ, and record the correction on the card.",
            "Do not ask the customer about this file and do not plan against a stale binding.",
        ):
            self.assertIn(clause, planner)
        coder = render_role(self.template("coder"), self.values("coder"), "coder")
        for clause in (
            "A local input the project's development entrypoint rejects stays in place: have Codex verify in a clean detached worktree at the candidate commit, and never delete, rewrite or mask it.",
            "you create no cards",
        ):
            self.assertIn(clause, coder)
        self.assertIn("Planner write authority includes the project's `HERMES.md`.", (ROOT / "references/setup.md").read_text())

    def test_reviewer_returns_questions_to_coder_without_inventing_defects(self):
        text = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        for clause in (
            "Return defects, missing evidence, questions, and requirement conflicts to the Coder on the same ticket.",
            "A question is not automatically a proven defect.",
            "Only the Coder escalates an unresolved customer decision through the Planner.",
            "Assess an explanation without requiring a project edit or an empty commit.",
            "A Coder answer or customer decision does not itself approve the implementation; it closes the finding it answers, and the implementation still needs its own evidence.",
            "Successful review completes the ticket directly; DONE has no return to the Coder.",
            "Respect the Coder's in-scope implementation discretion.",
        ):
            self.assertIn(clause, text)
        self.assertNotIn("Escalate a real requirement conflict to the Planner", text)
        self.assertIn('kanban_comment(task_id=..., body=...)', text)
        self.assertIn("resume it for corrections, failures and Reviewer returns", self.template("coder"))

    def test_reviewer_preserves_external_permission_limits_and_ordinary_checks(self):
        text = self.template("reviewer")
        for clause in (
            "Independent review grants no additional external-action permission.",
            "An already-consumed one-shot allowance does not renew for review.",
            "Reuse valid evidence or return an unpermitted evidence gap to the Coder.",
            "Run ordinary checks already covered by the assignment without new approval.",
            "Use internal Codex review helpers only for a concrete risk or evidence gap.",
        ):
            self.assertIn(clause, text)

    def test_planner_screens_blockers_and_resumes_through_state_appropriate_route(self):
        text = render_role(self.template("planner"), self.values("planner"), "planner")
        for clause in (
            "Record an overlooked solution and resume the Coder without a customer round.",
            "For a genuine customer-owned decision, discuss it in Mattermost and record the sufficient answer and scope on the ticket.",
            "Resume affected work without another start request when that answer permits continuation.",
            'kanban_comment(task_id=..., body=...)',
            'kanban_unblock(task_id=..., board=...)',
            "For automatic triage, use the installed `scripts/recover-triage` launcher under the recovery reference's checks.",
            "Triage means blocked work; never deliberately send work there.",
            "The Mattermost wake is not an active Reviewer run.",
            "Verify recipient, phase, parent gates, and adoption of the applicable baseline.",
        ):
            self.assertIn(clause, text)
        self.assertNotIn("ESCALATE_PLAN", text)
        self.assertNotIn("kanban_request_changes(reason=...)", text)

    def test_planner_amends_binding_baselines_and_closes_from_existing_results(self):
        text = self.template("planner")
        for clause in (
            "Distinguish binding requirements and architectural constraints from implementation suggestions.",
            "Expected file lists are guidance unless explicitly marked as hard boundaries.",
            "Assign each acceptance criterion to an implementation ticket and its existing independent Reviewer.",
            "Place combined-behavior checks in the phase where integrated behavior becomes available.",
            "Maintain the amended versioned plan after the required customer decision.",
            "Update affected current and future ticket bindings before release.",
            "Preserve already-reviewed history.",
            "When the last required ticket is DONE, confirm the required plan tickets completed and send a short Mattermost customer report.",
            "Name only what deviated from the plan: unplanned decisions, found gaps, reported test limits, carried limitations.",
            "Do not restate planned steps or successful checks. State separately what publication still requires.",
        ):
            self.assertIn(clause, text)

    def test_compression_preserves_authority_evidence_owner_and_exception(self):
        cases = (
            ("planner", "Ask the customer to confirm the implementation branch and start commit", "the customer"),
            ("planner", "explicit customer authorization to the confirmed remote and branch", "to the confirmed remote and branch"),
            ("coder", "`Checks:` performed, reused, failed or unrun", "or unrun"),
            ("coder", "never report a Codex result as your own check", "your own"),
            ("reviewer", "further aliases, routes, or encodings of an already-reported observation class", "already-reported"),
        )
        for role, clause, qualifier in cases:
            with self.subTest(role=role, qualifier=qualifier):
                rendered = render_role(self.template(role), self.values(role), role)
                self.assertIn(clause, rendered)
                mutated = rendered.replace(clause, clause.replace(qualifier, ""))
                self.assertNotIn(clause, mutated)

    def test_compact_contract_reaches_each_writer_without_external_style_load(self):
        for role in MANIFEST["role_templates"]:
            with self.subTest(role=role):
                rendered = render_role(self.template(role), self.values(role), role)
                self.assertNotIn("caveman", rendered.lower())
                self.assertRegex(rendered.lower(), r"compact|labeled")
        for role in ("planner", "reviewer"):
            with self.subTest(role=role):
                rendered = render_role(self.template(role), self.values(role), role)
                self.assertIn("Preserve requirements, conditions, open findings, and necessary evidence without a fixed character limit.", rendered)
                self.assertIn("Reference an existing entry only if the recipient can retrieve it unambiguously.", rendered)
        coder = self.template("coder")
        self.assertIn("Compact technical English for the team, exact identifiers and quoted values; distinguish implemented, tested, independently reviewed and approved.", coder)
        for label in ("Goal:", "Scope:", "Constraints:", "Evidence:", "Acceptance:", "Verify:"):
            self.assertNotIn(label, coder)
        contract = (ROOT / "templates/team-codex-AGENTS.md").read_text()
        for label in ("Change:", "Checked:", "Open:"):
            self.assertIn(label, contract)
        self.assertIn("Record one failing run of a new test before the production change.", contract)
        self.assertIn("For persisted value-set, enum, schema or outbound-mapping changes, verify stored data and every export path.", contract)
        self.assertNotIn("caveman", contract.lower())
        self.assertIn("sdlc-review", self.template("reviewer"))

    def test_cac_delivery_precedes_personalization_and_role_readback_follows_write(self):
        setup = (ROOT / "references/setup.md").read_text()
        delivery = setup.index("integrations.md#team-codex-instructions")
        write = setup.index("write `soul_text` only to the confirmed role home's `SOUL.md`.")
        readback = setup.index("6. **Read back every target.**", write)
        self.assertLess(delivery, write)
        for clause in ("default/max values and process binding", "compact exchanges", "task/resume", "effective sources"):
            self.assertIn(clause, setup[readback:])
        self.assertNotIn("caveman", setup.lower())

    def test_ticket_reporting_keeps_failures_without_success_catalogues(self):
        reviewer_text = self.template("reviewer")
        self.assertIn("Report successful required checks as `Tests passed`", reviewer_text)
        self.assertIn("Name failed, skipped, unavailable, or incomplete required checks and their consequence.", reviewer_text)
        coder_text = self.template("coder")
        self.assertIn("`Open:` failures, unrun checks and material limits", coder_text)
        self.assertNotIn("Report successful required checks as `Tests passed`", coder_text)
        for role, text in (("coder", coder_text), ("reviewer", reviewer_text)):
            with self.subTest(role=role):
                self.assertNotIn("the risk class, and the reasoning level used", text)
                self.assertNotIn("For high-risk verdicts report:", text)
        release = (ROOT / "skills/brownfield-feature-planning/references/kanban-phase-release.md").read_text()
        self.assertIn('Keep criteria and implementation context concise.', release)
        self.assertIn('Use the authoritative accepted plan for excerpts.', release)
        self.assertIn('binding constraints, and accepted task-specific exceptions.', release)
        self.assertNotIn("implementer-only harness instructions", release)
        self.assertNotIn("Record the verified graph checkpoint on the first phase card", release)

    def test_planner_story_and_card_contract_survives_rendering(self):
        """Static authored instructions, not a live Planner decomposition trial."""
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        for clause in (
            "Decompose by actor, desired behaviour, and benefit, with observable, independently verifiable outcomes.",
            "Trace necessary foundations to the stories they enable.",
            "Do not impose one story per phase or ticket.",
            "Use a concise actor-behaviour-benefit sentence as each title, not a technical task label.",
            "For technical prerequisites, name the real beneficiary and enabling story; do not invent user actions or benefits.",
            "Outcome/context beyond the title, observable criteria, affected interfaces and binding limits, verification, dependencies and exact plan path/phase/repository roots/commit",
            "Make the card understandable without opening the full plan.",
            "Keep excerpts aligned with the authoritative accepted plan; do not repeat the whole plan.",
            "Distinguish binding requirements and architectural constraints from implementation suggestions.",
            "Leave execution-time technical decisions within the accepted goal and constraints to Example.",
            "Set assignee, workspace, dependencies, and required runtime fields through the Kanban tools",
            "actor-behaviour-benefit",
            "Clarity takes precedence over word or line limits.",
            "obtain explicit plan acceptance before creating tickets.",
        ):
            self.assertIn(clause, planner)
        self.assertNotIn("{{", planner)
        release = (ROOT / "skills/brownfield-feature-planning/references/kanban-phase-release.md").read_text()
        for text in (planner, release):
            for obsolete in (
                "Keep requirements, acceptance criteria, files, and commit boundaries in that plan instead of copying them.",
                "Write a short goal and the exact plan/phase reference instead of copying phase text.",
                "Bind tickets to the exact accepted plan and phase instead of copying requirements or routine procedures.",
            ):
                self.assertNotIn(obsolete, text)


    def test_planner_synthesis_carries_domain_context_and_test_seams(self):
        """Static rendered contract; not a live planning or prototype exercise."""
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        workflow = planner.split("## Planning workflow\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "Apply glossary vocabulary to plans, specifications, and ticket titles/descriptions, even without active domain modelling.",
            "Respect relevant accepted ADRs in those outputs.",
            "Read existing glossaries, context maps, relevant ADRs with their acceptance status, and document conventions before writing.",
            "Mark unaccepted ADRs as proposed; writing one does not accept it.",
            "A glossary defines vocabulary, not specifications or acceptance requirements.",
            "Briefly state the user's problem and proposed user-visible solution before technical detail.",
            "Identify verification interfaces and explain their fit.",
            "Prefer existing behavior-facing test seams at the highest useful level.",
            "Retain necessary lower-level and risk-based checks.",
            "Name analogous existing tests as implementation guidance where available; otherwise use existing verification tools without inventing references.",
            "Record meaningful, easily misunderstood out-of-scope boundaries when needed.",
            "If a prototype clarified a decision, carry that decision into the plan.",
            "Retain only a minimal decision-rich state model, schema, or type snippet when more precise than prose; note its prototype origin.",
            "For broad mechanical changes, use Brownfield's conditional Expand–Migrate–Contract planning procedure.",
            "Do not repeat settled questions.",
            "Include relevant accepted glossary and ADR state in that baseline; bind exact paths and commits for separate records.",
            "obtain explicit plan acceptance before creating tickets.",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, workflow)
        self.assertIn("Briefly state the user's problem", workflow)
        self.assertLess(workflow.index("Briefly state the user's problem"), workflow.index("Write a phase-based plan"))
        self.assertIn("Leave execution-time technical decisions within the accepted goal and constraints to Example.", planner)
        for excluded in ("ideal number is one", "Check with the user that these seams", "ready-for-agent",
                         'skill_view(name="to-spec")', 'skill_view(name="to-tickets")'):
            self.assertNotIn(excluded, planner)
        for name in ("to-spec", "to-tickets"):
            self.assertNotIn(name, MANIFEST["upstream_components"])
            self.assertNotIn(name, MANIFEST["own_skills"])
            self.assertFalse((ROOT / "skills" / name).exists())
            self.assertFalse(any(path.endswith("/" + name) for component in MANIFEST["upstream_components"].values()
                                 for path in component.get("subpaths", [])))

    def test_selected_design_checks_stay_in_existing_conditional_workflow(self):
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        workflow = planner.split("## Planning workflow\n", 1)[1].split("\n## ", 1)[0]
        design = workflow.split("For relevant module/interface choices during design:", 1)[1].split("\n3. ", 1)[0]
        for clause in (
            "Identify everything callers must know: invariants, ordering, failure modes, and required configuration.",
            "Check whether the module encapsulates complexity or merely passes it through.",
            "Imagine removing the abstraction: would callers inherit its complexity?",
            "Justify proposed variability or interchangeable implementations from present needs.",
            "Use these checks within existing design work, not a new architecture phase or approval gate.",
        ):
            self.assertIn(clause, design)
        self.assertEqual(re.findall(r"^(\d+)\. ", workflow, re.M), [str(i) for i in range(1, 12)])
        self.assertNotIn('skill_view(name="codebase-design")', planner)
        self.assertNotIn("codebase-design", MANIFEST["upstream_components"])

    def test_cac_migration_requires_companion_readback_not_only_file_application(self):
        text = (ROOT / "references/update.md").read_text().split("## CAC migration", 1)[1].split("\n## ", 1)[0]
        for clause in ("no-op file proposals", "preserve", "historical tickets", "pending", "skills.auto_load", "PONYTAIL_DEFAULT_MODE=full"):
            self.assertIn(clause.lower(), text.lower())
        self.assertLess(text.index("**Stage CAC**"), text.index("**Apply files"))

    def test_nonplaceholder_bytes_preserved(self):
        for role in MANIFEST["role_templates"]:
            source = self.template(role)
            values = self.values(role)
            output = render_role(source, values, role)
            expected = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: values[m[1]], source)
            self.assertTrue(expected == output, role)


class PlannerKanbanToolsetTests(unittest.TestCase):
    """Static recipe/readback contracts; no live profile or model execution."""

    def test_new_planner_explicitly_enables_native_kanban_on_each_surface(self):
        setup = (ROOT / "references/setup.md").read_text()
        configuration = setup.split("## 3. ", 1)[1].split("\n## 4. ", 1)[0]
        for platform in ("cli", "mattermost", "api_server"):
            with self.subTest(platform=platform):
                enable = f'hermes -p "$PLANNER" tools enable kanban --platform {platform}'
                readback = f'hermes -p "$PLANNER" tools list --platform {platform}'
                self.assertIn(enable, configuration)
                self.assertIn(readback, configuration)
                self.assertLess(configuration.index(enable), configuration.rindex(readback))
        for clause in (
            "Kanban is default-off",
            "Desktop/TUI use `cli`",
            "OpenAI-compatible WebUI calls use `api_server`",
            "Before enabling, capture native tool selections per platform",
            "Preserve unrelated enabled and disabled tools",
            "Compare complete before/after selections and suppression entries",
            "Never replace `platform_toolsets` or root `toolsets` with a Kanban-only list",
            "such as clearing a `no_mcp` sentinel",
            "Keep native Kanban guards, the single active task, and the fixed independent Reviewer unchanged.",
        ):
            self.assertIn(clause, configuration)

    def test_existing_team_updates_require_separate_authorized_kanban_reconciliation(self):
        update = (ROOT / "references/update.md").read_text()
        self.assertIn("## Planner Kanban tools\n", update)
        section = update.split("## Planner Kanban tools\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "every requested team update, including same-version and no-op file updates",
            "setup.md#planner-kanban-tools",
            "The file helper does not enable tools",
            "Include missing Planner tool selections in the complete update scope",
            "Obtain authorization before changing native configuration",
            "Back up the affected configuration and native tool selections",
            "Recheck for concurrent drift before enabling",
            "Preserve unrelated enabled and disabled tools",
            "pending",
            "files updated; team update incomplete",
        ):
            self.assertIn(clause, section)
        handoff = update.split("## Verify and hand off\n", 1)[1]
        self.assertIn("#planner-kanban-tools", handoff)
        preparation = update.split("## Prepare and review one team\n", 1)[1]
        self.assertLess(preparation.index("Inspect [Planner Kanban tools](#planner-kanban-tools)"),
                        preparation.index("references/update_team.py plan"))

    def test_setup_readback_requires_kanban_availability_not_only_board_settings(self):
        verification = (ROOT / "references/verification.md").read_text()
        self.assertIn("- Planner Kanban tools:", verification)
        row = next(line for line in verification.splitlines()
                   if line.startswith("- Planner Kanban tools:"))
        for clause in (
            "`cli`", "`mattermost`", "`api_server`", "tools list", "enabled",
            "agent.disabled_toolsets", "unrelated enabled/disabled selections",
            "setup.md#planner-kanban-tools", "This checks configuration only.",
            "Do not create tasks or make model calls to test adoption by running conversations.",
        ):
            self.assertIn(clause, row)


class ReviewerEquipmentTests(unittest.TestCase):
    """Static package contracts; no target integration or model calls."""

    template = ReasoningContractTests.template
    values = ReasoningContractTests.values

    def test_default_equipment_retains_other_roles_and_sdlc(self):
        expected = {
            "brownfield-feature-planning": {"hermes": ["planner"]},
            "build-evidence": {"hermes": ["reviewer"], "codex": ["team-codex"]},
            "diagnosing-bugs": {"codex": ["team-codex"]},
            "minimal-change-engineering": {"hermes": ["planner"]},
            "plan-versioning-semver": {"hermes": ["planner"], "codex": ["team-codex"]},
            "prototype": {"hermes": ["planner"]},
            "retro": {"hermes": ["planner"]},
            "devteam-cleanup": {"hermes": ["planner"]},
            "screenshot-to-code": {"hermes": ["planner"], "codex": ["team-codex"]},
        }
        self.assertEqual({name: item["targets"] for name, item in MANIFEST["own_skills"].items()}, expected)
        upstream = MANIFEST["upstream_components"]
        for name in ("graphify", "codebase-memory"):
            self.assertEqual(upstream[name]["targets"], {
                "hermes": ["planner", "reviewer"], "codex": ["team-codex"],
            })
        self.assertEqual(upstream["sdlc-review"]["targets"], {"hermes": ["reviewer"]})
        self.assertEqual(upstream["sdlc-review"]["subpaths"], ["skills/devops/sdlc-review"])
        for name, item in MANIFEST["own_skills"].items():
            self.assertTrue((ROOT / item["skill_path"]).is_file(), name)
        self.assertIn("Use the installed `sdlc-review` checklist.", self.template("reviewer"))

    def test_owned_retro_delivery_and_collision_contract(self):
        item = MANIFEST["own_skills"]["retro"]
        self.assertEqual(item["status"], "included")
        self.assertEqual(item["targets"], {"hermes": ["planner"]})
        self.assertEqual(item["transport"], {"SKILL.md": "SKILL.md"})
        self.assertNotIn("retro", MANIFEST["upstream_components"])
        for key in ("skill_path", "license_path", "notice_path"):
            self.assertTrue((ROOT / item[key]).is_file(), key)
        inventory = {path.relative_to(ROOT).as_posix()
                     for path in (ROOT / "skills/retro").rglob("*") if path.is_file()}
        self.assertTrue(inventory.issubset(MANIFEST["files"]))
        self.assertIn("references/test_retro.py", MANIFEST["files"])
        sources = (ROOT / "references/upstream-sources.md").read_text()
        self.assertIn('id="own-retro"', sources)
        self.assertIn("native command registry and all resolved skill candidates", sources)
        self.assertIn("resolve any unrelated same-name skill or built-in command with the user before writing", sources)
        self.assertIn("Read back one unambiguous owned `retro` and its complete reference", sources)
        self.assertIn("Do not execute a retrospective as an installation test.", sources)

    def test_english_contract_at_each_consumer(self):
        for role in ("planner", "coder", "reviewer"):
            text = render_role(self.template(role), self.values(role), role)
            with self.subTest(role=role):
                self.assertNotIn("TAS", text)
                self.assertNotIn("user's requested language", text)
                if role == "coder":
                    self.assertNotIn("## Communication", text)
                    self.assertIn("Compact technical English for the team, exact identifiers and quoted values; distinguish implemented, tested, independently reviewed and approved.", text)
                    continue
                communication = text.split("## Communication\n", 1)[1].split("\n## ", 1)[0]
                self.assertNotIn("caveman", communication.lower())
                if role == "planner":
                    self.assertIn("In customer messages, use their language", communication)
                    self.assertIn("Write internal role communication, tickets, handoffs, findings, technical project docs and agent instructions in English.", communication)
                else:
                    self.check_agent_only_language(communication)
                self.assertIn("Preserve exact identifiers, quotations, error messages and deliberately localized product text.", text)
        codex = (ROOT / "templates/team-codex-AGENTS.md").read_text()
        self.check_agent_only_language(codex)
        self.assertIn("Preserve exact identifiers, quotations, error messages and deliberately localized product text.", codex)
        for relative in ("SKILL.md", "references/setup.md"):
            text = (ROOT / relative).read_text()
            with self.subTest(source=relative):
                self.assertIn("English for development communication and artifacts", text)
                self.assertIn("deliberately localized product text", text)
                self.assertNotIn("user's or project's language", text)
                self.assertNotIn("follows the user or project setting", text)

    def check_agent_only_language(self, text):
        self.assertNotIn("human reader's language", text)
        self.assertIn("Write all communication and artifacts in technical English for the team, not as customer-facing prose.", text)

    def test_reviewer_removes_graph_exception_without_replacing_review_policy(self):
        source = self.template("reviewer")
        text = render_role(source, self.values("reviewer"), "reviewer")
        for candidate in (source, text):
            procedure = candidate.split("## Review procedure\n", 1)[1].split("\n## ", 1)[0]
            self.assertNotRegex(procedure.lower(), r"\b(?:graphs?|graphify|codebase-memory)\b")
            self.assertEqual(re.findall(r"^(\d+)\. ", procedure, re.M),
                             [str(i) for i in range(1, 12)])
            self.assertIn("Form your own assessment from the diff, surrounding code, callers, tests, and relevant project contracts.", procedure)
            self.assertIn("Verify acceptance criteria and project invariants.", procedure)
        self.assertNotIn("Use the approved structural analysis integration", text)
        self.assertNotIn("minimal-change-engineering", text)
        self.assertNotIn("screenshot-to-code", text)
        self.assertNotIn("project-lib-versioning", text)
        self.assertIn("Use the approved structural analysis integration and original skill.", self.template("planner"))
        self.assertNotIn("analysis integration", self.template("coder"))
        self.assertNotIn("structural analysis", self.template("coder"))

    def test_scope_library_ui_and_finding_contracts_reach_reviewer(self):
        text = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        for clause in (
            "Flag unrelated scope or unnecessary complexity when it causes concrete risk or violates accepted requirements.",
            "Do not demand a smaller diff or alternative design solely by preference.",
            "For changed project libraries, verify SemVer and release policy against accepted changes and baseline.",
            "Check affected consumer dependency chains, effective artifact resolution and relevant builds/tests.",
            "Require no further bump once the intended step is met.",
            "For visual acceptance, independently view the specified source and actual render at the reviewed state.",
            "Compare relevant viewports, zoom/DPR, source page/crop, data, fonts, content, layout, typography, assets and required interactions/accessibility under comparable conditions.",
            "Respect accepted deviations and scope.",
            "Record visual evidence and gaps. Build success, DOM text or an image path alone cannot prove visual acceptance.",
            "Account for every prior open finding before approval.",
            "Ground findings in `At:` location, `When / observed:` failure condition and observation, `Correct outcome:` required correction, `Impact:` and `Evidence:`.",
            "Cite references for security findings. Give the rationale for architectural disagreements.",
            "If a finding's technical reason is unclear, explain it briefly.",
            "Clarity takes precedence over word or line limits.",
            "Distinguish observed defects, unverified risks, and optional improvements.",
        ):
            self.assertIn(clause, text)
        self.assertNotIn("Write one finding per line.", text)
        self.assertNotIn("onboarding findings", text.lower())

    def test_equipment_recipes_use_positive_assignments(self):
        analysis = (ROOT / "references/code-analysis.md").read_text()
        self.assertIn("| Planner and Reviewer | `graphify/skill-claw.md`", analysis)
        self.assertIn("| Planner and Reviewer | `skills/codebase-memory/SKILL.md`", analysis)
        self.assertIn("# Run for Planner and Reviewer with their respective ROLE_HOME.", analysis)
        self.assertNotIn("Jede Hermes-Rolle", analysis)
        sources = (ROOT / "references/upstream-sources.md").read_text()
        for name, targets in (
            ("minimal-change-engineering", "Hermes Planner"),
            ("plan-versioning-semver", "Planner and Team-Codex"),
            ("screenshot-to-code", "Planner and Team-Codex"),
        ):
            row = next(line for line in sources.splitlines() if "]" in line and f"[{name}]" in line)
            self.assertTrue(row.endswith("| " + targets + " |"), row)
        self.assertNotIn("project-lib-versioning", sources)
        self.assertNotIn('id="own-lib-versioning"', sources)
        for component in ("codebase-memory", "graphify"):
            row = next(line for line in sources.splitlines() if f'id="{component}"' in line)
            self.assertTrue(row.endswith("| Planner, Reviewer and Team-Codex |"), row)
        for relative in ("references/code-analysis.md", "references/integrations.md",
                         "references/setup.md", "references/native-workflow.md", "references/verification.md"):
            text = (ROOT / relative).read_text()
            with self.subTest(source=relative):
                self.assertIn("Planner, Reviewer and Team-Codex", text)
                for obsolete in ("Reviewer receives neither", "Do not install it in Reviewer by default",
                                 "Do not install analysis components in Reviewer by default",
                                 "no default Reviewer integration", "Reviewer has no default analysis",
                                 "Preserve existing local Reviewer adaptations"):
                    self.assertNotIn(obsolete, text)

    def test_retirement_scope_is_general_and_identity_resolved(self):
        """Prose contract only; this does not execute a target retirement."""
        update = (ROOT / "references/update.md").read_text()
        self.assertIn("## Required skill retirement\n", update)
        self.assertNotIn("## Required Reviewer skill retirement (1.1.22)", update)
        section = update.split("## Required skill retirement\n", 1)[1].split("\n## ", 1)[0]
        for state in ("pristine", "locally-modified", "extra-files", "indeterminate", "absent"):
            with self.subTest(state=state):
                self.assertIn(f"| `{state}` |", section)
        expected = ("minimal-change-engineering", "screenshot-to-code")
        for name in expected:
            item = MANIFEST["own_skills"].get(name) or MANIFEST["upstream_components"][name]
            self.assertNotIn("reviewer", item["targets"]["hermes"])
            self.assertIn(f"`{name}`", section)
        self.assertNotIn("project-lib-versioning", MANIFEST["own_skills"])
        self.assertNotIn("project-lib-versioning", section)
        for clause in (
            "It reports every candidate in the reviewed proposal with its role, identity, resolved root, managed targets, and local state.",
            "`update_team.py` deletes nothing.",
            "A skill the team created itself is never a candidate, and neither is a file the Maker does not manage.",
            "A candidate is one retired skill tree, or one retired file inside a tree that stays assigned.",
            "is the first instance of this rule, not a separate mechanism; a pending one resumes as an ordinary candidate.",
            "Resolve each identity against the [manifest](../manifest.json)",
            "never remove it from a guess",
            "Keep the native `sdlc-review` skill and its automatic integration unchanged.",
            "Preserve CBM/Graphify skills and bindings; restore the selected Reviewer integration through the approved upstream companion update.",
            "Preserve shared runtimes, caches, indices, MCP entries, hooks, and unrelated integrations; do not copy retired methods into SOUL or other skills.",
            "Keep every other adaptation and every Planner, Coder and Team-Codex asset.",
            "back up outside all native discovery roots, then remove",
            "removal needs a separate decision for that exact candidate",
        ):
            self.assertIn(clause, section)

    def test_retirement_requires_preapply_pending_state_and_verified_resume(self):
        update = (ROOT / "references/update.md").read_text()
        self.assertIn("## Required skill retirement\n", update)
        section = update.split("## Required skill retirement\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "Before invoking `apply`, capture the installed package version and exact Maker commit",
            "Save the pre-update version, target release/commit, and retirement status `pending`",
            "Read back this private record before file application.",
            "Run the pending retirement after successful file application and before reporting a complete team update.",
            "Treat already absent skills as successful no-ops after native readback.",
            "Keep failed or interrupted retirement `pending`, with the concrete blocker and next action.",
            "If retirement is withheld or fails, report `files updated; team update incomplete`.",
        ):
            self.assertIn(clause, section)
        self.assertIn("Before file application, complete the pre-apply record and approval steps", update)
        procedure = section.split("\n1. **", 1)[1].split("\nThe file-updater rollback", 1)[0]
        steps = re.findall(r"(?:^|\n)[1-5]\. \*\*([^*]+)\*\*(.*?)(?=\n[1-5]\. \*\*|\Z)",
                           "1. **" + procedure, re.S)
        self.assertEqual([title for title, _ in steps], [
            "Before file application:", "Read-only discovery:", "Approve the full update scope once:",
            "After successful file application:", "Verify and persist the result:",
        ])
        self.assertIn("Before invoking `apply`, capture the installed package version and exact Maker commit", steps[0][1])
        self.assertIn("retirement status `pending`", steps[0][1])
        preflight = steps[1][1]
        for clause in (
            "Read the proposal's obsolete entries and resolve each candidate's root, managed targets, state, and findings",
            "Keep this discovery strictly read-only.",
            "Do not remove trees or change exclusions or bindings during discovery.",
            "Record every unmanaged file in a candidate tree and every candidate the record does not manage.",
            "determine the supported role-specific exclusion or unbinding from the installed interface without applying it.",
            "Record the concrete role-specific obsolete bindings for scope approval.",
        ):
            self.assertIn(clause, preflight)
        self.assertNotRegex(preflight, r"(?im)^\s*(?:If [^\n]*, )?(?:use|apply|reconcile|remove|exclude|unbind)\b")
        approval = steps[2][1]
        self.assertIn("Include the exact `pristine` candidates, their resolved paths and backup destinations", approval)
        self.assertIn("Include the complete-tree backups, native readbacks, and the concrete role-specific obsolete bindings from that inventory.", approval)
        self.assertIn("add the approved exact reconciliation scope to the existing private record before file application", approval)
        postapply = steps[3][1]
        ordered = (
            "Run the pending retirement after successful file application",
            "Save every candidate's complete local tree and affected role-specific bindings",
            "Compare the complete backup inventory and file bytes/hashes with the source before removal.",
            "Save backup location, source inventory, verification, and unaffected-role inventories",
            "Continue only if file application, the complete backup, and backup comparison succeeded.",
            "Recheck the inspected source bytes and bindings immediately before any removal, exclusion, or binding change; stop on concurrent drift.",
            "Remove only the verified `pristine` candidates",
            "Apply only the inspected, supported role-specific exclusions/unbindings",
            "Reconcile only the inventoried role-specific obsolete bindings within the approved update scope.",
        )
        positions = [postapply.index(clause) for clause in ordered]
        self.assertEqual(positions, sorted(positions))
        between_drift_and_removal = postapply.split(ordered[5], 1)[1].split(ordered[6], 1)[0]
        self.assertFalse(between_drift_and_removal.strip(), "Drift check must immediately precede retirement writes")
        for clause in (
            "Do not follow links into shared assets.",
            "If no supported isolation is available, stop this reconciliation with a concrete blocker.",
            "outside all native discovery roots",
            "Recheck the inspected source bytes and bindings immediately before any removal, exclusion, or binding change",
            "Report each concrete retained instruction or autoload reference that would recreate or require a retired skill.",
            "Verify absence of every removed candidate through native discovery and source resolution.",
            "Verify preservation of unaffected roles and assets against the pre-removal inventory.",
            "Mark retirement `complete` only after these readbacks pass",
            "The file-updater rollback does not restore this prose poststep's removed trees or bindings.",
            "Restore complete trees, modes, and role-specific bindings from the external backup",
        ):
            self.assertIn(clause, section)
        self.assertIn("Within that approved update, retiring every `pristine` candidate is mandatory, not an optional second choice.", section)
        self.assertIn("Retain obsolete files that are not managed skill copies and preserve locally edited obsolete trees", update)
        self.assertIn("A current managed target is not obsolete: its local edit is an adaptation that the approved decision either replaces or retains.", update)
        self.assertNotIn("Preserve existing installations unless a separate concrete reconciliation is authorized.", update)
        for relative in ("README.md", "references/code-analysis.md", "templates/setup-record.md"):
            self.assertIn("#required-skill-retirement", (ROOT / relative).read_text())

    def test_selected_reviewer_analysis_requires_native_readbacks_before_completion(self):
        analysis = (ROOT / "references/code-analysis.md").read_text()
        graphify, cbm = analysis.split('<a id="codebase-memory"></a>', 1)
        self.assertIn("Verify native discovery/loading of the original `graphify` skill in Planner, Reviewer and Team-Codex.", graphify)
        self.assertIn("Bind the confirmed output CWD, corpus and runtime interpreter", graphify)
        self.assertIn("MCP entry in `config.yaml`, shell hook `hooks.pre_llm_call`", cbm)
        self.assertIn("For each Hermes role, including Reviewer, read back its MCP command, environment/cache, repository CWD, original shellhook and native skill discovery/loading.", cbm)
        self.assertIn("Read back actual native connection/configuration status", cbm)
        self.assertIn("Missing required Reviewer assets, configuration or native discovery keep setup or an authorized team update incomplete.", analysis)

    def test_selected_reviewer_analysis_restoration_covers_current_and_retired_teams(self):
        update = (ROOT / "references/update.md").read_text()
        section = update.split("## Required upstream companion update\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "For the selected CBM or Graphify branch, inspect Planner, Reviewer and Team-Codex even when installation metadata is already current.",
            "Include previously retired Reviewer analysis assets and missing MCP/CLI, cache, CWD, hook or discovery bindings in the concrete companion scope.",
            "Preserve the confirmed alternative and nonselected assets; do not silently re-select.",
            "Restore missing selected Reviewer assets and native bindings through the selected analysis recipe within the approved companion scope.",
            "Keep selected-analysis work pending until required Reviewer assets, configuration and native discovery readbacks pass.",
        ):
            self.assertIn(clause, section)
        retirement = update.split("## Required skill retirement\n", 1)[1].split("\n## ", 1)[0]
        self.assertNotRegex(retirement, r"\| `(?:graphify|codebase-memory)` \|")
        self.assertIn("Preserve CBM/Graphify skills and bindings; restore the selected Reviewer integration through the approved upstream companion update.", retirement)
        for relative in ("README.md", "templates/setup-record.md"):
            text = (ROOT / relative).read_text()
            self.assertIn("selected Reviewer analysis", text)
            self.assertNotIn("Reviewer has no default graph-tool prerequisite", text)


class DomainModelingContractTests(unittest.TestCase):
    """Static delivery/loading/authority contracts, not live Planner behavior."""

    template = ReasoningContractTests.template
    values = ReasoningContractTests.values

    def test_original_domain_tree_is_planner_only_in_existing_component(self):
        component = MANIFEST["upstream_components"]["grill-me"]
        self.assertEqual(component["original_repo"], "https://github.com/mattpocock/skills")
        self.assertEqual(component["source_revision"], "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d")
        self.assertEqual(component["targets"], {"hermes": ["planner"]})
        self.assertEqual(component["subpaths"], [
            "skills/productivity/grill-me", "skills/productivity/grilling",
            "skills/engineering/domain-modeling", "skills/productivity/to-questionnaire", "LICENSE",
        ])
        self.assertEqual(component["legal_files"], ["LICENSE"])
        self.assertNotIn("domain-modeling", MANIFEST["own_skills"])
        self.assertFalse((ROOT / "skills/domain-modeling").exists())
        recipe = (ROOT / "references/integrations.md").read_text().split('<a id="grill-me"></a>', 1)[1].split('<a id="ponytail"></a>', 1)[0]
        for clause in (
            "GLOSSARY-FORMAT.md", "ADR-FORMAT.md", "agents/openai.yaml",
            "skills/engineering/domain-modeling/", "skills/domain-modeling/",
            "complete file sets and bytes", "including legal files",
            "native discovery", "complete loading", "source-format or location conflict",
        ):
            self.assertIn(clause, recipe)
        self.assertIn("grill-with-docs", recipe)
        self.assertIn("do not install it", recipe)

    def test_planner_loads_domain_workflow_without_new_approval_phase(self):
        planner = render_role(self.template("planner"), self.values("planner"), "planner")
        for clause in (
            'skill_view(name="grilling")',
            '`grilling` takes precedence for requirement clarification.',
            'skill_view(name="domain-modeling")',
            "when actively clarifying domain terms or relationships, or recording a qualifying model decision",
            "Read existing glossaries, context maps, relevant ADRs with their acceptance status, and document conventions before writing.",
            "Use only authorized planning document locations.",
            "Surface source-format or location conflicts before writing; preserve project conventions.",
            "Capture resolved terms inline; create files only when needed.",
            "A glossary defines vocabulary, not specifications or acceptance requirements.",
            "Offer an ADR only when all three apply: hard to reverse, surprising without context, and a genuine trade-off.",
            "Mark unaccepted ADRs as proposed; writing one does not accept it.",
            "Keep requirements and phase gates in the accepted plan; use its existing acceptance gate.",
            "Include relevant accepted glossary and ADR state in that baseline; bind exact paths and commits for separate records.",
            "Leave execution-time technical decisions within the accepted goal and constraints",
            "obtain explicit plan acceptance before creating tickets.",
        ):
            self.assertIn(clause, planner)
        setup = (ROOT / "references/setup.md").read_text()
        role_write = setup.index("write `soul_text` only to the confirmed role home's `SOUL.md`.")
        self.assertGreater(setup.index("Verify conditional `domain-modeling` load"), role_write)
        self.assertIn("If a required tree or companion is unavailable, withhold dependent Planner output", setup)

    def test_consumers_read_accepted_definitions_without_mutating_domain_workflow(self):
        reviewer_text = render_role(self.template("reviewer"), self.values("reviewer"), "reviewer")
        self.assertIn("Read relevant accepted glossary definitions and ADRs at the plan's bound baseline.", reviewer_text)
        self.assertNotIn('skill_view(name="domain-modeling")', reviewer_text)
        coder = self.template("coder")
        self.assertNotIn("Read relevant accepted glossary definitions and ADRs at the plan's bound baseline.", coder)
        self.assertNotIn("Pass these definitions to Codex; route contradictions through existing exception routing instead of rewriting the product model.", coder)
        reviewer = self.template("reviewer")
        self.assertIn("Return contradictions to the Coder through the existing review route; consume these records read-only.", reviewer)

    def test_update_includes_domain_companions_before_dependent_files(self):
        update = (ROOT / "references/update.md").read_text()
        companion = update.split("## Required upstream companion update\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("grill-me/grilling/domain-modeling", companion)
        self.assertIn("GLOSSARY-FORMAT.md", companion)
        self.assertIn("ADR-FORMAT.md", companion)
        self.assertIn("agents/openai.yaml", companion)
        self.assertIn("If an asset, approval or compatible runtime is unavailable, withhold dependent outputs", companion)
        self.assertIn("Complete required assets and native loading before applying dependent role/skill file changes.", companion)


class QuestionnaireContractTests(unittest.TestCase):
    """Static upstream delivery and explicit loading, not live skill behavior."""

    def check_questionnaire_contract(self, root):
        manifest = json.loads((root / "manifest.json").read_text())
        component = manifest["upstream_components"]["grill-me"]
        self.assertEqual(component["targets"], {"hermes": ["planner"]})
        self.assertIn("skills/productivity/to-questionnaire", component["subpaths"])
        self.assertIn("LICENSE", component["legal_files"])
        self.assertNotIn("to-questionnaire", manifest["own_skills"])
        self.assertFalse((root / "skills/to-questionnaire").exists())
        recipe = (root / "references/integrations.md").read_text().split('<a id="grill-me"></a>', 1)[1].split('<a id="ponytail"></a>', 1)[0]
        for clause in (
            "skills/productivity/to-questionnaire/", "skills/to-questionnaire/",
            "agents/openai.yaml", "root `LICENSE`", "complete file sets and bytes",
            "native discovery", "complete loading of all four",
            "On an explicit questionnaire request, load the original `to-questionnaire`",
            "optional during planning", "Drafting does not authorize sending",
            "without treating `disable-model-invocation` as a verified Hermes access control",
        ):
            self.assertIn(clause, recipe)
        planning = (root / "skills/brownfield-feature-planning/SKILL.md").read_text()
        self.assertIn('On an explicit request for an expert questionnaire, load the original `to-questionnaire` with `skill_view(name="to-questionnaire")`.', planning)
        self.assertIn('Keep existing authorization gates for sending and plan acceptance.', planning)
        for relative in ("references/setup.md", "references/update.md", "references/verification.md"):
            self.assertIn("to-questionnaire", (root / relative).read_text())
        self.assertIn("Do not generate or send a questionnaire.", (root / "references/verification.md").read_text())

    def test_original_questionnaire_is_planner_only_and_request_driven(self):
        self.check_questionnaire_contract(ROOT)

    def test_removed_loading_instruction_fails_with_heading_intact(self):
        with tempfile.TemporaryDirectory(prefix="maker-questionnaire-") as directory:
            copy = Path(directory)
            for relative in ("manifest.json", "references/integrations.md", "references/setup.md",
                             "references/update.md", "references/verification.md",
                             "skills/brownfield-feature-planning/SKILL.md"):
                target = copy / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            self.check_questionnaire_contract(copy)
            target = copy / "skills/brownfield-feature-planning/SKILL.md"
            text = target.read_text()
            pointer = 'On an explicit request for an expert questionnaire, load the original `to-questionnaire` with `skill_view(name="to-questionnaire")`.\n'
            self.assertIn(pointer, text)
            target.write_text(text.replace(pointer, "", 1))
            with self.assertRaises(AssertionError):
                self.check_questionnaire_contract(copy)


class UpstreamLockTests(unittest.TestCase):
    """Static recipe contracts, not live plugin/runtime update evidence."""

    def test_independent_assets_have_commit_targets_not_hermes_pins(self):
        upstream = MANIFEST["upstream_components"]
        native = {"hermes-core", "hermes-codex", "sdlc-review"}
        for name, item in upstream.items():
            with self.subTest(component=name):
                if name in native:
                    self.assertNotIn("source_revision", item)
                    self.assertNotIn("source_release", item)
                else:
                    source = upstream[item["source_component"]] if "source_component" in item else item
                    self.assertRegex(source.get("source_revision", ""), r"^[0-9a-f]{40}$")
                    if name not in {"codex-cli", "disposable-demo", "dev-environment"}:
                        self.assertTrue(item.get("legal_files"), name)
        self.assertEqual(upstream["codex-cli"].get("source_release"), "rust-v0.167.1")
        graph = upstream["graphify"]
        self.assertEqual(graph.get("source_revision"), graph["reviewed_revision"])
        for bundle in graph["asset_bundles"].values():
            self.assertEqual(set(bundle["source_to_target"]), set(bundle["sha256"]))

    def test_setup_uses_native_pins_and_unchanged_local_codex_plugin_source(self):
        recipe = (ROOT / "references/integrations.md").read_text()
        self.assertIn('plugins install obra/superpowers --ref "$SUPERPOWERS_REVISION" --enable', recipe)
        self.assertNotIn('plugins install DietrichGebert/ponytail', recipe)
        self.assertNotIn('plugins enable ponytail', recipe)
        self.assertIn('plugins install vectorize-io/hindsight/hindsight-integrations/hermes --ref "$HINDSIGHT_REVISION"', recipe)
        self.assertIn('plugin marketplace add "$PONYTAIL_MARKETPLACE"', recipe)
        self.assertIn('plugin add ponytail@team-ponytail', recipe)
        self.assertIn('"source": {"source": "local", "path": "./ponytail"}', recipe)
        self.assertNotIn('plugin marketplace add DietrichGebert/ponytail\n', recipe)
        self.assertIn("The upstream marketplace's nested plugin source uses `main`.", recipe)
        self.assertIn("Keep the complete Ponytail repository unchanged", recipe)

    def test_plugin_delivery_requires_live_resolution_not_only_installed_files(self):
        recipe = (ROOT / "references/integrations.md").read_text()
        superpowers = recipe.split('<a id="superpowers"></a>', 1)[1].split('<a id="grill-me"></a>', 1)[0]
        self.assertIn("**Resolution, not presence.**", superpowers)
        self.assertIn('HERMES_HOME="<PLANNER_HOME>" python3 -B -c', superpowers)
        self.assertIn("from hermes_cli.plugins_activation import activate_plugin_now", superpowers)
        self.assertIn('ok = "superpowers:brainstorming" in live and not result.get("backend_error")', superpowers)
        self.assertIn(
            "the Desktop/dashboard backend hosts the former, the gateway the latter",
            superpowers,
        )
        self.assertIn(
            "Install plugins before their profile starts serving, and treat every later install the same way.",
            superpowers,
        )
        self.assertIn("`skill_view` needs the qualified name — a bare skill name never resolves a plugin skill.", superpowers)
        hindsight = recipe.split('<a id="hindsight"></a>', 1)[1]
        self.assertIn("run the [resolution readback](#superpowers) for the role's home before reporting the adapter active", hindsight)
        setup = (ROOT / "references/setup.md").read_text()
        self.assertIn("Superpowers counts as delivered only once its skills resolve in the Planner's serving process", setup)
        update = (ROOT / "references/update.md").read_text()
        verify = update.split("## Required upstream companion update\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("**Plugin resolution after a re-pin.**", verify)
        self.assertIn("Stored files and an `enabled` plugin are not resolution.", verify)

    def test_companion_update_covers_all_assets_before_completion(self):
        text = (ROOT / "references/update.md").read_text()
        self.assertIn("## Required upstream companion update\n", text)
        section = text.split("## Required upstream companion update\n", 1)[1].split("\n## ", 1)[0]
        for clause in (
            "Compare every assigned upstream asset on every requested team update, even when the Maker version is unchanged.",
            "Record missing historical provenance as unknown; never invent an installed revision or pristine baseline.",
            "Obtain advance explicit approval once for the complete concrete plugin/runtime/CLI change set.",
            "Pins are source targets, not operational permission.",
            "Keep Hermes core and its distribution skills native-managed and outside Maker updates.",
            "Keep the Hindsight service untouched.",
            "The file-helper rollback does not restore companion assets or native bindings.",
            "Report `files updated; team update incomplete` while required companion work is pending or deferred.",
        ):
            self.assertIn(clause, section)
        ordered = ("1. **Inspect:", "2. **Approve:", "3. **Back up:",
                   "4. **Apply:", "5. **Verify:", "6. **Rollback:")
        self.assertEqual([section.index(x) for x in ordered], sorted(section.index(x) for x in ordered))
        for relative in ("references/setup.md", "references/verification.md", "templates/setup-record.md"):
            self.assertIn("source_revision", (ROOT / relative).read_text())


class TicketDocumentationTests(unittest.TestCase):
    """Static instruction contracts, not live agent-behavior tests."""

    def setUp(self):
        self.root = ROOT / "skills/brownfield-feature-planning"
        self.skill = (self.root / "SKILL.md").read_text()
        self.release = (self.root / "references/kanban-phase-release.md").read_text()
        self.status = (self.root / "references/kanban-status-inspection.md").read_text()
        self.recovery = (self.root / "references/kanban-triage-recovery.md").read_text()
        self.operator = (self.root / "references/operator-script-acceptance.md").read_text()

    def test_normal_handoff_uses_git_baseline_and_native_card(self):
        self.assertIn("Keep the accepted plan and phase plan in the agreed versioned project location.", self.skill)
        self.assertIn("Record ticket documentation directly on the existing Kanban card.", self.skill)
        self.assertIn("Keep product documentation in its owning repository.", self.skill)
        self.assertIn('Read specification and plan at approved Git revisions.', self.release)
        self.assertIn('Resolve each plan reference to its approved revision.', self.release)
        self.assertIn("Verify every notification binding against the intended destination.", self.release)
        self.assertIn("Unblock descendants in reverse order and the first ticket last.", self.release)

    def test_partial_creation_resumes_from_persisted_cards(self):
        self.assertIn("approved plan path, plan commit and phase identifier", self.release)
        self.assertIn("including archived cards", self.release)
        self.assertIn('Reuse exact matches. Create only missing planned tickets.', self.release)
        self.assertIn('Read back each returned exact card before further writes.', self.release)
        self.assertIn('Stop release on unresolved mismatches.', self.release)

    def test_partial_release_preserves_completed_transitions(self):
        self.assertIn('Before first release, require every card blocked.', self.release)
        self.assertIn('On partial release, preserve completed transitions and verify current runs and dependency gates on released cards.', self.release)
        self.assertIn('On partial release, preserve completed transitions', self.release)
        self.assertIn('On resume, apply the order only to pending initial releases.', self.release)
        self.assertNotIn("Every card is still blocked", self.release)
        self.assertNotIn("attachment verification", self.skill)

    def test_correction_updates_existing_assignment_and_plan_reference(self):
        self.assertIn("Update both bodies to reference the exact approved amended plan revision.", self.release)
        self.assertIn('Replace contradictory active body text through the supported edit.', self.recovery)
        self.assertIn('Preserve card, authorized scope, history, valid dependencies, review provenance, counters, and native counter semantics, including legitimate transition resets.', self.recovery)
        self.assertIn("Keep independent review and required safety checks.", self.skill)

    def test_evidence_reuse_preserves_required_final_state_gates(self):
        self.assertIn('Reuse evidence only while checked inputs and relevant dependencies, configuration, and test conditions remain valid.', self.skill)
        self.assertIn("A new commit alone does not invalidate every prior result.", self.skill)
        self.assertIn('Keep original evidence. Do not create a separate summary or evidence register.', self.skill)
        self.assertIn('Explicit final-state integrated run: keep the gate open until the required run is evidenced and assessed by the reviewer.', self.status)
        self.assertIn('Targeted tests cannot satisfy a required full run.', self.status)
        self.assertNotIn("If full acceptance ran on an earlier tree, retain the exact-final-commit gap", self.status)

    def test_operator_blocker_keeps_evidence_and_ownership_on_card(self):
        self.assertIn("For unresolved blockers, report actor, next safe action, observed evidence, impact, and resumption condition to the existing card's authorized owner.", self.status)
        self.assertIn("restart impact", self.status)
        self.assertIn("rollback", self.status)
        self.assertIn('Append receipt and explicit assessment to existing acknowledgment card:', self.operator)
        self.assertIn('Record on the existing card: repaired boundary and evidence, intended owner, remaining file/verification/commit/review work, unchanged exclusions, and reusable completed prerequisites/final results.', self.recovery)
        self.assertIn('Read back body and resumption comment before release.', self.recovery)
        self.assertIn("Do not complete, reclaim, redispatch, or overwrite it.", self.operator)
        self.assertIn("Verify process exit separately from `ended_at` or board `done`.", self.recovery)
        self.assertIn('Existing cards hold orders, results, and assessments.', self.operator)

    def test_removed_file_duties_do_not_survive_in_loaded_procedures(self):
        retrospective = (self.root / "references/project-retrospectives.md").read_text()
        self.assertIn('If the user explicitly asks for ticket persistence, record the retrospective on the existing card.', retrospective)
        text = "\n".join((self.skill, self.release, self.status, self.recovery, self.operator, retrospective))
        for obsolete in (
            "durable manifest", "repository manifest commit", "existing manifest",
            "central receipt record", "central resumption decision",
            "central feature collection and its index", "README index",
            "Attach the accepted plan and specification as real files",
            "attach the amended plan to both tasks",
            "For an operator handoff, write a durable file",
        ):
            with self.subTest(obsolete=obsolete):
                self.assertNotIn(obsolete, text)


if __name__ == "__main__":
    unittest.main()
