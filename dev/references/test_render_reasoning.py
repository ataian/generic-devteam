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

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "references"))
from render_text import render_role, role_fields

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
MANIFEST = json.loads((ROOT / "manifest.json").read_text())
REASONING_FIELDS = {
    "planner": set(),
    "coder": {"CODEX_REASONING_DEFAULT", "CODEX_REASONING_MAX"},
    "reviewer": {"ROLE_REASONING_DEFAULT", "ROLE_REASONING_HIGH"},
}


class CacPortabilityTests(unittest.TestCase):
    """The exported package owns both authoring and native Codex texts."""

    def test_self_check_and_handoff_stay_with_their_owners(self):
        codex = (ROOT / "templates/team-codex-AGENTS.md").read_text()
        coder = (ROOT / "templates/roles/coder.SOUL.md.template").read_text()
        method = (ROOT / "skills/diagnosing-bugs/references/method.md").read_text()
        self.assertIn("final sibling-defect sweep", codex)
        self.assertIn("retries and resumed sessions", codex)
        self.assertIn("resume the existing Codex session for completion", coder)
        self.assertIn("Do not independently inspect source, repeat tests", coder)
        self.assertLess(method.index("Check related paths before fixing"),
                        method.index("## 5. Fix"))

    def check_source_contract(self, root):
        manifest = json.loads((root / "manifest.json").read_text())
        for legacy in ("tas", "caveman", "caveman-review"):
            self.assertNotIn(legacy, manifest["upstream_components"])
        self.assertIn("templates/team-codex-AGENTS.md", manifest["files"])
        self.assertTrue((root / "templates/team-codex-AGENTS.md").is_file())
        # 8.0.0: the authoring standard is workshop material and is not delivered.
        self.assertNotIn("references/cac-authoring.md", manifest["files"])
        self.assertFalse((root / "references/cac-authoring.md").exists())
        self.assertIn("cac-authoring.md", (root / "README.md").read_text())

    def test_manifest_export_contains_authoring_and_codex_texts(self):
        with tempfile.TemporaryDirectory(prefix="maker-cac-") as directory:
            export = Path(directory)
            for relative in MANIFEST["files"] + ["manifest.json"]:
                source = ROOT / relative
                target = export / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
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
            expected_keys = {"approvals.mode", "kanban.auto_subscribe_on_create"}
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

    def test_nonplaceholder_bytes_preserved(self):
        for role in MANIFEST["role_templates"]:
            source = self.template(role)
            values = self.values(role)
            output = render_role(source, values, role)
            expected = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: values[m[1]], source)
            self.assertTrue(expected == output, role)


class ReviewerEquipmentTests(unittest.TestCase):
    """Static package contracts; no target integration or model calls."""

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

    def test_owned_retro_delivery_and_source_anchor(self):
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
        sources = (ROOT / "references/upstream-sources.md").read_text()
        self.assertIn('id="own-retro"', sources)

class DomainModelingContractTests(unittest.TestCase):
    """Static delivery/loading/authority contracts, not live Planner behavior."""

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
        planning = (root / "skills/brownfield-feature-planning/SKILL.md").read_text()
        self.assertIn('skill_view(name="to-questionnaire")', planning)

    def test_original_questionnaire_is_planner_only(self):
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
                    if name not in {"codex-cli", "dev-environment"}:
                        self.assertTrue(item.get("legal_files"), name)
        self.assertEqual(upstream["codex-cli"].get("source_release"), "rust-v0.167.1")
        graph = upstream["graphify"]
        self.assertEqual(graph.get("source_revision"), graph["reviewed_revision"])
        for bundle in graph["asset_bundles"].values():
            self.assertEqual(set(bundle["source_to_target"]), set(bundle["sha256"]))

    def test_plugin_resolution_recipe_keeps_the_native_readback(self):
        recipe = (ROOT / "references/integrations.md").read_text()
        superpowers = recipe.split('<a id="superpowers"></a>', 1)[1].split('<a id="grill-me"></a>', 1)[0]
        self.assertIn('HERMES_HOME="<PLANNER_HOME>" python3 -B -c', superpowers)
        self.assertIn("from hermes_cli.plugins_activation import activate_plugin_now", superpowers)
        self.assertIn('ok = "superpowers:brainstorming" in live and not result.get("backend_error")', superpowers)
        hindsight = recipe.split('<a id="hindsight"></a>', 1)[1]
        update = (ROOT / "references/update.md").read_text()
        verify = update.split("## Required upstream companion update\n", 1)[1].split("\n## ", 1)[0]


if __name__ == "__main__":
    unittest.main()
