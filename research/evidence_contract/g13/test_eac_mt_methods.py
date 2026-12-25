import unittest

import numpy as np

from research.evidence_contract.g13.eac_mt_methods import (
    EXPERIMENTS, aurc, calibrate, contrasts, design_matrix, make_folds, preprocess, raw_rank, tied_expected,
)


class MethodTest(unittest.TestCase):
    def test_grouped_type_folds_are_outcome_independent(self):
        rows = [dict(kind=str(t), id=f"mock/{t}/{i}", panel="pilot20" if i < 2 else "dev30",
                     error=i % 2) for t in range(10) for i in range(5)]
        folds = make_folds(rows, "fixture")
        self.assertEqual(np.bincount(folds).tolist(), [10]*5)
        for t in range(10):
            self.assertEqual(set(folds[t*5:(t+1)*5]), set(range(5)))
        self.assertEqual(folds.tolist(), make_folds([dict(r, error=0) for r in rows], "fixture").tolist())

    def test_nested_columns_keep_baseline_and_availability(self):
        rows = [{"features": {"standard/quality_fail": 0, "role/dob/gap": .4,
                              "generic/dob/support": .5, "aligned/dob/same_rival_gap": None}}]
        spec = {e[0]: e for e in EXPERIMENTS}
        b9 = design_matrix(rows, spec["B9"])[1]
        full, cols = design_matrix(rows, spec["full"])
        self.assertEqual(set(cols) - set(b9), {"aligned/dob/same_rival_gap"})
        self.assertTrue(np.isnan(full[0, cols.index("aligned/dob/same_rival_gap")]))
        self.assertEqual(design_matrix(rows, spec["drop_same_rival_gap"])[1], b9)

    def test_preprocessing_and_fit_only_transform(self):
        train = np.array([[1., np.nan], [3., 2.]])
        observed = np.array([[5., np.nan]])
        x, z = preprocess(train, observed)
        np.testing.assert_allclose(x, [[-1., 0., 0., 1.], [1., 0., 0., 0.]])
        np.testing.assert_allclose(z, [[3., 0., 0., 1.]])
        scores, slope = calibrate(np.array([-2., -1., 1., 2.]), np.array([0, 0, 1, 1]), np.array([-1., 1.]))
        self.assertGreater(slope, 0)
        self.assertLess(scores[0], scores[1])

    def test_seeded_nonlinear_model_and_tie_budget(self):
        x = np.arange(20, dtype=float).reshape(10, 2)
        y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
        first = raw_rank(x, y, x, ("forest", 2), 9)
        np.testing.assert_array_equal(first, raw_rank(x, y, x, ("forest", 2), 9))
        self.assertEqual(tied_expected(np.array([2., 1., 1., 1.]), np.array([0, 0, 1, 1]), 2), 2/3)
        labels = np.array([0, 0, 1, 1])
        self.assertAlmostEqual(aurc(np.array([.1, .2, .8, .9]), labels), (1/3 + 2/4)/4)
        self.assertAlmostEqual(aurc(np.zeros(4), labels), .5)

    def test_paired_changes(self):
        y = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0])
        rows = [dict(kind="x", wrong=0, harmful=0, nonvalue=int(v)) for v in y]
        a = np.array([4., 5., 2., 3., 0., 0., 0., 0., 0., 0.])
        b = np.array([4., 0., 0., 5., 3., 0., 0., 0., 0., 0.])
        out = contrasts(a, b, y, np.array(list("abcdefghij")), rows, draws=30)
        self.assertEqual((out["added_error_pairs"], out["lost_error_pairs"]), (1, 0))
        self.assertAlmostEqual(out["recall_difference"], 1/3)
        self.assertAlmostEqual(out["accepted_risk_difference"], -1/7)
