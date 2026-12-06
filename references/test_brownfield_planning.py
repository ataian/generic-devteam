"""Static package/instruction checks; these do not test live agent behavior."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/brownfield-feature-planning"


def local_links(root):
    """Validate shipped Markdown targets, including explicit and heading anchors."""
    for source in root.rglob("*.md"):
        text = source.read_text()
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
            if re.match(r"[a-z]+:", link):
                continue
            path, _, fragment = link.partition("#")
            target = (source.parent / path).resolve() if path else source
            assert target.is_relative_to(root.resolve()), (source, link)
            assert target.is_file(), (source, link)
            if fragment:
                body = target.read_text()
                headings = re.findall(r"^#{1,6}\s+(.+)$", body, re.M)
                anchors = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}
                anchors.update(re.findall(r'<a\s+(?:id|name)="([^"]+)"', body))
                assert fragment in anchors, (source, link)


def core_contract(text):
    for requirement in (
        "Keep accepted product decisions binding when revising a plan.",
        "Record ticket documentation directly on the existing Kanban card.",
        "Do not create implementation tickets before explicit plan acceptance.",
        "Keep independent review and required safety checks.",
        "Load a reference only when its trigger applies.",
    ):
        assert requirement in text, requirement


class BrownfieldPackageTests(unittest.TestCase):

    def test_complete_skill_tree_is_in_manifest(self):
        manifest = json.loads((ROOT / "manifest.json").read_text())
        actual = {str(p.relative_to(ROOT)) for p in SKILL.rglob("*") if p.is_file()}
        declared = {p for p in manifest["files"] if p.startswith("skills/brownfield-feature-planning/")}
        self.assertEqual(actual, declared)
        self.assertFalse(any(p.is_symlink() for p in SKILL.rglob("*")))
        self.assertEqual(manifest["own_skills"]["brownfield-feature-planning"]["targets"], {"hermes": ["planner"]})

    def test_references_are_reachable_and_links_resolve(self):
        main = (SKILL / "SKILL.md").read_text()
        names = {
            "data-discovery.md", "replacement-imports.md", "operator-script-acceptance.md",
            "kanban-phase-release.md", "kanban-status-inspection.md",
            "kanban-triage-recovery.md", "project-retrospectives.md",
        }
        self.assertEqual({p.name for p in (SKILL / "references").glob("*.md")}, names)
        for name in names:
            self.assertIn("references/" + name, main)
        local_links(SKILL)

    def test_proposal_chain_budgets(self):
        core = (SKILL / "SKILL.md").stat().st_size
        # Bounded allowances, not assertions about token/monetary savings.
        # Allow bounded synthesis pointers and conditional migration planning.
        for name, ceiling in (
            ("data-discovery.md", 25000), ("replacement-imports.md", 28500),
            ("operator-script-acceptance.md", 32500), ("kanban-status-inspection.md", 26000),
            ("kanban-phase-release.md", 26000), ("kanban-triage-recovery.md", 29000),
        ):
            with self.subTest(reference=name):
                self.assertLessEqual(core + (SKILL / "references" / name).stat().st_size, ceiling)
        # The original 55–80 kB target is advisory. Retained recovery, privacy,
        # receipt conditions, and story/card contracts justify this bounded allowance.
        self.assertLessEqual(sum(p.stat().st_size for p in SKILL.rglob("*") if p.is_file()), 93000)

    def test_cards_carry_no_skill_pin(self):
        """A card-level skill pin kills a worker the assignee cannot load.

        SG1 run 10: `superpowers:verification-before-completion` on a Coder card whose profile
        has no Superpowers; the worker died before its first turn and the card stood for
        hours. Equipment comes from setup, method from the role text — the field must not
        return, and neither must its old wording.
        """
        release = (SKILL / "references/kanban-phase-release.md").read_text()
        planner = (ROOT / "templates/roles/planner.SOUL.md.template").read_text()
        self.assertIn("Set no `skills`: role skills come from setup", release)
        for name, text in (("kanban-phase-release.md", release),
                           ("planner.SOUL.md.template", planner)):
            with self.subTest(target=name):
                self.assertNotRegex(text, r"(?i)\b(required|pinned|pin) skills?\b")
                self.assertNotRegex(text, r"(?i)\bchoose (a |the )?skills? (for|on) (the |each )?card")
        self.assertNotIn("Check assignee, workspace, skill, runtime/retry fields", release)
        self.assertNotIn("idempotency key, required skill", release)


if __name__ == "__main__":
    unittest.main()
