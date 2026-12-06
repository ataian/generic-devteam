"""Static pinned-environment skill contracts, not Docker or agent behavior tests."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "manifest.json").read_text())

PINS = {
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

    def test_manifest_declares_the_component_for_all_hermes_roles(self):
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
                                 "The pin supplies no license file; record the empty inventory.")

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
            "dev-environment ships no tests/ files",
        )
        self.assertNotIn("references/development-verification.md", PINS["dev-environment"]["subpaths"])

    def test_setup_and_update_link_the_acquisition_recipe(self):
        for name in ("setup.md", "update.md"):
            text = read(f"references/{name}")
            with self.subTest(file=name):
                self.assertIn("[dev-environment](integrations.md#dev-environment)", text)

    def test_package_versions_match(self):
        skill = read("SKILL.md")
        self.assertIn(f"version: {MANIFEST['version']}", skill.splitlines())


if __name__ == "__main__":
    unittest.main()
