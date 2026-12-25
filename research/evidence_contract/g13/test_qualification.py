import unittest
from unittest.mock import patch

import numpy as np

from research.e2e_pipeline import to_source

from research.evidence_contract.g13.qualification import mapped_field, operational_gates, vlm_fields
from research.evidence_contract.g13.qualification_analysis import fixed_budget_risk, legacy_projection, requested_projection
from research.evidence_contract.g13.qualification_cyrillic import fallback
from research.evidence_contract.g13.qualification_evidence import auxiliary_support, capture_evidence, paired_evidence


class QualificationTests(unittest.TestCase):
    def test_prediction_conversion(self):
        p = vlm_fields('{"id_number":"001Аé","dob":"2000-02-29","expiry_date":null}')
        self.assertEqual(p["id_number"]["value"], "001Аé")
        self.assertEqual(p["dob"]["value"], "2000-02-29")
        self.assertEqual(p["expiry_date"]["status"], "missing")
        self.assertEqual(mapped_field("dob", "2001-02-29")["status"], "malformed")
        self.assertEqual(vlm_fields('{"id_number":"uncertain"}')["id_number"]["status"], "abstained")
        self.assertEqual(vlm_fields('{"id_number":1}')["id_number"]["status"], "malformed")
        self.assertEqual(vlm_fields('{"id_number":"001","id_number":"1"}')["dob"]["status"], "malformed")

    def test_deployment_schema_uses_only_predictions_and_quality(self):
        p = vlm_fields('{"id_number":"001","dob":null,"expiry_date":"uncertain"}')
        self.assertEqual(operational_gates(p, True), dict(schema=True, quality=True, combined=True))
        self.assertFalse(operational_gates(p, False)["combined"])
        p["dob"] = {"status": "malformed"}
        self.assertFalse(operational_gates(p, True)["schema"])

    def test_budget_ties(self):
        reference = {"id_number": {"kind": "identifier", "truth": "001"}}
        good = {"predictions": {"id_number": mapped_field("id_number", "001")}, "confidence": .9}
        bad = {"predictions": {"id_number": mapped_field("id_number", "01")}, "confidence": .9}
        rows = [{"fields": reference, "scan": good, "photo": bad} for _ in range(10)]
        self.assertEqual([b["expected_risk"] for b in fixed_budget_risk(rows)], [.5] * 5)

    def test_source_frame_and_missing_evidence(self):
        token = {"box": [[1, 2], [2, 2], [2, 3], [1, 3]], "text": "001", "confidence": .9}
        offset = np.asarray([[1, 0, 30], [0, 1, 10], [0, 0, 1]])
        self.assertEqual(to_source([token], offset)[0]["box"][0], [31, 12])
        a = capture_evidence({"text": '{"id_number":"001"}', "seconds": 2}, True)
        b = capture_evidence({"text": '{"id_number":"uncertain"}', "seconds": 3}, True)
        self.assertIsNone(a["native_confidence"])
        self.assertIsNone(paired_evidence(a, b)["prediction_agreement"]["id_number"])
        self.assertEqual(auxiliary_support(a["fields"], [token]), {"assessed_values": 1, "literal_matches": 1})

    def test_frozen_native_role_projection(self):
        self.assertEqual(legacy_projection('```json\n{"id_number":"001","personal_number":"009"}\n```')["id_number"]["value"], "001")
        self.assertEqual(legacy_projection('{"personal_number":"009"}')["id_number"]["status"], "missing")
        self.assertEqual(legacy_projection('{"id_number":"001","unexpected":"001"}')["id_number"]["status"], "malformed")
        self.assertEqual(legacy_projection('{"id_number":"001","id_number":"009"}')["id_number"]["status"], "malformed")
        self.assertEqual(requested_projection('{"id_number":"001","unexpected":"009"}')["id_number"]["value"], "001")
        self.assertEqual(requested_projection('{"unexpected":"009"}')["id_number"]["status"], "missing")

    def test_cyrillic_fallback_preserves_supplied_values(self):
        primary = vlm_fields('{"id_number":null,"dob":"2000-01-01"}')
        candidate = vlm_fields('{"id_number":"0001","dob":"2001-01-01"}')
        self.assertEqual(fallback(primary, [{"text": "English words"}]), (primary, False))
        with patch("research.evidence_contract.g13.qualification_cyrillic.fields", return_value=candidate):
            merged, allowed = fallback(primary, [{"text": "СЕРИЯ НОМЕР"}])
        self.assertTrue(allowed)
        self.assertEqual(merged["id_number"]["value"], "0001")
        self.assertEqual(merged["dob"], primary["dob"])
