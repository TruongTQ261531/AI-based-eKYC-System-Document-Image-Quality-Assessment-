"""Adversarial checks, tiny enumerations, and held-out interval verification."""
import itertools
import json
from pathlib import Path
import unittest

import numpy as np
from reproduce_locked_threshold import (transitions, frequencies, estimate, bootstrap,
                                        worst_case, HERE)


class LockedTests(unittest.TestCase):
    def test_non_nested(self):
        with self.assertRaises(ValueError):
            transitions({"joint": {"reject_error_to_accept_error": 1}}, 1)

    def test_changed_outcome(self):
        with self.assertRaises(ValueError):
            transitions({"joint": {"accept_correct_to_accept_error": 1}}, 1)

    def test_nonidentified(self):
        event = dict(physical_ids=1, captures=2, by_type={"a": 2})
        with self.assertRaises(ValueError):
            frequencies({"event_detail":{"marginal_error":event}}, {"a":3})

    def test_empty_risk(self):
        rec = transitions({"joint":{"accept_error_to_reject_error":1}}, 1)
        self.assertIsNone(rec["refit_accepted_risk"])

    def test_worst_case_against_enumeration(self):
        for k,n in ((2,2),(2,3),(3,2)):
            by_total = {}
            for x in itertools.product(range(3), repeat=k*n):
                y = np.asarray(x).reshape(k,n)/2
                v = y.var(axis=1, ddof=1).sum()/(k*k*n)
                by_total[sum(x)] = max(v,by_total.get(sum(x),0))
            for m,v in by_total.items():
                self.assertAlmostEqual(worst_case(k,n,m)["discrete"], v)

    def test_histogram(self):
        lock = json.loads((HERE/"locked_inputs.json").read_bytes())
        p = next(f for f in (HERE.parent, *[r/"reviewer_artifact_v8" for r in HERE.parents])
                 if (f/"data/se08r_aggregate.json").is_file())
        q = json.loads((p/"data/se08r_aggregate.json").read_bytes())
        b = q["policies"]["none"]["same_target_cutoff_transfer_vs_requalified"]
        groups = frequencies(b, lock["enrollment"]["ids_by_type"])
        point = estimate(groups)
        dist = bootstrap(groups,lock["primary"])
        self.assertEqual(point["df"], 350)
        self.assertAlmostEqual(point["estimate"], 30/720)
        np.testing.assert_allclose([point["lo"],point["hi"]],lock["check_only"]["t_95"],atol=1e-14,rtol=0)
        for k in ("exact_law_percentiles","simulated_percentiles"):
            np.testing.assert_allclose(dist[k],lock["check_only"]["bootstrap_95"],atol=1e-14,rtol=0)
        self.assertEqual(dist["valid"],10000)


if __name__ == "__main__":
    unittest.main()
