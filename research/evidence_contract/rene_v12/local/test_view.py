"""Synthetic geometry fixtures. Never open any subject images or checkpoints."""
import hashlib
import unittest
import cv2
import numpy as np
from collections import Counter
from recover import restore, failure


class Reconstruction(unittest.TestCase):
    def setUp(self):
        self.im = np.arange(48*48*3,dtype=np.uint8).reshape(48,48,3)
        self.mat = np.array([[1.,0.,-7.],[0.,1.,3.],[0.,0.,1.]])
        self.g = dict(mode='four_corner_warp',shape=list(self.im.shape),inverse_transform=self.mat.tolist())

    def fixture(self,white):
        value = cv2.warpPerspective(self.im,np.linalg.inv(self.mat),(48,48),borderValue=(255,255,255) if white else 0)
        self.g['view_sha256'] = hashlib.sha256(value).hexdigest()
        return value,[dict(view_sha256=self.g['view_sha256']) for _ in range(2)]

    def test_fills(self):
        for flag,method in [(False,'stored_inverse'),(True,'white_inverse')]:
            value,arms = self.fixture(flag)
            c = Counter()
            self.assertTrue(np.array_equal(restore(self.im,self.g,arms,c),value))
            self.assertEqual(c,{method:1})

    def test_bad_pixels(self):
        _,arms = self.fixture(True)
        self.im[23,20,1] ^= 1
        with self.assertRaisesRegex(ValueError,'Reconstructed view digest'):
            restore(self.im,self.g,arms,Counter())

    def test_bad_reader(self):
        _,arms = self.fixture(False)
        arms[1]['view_sha256'] = 'wrong'
        with self.assertRaisesRegex(ValueError,'Reader view digest'):
            restore(self.im,self.g,arms,Counter())

    def test_privacy(self):
        r = failure(ValueError('record specific content'),dict(stage='warp',counts=Counter()))
        self.assertEqual(r['reason'],'OTHER')
        self.assertNotIn('specific',str(r))


if __name__=='__main__':
    unittest.main()
