"""SE.08-R focused checks. No checkpoint or reader dependencies for test inputs."""
import unittest
from dataclasses import replace

from ...gate_transfer import Bootstrap, Capture, stable_hash
from . import se08r_cached_replay as se


def sample(kind="esp_id", identity="one", **changed):
    fields = {k: ("correct", changed.get(k, "correct")) for k in se.ROLES[kind]}
    return Capture(identity, kind, "synthetic", "scan", fields, (), (.9, .9), {"combined": (True, True)})


class Robustness(unittest.TestCase):
    def test_seven_is_conditional(self):
        for k in se.ROLES:
            row = sample(k, id_number="missing")
            self.assertEqual(se.masks(row, 1)["common_presence_seven"], k not in se.SEVEN)
            self.assertFalse(se.masks(row, 1)["common_presence"])
            self.assertTrue(se.masks(row, 0)["common_presence"])
        with self.assertRaises(ValueError):
            se.masks(replace(row, gates={"combined": (True, None)}), 1)

    def test_only_prediction_validity_affects_presence(self):
        for state in ("correct","wrong_value","malformed","abstained","missing"):
            row = sample(dob=state)
            self.assertEqual(se.masks(row, 1)["presence"], state in ("correct","wrong_value"))

    def test_workload_never_refills(self):
        rows = [sample(identity=str(i)) for i in range(4)]
        rows[2] = replace(rows[2], scores=(.95, None))
        rows[3] = replace(rows[3], scores=(.95, float("inf")))
        self.assertEqual(se.ranked(rows,[False,True,True,True],1,2,stable_hash), (None,1))
        chosen, n = se.ranked(rows,[True]*4,1,1,stable_hash)
        self.assertEqual(n,2)
        self.assertEqual(chosen,{min(range(2),key=lambda i:stable_hash(f"ease-gate-confirm-v1/{i}/scan/0"))})

    def test_mixed_regression_and_clustering(self):
        row = sample(dob="wrong_value", id_number="missing")
        other = replace(sample(dob="wrong_value"),modality="photo")
        rows = [row,other]
        out = se.detailed_gate(rows,[(True,True)]*2,None,None)["event_detail"]
        self.assertEqual(out["hidden"]["mixed"],1)
        self.assertEqual(out["hidden"]["physical_ids"],1)
        self.assertEqual(out["field_regressions_passed_both"],{"missing":1,"wrong_value":2})
        both = [(True, se.masks(r,1)["presence"]) for r in rows]
        self.assertEqual(se.composition(rows,both)["hidden"]["wrong_only"],1)

    def test_target_only_and_attenuation(self):
        rows = [sample(dob="missing"), sample(identity="two")]
        full, restricted = [(True,False)]*2, [(False,False),(True,False)]
        with self.assertRaises(ValueError):
            se.composition(rows,[(False,True)]*2,True)
        details = se.detailed_gate(rows,full,None,None,target_only=True)["event_detail"]
        self.assertEqual(details["marginal_error"]["nonvalue_only"],1)
        self.assertEqual(details["marginal_correct"]["captures"],1)
        result = se.interaction(rows, full, restricted, Bootstrap(rows, 40))
        self.assertEqual(result["errors_removed"]["difference"],.5)
        self.assertEqual(result["correct_removed"]["difference"],0)
