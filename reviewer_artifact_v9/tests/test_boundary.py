import unittest
from sensitivity.system import classify, select


class BoundaryTests(unittest.TestCase):
    def test_strict(self):
        self.assertEqual(classify(5,-.02),'TN')
        self.assertEqual(classify(5,-.021),'FP')
        self.assertEqual(classify(5.01,-.02),'FN')
        self.assertEqual(classify(5.01,-.021),'TP')

    def test_bands(self):
        self.assertEqual(list(map(select,[0,.5,4,5,7,7.01])),
                         ['non_degrading','mild','boundary','boundary','boundary','severe'])
