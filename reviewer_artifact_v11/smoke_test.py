"""Short acceptance run without resampling or TeX."""
import subprocess
import sys
from reproduce_tables import ROOT

for args in (["-m","unittest","discover","-s","tests"],["verify_claims.py"],
             ["scripts/s8_proxy.py","--scores","data/deidentified_field_scores_v2.jsonl.gz",
              "--cases","reference/S8_forensic_6_plus_1.csv"],
             ["reproduce_tables.py"],["reproduce_figures.py"]):
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
