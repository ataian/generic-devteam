"""Static guards against a removed mechanism leaking back into the delivered set."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "manifest.json").read_text())

# This module is repository evidence, not part of the delivered set; it carries
# the tokens it searches for and would otherwise find itself.
GUARD = "references/test_delivery_residue.py"

# Tokens of the demonstration delivery retired in 6.0.0. Historical migration
# prose may name the old owned tree (`demo-handover`) and a leftover project
# file (`<project>/demo/settings.json`); neither is a delivery instruction.
RESIDUES = (
    "disposable-demo",
    "setup_settings",
    "demo_entrypoint",
    "include demo builds",
    "demo builds",
    "fresh demo setting",
    "demo handover",
    "demonstration runtime",
    "project demo password",
)


def delivered_texts():
    """Every delivered file plus the manifest, as (name, text) pairs.

    A listed file that is gone fails here: a delivery list that names a file
    nobody has read would otherwise pass silently.
    """
    for name in MANIFEST["files"]:
        if name == GUARD:
            continue
        path = ROOT / name
        if not path.is_file():
            raise AssertionError(f"delivered file missing: {name}")
        yield name, path.read_text(encoding="utf-8", errors="ignore")
    yield "manifest.json", (ROOT / "manifest.json").read_text()


class DeliveryResidueTests(unittest.TestCase):
    def test_no_delivered_file_carries_the_retired_demo_mechanism(self):
        hits = []
        for name, text in delivered_texts():
            lowered = text.lower()
            hits.extend(f"{name}: {token}" for token in RESIDUES if token in lowered)
        self.assertEqual(hits, [])

    def test_retired_helper_files_stay_out_of_the_delivery(self):
        files = set(MANIFEST["files"])
        retired = {"references/setup_settings.py", "references/test_setup_settings.py"}
        self.assertEqual(sorted(retired & files), [])
        self.assertEqual(sorted(name for name in retired if (ROOT / name).exists()), [])
