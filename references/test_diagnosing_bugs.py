"""Static instruction/package contracts, not model behavior or live discovery.

Run: python3 -B -m unittest discover -s references -p 'test_diagnosing_bugs.py' -v
"""
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from render_text import render_role, role_fields
from test_retro import YAML_SAFE_LOAD

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/diagnosing-bugs/"
FILES = {"SKILL.md", "README.md", "LICENSE", "NOTICE.md", "references/method.md"}
REVISION = "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d"

# Bind concrete diagnostic conditions to operative guidance, not fixture labels.
SCENARIOS = {
    "simple evidenced boundary error with exact failing test": ("SKILL.md", (
        "Use direct fix only if concrete evidence supports both symptom and cause, the affected flow and required "
        "correction are clear, and a focused test or reproducible check can demonstrate the exact bug and its "
        "correction.",
        "Demonstrate the error, fix the cause, then verify.",
        "Verify resolution of the original symptom and passing required regression, acceptance and risk checks.",
        "Do not generate alternatives, build a separate harness, or further minimize an already simple case to satisfy a checklist.",
    )),
    "first targeted investigation leaves two competing causes": ("SKILL.md", (
        "Cause still unclear after the initial investigation, or plausible causes need distinguishing.",
        "Switch before attempting guessed fixes, as soon as uncertainty is evident or any trigger applies:",
        "Read [the full method](references/method.md) completely.",
    )),
    "intermittent state/timing/environment failure": ("SKILL.md", (
        "Intermittent failure or dependence on state, timing or environment.",
    )),
    "performance regression": ("SKILL.md", (
        "Performance regression requiring measurement and isolation.",
    )),
    "apparent fix leaves symptom or bug recurs": ("SKILL.md", (
        "Original symptom survives an apparent fix or recurs.",
        "Reuse completed investigation, repros and checks.",
        "Deepening within accepted scope requires no new Planner or customer approval.",
    )),
    "ordinary implementation develops unexplained test regression": ("SKILL.md", (
        "Trigger: bug or diagnosis task, or an unexplained test failure or regression during ordinary implementation.",
    )),
    "clear cause but material security/data-integrity risk": ("SKILL.md", (
        "Both paths retain required security, data-integrity, acceptance and independent-review checks.",
        "Risk alone does not require extended cause exploration. Ticket and diff size do not select the path.",
    )),
    "handoff with a required check unavailable": ("SKILL.md", (
        "Use compact bullets within task conventions.",
        "Cause: confirmed cause, if established.",
        "Checked: meaningful verification and retrievable original evidence.",
        "Open: remaining uncertainty and any failed, unavailable, or incomplete required checks with their consequences.",
        "Keep the existing handoff and independent review.",
        "No separate diagnosis dossier is required.",
    )),
    "ambiguous cause needs discriminating probes": ("references/method.md", (
        "Remaining ambiguity: rank competing falsifiable hypotheses by evidence and state each prediction.",
        "Probe to distinguish predictions, changing one variable at a time.",
        "Prefer a debugger or REPL, then targeted boundary instrumentation, over indiscriminate logging.",
        "Ask through existing routing only for needed customer knowledge, decisions or permissions.",
    )),
    "rare failure and slow necessary integration check": ("references/method.md", (
        "Intermittent failure: record reproduction rates and controlled conditions before and after the fix.",
        "A single green run is insufficient,",
        "Aim for seconds while keeping necessary slow integration checks.",
        "Performance: establish a baseline and measure/profile, compare or bisect before claiming cause or "
        "improvement.",
    )),
    "no loop; protected production artifact required": ("references/method.md", (
        "No reproducible loop: report attempts and missing evidence. Use provisional hypotheses only to guide safe "
        "evidence collection.",
        "Claims of confirmed cause or fix require supporting evidence.",
        "Request required environment/access, redacted artifacts or production-instrumentation permission through "
        "existing routing.",
        "Missing reproduction grants no additional access or operational authority.",
    )),
    "chain bug cannot be locked down by single-caller test": ("references/method.md", (
        "at a seam that exercises the real failure, including multi-caller or chain behavior as needed.",
        "\n2. Run the regression red before fixing the evidenced cause within scope, then green afterward.",
        "\n3. Rerun the original unminimized scenario.",
        "Document any missing suitable seam or required access precisely. Keep explicit acceptance and safety checks.",
        "A missing seam gives no waiver or authority to redesign architecture.",
    )),
    "human reproduction and task-owned cleanup": ("references/method.md", (
        "Use human-assisted repro only as a necessary last resort, through existing communication and "
        "protected-input facilities.",
        "Never collect passwords or tokens as observations.",
        "Remove only task-owned temporary artifacts and instrumentation within existing ownership and approval limits.",
        "any useful repro as regression coverage or in a clearly designated debug area when justified.",
        "Use existing commit, handoff or task conventions for confirmed cause and meaningful verification.",
    )),
}


def require(text, clauses):
    for clause in clauses:
        assert clause in text, "Missing operative instruction: " + clause


def scenario_contract(root, filename, clauses):
    path = root / SKILL / filename
    assert path.is_file(), "Missing diagnosis instruction: " + str(path)
    require(path.read_text(), clauses)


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
        self.assertIn("bug", meta["description"])
        self.assertIn("regression", meta["description"])
        self.assertLessEqual(len(meta["description"]), 60)
        self.assertNotIn("disable-model-invocation", meta)
        self.assertTrue(body.strip())
        for p in (ROOT / SKILL).rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(), r"/home/|/workspace/|/tmp/")
        self.assertFalse(self.text("references/method.md").startswith("---"))

    def test_export_relative_links_and_contract_mutations(self):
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
            # Remove actual instructions with headings intact, then run the same contract.
            for scenario, (filename, clauses) in SCENARIOS.items():
                path = export / SKILL / filename
                original = path.read_text()
                for clause in clauses:
                    path.write_text(original.replace(clause, "", 1))
                    with self.subTest(scenario=scenario, removed=clause), self.assertRaisesRegex(AssertionError, "Missing operative instruction"):
                        scenario_contract(export, filename, clauses)
                path.write_text(original)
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
