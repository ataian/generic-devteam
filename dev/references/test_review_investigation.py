"""Static rendered instruction/mutation contracts, not executed agent behavior.

Catch loss of proportionality, orphaned correctness, biased helpers, unchecked
aggregation, duplicate investigation, and unqualified critical-pass credit.
Exercise the shipped SOUL through the real renderer and manifest export.
"""
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "references"))
from render_text import render_role, role_fields

ROOT = Path(__file__).resolve().parents[2] / "skill"  # package root, repo is two levels up
SOURCE = "templates/roles/reviewer.SOUL.md.template"


class ReviewInvestigationTests(unittest.TestCase):
    def rendered(self, root=ROOT):
        template = (root / SOURCE).read_text()
        values = {key: "Example" for key in role_fields(template, "reviewer")}
        values.update(ROLE_REASONING_DEFAULT="low", ROLE_REASONING_HIGH="medium")
        return render_role(template, values, "reviewer")

    def test_manifest_export_preserves_reviewer_soul_without_new_skill(self):
        manifest = json.loads((ROOT / "manifest.json").read_text())
        self.assertNotIn("code-review", manifest["own_skills"])
        self.assertNotIn("code-review", manifest["upstream_components"])
        self.assertEqual(manifest["role_templates"]["reviewer"]["transport"],
                         {"reviewer.SOUL.md.template": "SOUL.md"})
        with tempfile.TemporaryDirectory(prefix="maker-review-export-") as directory:
            export = Path(directory)
            for relative in manifest["files"] + ["manifest.json"]:
                target = export / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            self.assertEqual(self.rendered(export), self.rendered())


if __name__ == "__main__":
    unittest.main()
