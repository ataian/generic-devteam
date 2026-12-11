"""Static instruction/package contracts, not model behavior or live discovery.

Run: python3 -B -m unittest discover -s references -p 'test_diagnosing_bugs.py' -v
"""
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from test_retro import YAML_SAFE_LOAD

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
SKILL = "skills/diagnosing-bugs/"
FILES = {"SKILL.md", "README.md", "LICENSE", "NOTICE.md", "references/method.md"}
REVISION = "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d"

def delivery_contract(root):
    manifest = json.loads((root / "manifest.json").read_text())
    item = manifest["own_skills"].get("diagnosing-bugs")
    assert item is not None, "Missing owned diagnosis delivery"
    assert item["targets"] == {"codex": ["team-codex"]}, "Wrong diagnosis consumer"
    assert item["transport"] == {"SKILL.md": "SKILL.md"}
    assert "diagnosing-bugs" not in manifest["upstream_components"]
    for key in ("skill_path", "license_path", "notice_path"):
        assert (root / item[key]).is_file(), "Missing diagnosis asset: " + key
    paths = list((root / SKILL).rglob("*"))
    assert not any(p.is_symlink() for p in paths), "Symlink in diagnosis package"
    actual = {p.relative_to(root / SKILL).as_posix() for p in paths if p.is_file()}
    assert actual == FILES, "Incomplete diagnosis tree"
    assert {SKILL + name for name in FILES} <= set(manifest["files"]), "Missing diagnosis inventory"


class DiagnosisContracts(unittest.TestCase):
    def text(self, filename):
        path = ROOT / SKILL / filename
        self.assertTrue(path.is_file(), "Missing diagnosis instruction: " + str(path))
        return path.read_text()

    def test_complete_owned_tree_has_exact_team_codex_assignment(self):
        delivery_contract(ROOT)

    def test_metadata_remains_implicitly_callable_and_portable(self):
        text = self.text("SKILL.md")
        self.assertTrue(text.startswith("---\n"))
        header, body = text[4:].split("\n---\n", 1)
        meta = YAML_SAFE_LOAD(header)
        self.assertEqual(meta["name"], "diagnosing-bugs")
        self.assertEqual(meta["license"], "MIT")
        self.assertEqual(meta["version"], "0.1.0")
        self.assertNotIn("disable-model-invocation", meta)
        self.assertTrue(body.strip())
        self.assertIn("](references/method.md)", body)
        for p in (ROOT / SKILL).rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(), r"/home/|/workspace/|/tmp/")
        self.assertFalse(self.text("references/method.md").startswith("---"))

    def test_export_links_and_delivery_mutations(self):
        manifest = json.loads((ROOT / "manifest.json").read_text())
        with tempfile.TemporaryDirectory(prefix="maker-diagnosis-") as directory:
            export = Path(directory)
            for relative in manifest["files"] + ["manifest.json"]:
                target = export / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            delivery_contract(export)
            for path in (export / SKILL).rglob("*.md"):
                for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                    if re.match(r"[a-z]+:", link):
                        continue
                    target = (path.parent / link).resolve()
                    self.assertTrue(target.is_relative_to((export / SKILL).resolve()), (path, link))
                    self.assertTrue(target.is_file(), (path, link))
            path = export / "manifest.json"
            candidate = json.loads(path.read_text())
            candidate["own_skills"]["diagnosing-bugs"]["targets"] = {"hermes": ["coder"]}
            path.write_text(json.dumps(candidate))
            with self.assertRaisesRegex(AssertionError, "Wrong diagnosis consumer"):
                delivery_contract(export)
            path.write_text(json.dumps(manifest))
            (export / SKILL / "references/method.md").unlink()
            with self.assertRaisesRegex(AssertionError, "Incomplete diagnosis tree"):
                delivery_contract(export)


if __name__ == "__main__":
    unittest.main()
