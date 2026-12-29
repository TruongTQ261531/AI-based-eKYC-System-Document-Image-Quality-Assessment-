"""Recount S21/S23 from archived correctness flags without exposing identifiers."""
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "reviewer_artifact_v12"
FIRST = 'd6458c53dfba0d2c1d5c19bcec6e3c687fd53101e9d0289097f404234726a4c2'


def check_labels(cache):
    sys.path.insert(0, str(ROOT/'audit_s21_human'))
    from check_agreement import check_archive, published, TEST
    check_archive(cache)
    published()
    x,y=[(cache/k).read_text(encoding='utf8').split() for k in ('labels.initial','labels')]
    payload=''.join(' '.join(x[i:i+3])+'\n' for i in range(0,len(x),3)).encode()
    assert len(x)==len(y)==48 and hashlib.sha256(payload).hexdigest()==FIRST
    assert sum(x[i]!=y[i] for i in TEST)==1
    print('Checked both pinned private versions. One of 36 test references changed.')


def counts(rows):
    q=[r for r in rows if (r['split'],r['mode'],r['arm'])==('test','photo','window')]
    assert len(q)==len({r['unit'] for r in q})==36
    return [sum(not r['ok'][k] for r in q) for k in (0,1)] + [sum(not any(r['ok']) for r in q)]


def check():
    path=BASE/'historical.zip'
    if path.exists():
        raw=path.read_bytes()
    else:
        with ZipFile(ROOT/'research/evidence_contract/rene_v12/artifact/reviewer_artifact_v12.zip') as z:
            raw=z.read('reviewer_artifact_v12/historical.zip')
    with ZipFile(io.BytesIO(raw)) as z:
        old,final=[counts(json.loads(z.read('reviewer_artifact_v11/image_check/'+n+'.json')))
                   for n in ('initial','paired')]
    latest=counts(json.loads((BASE/'results/midv_scores.json').read_bytes()))
    assert old==[3,3,3] and final==latest==[2,2,2]
    print('S21 initial, corrected and S23 photo-window errors [old, new, shared]',old,final,latest)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    check()
    if len(sys.argv)>1: check_labels(Path(sys.argv[1]))
