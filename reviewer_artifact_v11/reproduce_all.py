"""Run offline inside the anonymous root, including the original score replay."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')


def run(*args):
    subprocess.run([sys.executable,'-B',*args],check=True,cwd=ROOT)


def additions(build=False):
    run('scripts/audit11.py')
    run('image_check/score.py')
    run('linkage/linkage_unit_tests.py')
    run('threshold/threshold_unit_tests.py')
    run('statistical_robustness/statistical_calibration_tests.py')
    for folder,program in [('linkage','verify_independent_linkage'),('threshold','reproduce_locked_threshold'),
                           ('headroom','paired_headroom_analysis'),('cost_analysis','decision_utility_analysis'),
                           ('statistical_robustness','alternative_inference'),('sensitivity','system')]:
        if folder in ('threshold','linkage'):
            run(f'{folder}/{program}.py','--artifact',ROOT,'--output',OUT/folder)
        else:
            extra=['--linkage',OUT/'linkage'] if folder=='sensitivity' else []
            run(f'{folder}/{program}.py','--root',ROOT,'--out',OUT/folder,*extra)
    run('companion.py',OUT,OUT/'generated')
    count=0
    for name in ('linkage','threshold','headroom','cost_analysis','statistical_robustness','sensitivity','generated'):
        for f in (ROOT/name).iterdir():
            if f.suffix not in ('.csv','.json','.tex') or f.name in ('locked_inputs.json','hypothesis_family_registry.csv'):
                continue
            if f.read_bytes() != (OUT/name/f.name).read_bytes():
                raise ValueError('Generated output mismatch '+f.name)
            count+=1
    print(f'Verified {count} v9 tables, summaries and TeX inputs.',flush=True)
    v10 = OUT/'extension'
    run('scripts/composition.py','--out',v10)
    run('scripts/extension.py','--out',v10)
    run('scripts/guard_scoring.py',v10/'guard_scoring.csv')
    run('scripts/mix_table.py',v10/'leave_one_type_out.csv',v10/'mix.tex')
    run('scripts/plan_precision.py',v10/'sample_size_plan.csv')
    from scripts.transfer import build_table
    (v10/'aligned.tex').write_bytes(build_table(True).encode())
    expected = ROOT/'expected_outputs'
    if sorted(p.name for p in expected.iterdir()) != sorted(p.name for p in v10.iterdir()):
        raise ValueError('Unexpected output inventory')
    for p in sorted(expected.iterdir()):
        if p.read_bytes() != (v10/p.name).read_bytes():
            raise ValueError('Mismatch in '+p.name)
    print('Verified',len(list(expected.iterdir())),'v10 outputs.',flush=True)
    if build:
        run('reproduce_figures.py','--build')
        for name in ('headroom/paired_headroom_figure','sensitivity/guard_boundary_plot'):
            tex=OUT/(name+'.tex')
            subprocess.run(['pdflatex','-halt-on-error','-interaction=batchmode',tex.name],cwd=tex.parent,check=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--build',action='store_true')
    parser.add_argument('--additions-only',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError('Verification requires assertions')
    if not args.additions_only:
        run('smoke_test.py')
        run('reproduce_statistics.py')
    additions(args.build)
