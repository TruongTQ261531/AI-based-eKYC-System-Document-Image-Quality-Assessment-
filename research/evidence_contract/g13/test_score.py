"""Hand-counted software fixtures. These rows are never study observations."""
from copy import deepcopy
import unittest

from score import category, evaluate, judge, normalize, rate


def prediction(value):
    return {"status": "value", "value": value}


def row(identity, scan, photo, accepts):
    spec = {"kind": "identifier", "truth": "001"}
    def cap(values, accept):
        return {"predictions": dict(zip(("a", "b"), values)),
                "gates": {"combined": accept, "schema": True, "mrz": None},
                "confidence": 0.8}
    return {"physical_document_id": identity, "split": "pilot", "document_type": "test",
            "fields": {"a": spec, "b": spec}, "scan": cap(scan, accepts[0]),
            "photo": cap(photo, accepts[1])}


class TestPairedScore(unittest.TestCase):
    def test_conservative_normalization(self):
        text = {"kind": "text"}
        self.assertEqual(normalize(" e\u0301 ", text), "é")
        for left, right in [("001", "1"), ("A-B", "AB"), ("A  B", "A B"), ("a", "A"),
                            ("А", "A"), ("１２", "12")]:
            self.assertNotEqual(normalize(left, text), normalize(right, text))
        date = {"kind": "date", "truth": "2024-02-29"}
        self.assertEqual(judge(prediction("2023-02-29"), date), ("malformed", None))
        self.assertEqual(judge(prediction("2024-2-29"), date), ("malformed", None))
        self.assertEqual(judge(prediction("2024-02-29"), date)[0], "correct")
        with self.assertRaises(ValueError):
            judge(prediction(""), {"kind": "date", "truth": "2023-02-29"})
        self.assertEqual(normalize("09/01/2024", {"kind":"date", "format":"DMY/slash"}), "2024-01-09")

    def test_taxonomy_with_explicit_nonvalue_residual(self):
        spec = {"kind": "text", "truth": "ref"}
        pairs = [("ref", "ref", "both_correct"), ("ref", "x", "scan_correct_photo_wrong"),
                 ("x", "ref", "scan_wrong_photo_correct"), ("x", "x", "both_wrong_same_value"),
                 ("x", "z", "both_wrong_different_values")]
        for a, b, label in pairs:
            self.assertEqual(category(judge(prediction(a), spec), judge(prediction(b), spec)), label)
        for status in ("missing", "abstained", "malformed"):
            absent = judge({"status": status}, spec)
            self.assertEqual(absent, (status, None))
            self.assertEqual(category(absent, absent), "both_wrong_no_comparable_values")

    def test_denominators_and_tied_coverage(self):
        ok, bad = prediction("001"), prediction("1")
        samples = [row("test1", [ok, bad], [bad, bad], [False, True]),
                   row("test2", [ok, ok], [ok, ok], [True, True])]
        out = evaluate(samples)
        gate = out["capture_gates"]["combined"]
        self.assertEqual(gate["field_error_conditioned_false_pass"], rate(2,3))
        self.assertEqual(gate["accepted_field_error_risk"], rate(2,6))
        self.assertEqual(gate["capture_harmful_pass_prevalence"], rate(1,4))
        self.assertEqual(gate["accepted_capture_error_risk"], rate(1,3))
        self.assertEqual(gate["coverage"], rate(3,4))
        self.assertEqual(out["combined_harmful_pass_prevalence_either_capture_per_id"], rate(1,2))
        self.assertEqual(out["same_wrong_per_field_pair"], rate(1,4))
        self.assertEqual(out["scan_to_photo_given_correct_scan"], rate(1,3))
        self.assertEqual(out["photo_to_scan_given_correct_photo"], rate(0,2))
        self.assertEqual(out["combined_missed_regressions_by_destination"]["photo"], rate(1,1))
        self.assertEqual(out["capture_gates"]["mrz"]["accepted_field_error_risk"], rate(0,0))
        self.assertEqual(out["capture_gates"]["schema"]["field_error_conditioned_false_pass"], rate(3,3))
        self.assertEqual(out["capture_risk_coverage"], [
            {"threshold": 0.8, "accepted": 4, "harmful": 2, "coverage": 1., "risk": .5}])
        samples[0]["photo"]["confidence"] = None
        self.assertIsNone(evaluate(samples)["capture_risk_coverage"])

    def test_rejects_contamination_and_incomplete_input(self):
        ok = prediction("001")
        sample = row("test", [ok,ok], [ok,ok], [True,True])
        with self.assertRaises(ValueError):
            evaluate([sample, sample])
        for key, value in [("split", "holdout"), ("fields", {}), ("physical_document_id", "")]:
            with self.assertRaises(ValueError):
                evaluate([{**sample, key: value}])
        for key, value in [("gates", {"combined": None}), ("predictions", {"a": ok}),
                           ("confidence", float("nan"))]:
            other = deepcopy(sample)
            other["photo"][key] = value
            with self.assertRaises(ValueError):
                evaluate([other])


if __name__ == "__main__":
    unittest.main()
