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

    def test_missing_reasoning_values_are_rejected(self):
        for role, required in REASONING_FIELDS.items():
            for field in required:
                values = self.values(role)
                values.pop(field, None)
                with self.subTest(role=role, field=field), self.assertRaises(ValueError):
                    render_role(self.template(role), values, role)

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

    def test_nonplaceholder_bytes_preserved(self):
        for role in MANIFEST["role_templates"]:
            source = self.template(role)
            values = self.values(role)
            output = render_role(source, values, role)
            expected = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: values[m[1]], source)
            self.assertTrue(expected == output, role)


class PlannerKanbanToolsetTests(unittest.TestCase):
    """Static recipe/readback contracts; no live profile or model execution."""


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

    def check_agent_only_language(self, text):
        self.assertNotIn("human reader's language", text)
        self.assertIn("Write all communication and artifacts in technical English for the team, not as customer-facing prose.", text)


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


class TicketDocumentationTests(unittest.TestCase):
    """Static instruction contracts, not live agent-behavior tests."""

    def setUp(self):
        self.root = ROOT / "skills/brownfield-feature-planning"
        self.skill = (self.root / "SKILL.md").read_text()
        self.release = (self.root / "references/kanban-phase-release.md").read_text()
        self.status = (self.root / "references/kanban-status-inspection.md").read_text()
        self.recovery = (self.root / "references/kanban-triage-recovery.md").read_text()
        self.operator = (self.root / "references/operator-script-acceptance.md").read_text()


if __name__ == "__main__":
    unittest.main()
