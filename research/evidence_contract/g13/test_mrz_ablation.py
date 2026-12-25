"""Synthetic unit tests for G13.11-D MRZ extraction & verification independence."""
import unittest

from research.evidence_contract.g13.mrz_ablation import (
    extract_ablation_fields,
    mrz_line2_checkdigit_gate,
    viz_mrz_cross_check_gate,
)
from research.evidence_contract.g13.test_field_adapter import make_td3_line2, tok


class TestMrzAblation(unittest.TestCase):
    def test_viz_only_ignores_mrz_while_mrz_only_uses_mrz(self):
        l2 = make_td3_line2("AB1234567", dob6="900512", exp6="300512")
        tokens = [
            tok("Date of birth", 10, 10, 100, 28),
            tok("12.05.1990", 10, 34, 100, 52),
            tok("Date of expiry", 150, 10, 260, 28),
            tok("12.05.2030", 150, 34, 240, 52),
            # No Passport No label -> viz_only has no id_number label, only MRZ has AB1234567
            tok(l2, 10, 200, 450, 220),
        ]
        viz_f, viz_s = extract_ablation_fields(tokens, "viz_only")
        self.assertEqual(viz_f["dob"], "1990-05-12")
        self.assertEqual(viz_f["expiry_date"], "2030-05-12")
        # viz_only domain fallback picks unique AB1234567 only if clean token exists outside MRZ!
        self.assertNotIn("id_number", viz_f)
        self.assertEqual(viz_s["id_number"], "missing")

        mrz_f, _ = extract_ablation_fields(tokens, "mrz_only")
        self.assertEqual(mrz_f["id_number"], "AB1234567")
        self.assertEqual(mrz_f["dob"], "1990-05-12")
        self.assertEqual(mrz_f["expiry_date"], "2030-05-12")

    def test_viz_mrz_cross_check_catches_disagreement(self):
        l2 = make_td3_line2("AB1234567", dob6="900512", exp6="300512")
        tokens = [tok("12.05.1990", 10, 34, 100, 52), tok("12.05.2030", 150, 34, 240, 52), tok(l2, 10, 200, 450, 220)]
        self.assertTrue(mrz_line2_checkdigit_gate(tokens, True))
        self.assertIsNone(mrz_line2_checkdigit_gate(tokens, False))

        specs = {
            "id_number": {"kind": "identifier", "truth": "AB1234567"},
            "dob": {"kind": "date", "truth": "1990-05-12"},
            "expiry_date": {"kind": "date", "truth": "2030-05-12"},
        }
        good_viz = {
            "id_number": {"status": "value", "value": "AB1234567"},
            "dob": {"status": "value", "value": "1990-05-12"},
            "expiry_date": {"status": "value", "value": "2030-05-12"},
        }
        bad_viz = dict(good_viz, id_number={"status": "value", "value": "AB1234568"})
        self.assertTrue(viz_mrz_cross_check_gate(tokens, good_viz, specs, True))
        self.assertFalse(viz_mrz_cross_check_gate(tokens, bad_viz, specs, True))


if __name__ == "__main__":
    unittest.main()
