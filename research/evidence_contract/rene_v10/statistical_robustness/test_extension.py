"""Independent toy checks for tie semantics, shortlist re-selection and bound sharpness."""
from itertools import combinations, product
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'reviewer_artifact_v10'/'scripts'))
import extension as ex


class TestExtension(unittest.TestCase):
    def test_early_exit_preserves_boundary(self):
        # The second score can exactly tie the first. The last cannot.
        x,z = np.array([1.,.5,.4]), np.array([.5,0.,0.])
        score,n = ex.utility.selected_upper(x,z,1)
        self.assertEqual(n,2)
        np.testing.assert_array_equal(ex.selection(score,1)[0],[.5,.5,0])

    def test_exhaustive_small_ties(self):
        for values in product([0.,.5,1.],repeat=6):
            x,z = np.array(values).reshape(2,3)
            for k in (1,2,3):
                lazy,n = ex.utility.selected_upper(x,z,k)
                self.assertGreaterEqual(n,k)
                np.testing.assert_array_equal(ex.selection(lazy,k)[0], ex.selection(x*(1-z),k)[0])

    def test_bootstrap_shortlists(self):
        # Compare weighted implementation against literal repeated fields.
        rng = np.random.default_rng(3)
        groups = np.repeat(np.arange(20),2)
        y = np.tile([True,False],20)
        weights = ex.hr.resample(20,40)
        scores = {s:rng.integers(0,5,len(y)).astype(float) for s in ex.MAIN}
        _,reviews,hits = ex.boot_hits(scores,y,groups,weights,20,20)
        for i,w in enumerate(weights):
            idx = np.repeat(np.arange(len(y)),w[groups])
            k = int(reviews[i])
            for d,(old,joint) in ex.DEPTHS.items():
                for rule,rank in [('conf','old_conf'),('old',old)]:
                    first = scores[rank][idx]
                    kept = idx[first >= sorted(first)[-2*k]]
                    select = ex.selection(scores[joint][kept],k)[0]
                    self.assertAlmostEqual(select[y[kept]].sum(),hits[f'{rule}_short_t{d}'][i])

    def test_bounds(self):
        a,b = ex.hr.A,ex.hr.B
        old,new = np.array([0,0,1,1,0,1]),np.array([0,1,0,0,0,1])
        rows = [{a:{'is_correct':x},b:{'is_correct':z}} for x,z in zip(old,new)]
        for x,z in product(range(4),range(5)):
            def tax(count,k):
                return {'all_errors_breakdown':{'case_only':k,'other':count-k}}
            base = ex.normalization('toy',rows,{a:tax(3,x),b:tax(4,z)})
            next(base)
            result=next(base)
            events=[]
            for l,r in product(combinations(np.flatnonzero(old==0),x),combinations(np.flatnonzero(new==0),z)):
                p,q = old.copy(),new.copy()
                p[list(l)],q[list(r)]=1,1
                events.append(p@(1-q))
            self.assertEqual((min(events),max(events)),(result['min_regressions'],result['max_regressions']))


if __name__=='__main__':
    unittest.main()
