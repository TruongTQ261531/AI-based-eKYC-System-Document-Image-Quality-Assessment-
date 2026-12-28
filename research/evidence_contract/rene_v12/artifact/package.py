"""Bundle only code, documentation, deidentified scores and verified historical bytes."""
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
R = HERE.parents[3]
A = R/'reviewer_artifact_v12'
previous = HERE.parents[1]/'rene_v11/artifact/reviewer_artifact_v11.zip'
target = HERE/'reviewer_artifact_v12.zip'
refresh = '--refresh' in sys.argv
sha = lambda b:hashlib.sha256(b).hexdigest()
assert sha(previous.read_bytes())=='baba0989c9a09a95df9529af4103a91027a376b83599dfe801659e11cb93afba'
assert (A/'PROTOCOL.md').read_bytes()==(HERE.parent/'PROTOCOL.md').read_bytes()
data = {}
for path in sorted(A.rglob('*')):
    if not path.is_file() or '__pycache__' in path.parts:
        continue
    key = path.relative_to(A).as_posix()
    assert not path.is_symlink() and re.fullmatch(r'[\w./-]+',key)
    assert path.suffix in ('.py','.md','.lock','.json','.tex')
    b = path.read_bytes()
    if path.suffix=='.json':
        json.loads(b,parse_constant=lambda s:sys.exit('Nonfinite JSON'))
    assert not re.search(rb'(?i)(?:/workspace/|/(?:users|home)/|truongtq|BEGIN PRIVATE KEY|gh[pousr]_\w{30})',b),key
    data[key] = b
for edition in (11,12):
    source = HERE.parents[1]/f'rene_v{edition}/local/recover.py'
    name = f'operator_sources/desktop{edition}.py'
    assert not source.is_symlink() and name not in data
    code = source.read_bytes()
    assert not re.search(rb'(?i)(?:/workspace/|/(?:users|home)/|truongtq|BEGIN PRIVATE KEY|gh[pousr]_\w{30})',code)
    data[name] = code
data['historical.zip'] = previous.read_bytes()
data['MANIFEST.sha256'] = ''.join(f'{sha(b)}  {name}\n' for name,b in data.items()).encode()
if refresh:
    with ZipFile(target,'w') as z:
        for k,b in data.items():
            z.writestr(ZipInfo(A.name+'/'+k),b,compress_type=ZIP_DEFLATED)
with ZipFile(target) as z:
    assert z.testzip() is None and z.namelist()==[A.name+'/'+k for k in data]
    for entry,b in zip(z.infolist(),data.values(),strict=True):
        assert z.read(entry)==b and entry.date_time==(1980,1,1,0,0,0)
receipt = dict(zip_sha256=sha(target.read_bytes()),files={k:sha(b) for k,b in data.items()})
dest = HERE/'manifest.json'
if refresh:
    dest.write_text(json.dumps(receipt,indent=2)+'\n')
assert receipt==json.loads(dest.read_bytes())
print('Verified',len(data),'members',receipt['zip_sha256'])
