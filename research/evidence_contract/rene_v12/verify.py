"""Cross-check author-side inputs and review deliverables with no private assets."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A = ROOT/'reviewer_artifact_v12'
P = ROOT/'manuscript_v12'
sys.path.insert(0,str(A))
from inputs import MODELS,HASH
from verify import validate


def load(p):
    return json.loads(p.read_bytes())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if not __debug__:
    raise RuntimeError('Enable assertions')
from audit_return import RUNNER
import audit_geometry
assert digest(HERE/'local/recover.py')==audit_geometry.RUNNER
spec = load(HERE.parent/'g13/confirmatory_lock.json')['pins']['runtime_versions']
for key in ['python','numpy','onnxruntime','scipy']:
    assert spec[key]==audit_geometry.VERSIONS[key]
assert audit_geometry.VERSIONS['opencv-python'].rsplit('.',1)[0]==spec['opencv']
assert digest(HERE.parent/'rene_v11/local/recover.py')==RUNNER
pins = load(HERE.parent/'g13/confirmatory_lock.json')['pins']['assets_sha256']
for k,orig in zip(('v5.onnx','med.onnx','med.yml'),('latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx','v6_rec.yml')):
    assert pins[orig]==MODELS[k][1]
assert HASH==load(A/'results/exposure.json')['test']['sha256']
assert digest(HERE/'PROTOCOL.md')==digest(A/'PROTOCOL.md')
assert digest(A/'src/codh_core.py')==digest(ROOT/'reviewer_artifact_v11/src/codh_core.py')
for a,b in zip(load(ROOT/'reviewer_artifact_v11/image_check/paired.json'),load(A/'results/midv_scores.json'),strict=True):
    assert all(a[k]==b[k] for k in ('unit','mode','arm','split'))
    assert ('old' in a)==('old' in b)
    if b['split']=='test':
        assert a['ok']==b['ok']
validate()
for t in ('layouts','ranks','cost','replay'):
    f = 'dx-'+t+'.tex'
    assert digest(P/'supplementary'/f)==digest(A/'tables'/f)
receipt = load(P/'GATE_RECEIPT.json')
assert receipt['version']==12 and not receipt['submission_ready']
assert receipt['paper']['references_begin']<=10 and receipt['paper']['pages']<=12
for k,p in [('paper','main.pdf'),('supplement','supplementary/supplementary_results.pdf')]:
    assert digest(P/p)==receipt[k]['sha256']
for script in [HERE/'doc45/report.py',HERE/'artifact/review.py',P/'figures/draw.py',P/'update_tables.py',A/'tests.py',HERE/'local/package.py',HERE/'artifact/package.py']:
    subprocess.run([sys.executable,'-B',script],check=True)
print('Model digests, test roster, labels, generated tables, PDF hashes and archive verified.')
