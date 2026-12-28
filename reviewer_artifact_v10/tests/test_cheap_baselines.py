"""SYNTHETIC_VALIDATION of gate identification and clustered rank calculations."""
from itertools import permutations
import unittest

import numpy as np

from scripts.cheap_baselines import flat_mask, metrics


class Controls(unittest.TestCase):
    def test_gate_identification(self):
        pixel = np.array([[0., 0.], [.01, 0.], [0., 0.], [0., 0.]])
        null = np.array([[0., 0.], [.01, 0.], [0., 0.], [0., .2]])
        fixed = np.array([[0, 0], [0, 1], [0, 1], [0, 0]], dtype=bool)
        flat, unknown = flat_mask(pixel, null, fixed, [0, 1])
        self.assertEqual(flat.tolist(), [False, False, True, True])
        self.assertEqual(unknown.tolist(), [True, False, False, False])
        with self.assertRaisesRegex(ValueError, "unresolved"):
            flat_mask(pixel, null, fixed, [0, 2])

    def test_inconsistent_shared_gate(self):
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            flat_mask(np.array([[0., .2]]), np.array([[.4, .2]]),
                      np.zeros((1, 2), dtype=bool), [0, 0])

    def test_zero_versus_tiny_positive(self):
        x = np.array([[0.], [1.e-15]])
        flat, unknown = flat_mask(x, x, np.zeros(x.shape, dtype=bool), [0])
        self.assertFalse(flat.any())
        self.assertEqual(unknown.tolist(), [True, False])

    def test_weighted_ties_against_exhaustive_permutation(self):
        y = np.array([1, 0, 1, 0])
        s = np.array([.4, .4, .6, .1])
        weights = np.array([[2, 1, 1, 1], [0, 2, 1, 0], [2, 1, 0, 0], [1, 1, 1, 1]])
        for w, observed in zip(weights, metrics(y, s, weights)):
            yy, ss = np.repeat(y, w), np.repeat(s, w)
            expected = []
            for perm in permutations(range(len(yy))):
                order = list(perm)
                if np.any(np.diff(ss[order]) > 0):
                    continue
                errors = 1 - yy[order]
                ranks = np.arange(1, len(yy) + 1)
                auc = np.mean([i < j for i in np.where(errors == 0)[0]
                               for j in np.where(errors == 1)[0]])
                risk = np.cumsum(errors) / ranks
                ap = np.mean((np.cumsum(errors[::-1]) / ranks)[errors[::-1] == 1])
                expected.append([auc, risk.mean(), risk[round(.8*len(yy))-1], ap])
            np.testing.assert_allclose(observed, np.mean(expected, axis=0), atol=1.e-12)

    def test_one_class_omitted(self):
        result = metrics(np.array([1, 0]), np.array([.2, .8]),
                         np.array([[2, 0], [0, 2], [1, 1]]))
        self.assertTrue(np.isnan(result[:2]).all())
        self.assertEqual(result[2, 0], 0.)
