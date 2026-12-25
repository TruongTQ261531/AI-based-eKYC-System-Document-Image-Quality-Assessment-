"""Synthetic cases only. No image, model, cache or scoring reference required."""
import json
from unittest import TestCase
from unittest.mock import patch

from . import replay as r
from .preflight import metadata

VALUES = dict(id_number="00123", dob="1990-02-01", expiry_date="2030-03-02")
TOKENS = [{"text": s} for s in ("00123", "01.02.1990", "2030-03-02")]


def flags(output=VALUES, quality=True, rapid=TOKENS, pp=TOKENS, roles=VALUES):
    with patch.object(r.q, "extract_fields", return_value=(roles, {k: "value" for k in roles})) as adapter:
        result = r.decide(json.dumps(output), quality, rapid, pp)
        adapter.assert_called_once_with(pp, mode="combined_domain")
        return tuple(int(result["gates"][g]) for g in r.GATES)


class Diagnostic(TestCase):
    def test_basic_gates(self):
        self.assertEqual(flags(), (1, 1, 1, 1, 1, 1))
        self.assertEqual(flags(quality=False), (0,) * 6)
        for value in (None, "uncertain"):
            self.assertEqual(flags({**VALUES, "dob": value}), (1, 0, 0, 0, 0, 0))
        self.assertEqual(flags({**VALUES, "dob": "impossible"}), (0,) * 6)

    def test_literal_does_not_assign_role(self):
        swapped = dict(VALUES, dob=VALUES["expiry_date"], expiry_date=VALUES["dob"])
        self.assertEqual(flags(roles=swapped), (1, 1, 1, 1, 0, 0))
        self.assertEqual(flags(roles={}), (1, 1, 1, 1, 0, 0))

    def test_role_without_literal_and_separate_readers(self):
        self.assertEqual(flags(pp=TOKENS[1:]), (1, 1, 1, 0, 1, 0))
        for text in ("123", "No. 00123"):
            self.assertEqual(flags(rapid=[{"text": text}, *TOKENS[1:]]), (1, 1, 0, 1, 1, 1))

    def test_workload(self):
        self.assertEqual(r.workload(8, 4, 10), dict(feasible=1, expected_harmful=40/12, minimum=2, maximum=4))
        self.assertEqual(r.workload(8, 4, 12)["minimum"], 4)
        self.assertEqual(r.workload(0, 0, 10), dict(feasible=0, shortfall=10))

    def test_reference_span_not_decoded(self):
        row = dict(physical_document_id=1, document_type=2, capture_modality=3,
                   sha256=4, image_path=5, split_assignment=6)
        line = json.dumps(dict(row, field_category=7, fields=8, ground_truth_reference=9), sort_keys=True)
        self.assertEqual(metadata(line.replace('"fields": 8', '"fields": INVALID').encode()), row)
        with self.assertRaises(ValueError):
            metadata(b"{}")

    def test_freeze_both_panels_before_scoring(self):
        events = []
        row = dict(identity=1, kind=2, modality=3, fingerprint=4, times={}, inputs=())
        panels = {p: [row] for p in r.PANELS}
        with patch.object(r, "verified_inputs", return_value=panels), \
                patch.object(r, "decide", side_effect=lambda: events.append(1) or {}), \
                patch.object(r.q, "records", side_effect=RuntimeError("scoring")):
            with self.assertRaisesRegex(RuntimeError, "scoring"):
                r.run()
        self.assertEqual(events, [1, 1])

    def test_distinct_harms_and_omission(self):
        rows = [dict(identity=1, error=True, wrong=True), dict(identity=1, error=True, wrong=True),
                dict(identity=2, error=True, wrong=False), dict(identity=3, error=False, wrong=False)]
        self.assertEqual(r.counts(rows), dict(accepted=4, correct=1, harmful=3, wrong_value=2,
                                             nonvalue_only=1, harmful_ids=2))
        self.assertFalse(r.numeric_only({"data": "text"}))
