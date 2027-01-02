"""Offline replay and regression checks for the revised S40A and A3."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
import numpy as np
from inventory import HERE, ROOT, outputs, hit
from mechanism import evaluate


class Checks(unittest.TestCase):
    def test_cutoff(self):
        self.assertAlmostEqual(hit(np.array([.8,.7,.7,.7]),np.array([1,1,0,0]),2),4/3)
        with self.assertRaises(ValueError):
            hit(np.array([np.nan]),np.array([1]),1)

    def test_reconstruction(self):
        for name,s in outputs().items():
            self.assertEqual(s,(HERE/name).read_text())
        stats=json.loads((HERE/'contrast.json').read_text())
        self.assertEqual(stats['joint4'],dict(n=7,loss=6,gain=1,tie=0))
        self.assertEqual([stats[k] for k in ('joint_hits','old_hits')],[142,174])
        self.assertEqual(stats['fixed'],dict(n=20,loss=16,tie=0,gain=4))
        self.assertEqual(stats['fixed_plus_geo'],dict(n=23,loss=19,tie=0,gain=4))
        self.assertEqual(stats['factorial_joint4'],dict(n=8,loss=1,tie=2,gain=5))

    def test_interpolation(self):
        d=evaluate()
        self.assertEqual(d,json.loads((HERE/'mechanisms.json').read_text()))
        p=d['projection']
        self.assertEqual(p['sample_channels'],p['grid_old'])
        self.assertEqual(round(100*p['both_match_changed']/p['changed'],2),99.59)
        r=d['remap']
        self.assertEqual(round(100*(1-r['old_vs_snap']/r['old_vs_float']),2),91.45)
        self.assertEqual(d['crops_improved'],1800)

    def test_intervention(self):
        r=evaluate()['attention']
        self.assertEqual(r['original_flips'],140)
        self.assertEqual(r['original_flips'],r['first40_flips'])
        self.assertEqual(r['wide_suffix_changes'],0)
        self.assertEqual(r['mask_changes'],sum(r[k] for k in ['restored','introduced','different_again']))
        self.assertEqual(r['masked_flips'],140-r['restored']+r['introduced'])
        self.assertEqual([r[k] for k in ['restored','introduced','different_again']],[12,23,17])

    def test_documents(self):
        m=ROOT/'manuscript_unified'
        s=m/'supplementary'
        rendered=subprocess.check_output([sys.executable,'-B',ROOT/'round2/render.py'],text=True)
        self.assertEqual(rendered,(s/'round2.tex').read_text())
        for p,n,tokens in [(m/'Ekyc.pdf',12,['91.45%','142 vs. 174','S43']),
                            (s/'supplementary_results_ekyc.pdf',66,
                            ['19 losses in 23','2,424,360','642,420','151 total','S43.'])]:
            text=subprocess.check_output(['pdftotext','-layout',p,'-'],text=True).rstrip()
            self.assertEqual(len(text.split('\f')),n)
            for t in tokens:
                self.assertIn(t,' '.join(text.split()),t)
            self.assertNotIn('13 of 34',text)
            self.assertNotIn('??',text)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main(verbosity=2)
