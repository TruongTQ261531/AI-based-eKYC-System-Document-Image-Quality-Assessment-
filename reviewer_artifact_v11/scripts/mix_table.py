"""Typeset S6 using the recomputed exclusion results."""
from pathlib import Path
import sys
import csv
with Path(sys.argv[1]).open() as inp, Path(sys.argv[2]).open('w', newline='') as f:
    for r in csv.DictReader(inp):
        cells = [r['excluded'].replace('_',' ').replace('internalpassport','internal passport'),
                 r['extra_errors'],r['extra_correct'], f"{float(r['effect_pp']):.2f}", f"{float(r['se_pp']):.2f}",
                 f"[{float(r['lo_pp']):.2f}, {float(r['hi_pp']):.2f}]", 'Yes' if r['lower_above_margin']=='True' else 'No']
        f.write(' & '.join(cells)+r' \\'+'\n')
