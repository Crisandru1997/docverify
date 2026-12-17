import sys
import unittest
from pathlib import Path

# Test the pure scoring module without loading the PDF and image parsers.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend" / "analyzers"))
from score_calculator import calculate_score, strip_deductions


class ScoreTests(unittest.TestCase):
    def test_clean_document(self):
        self.assertEqual(calculate_score([], []), 100)

    def test_default_severity(self):
        self.assertEqual(calculate_score([{}], []), 75)
        self.assertEqual(calculate_score([], [{}]), 90)

    def test_mixed_custom_and_default(self):
        self.assertEqual(calculate_score([{"deduction": 12}, {}], [{}, {"deduction": 0}]), 53)

    def test_score_bounds(self):
        self.assertEqual(calculate_score([{}] * 5, [{}]), 0)
        self.assertEqual(calculate_score([], [{"deduction": -1}]), 100)

    def test_public_findings_hide_internal_weights(self):
        findings = [{"label": "PDF", "desc": "Metadatos", "deduction": 5}]
        self.assertEqual(strip_deductions(findings), [{"label": "PDF", "desc": "Metadatos"}])
        self.assertEqual(findings[0]["deduction"], 5)
