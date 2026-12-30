"""Small controls for independent replay, including negative and adversarial inputs."""
import unittest
import numpy as np
from stats13 import read,HERE
from refit import midrank, deletes, auc, inputs, cutoffs, validate
from probe_scores import check_digit, recovery, bisect_score, audit_reader
from release_stats import evidence,decision
from probe_analysis import passport


class ReleaseChecks(unittest.TestCase):
    def test_deleting_clusters_with_both_outcomes_and_ties(self):
        g=np.array([0,1,0,1,2,3,3,2])
        y=np.array([1,0,1,1,0,1,0,0],bool)
        x=np.array([1,1,2,2,1,0,1,0])
        np.testing.assert_allclose(deletes(y,x,g),[auc(y[g!=k],x[g!=k]) for k in range(4)])

    def test_marginals_not_joint_ranks(self):
        np.testing.assert_array_equal(midrank([.2,.2,.5,.9],[.1,.2,.3,.5,1]),[0,.25,.5,.625,1])

    def test_no_string_or_extra_key(self):
        a=inputs()
        a[2][1][3][2][0]='0.0'
        with self.assertRaises(ValueError):validate(a)
        with self.assertRaises(ValueError):validate([{},[],[]])

    def test_order_statistic(self):
        a=inputs()
        self.assertEqual([x['accepted'] for x in cutoffs(a[0])],[80,80])
        a[0][0][0].pop()
        with self.assertRaises(ValueError):validate(a)

    def test_gates_and_family(self):
        a=evidence()
        self.assertEqual((a['family'],a['holm_pass']),(138,5))
        self.assertEqual(a['cases'],[3,1,2])
        self.assertAlmostEqual(a['economics']['ratio'],7085.)

    def test_scoring_does_not_fit_test_labels(self):
        valid,test=(read(HERE/(n+'.json')) for n in ('valid','test'))
        held=test[:200]
        train=[r for r in valid if r['g']!=0]
        saved=decision(train,held,2)
        for r in held:
            r['r'][1]['ok']=False
            r['r'][3]['ok']=True
        self.assertEqual(decision(train,held,2)[3:],[0]*4)
        self.assertEqual(saved[0],decision(train,held,2)[0])
        self.assertEqual(saved[2],decision(train,held,2)[2])

    def test_no_scene_or_layout_used_in_fit(self):
        a,b=map(np.asarray, read(HERE/'scene_groups.json'))
        d=read(HERE/'release_stats.json')['disjoint']
        set_b=set(b)
        for fold in d['folds']:
            ix=[j for j,s in enumerate(a) if j//200!=fold['layout'] and s not in set_b]
            self.assertEqual(len(ix),fold['n'])
            self.assertTrue(set(a[ix]).isdisjoint(b))
            self.assertEqual(len(set(j//200 for j in ix)),8)

    def test_recovery_is_directional(self):
        self.assertFalse(recovery([0]*8+[1]*8+[0,0]))
        self.assertTrue(recovery([0]*8+[1]*7+[0]))
        self.assertFalse(recovery([0]*16))
        self.assertTrue(recovery([1]+[0]*15))

    def test_bisection_sentinel_and_interpolation(self):
        self.assertEqual(bisect_score([0]*16,4),15/16)
        self.assertEqual(bisect_score([1]*16,4),0.)
        self.assertEqual(bisect_score([0]*7+[.5]*9,4),7.5/16)

    def test_tta_must_reuse_the_same_views(self):
        p=dict(null=0,ok=1,conf=.3,fold=1,checksum=None,axis=[[0]*18]*3,
               tta=[[0,.75]]*4+[[1,.25]],warp=[[1,0]]*5)
        y=dict(ok=1,conf=.3,t4=15/16,entropy=.7)
        s,_=audit_reader(p,y)
        self.assertAlmostEqual(s['tta_mean'],.65)
        self.assertAlmostEqual(s['tta_sim'],.8)
        p['null']=1
        with self.assertRaises(AssertionError):audit_reader(p,y)
        y['t4']=0.
        s,_=audit_reader(p,y)
        self.assertEqual(s['grid48'],0.)
        self.assertAlmostEqual(s['tta_mean'],.65)

    def test_check_digit(self):
        self.assertEqual(check_digit('A1<'),3)
        self.assertEqual(check_digit('111'),1)
        self.assertEqual(check_digit('012345678'),4)
        self.assertIsNone(check_digit('a!'))
        self.assertIsNone(check_digit(''))
        self.assertIsNone(check_digit('0'*10))

    def test_mrz_inconsistent_approval(self):
        rows=read(HERE/'passport.json')
        probe=[dict(readers=[dict(ok=r[2],fold=r[3]) for r in rows[i:i+2]]) for i in range(0,144,2)]
        passport(rows,probe)
        rows[0][-3:]=[0,1,1]
        with self.assertRaises(AssertionError):passport(rows,probe)


if __name__=='__main__':
    unittest.main()
