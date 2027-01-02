import unittest
from unittest.mock import patch
import numpy as np
import analyze as a
import gate


class Mapping(unittest.TestCase):
    def setUp(self):
        self.row=dict(layout=1,document=2,copy=3,device=4,capture=5,role="document_number",
                      value="A2",size=[100,50],frame=[200,100],box=[5,10,20,30],
                      quad=[[0,0],[200,0],[200,100],[0,100]],synthetic=True,bona_fide=True,
                      portrait_free=True,ordered=True,independent_reference=True,
                      blind_geometry=True,adjudicated=True,readable=True)

    def test_geometry(self):
        r=self.row
        np.testing.assert_allclose(gate.project(r["size"],r["frame"],r["quad"],r["box"]),
                                   [[10,20],[40,20],[40,60],[10,60]])

    def test_gate(self):
        def check(rows):
            return gate.audit(rows,set("A2"),{10},{11})
        self.assertEqual(len(check([self.row])),1)
        for update in [dict(layout=10),dict(document=11),dict(ordered=False),dict(adjudicated=False),
                       dict(value="A3"),dict(quad=self.row["quad"][::-1]),dict(box=[-1,0,1,1]),
                       dict(portrait_free=False),dict(value="Ω")]:
            with self.assertRaises(ValueError):
                check([self.row|update])
        with self.assertRaises(ValueError):
            check([self.row]*2)

    def test_cap(self):
        keys=[(1,i,i,1,3*i+j) for i in range(110) for j in range(3)]
        self.assertEqual(len(gate.draw(keys)),200)
        self.assertEqual(gate.draw(keys),gate.draw(reversed(keys)))


class Stats(unittest.TestCase):
    def test_boundary_tie(self):
        w=np.array([[2,1,1],[0,1,2]])
        out=a.hits(a.rank_blocks(np.array([1.,1.,0.])),w,np.array([1,0,1]),np.array([1,2]))
        np.testing.assert_allclose(out,[2/3,1])

    def test_sparse(self):
        q=np.array([[1,1,0,.9,.5]]+[[0,1,1,.2,.1]]*9)
        out=a.resample(q,list(range(10)),42,300)["pct20"]
        self.assertGreater(out["undefined"],0)
        self.assertIsNone(out["interval_pp"])
        self.assertIsNone(a.estimate(q[1:],{"ID":list(range(9))})["delta_pp"])

    def test_dependence(self):
        self.assertAlmostEqual(a.groups([1,0,1,0],range(4))["design_effect"],1)
        self.assertGreater(a.groups([1,1,0,0],[0,0,1,1])["design_effect"],1)

    def test_crossed(self):
        q=np.array([[1,1,0,.8,.8]]*80)
        ids=np.arange(80)%8
        r=a.resample(q,ids,45,100,ids//2)
        self.assertEqual(r,a.resample(q,ids,45,100,ids//2))
        self.assertEqual(r["pct20"]["interval_pp"],[0.,0.])

    def test_no_leak(self):
        with self.assertRaises(ValueError):
            gate.audit([],set(),set(),set())


if __name__=="__main__":
    unittest.main(verbosity=2)
