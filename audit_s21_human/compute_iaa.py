"""Offline only. Keep human strings and references out of public output."""
import csv,json,hashlib,argparse
from collections import Counter
from pathlib import Path
import unicodedata
IDS=[f'B{i:02d}' for i in range(1,37)]


def norm(t):
    return ' '.join(unicodedata.normalize('NFC',t).split())


CAL_IDS=[f'C{i:02d}' for i in range(1,13)]


def load(path,ids=IDS):
    with path.open(encoding='utf-8-sig',newline='') as f:
        data=list(csv.DictReader(f))
    if len(data)!=len(ids) or [r['blind_id'] for r in data]!=ids or not all(norm(r['transcription']) for r in data):
        raise ValueError(f'Need {len(ids)} complete ordered rows')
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


def order(folder, expected):
    perm=json.loads((folder/'private_order.json').read_bytes())
    if (not isinstance(perm,list) or any(type(i) is not int for i in perm)
            or sorted(perm)!=list(expected)):
        raise ValueError("Wrong or missing blind order")
    return perm


def compare_panel(folder, keys=None, calibration=False):
    suffix,ids,indices=('_cal',CAL_IDS,range(12)) if calibration else ('',IDS,range(12,48))
    mapping=order(folder,indices)
    a,b=[load(folder/f'annotator_{k}{suffix}.csv',ids) for k in 'AB']
    aligned=[[x for i,x in sorted(zip(mapping,v))] for v in (a,b)]
    out=report(a,b,[keys[i] for i in mapping] if keys else None)
    return aligned,out


def report(a,b,ref=None):
    result=dict(n=len(a),A_to_B=compare(a,b),B_to_A=compare(b,a))
    if ref is not None:
        result.update(reference_to_A=compare(ref,a),reference_to_B=compare(ref,b))
    return result


def reference_digest(values):
    data=''.join(' '.join(values[i:i+3])+'\n' for i in range(0,len(values),3))
    return hashlib.sha256(data.encode()).hexdigest()


def evaluate(folder,cache=None,calibration=None):
    pins=json.loads((Path(__file__).resolve().parents[1]/'reviewer_artifact_v12/image_check/pins.json').read_bytes())
    keys=None
    if cache:
        keys=(cache/'labels').read_text(encoding='utf-8').split()
        if len(keys)!=48 or reference_digest(keys)!=pins['labels']:
            raise ValueError('Wrong archived references')
    test,stat=compare_panel(folder,keys)
    if calibration is None:
        if keys:
            # Difference flags stay with the coordinator. Do not overwrite an earlier audit.
            mapping=order(folder,range(12,48))
            with (folder/'private_differences.csv').open('x',newline='') as out:
                writer=csv.writer(out)
                writer.writerow(['blind_id','A_ne_B','A_ne_archive','B_ne_archive'])
                for blind,i in zip(IDS,mapping):
                    x,y,z=test[0][i-12],test[1][i-12],keys[i]
                    if x!=y or x!=z: writer.writerow([blind,x!=y,x!=z,y!=z])
        return stat
    cal,cstat=compare_panel(calibration,keys,True)
    a,b=[c+t for c,t in zip(cal,test)]
    matches=[reference_digest(values)==pins['labels'] for values in (a,b)]
    return dict(test=stat,calibration=cstat,combined=report(a,b,keys),
                A_reference_exact_all=matches[0],B_reference_exact_all=matches[1])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('cache',type=Path,nargs='?')
    parser.add_argument('--calibration',type=Path)
    args=parser.parse_args()
    print(json.dumps(evaluate(**vars(args)),indent=2))
