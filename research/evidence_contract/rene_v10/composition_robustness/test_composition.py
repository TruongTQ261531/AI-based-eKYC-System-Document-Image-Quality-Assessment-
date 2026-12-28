"""Independent checks against the lock, explicit frequency arrays and v9 tables."""
import csv
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from scipy.stats import t

HERE = Path(__file__).resolve().parent
ART = HERE.parents[3]/'reviewer_artifact_v10'


def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


class Composition(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, '-B', ART/'scripts/composition.py', '--out', folder],
                           cwd=folder, check=True)
            for file in HERE.glob('*.csv'):
                self.assertEqual(file.read_bytes(), (Path(folder)/file.name).read_bytes(), file.name)

    def test_deletions(self):
        lock = json.loads((ART/'threshold/locked_inputs.json').read_text())
        events = lock['type_event_counts']
        arrays = {k: np.repeat([0., 50.], [36-h, h]) for k, h in events.items()}
        for k, stem in enumerate(('leave_one_type_out', 'leave_two_types_out'), 1):
            rows = read(HERE/(stem+'.csv'))
            self.assertEqual([r['excluded'] for r in rows],
                             ['|'.join(x) for x in combinations(sorted(events), k)])
            for row in rows:
                x = np.array([a for kind, a in arrays.items() if kind not in row['excluded'].split('|')])
                se = np.sqrt(x.var(1, ddof=1).sum()/36)/len(x)
                lo = x.mean()-t.ppf(.975, x.size-len(x))*se
                self.assertEqual(int(row['captures']), 2*x.size)
                self.assertAlmostEqual(float(row['lo_pp']), lo)
                self.assertEqual(row['lower_above_margin'], str(lo > 2))

    def test_weighting(self):
        rows = read(HERE/'reweighting_scenarios.csv')
        self.assertEqual([r['status'] for r in rows].count('BLOCKED_INPUT'), 1)
        self.assertAlmostEqual(float(rows[0]['transfer_risk']), 145/644)
        self.assertAlmostEqual(float(rows[0]['refit_risk']), 115/580)
        for row in rows[:-1]:
            weights = np.array([float(v) for k, v in row.items() if k.startswith('weight_')])
            self.assertAlmostEqual(weights.sum(), 1)
            self.assertAlmostEqual(36/(weights@weights), float(row['id_ess']), places=5)
            diff = sum(direction*float(row[a+'_risk'])*float(row[a+'_coverage'])
                       for direction, a in ((1, 'transfer'), (-1, 'refit')))
            self.assertAlmostEqual(float(row['effect_pp']), 100*diff)

    def test_laws_and_modality(self):
        old = json.loads((ART/'threshold/locked_inputs.json').read_text())['check_only']
        for row, key in zip(read(HERE/'threshold_intervals.csv'), ('t_95', 'bootstrap_95')):
            for col, target in zip(('lo_pp','hi_pp'), old[key]):
                self.assertAlmostEqual(float(row[col]), target*100)
        paired = np.repeat([-100., 0., 100.], [13, 330, 17])
        contrast = read(HERE/'capture_modality.csv')[-1]
        self.assertAlmostEqual(float(contrast['effect_pp']), paired.mean())
        self.assertAlmostEqual(float(contrast['se_pp']), paired.std(ddof=1)/np.sqrt(len(paired)))

    def test_readers(self):
        rows = read(HERE/'statistical_sensitivity_v10.csv')
        old = read(ART.parent/'reviewer_artifact_v9/statistical_robustness/statistical_sensitivity.csv')
        self.assertEqual(rows, [r for r in old if r['contrast'].endswith('AUROC')])
        self.assertEqual(sum(r['holm_decision_agreement']=='False' for r in rows), 3)

    def test_influence(self):
        keys = ('panel', 'old', 'new')
        rows = read(HERE/'template_sensitivity.csv')
        for bound in read(HERE/'clip_sensitivity.csv'):
            sub = [r for r in rows if all(r[k]==bound[k] for k in keys)]
            self.assertEqual(len(set(r['removed'] for r in sub)), 33)
            self.assertEqual(sum(int(r['regressions']) for r in sub), 32*int(bound['regressions']))
            for row in sub:
                self.assertLessEqual(float(bound['outer_recall_lo']), float(row['recall']))
                self.assertLessEqual(float(row['recall']), float(bound['outer_recall_hi']))


if __name__ == '__main__':
    unittest.main(verbosity=2)
