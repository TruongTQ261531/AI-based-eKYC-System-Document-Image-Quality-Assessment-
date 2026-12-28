"""Fast offline unit tests for paired evaluation and bound handling."""
import unittest
import numpy as np
from analyze import cost,exact,prefixes,weights,ratios,review
from score import cutoff
from inputs import roster,check_models
from pathlib import Path
from tempfile import TemporaryDirectory


def example(x,stop=False):
    lower = [np.floor(x*2**j)/2**j for j in (1,2,3)]
    return dict(t4=x,lower=lower,null_stop=stop,probes=1 if stop else 13)


class Study(unittest.TestCase):
    def test_bounds(self):
        rng = np.random.default_rng(212)
        for n in (1,2,11,24,51):
            for _ in range(9):
                pairs = [(example(a),example(b)) for a,b in rng.integers(0,17,(n,2))/16]
                for k in (1,n,max(1,round(.2*n))):
                    r = cost(pairs,k)
                    self.assertTrue(r['exact_weights'])
                    self.assertGreaterEqual(r['calls_saved'],0)

    def test_tie_and_zero(self):
        self.assertTrue(np.array_equal(weights([0,0,0],1),[1/3]*3))
        r = cost([(example(0,True),example(1)) for i in range(9)],3)
        self.assertEqual(r['progressive'],[9,0])
        self.assertEqual(r['calls_saved'],117)

    def test_unobserved(self):
        def fail_if_used():
            raise AssertionError('Candidate must remain unread')
            yield
        w,c = exact([(prefixes(example(0,True)),fail_if_used())],1)
        self.assertEqual(c,[1,0])
        self.assertEqual(w[0],1)

    def test_cost_savings(self):
        pairs = [(example(.92),example(.05))]+[(example(.2),example(.8))]*9
        r = cost(pairs,1)
        self.assertLess(sum(r['progressive']),sum(r['lazy']))

    def test_transitions(self):
        r = ratios([(0,0),(1,1),(1,0),(0,1)])
        self.assertEqual((r['fixes'],r['regressions'],r['delta_pp']),(1,1,0))
        self.assertEqual(cutoff([1,1,1,0,0]),(3,1))
        self.assertEqual(review([])['n'],0)

    def test_pin(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'v5.onnx'
            p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                check_models(Path(d))
            with self.assertRaises(ValueError):
                roster(p)


if __name__=='__main__':
    unittest.main()
