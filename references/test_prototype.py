"""Static clarification contracts, not tests of a demo or live model behavior."""
import json
from pathlib import Path
import unittest

from render_text import render_role, role_fields
from test_brownfield_planning import local_links

try:
    from ruamel.yaml import YAML
    yaml_load = YAML(typ="safe").load
except ImportError:
    import yaml
    yaml_load = yaml.safe_load

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "skills/prototype"
FILES = {"SKILL.md", "LOGIC.md", "UI.md", "NOTICE.md", "LICENSE"}
CONTRACT = (
    "Owner: the Planner writes and adjusts the demo directly during grilling, before final plan acceptance when "
    "useful.",
    "Demo only: no Coder, Team-Codex, delegation, Kanban ticket, automated tests, test suite, independent review "
    "or extra approval round.",
    "Product work retains accepted-plan, Codex, testing and independent-review requirements.",
    "Files: the Planner's existing planning `docs/` beside the plan, even across repositories.",
    "Exclude the product directory, application routes, build configuration and production assets.",
    "No required commit, throwaway branch, publication, separate report or cleanup ritual.",
    "Carry only the clarified decision into the product plan. The demo provides no evidence of production correctness "
    "or approval of new scope.",
)


def require_contract(text):
    for clause in CONTRACT:
        assert clause in text, clause


class PrototypeTests(unittest.TestCase):
    def text(self, name="SKILL.md"):
        return (PACKAGE / name).read_text()

    def test_complete_planner_only_package_and_export_inventory(self):
        manifest = json.loads((ROOT / "manifest.json").read_text())
        self.assertEqual({p.name for p in PACKAGE.iterdir() if p.is_file()}, FILES)
        entry = manifest["own_skills"]["prototype"]
        self.assertEqual(entry["targets"], {"hermes": ["planner"]})
        self.assertEqual(entry["skill_path"], "skills/prototype/SKILL.md")
        self.assertEqual(entry["transport"], {"SKILL.md": "SKILL.md"})
        self.assertEqual({p for p in manifest["files"] if p.startswith("skills/prototype/")},
                         {"skills/prototype/" + name for name in FILES})
        self.assertNotIn("prototype", manifest["upstream_components"])
        for path in PACKAGE.rglob("*"):
            self.assertFalse(path.is_symlink())
            if path.is_file():
                self.assertNotRegex(path.read_text(), r"/home/|/workspace/|/tmp/")
        local_links(PACKAGE)

    def test_metadata_and_conditional_branch_loading(self):
        header, body = self.text()[4:].split("\n---\n", 1)
        meta = yaml_load(header)
        self.assertEqual(meta["name"], "prototype")
        self.assertEqual(meta["license"], "MIT")
        self.assertTrue(meta["description"].startswith("Use when"))
        self.assertLessEqual(len(meta["description"]), 60)
        self.assertNotIn("disable-model-invocation", meta)
        for clause in ("read its branch before building", "[LOGIC.md](LOGIC.md)", "[UI.md](UI.md)",
                       "continue verbal clarification", "synthetic data, in-memory state",
                       "No real mutations, sensitive data, live services or dependency installations.",
                       "Open it with available local preview or browser tools and try the relevant controls",
                       "without building preview infrastructure",
                       "Simplify if construction grows into a development project",
                       "Resume grilling from that result without separate prototype acceptance"):
            self.assertIn(clause, body)


if __name__ == "__main__":
    unittest.main()
