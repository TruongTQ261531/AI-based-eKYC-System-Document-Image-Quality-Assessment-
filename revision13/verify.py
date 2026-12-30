"""Offline verification from the top of a newly unpacked review archive."""
from pathlib import Path
from hashlib import sha256
import sys,subprocess,os

def main(root):
    if not __debug__: raise RuntimeError('Enable assertions')
    for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
        os.environ[k]='1'
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest,filename=line.split('  ')
        p=(root/filename).resolve()
        assert p.is_relative_to(root) and sha256(p.read_bytes()).hexdigest()==digest,filename
    for program in ['audit_s21_human/check_agreement','revision13/window_check','doc45/report','revision13/tests','revision13/stats13','revision13/baselines',
                    'revision13/diagnostics','revision13/temperature','revision13/sensitivity','revision13/live_checks',
                    'revision13/release_tests','revision13/refit','revision13/release_stats','revision13/probe_analysis',
                    'revision13/render','revision13/release_tables','revision13/pdf_audit','reviewer_artifact_v12/verify']:
        print('Checking',program,flush=True)
        subprocess.run([sys.executable,'-B',program+'.py'],cwd=root,check=True)
    print('Verified the score analyses and recorded costs. No fresh OCR, downloads or human labels.')

if __name__=='__main__':
    main(Path(__file__).resolve().parent)
