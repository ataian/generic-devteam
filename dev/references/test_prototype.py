"""Static clarification contracts, not tests of a demo or live model behavior."""
import json
from pathlib import Path
import unittest

from test_brownfield_planning import local_links

try:
    from ruamel.yaml import YAML
    yaml_load = YAML(typ="safe").load
except ImportError:
    import yaml
    yaml_load = yaml.safe_load

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
PACKAGE = ROOT / "skills/prototype"
FILES = {"SKILL.md", "LOGIC.md", "UI.md", "NOTICE.md", "LICENSE"}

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

    def test_metadata_and_branch_links(self):
        header, body = self.text()[4:].split("\n---\n", 1)
        meta = yaml_load(header)
        self.assertEqual(meta["name"], "prototype")
        self.assertEqual(meta["license"], "MIT")
        self.assertNotIn("disable-model-invocation", meta)
        for branch in ("LOGIC.md", "UI.md"):
            self.assertIn(f"]({branch})", body)


if __name__ == "__main__":
    unittest.main()
