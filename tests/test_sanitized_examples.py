import unittest
from pathlib import Path

from agentic_binder_design.leak_check import scan
from agentic_binder_design.holistic_af3_manifest import make_af3_json


class SanitizedPortfolioTests(unittest.TestCase):
    def test_af3_json_uses_supplied_target_sequence(self):
        data = make_af3_json("example", "EVQL", "DIQMT", "TARGETSEQ")
        seqs = {entry["protein"]["id"]: entry["protein"]["sequence"] for entry in data["sequences"]}
        self.assertEqual(seqs["T"], "TARGETSEQ")
        self.assertEqual(data["modelSeeds"], [42])

    def test_repository_has_no_obvious_sensitive_files(self):
        root = Path(__file__).resolve().parents[1]
        findings = scan(root)
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()

