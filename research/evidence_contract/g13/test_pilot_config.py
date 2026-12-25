import unittest

import numpy as np

from research.evidence_contract.g13.oracle_order import upright_turns
from research.evidence_contract.g13.pilot import canonical_date, prediction, schema
from research.evidence_contract.g13.vlm import strict_object


class PilotConfigTest(unittest.TestCase):
    def test_author_rotation(self):
        native = np.float32([[0, 0], [60, 0], [60, 40], [0, 40]])
        for k in range(4):
            self.assertEqual(upright_turns(np.roll(native, -k, axis=0)), k)
        with self.assertRaises(ValueError):
            upright_turns(native[::-1])

    def test_schema_is_independent_of_correctness(self):
        p = {"id_number": prediction("id_number", "001", "est_id")}
        for truth in ("001", "002"):
            spec = {"id_number": {"kind": "identifier", "truth": truth}}
            self.assertTrue(schema(p, spec))
        self.assertEqual(canonical_date("29.02.2024", "est_id"), "2024-02-29")
        self.assertIsNone(canonical_date("29.02.24", "est_id"))
        self.assertIsNone(canonical_date("29.02.2023", "est_id"))
        self.assertIsNone(strict_object('{"dob":"x","dob":"y"}'))
