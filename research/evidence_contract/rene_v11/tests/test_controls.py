"""Regression tests for blind recovery and case handling."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

X = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(X/'local'))
import recover as rc
from score import summarize, hits
import numpy as np


class Controls(unittest.TestCase):
    def test_pin_and_change(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'000.json'
            p.write_text('{"tokens":[{"confidence":0.9}]}')
            pin = hashlib.sha256(bytes.fromhex(rc.digest(p))).hexdigest()
            panel = dict(captures=1,raw_chains={rc.cross.CUTS[1]:pin})
            self.assertEqual(rc.recover_scores([p.parent],panel,'.json'),[.9])
            p.write_text('{}')
            self.assertIsNone(rc.recover_scores([p.parent],panel,'.json'))

    def test_tie(self):
        self.assertEqual(rc.refit([1,1,1,0,0])['accepted'],3)
        self.assertEqual(hits(np.array([True,False]),np.ones(2),1),.5)

    def test_box_swap(self):
        def arm(offset):
            token = dict(text='ABC',box=[[offset,10],[offset+30,10],[offset+30,28],[offset,28]])
            return dict(tokens=[token],predictions=dict(id_number=dict(status='value',value='ABC')))
        def box(old,offset=11):
            return list(rc.crops([arm(8),arm(offset)],['id_number'],90,50,old))
        self.assertEqual(box(True),[('id_number','shared',(6,8,40,30))])
        self.assertEqual(box(False),[('id_number','shared',(9,8,43,30))])
        self.assertEqual(len(box(False,41)),2)

    def test_no_data(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            (path/'repo').mkdir()
            rc.main(path/'repo',path/'private',False)
            with ZipFile(path/'private/return11.zip') as z:
                self.assertEqual(z.namelist(),['receipt.json','SHA256'])
                r=json.loads(z.read('receipt.json'))
                self.assertEqual(r['linkage'],'BLOCKED_INPUT')
                self.assertFalse(any(r['pinned_assets'].values()))

    def test_empty_queue(self):
        self.assertEqual(summarize([])['hits'],{})


if __name__=='__main__':
    unittest.main()
