"""Small oracle checks for the post-hoc analyses. No OCR calls."""
import importlib.util
import itertools
from pathlib import Path
import unittest
import numpy as np


def local(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


q = local("queue")
s = local("sensitivity")


class Checks(unittest.TestCase):
    def test_uniform_ap(self):
        y = np.array([1,0,0,1,0])
        aps = []
        for order in itertools.permutations(y):
            aps.append(sum(sum(order[:i])/i for i,event in enumerate(order,1) if event)/2)
        self.assertAlmostEqual(q.ap(y,q.rank(np.zeros(5))),np.mean(aps))

    def test_weighted_tie(self):
        y = np.array([1,0,0])
        a = q.recall(y,{"x":q.rank(np.array([1,1,0]))},np.array([[2,2,1],[0,1,2]]))
        np.testing.assert_allclose(a["x"],[[.25,.25,.5]])

    def test_zero_weight_prefix(self):
        y = np.array([0,1,1])
        a = q.recall(y,{"x":q.rank(np.array([3,2,1]))},np.array([[0,1,1]]))
        np.testing.assert_allclose(a["x"],[[.5,.5,.5]])

    def test_guard(self):
        self.assertEqual(s.decisions(5.,-.02),"TN")
        self.assertEqual(s.decisions(5.01,-.02),"FN")
        self.assertEqual(s.decisions(5.01,-.021),"TP")
        self.assertEqual(s.decisions(5.,-.021),"FP")

    def test_auc(self):
        self.assertEqual(s.auc(np.array([1,0]),np.array([.5,.5])),.5)
        with self.assertRaises(ValueError):
            s.auc(np.array([1,1]),np.array([.5,.5]))


if __name__ == "__main__":
    unittest.main()
