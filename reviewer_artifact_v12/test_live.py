import unittest
import numpy as np
from live import progressive,core
from run import probe


class TestQueries(unittest.TestCase):
    def test_stream_matches_batch(self):
        rng = np.random.default_rng(873)
        for shape in [(13,70),(26,104)]:
            image = rng.integers(0,256,size=(*shape,3),dtype=np.uint8)
            for v in range(4):
                def reader(xs):
                    return [('A' if int(x[3,4,1])%3==v else 'AB',.9) for x in xs],0
                for base in ['','A','AB','C']:
                    result = {}
                    result['conf'] = .9
                    probe(reader,image,base,result,True)
                    parts = list(progressive(image,reader,base))
                    self.assertEqual(parts[-1][0],result['t4'])
                    for x,y,_ in parts:
                        self.assertTrue(x<=result['t4']<=y)


if __name__=='__main__':
    unittest.main()
