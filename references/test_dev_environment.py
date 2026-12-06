"""Static pinned-environment skill contracts, not Docker or agent behavior tests."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "manifest.json").read_text())

PINS = {
    "disposable-demo": {
        "repo": "https://github.com/ataian/disposable-demo",
        "revision": "cf54329d16c809f794de23d8652220b067aa24b1",
        "version": "0.2.3",
        "subpaths": [
            "SKILL.md",
            "README.md",
            "references/install.md",
            "scripts/demo.sh",
            "scripts/demo_state.py",
            "scripts/demo_accounts.py",
            "scripts/grant_profile.py",
            "templates/AGENTS.md",
            "templates/compose.yaml",
            "templates/init.example.sql",
            "templates/realm.example.json",
            "templates/seed.example.sql",
            "tests/check_login.py",
            "tests/smoke.md",
        ],
        "references": ("SKILL.md", "README.md", "references/install.md", "tests/smoke.md"),
    },
    "dev-environment": {
        "repo": "https://github.com/ataian/dev-environment",
        "revision": "e3c436b845e092cd28070dff27ae1fa5dad9d1b3",
        "version": "0.3.1",
        "subpaths": [
            "SKILL.md",
            "references/install.md",
            "references/toolchain.md",
            "scripts/dev.sh",
            "scripts/dev-runner.py",
            "scripts/install.py",
            "scripts/run-in-tools.sh",
        ],
        "references": ("SKILL.md", "references/install.md", "references/toolchain.md"),
    },
}


def read(name):
    return (ROOT / name).read_text()


def section(text, start, end):
    """Return the text between two exact markers, excluding both."""
    assert start in text, start
    assert end in text, end
    return text.split(start, 1)[1].split(end, 1)[0]


class PinnedEnvironmentDeliveryTests(unittest.TestCase):
    """Written state only; native loading and runtime remain separate evidence."""

    def test_manifest_declares_both_components_for_all_hermes_roles(self):
        for name, pin in PINS.items():
            with self.subTest(component=name):
                entry = MANIFEST["upstream_components"][name]
                self.assertEqual(entry["original_repo"], pin["repo"])
                self.assertEqual(entry["source_revision"], pin["revision"])
                self.assertEqual(entry["subpaths"], pin["subpaths"])
                self.assertEqual(entry["targets"], {
                    "hermes": ["planner", "coder", "reviewer"],
                })
                self.assertEqual(entry["recipe_ref"], f"references/integrations.md#{name}")
                self.assertEqual(entry["recipe_status"], "documented")
                self.assertEqual(entry["legal_files"], [],
                                 "Neither pin supplies a license file; record the empty inventory.")

    def test_selected_paths_exclude_repository_planning_files(self):
        for name, pin in PINS.items():
            with self.subTest(component=name):
                for path in pin["subpaths"]:
                    self.assertNotEqual(path, "AGENTS.md")
                    self.assertNotEqual(path, "HERMES.md")
                    self.assertNotEqual(path, ".gitignore")
                    self.assertFalse(path.startswith(("docs/", ".hermes/")))
                    self.assertFalse(path.startswith("tests/test_"))
                self.assertNotIn("HERMES.md", pin["subpaths"])
        self.assertFalse(
            any(path.startswith("tests/") for path in PINS["dev-environment"]["subpaths"]),
            "dev-environment ships no tests/ files; disposable-demo keeps tests/smoke.md",
        )
        self.assertNotIn("references/development-verification.md", PINS["dev-environment"]["subpaths"])
        self.assertIn("tests/smoke.md", PINS["disposable-demo"]["subpaths"])

    def test_setup_and_update_link_both_acquisition_recipes(self):
        for name in ("setup.md", "update.md"):
            text = read(f"references/{name}")
            with self.subTest(file=name):
                self.assertIn("[disposable-demo](integrations.md#disposable-demo)", text)
                self.assertIn("[dev-environment](integrations.md#dev-environment)", text)

    def test_package_versions_match(self):
        skill = read("SKILL.md")
        self.assertIn(f"version: {MANIFEST['version']}", skill.splitlines())


if __name__ == "__main__":
    unittest.main()
