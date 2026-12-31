"""Validate a single run and regenerate the G4 tables without instantiating OCR."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
from io import StringIO

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'src'))
import numpy as np
from timing import order, SEED, summarize, stats
from paths import B, read
from analyze import weights

LABELS = {'full':'Exhaustive', 'old':'Incumbent-first', 'symmetric':'Symmetric', 'cost':'Cost-aware'}
DEPTH = {'base':1, 'T2':8, 'T4':14}
FROZEN = 'e3a4b8388694749e092b71d23f5f62849924edd9'
EXPECTED_ORDER = [5,6,7,8,9,10,1,2,3,4]
QUARTILES = ['min','q1','median','q3','iqr','max']


def digest(b):
    return hashlib.sha256(b).hexdigest()


def encoded(d):
    return (json.dumps(d, allow_nan=False, indent=1, sort_keys=True)+'\n').encode()


def table(rows):
    buf = StringIO(newline='')
    w = csv.writer(buf,lineterminator='\n')
    w.writerows(rows)
    return buf.getvalue().encode()


def ref_weights():
    doc = read(B/'results/doc_scores.json')
    products = [s['old']['t4']*(1-s['new']['t4']) for r in doc if (s:=r['primary'])['disagree']]
    assert len(doc)==1800 and len(products)==503
    ref = weights(products,101)
    assert abs(sum(ref)-101)<1e-10
    return ref


def finite(x):
    return type(x) in (int,float) and x>0 and math.isfinite(x)


def validate_block(rows, b, ref, additional=False):
    assert 1<=b<=10 and type(b) is int
    policies = [p for p in order(b) if not additional or p in DEPTH]
    assert [r['policy'] for r in rows]==policies
    for j,r in enumerate(rows):
        assert r['block']==b
        p=r['policy']
        fields={'block','policy'}
        if not additional:
            fields.update(['slot','pilot'])
            assert r['slot']==j
            assert len(r['pilot'])==2 and all(len(v)==2 and all(map(finite,v)) for v in r['pilot'])
        if p in LABELS:
            assert set(r)==fields|{'calls','cpu','wall','weights'}
            assert finite(r['cpu']) and finite(r['wall'])
            assert np.array_equal(ref,r['weights'])
            assert len(r['calls'])==2 and all(type(n) is int and 1<=n<=6539 for n in r['calls'])
            if p=='full':assert r['calls']==[6539,6539]
            if p=='old':assert r['calls'][0]==6539
        else:
            assert set(r)==fields|{'fields'}
            assert len(r['fields'])==(3 if additional else 2)
            for count,wall,cpu in r['fields']:
                assert type(count) is int and 36<=count<=36*DEPTH[p]
                assert finite(wall) and finite(cpu)


def checkpoint(folder):
    # Retain complete blocks in two distinct restart epochs. Never supply them to summarize().
    src=folder/'bench'
    ref=ref_weights()
    archive={'host':read(src/'host.json'),'completed':[], 'excluded':[]}
    for b in (1,2,3,4):
        files=sorted(src.glob(f'{b:02}_*.json'))
        rows=list(map(read,files))
        validate_block(rows,b,ref)
        archive['completed'].append(dict(epoch=1 if b<=2 else 2,block=b,observations=rows,
            sha256={p.name:digest(p.read_bytes()) for p in files}))
    for epoch,d,b in [(1,folder/'partial',3),(2,src,5)]:
        files=sorted(d.glob(f'{b:02}_*.json'))
        assert 0<len(files)<7
        assert [read(p)['policy'] for p in files]==order(b)[:len(files)]
        archive['excluded'].append(dict(epoch=epoch,block=b,finished_slots=order(b)[:len(files)],
            next_policy=order(b)[len(files)],sha256={p.name:digest(p.read_bytes()) for p in files}))
    return archive


def audit_prior(archive):
    assert [(v['epoch'],v['block']) for v in archive['completed']]==[(1,1),(1,2),(2,3),(2,4)]
    assert [(v['block'],len(v['finished_slots'])) for v in archive['excluded']]==[(3,3),(5,2)]
    ref=ref_weights()
    rows=[['epoch','block','policy','slots','queue','v5_calls','medium_calls','wall_s','cpu_s']]
    for r in archive['completed']:
        b=r['block']
        validate_block(r['observations'], b, ref)
        for i,x in enumerate(r['observations']):
            assert digest(encoded(x))==r['sha256'][f'{b:02}_{i}.json']
            if x['policy'] in LABELS:
                rows.append([r['epoch'],b,x['policy'],101,503,*x['calls'],x['wall'],x['cpu']])
    return table(rows)


def gather(run, include_extra):
    start=read(run/'start.json')
    files={'start':start, 'receipts':[], 'host':read(run/'records/host.json'),'observations':[]}
    for mode in (['primary','additional'] if include_extra else ['primary']):
        for b in EXPECTED_ORDER:
            receipt=read(run/f'{mode}-{b:02}.json')
            files['receipts'].append(receipt)
            for name,h in sorted(receipt['files'].items()):
                assert Path(name).name==name
                p=run/'records'/name
                assert digest(p.read_bytes())==h
                files['observations'].append(read(p))
    return files


def verify(record,prior):
    start=record['start']
    assert start['order']==EXPECTED_ORDER and start['source']==FROZEN
    assert start['same_boot_required'] is True and start['logical_cpus']==1
    assert len(start['sources'])==18
    for name,h in start['sources'].items():
        p=(HERE.parents[1]/name).resolve()
        assert p.is_relative_to(HERE.parents[1]) and digest(p.read_bytes())==h
    host=record['host']
    assert host==prior['host'] and host['seed']==SEED
    assert host['intra']==host['inter']==host['affinity']==host['opencv_threads']==host['lanes']==1
    assert host['warmup']==8 and host['pilot']==24 and host['blocks']==10 and host['per_layout']==4
    assert host['provider']=='CPU'
    expected=[('primary',b) for b in EXPECTED_ORDER]
    if len(record['receipts'])==20: expected+=[('additional',b) for b in EXPECTED_ORDER]
    assert [(r['mode'],r['block']) for r in record['receipts']]==expected
    t=dt.datetime.fromisoformat(start['start'])
    items=record['observations']
    assert len(items)==(100 if len(expected)==20 else 70)
    i=0
    ref=ref_weights()
    for receipt in record['receipts']:
        assert receipt['same_boot_checked'] is True
        b=receipt['block']
        extra=receipt['mode']=='additional'
        n=3 if extra else 7
        rows=items[i:i+n]
        i+=n
        files={f'extra_{b:02}_{x["policy"]}.json' if extra else f'{b:02}_{j}.json':digest(encoded(x))
               for j,x in enumerate(rows)}
        assert files==receipt['files']
        if extra:rows=sorted(rows,key=lambda x:order(b).index(x['policy']))
        validate_block(rows,b,ref,extra)
        t1=dt.datetime.fromisoformat(receipt['end'])
        elapsed=sum(x['wall'] if 'wall' in x else sum(z[1] for z in x['fields']) for x in rows)
        assert (t1-t).total_seconds()+1>=elapsed
        t=t1
    if len(items)==100:summarize(record)
    return items


def outputs(record,prior):
    obs=verify(record,prior)
    schedule=[['policy','n','queue','review_slots','clock',*QUARTILES,'v5_min','v5_max','medium_min','medium_max','weights_verified']]
    trials=[['block','slot','policy','v5_calls','medium_calls','wall_s','cpu_s','pilot_wall_ratio','weights_verified']]
    field=[['reader','depth','n','n_fields','calls_per_block','clock',*QUARTILES]]
    changes=[['baseline','comparison','measure','n',*QUARTILES]]
    machines={}
    for r in obs:
        p=r['policy']
        if p in LABELS:
            trials.append([r['block'],r['slot'],p,*r['calls'],r['wall'],r['cpu'],r['pilot'][1][0]/r['pilot'][0][0],503])
        else:
            for engine,x in zip(['v5','Medium'] if 'slot' in r else ['v4','EasyOCR','Tesseract'],r['fields'],strict=True):
                machines.setdefault((engine,p),[]).append(x)
    for (engine,p),z in sorted(machines.items()):
        assert len(z)==10 and len(set(x[0] for x in z))==1
        for i,k in [(1,'wall_s'),(2,'cpu_s')]:
            q=stats([x[i]/36 for x in z])
            field.append([engine,p,10,36,z[0][0],k,*[q[j] for j in QUARTILES]])
    by_policy={p:{r['block']:r for r in obs if r['policy']==p} for p in LABELS}
    lines=['# G4 CPU timings','','Each run allocates 101 review slots across the same 503 disagreements. Times exclude the cached base reads and the pilot. All 503 selection weights match the frozen target on every pass.','','| Schedule | n | Elapsed seconds, median [Q1, Q3] | Process CPU seconds, median [Q1, Q3] | v5 calls | Medium calls |','|---|---:|---:|---:|---:|---:|']
    for p,group in by_policy.items():
        assert len(group)==10
        counts=[(min(v),max(v)) for v in zip(*(x['calls'] for x in group.values()))]
        cells=[LABELS[p],'10']
        for clock in ('wall','cpu'):
            q=stats([r[clock] for r in group.values()])
            schedule.append([p,10,503,101,clock+'_s',*[q[j] for j in QUARTILES],*counts[0],*counts[1],5030])
            cells.append('{median:.1f} [{q1:.1f}, {q3:.1f}]'.format(**q))
            if p!='cost':
                saved=[100*(1-by_policy['cost'][b][clock]/x[clock]) for b,x in group.items()]
                pct=stats_signed(saved)
                changes.append([p,'cost',clock+'_saved_percent',10,*[pct[j] for j in QUARTILES]])
        cells.extend(str(lo) if lo==hi else f'{lo}–{hi}' for lo,hi in counts)
        lines.append('| '+' | '.join(cells)+' |')
    lines+=['','The sample comprises ten fresh process starts on one pinned logical CPU. Quartiles use linear interpolation. The four policies share a queue and are paired within each block. The savings file reports quantiles of within-block percentage reductions. Clock values are seconds. Timings do not establish accuracy or generalize to other hardware.','']
    return {'timing.csv':table(schedule),'passes.csv':table(trials),'fields.csv':table(field),
        'paired_savings.csv':table(changes),'TIMING.md':'\n'.join(lines).encode()}


def stats_signed(values):
    assert len(values)==10 and np.all(np.isfinite(values))
    lo,q1,m,q3,hi=np.quantile(values,[0,.25,.50,.75,1.],method='linear')
    return dict(min=lo,q1=q1,median=m,q3=q3,iqr=q3-q1,max=hi)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--checkpoint',type=Path)
    parser.add_argument('--collect',type=Path)
    parser.add_argument('--primary-only',action='store_true')
    args=parser.parse_args()
    if args.checkpoint:
        assert not (HERE/'prior.json').exists()
        prior=checkpoint(args.checkpoint)
        (HERE/'prior.csv').write_bytes(audit_prior(prior))
        (HERE/'prior.json').write_bytes(encoded(prior))
    old=read(HERE/'prior.json')
    assert (HERE/'prior.csv').read_bytes()==audit_prior(old)
    print('Four prior blocks verified in two separate epochs. Two interrupted blocks excluded.')
    if args.collect:
        record=gather(args.collect,not args.primary_only)
        result=outputs(record,old)
        result['run.json']=encoded(record)
        for name,b in result.items():(HERE/name).write_bytes(b)
    if (HERE/'run.json').exists():
        record=read(HERE/'run.json')
        for name,b in outputs(record,old).items():assert (HERE/name).read_bytes()==b,name
        print('Verified all 40 policy passes and',len(record['observations']),'observations in one run.')
    elif not args.checkpoint:
        raise SystemExit('No completed ten-block run is present.')
