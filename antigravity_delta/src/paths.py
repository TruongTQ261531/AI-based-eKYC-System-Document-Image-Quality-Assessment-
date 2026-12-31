"""Paths for the sibling release in a checkout or a clean anonymous extraction."""
from pathlib import Path
import json,hashlib,sys,os
AG=Path(__file__).resolve().parents[1]
OUT=AG/'data'
ROOT=AG.parent
V=ROOT/'revision13'
B=ROOT/'reviewer_artifact_v12'
sys.path[:0]=[str(V),str(B)]
def read(p):
    return json.loads(Path(p).read_bytes())
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,value):
    Path(p).write_text(json.dumps(value,allow_nan=False,sort_keys=True,indent=1)+'\n')
def lines(path):
    return [json.loads(x) for x in path.read_bytes().splitlines()]
def historic():
    import io,zipfile
    name='reviewer_artifact_v11/data/confirmatory_novelty_aggregate.json'
    if (B/'historical.zip').exists():
        with zipfile.ZipFile(B/'historical.zip') as z:return json.loads(z.read(name))
    return read(ROOT/name)
