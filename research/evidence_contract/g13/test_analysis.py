import unittest

from scipy.stats import binom, binomtest

from pilot_analysis import analyze, compare, matched_gate_budget
from planning import expected_wilson_width, mcnemar_power
from test_score import prediction, row


class AnalysisTest(unittest.TestCase):
    def test_power_against_enumeration(self):
        n, f, r = 12, 0.3, 0.1
        expected = sum(binom.pmf(d, n, f+r) * binom.pmf(k, d, f/(f+r))
                       for d in range(1, n+1) for k in range(d+1)
                       if binomtest(k, d).pvalue <= 0.05)
        self.assertAlmostEqual(expected, mcnemar_power(n, f, r))
        self.assertLess(expected_wilson_width(384, .01), expected_wilson_width(250, .01))

    def test_transitions_and_cluster_unit(self):
        good, bad = prediction("001"), prediction("01")
        a = row("fixture", [good, bad], [bad, bad], [True, False])
        b = row("fixture", [good, good], [good, bad], [True, True])
        out = compare([a], [b])
        self.assertEqual(out["error_to_correct"], {"n": 2, "d": 3, "rate": 2/3})
        self.assertEqual((out["newly_harmful_captures"], out["resolved_harmful_captures"]), (1, 1))
        self.assertEqual(analyze([a])["paired_field_accuracy_effect"]["photo_minus_scan_pp"], -50)
        budget = matched_gate_budget([a], [b], "combined")
        self.assertEqual(budget["matched_coverage"]["rate"], .5)
        self.assertEqual([risk["rate"] for risk in budget["expected_accepted_capture_risks"]], [1, .5])
        b["physical_document_id"] = "different_fixture"
        with self.assertRaises(ValueError):
            compare([a], [b])
