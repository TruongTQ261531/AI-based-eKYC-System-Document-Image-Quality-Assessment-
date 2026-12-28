"""Regression checks from repository root. No network and no modification of historical data."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
N=Path(__file__).resolve().parent
R=N.parents[2]
A=R/'reviewer_artifact_v10'
V=R/'manuscript_v10'

def rows(f):
    with f.open() as src:
        return list(csv.DictReader(src))

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def load(f):
    return json.loads(f.read_bytes())

def check_list(f):
    for line in f.read_text().splitlines():
        sha,key=line.split('  ',1)
        assert digest(R/key)==sha,key

check_list(N/'baseline_v9.sha256')
if (N/'evidence.sha256').exists():
    check_list(N/'evidence.sha256')
subprocess.run([sys.executable,'-B',N/'artifact/package.py'],check=True)
threshold=load(A/'threshold/locked_inputs.json')['thresholds']
assert [round(threshold[k]['cutoff'],4) for k in ('rapid-v5','pp-v6-medium')]==[.8694,.9018]
r=rows(A/'reference/S1c_validation_replay.csv')
assert [int(x['extra_errors']) for x in r]==[30,16,1,1]
for x in r:
    assert int(x['transfer_error'])-int(x['refit_error'])==int(x['extra_errors'])
    assert int(x['transfer_correct'])-int(x['refit_correct'])==int(x['extra_correct'])==34
assert int(r[0]['extra_errors'])+34==64
h=[x for x in rows(A/'headroom/paired_headroom_results.csv') if x['family']=='same']
assert len({(x['panel'],x['src'],x['tgt']) for x in h})==len(h)==12
cases=[x for x in rows(N/'linkage/linkage_comparison.csv') if x['case'].startswith('Hidden')]
assert len(cases)==6 and sum(x['crop']=='C->E' for x in cases)==4
assert all(x['linkage']=='PROXY_ONLY' for x in cases)
assert not rows(N/'linkage/capture_to_crop_crosswalk.csv')
for key,sha in load(N/'linkage/linkage_provenance_manifest.json')['sha256'].items():
    assert digest(R/key)==sha
for which,n,count,adjusted,denom in [('one',10,9,7,648),('two',45,35,21,576)]:
    r=rows(N/'composition_robustness'/('leave_'+which+('_type_out.csv' if which=='one' else '_types_out.csv')))
    assert len(r)==len({x['excluded'] for x in r})==n
    assert all(int(x['captures'])==denom and int(x['physical_ids'])*2==denom and
               int(x['margin_pp'])==2 and x['status']=='ESTIMABLE' for x in r)
    assert sum(float(x['lo_pp'])>2 for x in r)==count
    assert sum(float(x['bonferroni_lo_pp'])>2 for x in r)==adjusted
r=rows(N/'statistical_robustness/guard_scoring.csv')
assert len(r)==480
def flags(s):
    return {(x['panel'],x['old'],x['new']):x for x in r if x['scenario']==s}
h,z=flags('historical_endpoint'),flags('exclude_date_format')
s=[k for k,v in h.items() if k[0].startswith('M20') and v['conf']=='FN' and v['t4']=='TP']
assert len(s)==4 and all(z[k]['t4']=='FP' for k in s)
sources=rows(N/'external_validation/dataset_eligibility_matrix.csv')
assert len(sources)==19 and all(x['eligibility_status'] in ('INELIGIBLE','BLOCKED_INPUT') for x in sources)
receipts=[p for p in N.glob('*/*_receipt.json') if p.parent.name!='artifact']
assert len(receipts)==4 and all(load(f)['complete'] is False for f in receipts)
assert len(rows(N/'literature/reference_audit_v10.csv'))==43
receipt=load(V/'GATE_RECEIPT.json')
for name,path in [('paper','main.pdf'),('supplement','supplementary/supplementary_results.pdf')]:
    assert digest(V/path)==receipt[name]['sha256']
assert receipt['paper']['references_begin']<=10 and receipt['paper']['pages']<=12
assert 'The other 40 reverse' not in (V/'supplementary/supplementary_results.tex').read_text()
assert all((N/'reviews'/f'{key}.md').is_file() for key in 'ABCD')
print('Verified baseline, threshold cells, 12 warnings, 55 exclusions, 480 scoring rows, evidence limits and PDF hashes.')
subprocess.run([sys.executable,'-B',N/'gates/check_delivery.py'],check=True)
