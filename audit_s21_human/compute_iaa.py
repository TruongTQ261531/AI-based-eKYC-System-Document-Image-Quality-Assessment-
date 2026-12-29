"""Offline only. Keep human strings and references out of public output."""
import csv,json,hashlib,sys
from collections import Counter
from pathlib import Path
import unicodedata
IDS=[f'B{i:02d}' for i in range(1,37)]


def norm(t):
    return ' '.join(unicodedata.normalize('NFC',t).split())


def load(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        data=list(csv.DictReader(f))
    if len(data)!=36 or [r['blind_id'] for r in data]!=IDS or not all(norm(r['transcription']) for r in data):
        raise ValueError('Need 36 complete ordered rows')
    return [norm(r['transcription']) for r in data]


def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(row[j]+1,nxt[-1]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]


def compare(a,b):
    assert len(a)==len(b)>0
    n=len(a)
    obs=sum(x==y for x,y in zip(a,b))/n
    ca,cb=Counter(a),Counter(b)
    pe=sum(ca[t]*cb[t] for t in ca)/n**2
    return dict(exact=obs,kappa=(obs-pe)/(1-pe) if pe<1 else None,
                cer=sum(distance(x,y) for x,y in zip(a,b))/sum(map(len,a)),
                different=sum(x!=y for x,y in zip(a,b)))


def main(folder,cache):
    a,b=[load(folder/f'annotator_{k}.csv') for k in 'AB']
    keys=(cache/'labels').read_text().split()
    pins=json.loads((Path(__file__).resolve().parents[1]/'reviewer_artifact_v12/image_check/pins.json').read_bytes())
    if hashlib.sha256(''.join(' '.join(keys[i:i+3])+'\n' for i in range(0,len(keys),3)).encode()).hexdigest()!=pins['labels']:
        raise ValueError('Wrong archived references')
    mapping=json.loads((folder/'private_order.json').read_bytes())
    assert sorted(mapping)==list(range(12,48))
    r=[keys[i] for i in mapping]
    with (folder/'private_differences.csv').open('x',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['blind_id','A_ne_B','A_ne_archive','B_ne_archive'])
        writer.writerows([i,x!=y,x!=z,y!=z] for i,x,y,z in zip(IDS,a,b,r) if x!=y or x!=z)
    print(json.dumps(dict(A_to_B=compare(a,b),B_to_A=compare(b,a),reference_to_A=compare(r,a),
                          reference_to_B=compare(r,b)),indent=2))


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main(*map(Path,sys.argv[1:]))
