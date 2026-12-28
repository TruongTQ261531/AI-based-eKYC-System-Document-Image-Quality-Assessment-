"""Check historical sensitivity, new control traces, public boundaries and PDFs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
X = Path(__file__).resolve().parent
R = X.parents[2]
B = R/'reviewer_artifact_v11'
P = R/'manuscript_v11'
I = B/'image_check'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for script in (P/'figures/draw.py',P/'update_tables.py',X/'local/package.py',X/'tests/test_controls.py',B/'scripts/audit11.py',I/'score.py'):
    subprocess.run([sys.executable,'-B',script],check=True)
report = read(B/'reference/audit11.json')
s = report['studio']
stress = [r for r in s.values() if isinstance(r,dict) and 'count' in r]
assert sum(r['count'] for r in stress)==622 and max(r['max_pp'] for r in stress)<0
q = report['queue']
assert len(q)==138 and sum(r['holm']<.05 for r in q)==5
focal = [r for r in q if r['panel']=='M519-PROSP' and r['src']=='rapid_v5'
         and r['tgt']=='pp_v6' and r['pct']==20]
assert len(focal)==2 and all(r['holm']==1 and r['lo']<-10 and r['hi']>10 for r in focal)
data = read(I/'paired.json')
first = read(I/'initial.json')
assert len(data)==len(first)==192
assert [i for i,(a,b) in enumerate(zip(first,data)) if a!=b]==[100,101,102,103]
for a,b in zip(first,data):
    assert all(a[k]==b[k] for k in a if k not in ('ok','fold'))
s = read(I/'paired_summary.json')
assert s['intersection']['n']==36 and s['photo_detector']['dev']==10
for arm,c in s['intersection']['cells'].items():
    assert c['regressions']==0 and c['new']['errors']==c['old']['errors']==(2 if arm=='photo_window' else 0)
s = read(I/'render_summary.json')['render_window']
t = s['strict']
assert [s['dev'],s['test'],t['regressions'],t['disagreements'],t['reviews']]==[72,288,3,21,4]
assert [t[k]['errors'] for k in ('old','new')]==[35,20] and t['hits']['t4']==[0,0,0]
assert s['old_threshold']['test_new_wrong']==20 and s['new_threshold']['test_new_wrong']==13
g = read(P/'GATE_RECEIPT.json')
assert g['version']==11 and not g['submission_ready'] and g['paper']['references_begin']<=10
assert g['paper']['pages']<=12 and g==read(P/'build_logs/clean_build.json')
for p,k in [('main.pdf','paper'),('supplementary/supplementary_results.pdf','supplement')]:
    assert digest(P/p)==g[k]['sha256']
assert not any(p.suffix in ('.onnx','.yml','.jpg','.png','.whl') for p in B.rglob('*'))
assert (P/'references.bib').read_bytes()==(R/'manuscript_v10/references.bib').read_bytes()
assert digest(X/'artifact/reviewer_artifact_v11.zip')==read(X/'artifact/artifact_sha256_manifest.json')['zip_sha256']
print('Verified v11 historical checks, corrected labels, control traces, local package and release PDFs.')
public = read(X/'reports/download.json')
assert not public['blind_host_verified'] and len(public['files'])==4
assert all(digest(R/k)==v for k,v in public['files'].items())
