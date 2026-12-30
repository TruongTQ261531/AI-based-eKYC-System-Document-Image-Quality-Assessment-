"""Offline author tool. Export numeric evidence only, without any private keys."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean
import sys

READERS=('rapid_v4','rapid_v5','pp_v6','easyocr_en_g2','tesseract_v5')
LOCK='e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e'
PANELS=(('m519',350),('m20',216))


def require(ok):
    if not ok:
        raise ValueError('Invalid or unverified input')


def number(x):
    require(type(x) in (int,float) and math.isfinite(x) and 0<=x<=1)
    return float(x)


def check_tree(x):
    if type(x) is list:
        for item in x:
            check_tree(item)
    else:
        number(x)


def read(path):
    return json.loads(path.read_bytes())


def recover(folder,suffix,n,digest):
    files=[folder/(f'{i:03d}'+suffix) for i in range(n)]
    if not all(p.is_file() and not p.is_symlink() for p in files):
        return None
    payloads=[p.read_bytes() for p in files]
    if sha256(b''.join(sha256(x).digest() for x in payloads)).hexdigest()!=digest:
        return None
    tokens=[json.loads(p)['tokens'] for p in payloads]
    return sorted(mean(number(t['confidence']) for t in row) if row else 0. for row in tokens)


def refit(values):
    require(len(values)==100)
    return min((abs(n-80),n,x) for x in set(values) for n in [sum(v>=x for v in values)])


def cutoffs(root):
    path=root/'research/evidence_contract/g13/confirmatory_lock.json'
    require(sha256(path.read_bytes()).hexdigest()==LOCK)
    spec=read(path)['thresholds']
    result=[]
    for key,suffix in (('rapid-v5','_predicted.json'),('pp-v6-medium','.json')):
        candidates=[p.parent for p in root.rglob('000'+suffix) if p.resolve().is_relative_to(root)]
        panel=[]
        for part,n in [('dev30',60),('pilot20',40)]:
            required=spec['calibration'][part]
            require(n==required['captures'])
            pin=required['raw_chains'][key]
            found=next((v for folder in candidates if (v:=recover(folder,suffix,n,pin)) is not None),None)
            if found is None:
                return []
            panel.append(found)
        _,count,cut=refit(panel[0]+panel[1])
        require(count==spec[key]['accepted'] and cut==spec[key]['cutoff'])
        result.append(panel)
    return result


def reference_arrays(root):
    result=[]
    for name,n in PANELS:
        directory=root/'research/evidence_contract/local/novelty_expansion'/name
        path=directory/(name+'_metadata.json')
        panel=[]
        for key in READERS:
            file=directory/('reader_'+key+'.json')
            if not (path.is_file() and file.is_file()):
                panel.append([])
                continue
            meta=read(path)
            fields=meta['records' if name=='m519' else 'field_records']
            data=read(file)['per_field']
            require(len(fields)==len(data))
            columns=[[],[],[]]
            for i,(r,x) in enumerate(zip(fields,data)):
                if r['split']!='dev':continue
                require(r.get('fidx',i)==i)
                require(x['null_exact_fp'] in (0,1))
                columns[0].append(number(x['conf']))
                for j,k in enumerate(('h_opt','step2'),1):
                    columns[j].append(0. if x['null_exact_fp'] else number(x[k]))
            require(all(len(values)==n for values in columns))
            panel.append([sorted(values) for values in columns])
        result.append(panel)
    return result


def differences(records):
    # S28 counted strict matches below 1e-7. Retain boundary values exactly.
    require(type(records) is list and len(records)==3288)
    require(all((type(row) is list)==(type(records[0]) is list) for row in records))
    values=[]
    for row in records:
        if type(row) is list:
            require(len(row)==2)
            values.append(abs(number(row[0])-number(row[1])))
        else:
            values.append(number(row))
    excess=sorted(x for x in values if x>=1e-7)
    require(len(excess)==106)
    return excess


def validate(result):
    check_tree(result)
    require(type(result) is list and len(result)==3)
    scores,delta,panels=result
    require(type(scores) is list and len(scores) in (0,2))
    for panel,cut in zip(scores,(0.8693748584397717,0.9018063934947688)):
        require([len(v) for v in panel]==[60,40])
        require(all(v==sorted(v) for v in panel))
        require(refit(sum(panel,[]))==(0,80,cut))
    require(type(delta) is list and len(delta) in (0,106))
    require(delta==sorted(delta) and all(x>=1e-7 for x in delta))
    require(len(panels)==2)
    for panel,(_,n) in zip(panels,PANELS):
        require(len(panel)==len(READERS))
        for arrays in panel:
            require(type(arrays) is list and len(arrays) in (0,3))
            require(all(len(v)==n and v==sorted(v) for v in arrays))
    return sum(bool(a) for panel in panels for a in panel)


def export(root,output,t4=None):
    require(root.is_dir() and output.suffix=='.json')
    require(not any((p/'.git').exists() for p in output.parents))
    require(not output.is_relative_to(root))
    scores=cutoffs(root)
    delta=differences(read(t4)) if t4 else []
    result=[scores,delta,reference_arrays(root)]
    count=validate(result)
    require(bool(scores or delta or count))
    payload=(json.dumps(result,allow_nan=False,separators=(',',':'))+'\n').encode('ascii')
    validate(json.loads(payload))
    with output.open('xb') as f:
        f.write(payload)
    print('Reader panels',len(scores),'T4 distances',len(delta),'CDF sets',count,'SHA256',sha256(payload).hexdigest())


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--t4',type=Path,help='Historical JSON array of 3288 numeric pairs or absolute differences')
    a=cli.parse_args()
    try:
        export(a.root.resolve(),a.output.resolve(),a.t4)
    except Exception:
        sys.exit('No export. Check input schemas, pinned files, evidence availability and new destination.')
