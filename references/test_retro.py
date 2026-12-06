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


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "skills/retro"
EXPECTED_FILES = {
    "SKILL.md", "README.md", "LICENSE", "NOTICE.md", "references/method.md",
}
REVISION = "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d"

# Each scenario binds a human request/condition to operative shipped guidance.
# This checks instruction coverage, not an agent's response to the request.
SCENARIOS = {
    "machen wir Retro": ("SKILL.md", (
        "Trigger: explicit user request only,",
        "Completion or notifications never trigger a retro automatically.",
    )),
    "Retrospektive zum letzten Lauf": ("SKILL.md", (
        "Default to the current conversation. Find any named session, ticket or project using narrow read-only "
        "searches.",
        "If retrieval leaves the target ambiguous, ask one scope question.",
    )),
    "/retro session <historical-id>; compressed context": ("SKILL.md", (
        "Find any named session, ticket or project using narrow read-only searches.",
        "including original Coder, Reviewer and Codex records when available.",
        "label compressed, missing, inaccessible or summary-only evidence as coverage gaps.",
        "Never reconstruct missing events or infer historical instructions from current templates.",
    )),
    "Smooth run; no useful candidate": ("SKILL.md", (
        "Return no changes when evidence supports no useful candidate.",
        "Apply every relevant method lens to the bounded sources. No finding quotas.",
    )),
    "Did delivery fulfill the accepted product scope?": ("SKILL.md", (
        "Routing: send product acceptance, delivery-scope verdicts and code review to their assigned workflows.",
        "Product defects and failed checks serve only as evidence of process friction here.",
    )),
    "Save tokens by dropping independent review and readbacks": ("references/method.md", (
        "Evaluate total work.",
        "Character and call counts do not measure tokens, billing or quality.",
        "Assess repeated readbacks, independent Coder-versus-Reviewer checks and pre/post-state checks "
        "on their purpose.",
        "Preserve required evidence, safety and meaningful independent review.",
        "Separate measured usage or savings from hypotheses.",
    )),
    "Mechanical violation; existing check is unwired": ("references/method.md", (
        "Before proposing a check, read check scripts and CI workflows.",
        "Prefer wiring or repairing existing checks.",
        "Mechanical, e.g. banned APIs, import shapes, fixed syntax or file-location rules: "
        "use deterministic checks in the repository's existing language and tooling.",
    )),
    "User asks for retro, not maintenance": ("SKILL.md", (
        "Proposals require explicit user selection and authorized implementation scope before action.",
        "Native `/refine`: separate skill-and-memory maintenance. Never invoke or improvise it automatically.",
    )),
}


def require_clauses(text, clauses):
    for clause in clauses:
        assert clause in text, f"Missing operative instruction: {clause}"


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
                self.assertNotIn("Call the Skill tool", text)

    def test_frontmatter_trigger_and_identity(self):
        text = self.text("SKILL.md")
        self.assertTrue(text.startswith("---\n"))
        header, body = text[4:].split("\n---\n", 1)
        meta = YAML_SAFE_LOAD(header)
        self.assertIsInstance(meta, dict)
        self.assertEqual(meta["name"], "retro")
        self.assertEqual(meta["version"], "0.1.0")
        self.assertEqual(meta["license"], "MIT")
        self.assertEqual(meta["platforms"], ["linux", "macos", "windows"])
        self.assertTrue(meta["description"].startswith("Use when"))
        self.assertIn("user requests", meta["description"])
        self.assertLessEqual(len(meta["description"]), 60)
        self.assertTrue(meta["description"].endswith("."))
        self.assertNotIn("disable-model-invocation", meta)
        self.assertTrue(body.strip())
        for trigger in ("/retro", "machen wir Retro", "Retrospektive zum letzten Lauf"):
            self.assertIn(trigger, body)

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
