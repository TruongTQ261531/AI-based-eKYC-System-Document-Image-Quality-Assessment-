from copy import deepcopy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import HERE,read,audit_prior,stats_signed,ref_weights,validate_block


class G4(unittest.TestCase):
    def setUp(self):
        self.archive=read(HERE/'prior.json')
        self.rows=self.archive['completed'][0]['observations']
        self.ref=ref_weights()

    def test_recovery(self):
        self.assertEqual(audit_prior(self.archive),(HERE/'prior.csv').read_bytes())
        self.assertEqual(len(self.ref),503)
        self.assertAlmostEqual(sum(self.ref),101)

    def test_partial(self):
        with self.assertRaises(AssertionError):
            validate_block(self.rows[:2],1,self.ref)

    def test_duplicate_slot(self):
        self.rows[1]=deepcopy(self.rows[0])
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)

    def test_boot_epoch_mix(self):
        self.archive['completed'][1]['epoch']=2
        with self.assertRaises(AssertionError):
            audit_prior(self.archive)

    def test_equal_sum_different_membership(self):
        w=self.rows[0]['weights']
        i,j=w.index(0.0),w.index(1.0)
        w[i],w[j]=w[j],w[i]
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)

    def test_call_count(self):
        self.rows[0]['calls'][0]-=1
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)

    def test_nonfinite_time(self):
        self.rows[0]['cpu']=float('nan')
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)

    def test_negative_savings_allowed(self):
        q=stats_signed(list(range(-5,5)))
        self.assertEqual([q[k] for k in ('q1','median','q3','iqr')],[-2.75,-0.5,1.75,4.5])

    def test_wrong_order(self):
        self.rows.reverse()
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)

    def test_bad_pilot(self):
        self.rows[0]['pilot'][1][0]=0
        with self.assertRaises(AssertionError):
            validate_block(self.rows,1,self.ref)


if __name__=='__main__':
    unittest.main()
