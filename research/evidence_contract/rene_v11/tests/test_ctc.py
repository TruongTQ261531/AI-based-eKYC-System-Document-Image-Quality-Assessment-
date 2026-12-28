"""Run with the image environment, no models or images needed."""
import math
from pathlib import Path
import unittest
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'reviewer_artifact_v11/image_check'))
from replay import ctc


class Decoder(unittest.TestCase):
    def test_blank(self):
        self.assertEqual(ctc(np.array([[.8,.2],[.9,.1]])),(1.,0.,1.,0.))

    def test_repeat_and_separator(self):
        p = np.array([[.1,.9],[.45,.55],[1.,0.],[.2,.8]])
        entropy,margin,gini,minimum = ctc(p)
        self.assertAlmostEqual(entropy,-sum(x*math.log2(x) for x in [.1,.9,.2,.8])/2)
        self.assertAlmostEqual(margin,.7)
        self.assertAlmostEqual(gini,.25)
        self.assertAlmostEqual(minimum,.8)

    def test_invalid(self):
        for bad in [np.array([[.6,.5]]),np.array([[np.nan,.2]])]:
            with self.assertRaises(AssertionError):
                ctc(bad)


if __name__=='__main__':
    unittest.main()
