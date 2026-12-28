"""Aggregate the public score trace or check freshly replayed image results."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent


def auc(y,x):
    n = sum(y)
    if 0<n<len(y):
        return round(float((rankdata(x)[y].sum()-n*(n+1)/2)/(n*(len(y)-n))),5)


def hits(y,x,k):
    cut = np.sort(x)[-k]
    return round(float(sum(y & (x>cut))+(k-sum(x>cut))*sum(y & (x==cut))/sum(x==cut)),4)


def cutoff(values):
    return min((abs(5*n-4*len(values)),n,x) for x in set(values)
               for n in [sum(v>=x for v in values)])[1:]


def summarize(rows,fold=False):
    out = {}
    key = 'fold' if fold else 'ok'
    for j,reader in enumerate(('old','new')):
        y = np.array([r[key][j] for r in rows],dtype=bool)
        out[reader] = dict(errors=int(sum(~y)),auc={k:auc(y,[sg*r[reader][k] for r in rows])
           for k,sg in [('conf',1),('t4',1),('entropy',-1),('gini',-1),('margin',1),('minimum',1)]})
    queue = [r for r in rows if r['fold_disagree' if fold else 'disagree']]
    y = np.array([r[key][0] for r in queue],dtype=bool)
    assert all(not all(r[key]) for r in queue)
    n = len(y)
    k = max(1,round(n/5)) if n else 0
    gain = {}
    if k:
        def values(reader,signal):
            return np.array([r[reader][signal] for r in queue])
        for signal in ('conf','t2','t4','entropy','margin','gini','minimum'):
            a,b = values('old',signal),values('new',signal)
            if signal in ('entropy','gini'):
                a,b = 1-a,1-b
            gain[signal] = [hits(y,x,k) for x in (a,1-b,a*(1-b))]
    out.update(disagreements=n,reviews=k,regressions=int(sum(y)),hits=gain)
    return out


def analyze(root,tag):
    data,times = [json.loads((root/f'{tag}{suffix}.json').read_bytes()) for suffix in ('','_times')]
    paired = tag!='render'
    assert len(data)==(192 if paired else 360)
    assert [i for i,r in enumerate(data) if 'old' in r]==[t['row'] for t in times]
    assert all(min(t[r+'_ns'])>0 for t in times for r in ('old','new'))
    seen = set()
    for r in data:
        label = r['unit'],r['mode'],r['arm']
        assert label not in seen and r['split']==('dev' if r['unit']<(12 if paired else 72) else 'test')
        seen.add(label)
        if 'old' in r:
            for side in ('old','new'):
                assert all(0<=x<=1.000001 for x in r[side].values())
    report = {}
    for mode in (['photo','scan_upright'] if paired else ['render']):
        for arm in (['window','detector'] if paired else ['window']):
            group = [r for r in data if r['mode']==mode and r['arm']==arm]
            dev,test = [[r for r in group if r['split']==s and 'old' in r] for s in ('dev','test')]
            assert len(group)==(48 if paired else 360)
            item = dict(dev=len(dev),test=len(test),strict=summarize(test),fold=summarize(test,True))
            for side in ['old','new']:
                count,cut = cutoff([r[side]['conf'] for r in dev])
                approved = [r for r in test if r['new']['conf']>=cut]
                item[side+'_threshold'] = dict(dev_accept=count,cut=cut,test_new_accept=len(approved),
                                                test_new_wrong=sum(not r['ok'][1] for r in approved))
            report[mode+'_'+arm] = item
    if paired:
        complete = {j for j in range(12,48) if sum(r['unit']==j and 'old' in r for r in data)==4}
        groups = {}
        for r in data:
            if r['unit'] in complete:
                groups.setdefault(r['mode']+'_'+r['arm'],[]).append(r)
        report['intersection'] = dict(n=len(complete),cells={k:summarize(v) for k,v in groups.items()})
        for mode in ('photo','scan_upright'):
            a,b = [groups[mode+'_'+arm] for arm in ('window','detector')]
            assert [r['unit'] for r in a]==[r['unit'] for r in b]
            report['intersection'][mode] = {side:[sum(x['ok'][i] and not y['ok'][i] for x,y in zip(l,r))
                for l,r in [(a,b),(b,a)]] for i,side in enumerate(('old','new'))}
    return report


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    root = Path(sys.argv[1]) if len(sys.argv)>1 else HERE
    for tag in sys.argv[2:] or ('paired','initial','render'):
        report = analyze(root,tag)
        out = HERE/(tag+'_summary.json')
        assert report==json.loads(out.read_bytes()),'Numerical mismatch, inspect local trace'
        print('Verified',tag)
