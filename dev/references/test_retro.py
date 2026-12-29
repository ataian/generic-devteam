"""Static package and instruction contracts, not model-behavior or runtime tests.

Run: python3 -B -m unittest discover -s references -p 'test_retro.py' -v
Uses an already available safe YAML parser; never installs dependencies.
"""
from pathlib import Path
import re
import unittest

try:
    from ruamel.yaml import YAML
    YAML_SAFE_LOAD = YAML(typ="safe").load
except ImportError:
    import yaml
    YAML_SAFE_LOAD = yaml.safe_load


ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
PACKAGE = ROOT / "skills/retro"
EXPECTED_FILES = {
    "SKILL.md", "README.md", "LICENSE", "NOTICE.md", "references/method.md",
}
REVISION = "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d"

class RetroPackageTests(unittest.TestCase):
    def text(self, relative):
        return (PACKAGE / relative).read_text(encoding="utf-8")

    def test_complete_portable_package(self):
        self.assertTrue(PACKAGE.is_dir(), "Missing standalone retro package")
        paths = list(PACKAGE.rglob("*"))
        self.assertFalse(any(p.is_symlink() for p in paths))
        self.assertEqual({p.relative_to(PACKAGE).as_posix() for p in paths if p.is_file()}, EXPECTED_FILES)
        for path in paths:
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"/home/|/workspace/|/tmp/")

    def test_frontmatter_and_identity(self):
        text = self.text("SKILL.md")
        self.assertTrue(text.startswith("---\n"))
        header, body = text[4:].split("\n---\n", 1)
        meta = YAML_SAFE_LOAD(header)
        self.assertIsInstance(meta, dict)
        self.assertEqual(meta["name"], "retro")
        self.assertEqual(meta["version"], "0.1.0")
        self.assertEqual(meta["license"], "MIT")
        self.assertEqual(meta["platforms"], ["linux", "macos", "windows"])
        self.assertNotIn("disable-model-invocation", meta)
        self.assertTrue(body.strip())

    def test_all_local_markdown_links_resolve_inside_package(self):
        for path in PACKAGE.rglob("*.md"):
            for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                if re.match(r"[a-z]+:", link):
                    continue
                self.assertNotIn("#", link, "Validate anchors if package adds them")
                target = (path.parent / link).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE.resolve()), (path, link))
                self.assertTrue(target.is_file(), (path, link))


if __name__ == "__main__":
    unittest.main()
