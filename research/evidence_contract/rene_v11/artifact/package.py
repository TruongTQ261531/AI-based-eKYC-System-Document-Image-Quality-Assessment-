"""Author packaging. Refresh only after checking review inputs. Default verifies without writes."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
N=HERE.parent
R=N.parents[2]
A=R/'reviewer_artifact_v11'
M=R/'manuscript_v11'
ZIP=HERE/'reviewer_artifact_v11.zip'
refresh='--refresh' in sys.argv
if not __debug__:
    raise RuntimeError('Enable assertions')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sync(source, dest):
    if refresh:
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(source,dest)
    assert source.read_bytes()==dest.read_bytes(),dest


def bad(s):
    raise ValueError(s)


for folder in ('linkage','threshold','headroom','statistical_robustness','cost_analysis','sensitivity'):
    for f in (N.parent/'rene_v9'/folder).iterdir():
        if f.suffix in ('.py','.tex','.json','.csv') and f.name not in ('extract_inputs.py','private_cache_replay.py'):
            sync(f,A/folder/f.name)
for folder in ('composition_robustness','baseline_analysis','statistical_robustness'):
    for f in (N.parent/'rene_v10'/folder).glob('*.csv'):
        if f.name!='claim_audit_v10.csv':
            sync(f,A/'expected_outputs'/f.name)
sync(N.parent/'rene_v10'/'external_validation/sample_size_plan.csv',A/'expected_outputs/sample_size_plan.csv')
sync(M/'supplementary/aligned.tex',A/'expected_outputs/aligned.tex')
sync(M/'supplementary/mix.tex',A/'expected_outputs/mix.tex')
sync(A/'README.md',HERE/'anonymous_artifact_README.md')
sync(A/'artifact_coverage_matrix.csv',HERE/'artifact_coverage_matrix_v11.csv')
sync(N.parent/'rene_v9/reproducibility/companion.py',A/'companion.py')
for n in ('s11c','snear','s15','s16','s17','s18','s19','s19b','s19c','vNine'):
    sync(M/'generated'/(n+'.tex'),A/'generated'/(n+'.tex'))
for n in (M/'supplementary/csv').glob('S*.csv'):
    assert (A/'reference'/n.name).read_bytes()==n.read_bytes(),n
assert (M/'generated/tab2_transfer.tex').read_bytes()==(A/'reference/tab2_transfer.tex').read_bytes()
for n in ['ranking','replay','yield','forest']:
    assert (A/'figures'/(n+'-values.tex')).read_bytes()==(M/'figures'/(n+'-values.tex')).read_bytes()
files={}
for f in sorted(A.rglob('*')):
    key=f.relative_to(A).as_posix()
    if f.is_dir() or key in (".gitignore","MANIFEST.sha256") or key.startswith('results/') or '__pycache__' in f.parts:
        continue
    assert not f.is_symlink() and re.fullmatch('[a-zA-Z0-9_/.-]+',key) and not any(x.startswith('.') for x in f.relative_to(A).parts)
    assert f.suffix in ('.py','.json','.lock','.csv','.md','.tex','.gz'),key
    data=f.read_bytes()
    if f.suffix=='.gz':
        assert key=='data/deidentified_field_scores_v2.jsonl.gz' and sha(data)=='e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc'
        data=gzip.decompress(data)
    if f.suffix=='.json':
        json.loads(data,parse_constant=bad)
    if key=='image_check/replay.py':
        data=data.replace(b'https://raw.githubusercontent.com/chloe-dynamsoft/midv-2020-',b'PUBLIC_MIDV_SOURCE')
    assert not re.search(rb'(?i)(?:/workspace/|/(?:users|home)/|[a-z]:\\users\\|github\.com/|[\w.+-]{1,80}@[\w.-]+\.(?:com|edu|org)|truongtq|BEGIN PRIVATE KEY|gh[pousr]_\w{30}|https://doi.org|\.git/config)',data),key
    files[key]=f.read_bytes()
manifest=''.join(f'{sha(b)}  {key}\n' for key,b in files.items()).encode()
if refresh:
    (A/'MANIFEST.sha256').write_bytes(manifest)
assert (A/'MANIFEST.sha256').read_bytes()==manifest
files['MANIFEST.sha256']=manifest
if refresh:
    with ZipFile(ZIP,'w') as z:
        for k,b in files.items():
            z.writestr(ZipInfo(A.name+'/'+k),b,compress_type=ZIP_DEFLATED)
with ZipFile(ZIP) as z:
    assert not z.comment and z.testzip() is None
    assert z.namelist()==[A.name+'/'+k for k in files]
    for entry,b in zip(z.infolist(),files.values(),strict=True):
        assert not entry.comment and not entry.extra and entry.date_time==(1980,1,1,0,0,0)
        assert z.read(entry)==b
receipt=dict(zip_sha256=sha(ZIP.read_bytes()),manifest_sha256=sha(manifest),members=len(files))
print(json.dumps(receipt))
dest=HERE/'artifact_sha256_manifest.json'
receipt['files']={k:sha(b) for k,b in files.items()}
if refresh:
    dest.write_text(json.dumps(receipt,indent=2)+chr(10))
assert json.loads(dest.read_bytes())==receipt
