"""SYNTHETIC_VALIDATION. Deterministic checks, never empirical OCR results."""
from itertools import permutations
from pathlib import Path
import sys
import unittest
import numpy as np

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE/x) for x in ('headroom','cost_analysis','statistical_robustness')]
import paired_headroom_analysis as hr
import decision_utility_analysis as cost
import alternative_inference as stat


def simulated_null(n=500):
    """Both scores have the same conditional law given truth and cluster effects."""
    rng = np.random.default_rng(20261215)
    ids = np.repeat(np.arange(33),5)
    p = []
    for _ in range(n):
        y = rng.normal(size=len(ids)) + rng.normal(size=33)[ids] > 0
        shared = .4*y + rng.normal(size=33)[ids]
        a,b = shared + rng.normal(size=(2,len(ids)))
        p.append(stat.jackknife_test(y,a,b,ids)[3])
    return sum(v<.05 for v in p)


class ReanalysisChecks(unittest.TestCase):
    def test_cluster_delete_matches_direct_with_ties(self):
        y = np.array([1,0,1,0,1,0,0,1],bool)
        s = np.array([1,0,1,1,0,0,0,1])
        ids = np.repeat(np.arange(4),2)
        point,leave = stat.jackknife_auc(y,s,ids)
        self.assertEqual(point,hr.comparison(s[y],s[~y]))
        for i,value in enumerate(leave):
            keep = ids!=i
            self.assertAlmostEqual(value,hr.comparison(s[y & keep],s[~y & keep]))

    def test_jackknife_paired_sign(self):
        y = np.tile([True,False],20)
        ids = np.arange(len(y))//2
        a,b = np.random.default_rng(3).normal(size=(2,len(y)))
        e,l,h,p = stat.jackknife_test(y,a,b,ids)
        np.testing.assert_allclose(stat.jackknife_test(y,b,a,ids),[-e,-h,-l,p])

    def test_degenerate_inference_raises(self):
        y = np.tile([True,False],15)
        with self.assertRaises(ValueError):
            stat.jackknife_test(y,y,y,np.arange(len(y))//2)

    def test_holm(self):
        np.testing.assert_allclose(stat.holm([.03,.024,.001,.8]),[.072,.072,.004,.8])

    def test_null_simulation(self):
        count = simulated_null()
        print(f'SYNTHETIC_VALIDATION 33 clusters x 5 rows, two-sided unadjusted jackknife t: {count}/500 below .05')
        # A broad smoke check for gross failures only.
        self.assertTrue(0<count<100)

    def test_expected_tie_yield(self):
        y = np.array([1,1,0,0],bool)
        s = np.array([2,1,1,1])
        exact = np.mean([sum(y[[0,t[0]]]) for t in permutations((1,2,3))])
        hits = hr.rank_hits(s,y,np.ones((1,4),int),np.array([2]))
        self.assertAlmostEqual(hits[0],exact)

    def test_weighted_tie_and_empty_queue(self):
        w = np.array([[0,0],[2,1],[0,3]])
        y = np.array([1,0],bool)
        np.testing.assert_allclose(hr.rank_hits(np.ones(2),y,w,np.array([0,2,3])),[0,4/3,0])

    def test_confusion(self):
        data = hr.metrics(np.array([1,0,0,1],bool),np.array([1,1,0,0],bool))
        self.assertEqual([data[k] for k in ('tp','tn','fp','fn')],[1]*4)
        self.assertEqual(data['lift'],1)
        self.assertEqual(data['reviews_per_hit'],2)

    def test_denominators(self):
        y = np.array([1,0,0,0],bool)
        f = np.array([1,0,1,0],bool)
        w = np.array([[2,0],[0,2],[1,1]])
        b = hr.warning_draws(w,np.array([0,0,1,1]),y,f)
        self.assertTrue(np.isnan(b['recall'][1]))
        np.testing.assert_equal(b['precision'],[1,0,.5])
        self.assertIsNone(hr.metrics(y,f & ~f)['precision'])

    def test_support_guards(self):
        a = np.linspace(0,1,hr.DRAWS)
        self.assertIsNone(hr.interval(a,9)['lo'])
        self.assertIsNone(hr.interval(a*0,10)['hi'])
        self.assertAlmostEqual(hr.interval(a,10)['lo'],.025)
        a[:51] = np.nan
        self.assertIsNone(hr.interval(a,10)['lo'])

    def test_allocation(self):
        self.assertEqual(cost.calls_per_field('old_conf',False),0)
        self.assertEqual(cost.calls_per_field('old_h_opt',False),13)
        self.assertEqual(cost.calls_per_field('old_h_opt',True),0)
        self.assertEqual(cost.calls_per_field('j_codh_t2_fast',True),7)
        self.assertEqual(cost.calls_per_field('j_codh_t4',False),26)

    def test_early_exit_ties(self):
        old=np.array([1.,.9,.5,.4])
        new=np.array([.5,0.,0.,0.])
        ranks,calls=cost.selected_upper(old,new,2)
        self.assertEqual(calls,3)
        np.testing.assert_allclose(ranks,[.5,.9,.5,-1.])

    def test_early_exit_domain(self):
        with self.assertRaises(ValueError):
            cost.selected_upper(np.array([1.1]),np.array([0.]),1)

    def test_frontier(self):
        a = dict(hits=3,calls=10,reviews=4)
        b = dict(hits=2,calls=0,reviews=4)
        c = dict(hits=3,calls=20,reviews=4)
        self.assertTrue(cost.dominates(a,c))
        self.assertFalse(cost.dominates(a,b))
        self.assertEqual(cost.query_range(a,[a,b,c],0),'[0,0.1]')
        self.assertEqual(cost.query_range(c,[a,b,c],0),'[0,0]')
        self.assertAlmostEqual(cost.utility(a,2,.1),cost.utility(b,2,.1))


if __name__=='__main__':
    unittest.main()
