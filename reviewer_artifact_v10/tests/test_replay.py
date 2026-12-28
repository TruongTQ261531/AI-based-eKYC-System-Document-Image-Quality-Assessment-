import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np

from scripts import analysis, queue
from scripts.reproduce_fixed_budget_from_deidentified import tie_groups, recall_at
from verify_claims import verify_manifest, strict, movements


class Replay(unittest.TestCase):
    def test_sha_failure(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"MANIFEST.sha256").write_text("0"*64+"  altered\n")
            (root/"altered").write_text("test")
            with self.assertRaises(ValueError):
                verify_manifest(root)

    def test_strict_json(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"check.json"
            for value in ("Infinity","-Infinity","NaN"):
                path.write_text(value)
                with self.assertRaises(ValueError):
                    strict(path)

    def test_guard_boundaries(self):
        self.assertEqual(analysis.guard(5.,-.02),"TN")
        self.assertEqual(analysis.guard(5.01,-.02),"FN")
        self.assertEqual(analysis.guard(5.01,-.021),"TP")

    def test_ties(self):
        scores = np.array([1.,.5,.5,0.,0.,0.,0.,0.,0.,0.])
        y = np.array([0,1,0,0,0,0,0,0,0,0])
        self.assertEqual(recall_at(tie_groups(scores),y,np.ones(10,int),20),.5)
        self.assertAlmostEqual(queue.ap(y,queue.rank(scores)),(.5+1/3)/2)

    def test_admission(self):
        policy = dict(joint=dict(accept_correct_to_accept_error=2,reject_correct_to_accept_error=1,
                                 reject_error_to_reject_error=717),
                      movements=dict(admission_changed=1,newly_harmful=3,stable_accept_correct_to_error=2))
        self.assertEqual(movements(policy),(1,3,2))
