"""Build evidence, role approval settings."""
import json
from pathlib import Path
import unittest

from test_brownfield_planning import local_links

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
SKILL = ROOT / "skills/build-evidence"
MANIFEST = json.loads((ROOT / "manifest.json").read_text())


class BuildEvidenceTests(unittest.TestCase):
    def test_complete_role_skill_tree_and_targets(self):
        item = MANIFEST["own_skills"]["build-evidence"]
        self.assertEqual(item["targets"], {"hermes": ["reviewer"], "codex": ["team-codex"]})
        self.assertEqual(item["skill_path"], "skills/build-evidence/SKILL.md")
        self.assertNotIn("build-evidence", MANIFEST["upstream_components"])
        inventory = {path.relative_to(ROOT).as_posix()
                     for path in SKILL.rglob("*") if path.is_file()}
        self.assertEqual(inventory, {
            "skills/build-evidence/SKILL.md",
            "skills/build-evidence/references/jfr-observer.md",
            "skills/build-evidence/references/portless-testcontainers.md",
            "skills/build-evidence/references/production-build-selectors.md",
        })
        self.assertTrue(inventory.issubset(set(MANIFEST["files"])))
        local_links(SKILL)

    def test_role_approval_mode_replaces_project_grants(self):
        for role in ("planner", "coder", "reviewer"):
            with self.subTest(role=role):
                self.assertEqual(MANIFEST["settings"][role]["approvals.mode"], "off")
        setup = (ROOT / "references/setup.md").read_text()
        update = (ROOT / "references/update.md").read_text()
        self.assertIn('config get approvals.mode --json', setup)
        for recipe in (setup, update):
            self.assertNotIn('config set command_allowlist', recipe)
            self.assertNotIn('dev_grants', recipe)


if __name__ == "__main__":
    unittest.main()
