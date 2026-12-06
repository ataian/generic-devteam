"""Static guards against a removed mechanism leaking back into the delivered set."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "manifest.json").read_text())

# Tokens of the demonstration delivery retired in 6.0.0. Historical migration
# prose may name the old owned tree (`demo-handover`) and a leftover project
# file (`<project>/demo/settings.json`); neither is a delivery instruction.
RESIDUES = (
    "disposable-demo",
    "setup_settings",
    "demo_entrypoint",
    "include demo builds",
    "fresh demo setting",
)

TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".template", ".yaml", ".txt"}


class DeliveryResidueTests(unittest.TestCase):
    def test_no_delivered_file_carries_the_retired_demo_mechanism(self):
        hits = []
        for name in MANIFEST["files"]:
            path = ROOT / name
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            hits.extend(f"{name}: {token}" for token in RESIDUES if token in text)
        self.assertEqual(hits, [])

    def test_retired_helper_files_stay_out_of_the_delivery(self):
        files = set(MANIFEST["files"])
        retired = {"references/setup_settings.py", "references/test_setup_settings.py"}
        self.assertEqual(sorted(retired & files), [])
        self.assertEqual(sorted(name for name in retired if (ROOT / name).exists()), [])


if __name__ == "__main__":
    unittest.main()
