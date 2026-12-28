"""Offline calculations. Do not open the outcome labels when scheduling probes."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'image_check'))
from score import hits,cutoff


def weights(scores,k):
    a = np.asarray(scores)
    assert np.isfinite(a).all() and 0<k<=len(a)
    edge = np.partition(a,-k)[-k]
    tie = a==edge
    high = a>edge
    w = high + tie*((k-high.sum())/tie.sum())
    assert np.isclose(w.sum(),k)
    return w


def ratios(labels):
    n = len(labels)
    old,new = (sum(z[j] for z in labels) for j in (0,1))
    regressions = sum(a and not b for a,b in labels)
    fixes = sum(b and not a for a,b in labels)
    assert new-old==fixes-regressions
    return dict(n=n,old=old,new=new,regressions=regressions,fixes=fixes,
                delta_pp=round(100*(new-old)/n,6) if n else None)


def changes(rows):
    return {k:ratios([x[k] for x in rows]) for k in ('ok','fold')}


def prefixes(channel):
    """Generator of observable score bounds. Only reveal next round when asked."""
    if channel['null_stop']:
        yield 0.,0.,1
        return
    yield 0.,1.,1
    for level,lo in enumerate(channel['lower'],1):
        yield lo,min(1.,lo+2.**(-level)),3
    yield channel['t4'],channel['t4'],3


def engine_prefixes(channel):
    """Replay the online operation order, averaging three upper endpoints."""
    for level,(lo,hi,charge) in enumerate(prefixes(channel)):
        if 1<=level<=3:
            # Three dyadic axes with width 2^-level. Invert the recorded
            # mean to obtain their sum, then average the upper endpoints.
            hi = (3*lo+3*2.**(-level))/3
        yield lo,hi,charge


def engine_cost(rows,k):
    pairs = [(r['old'],r['new']) for r in rows]
    target = weights([old['t4']*(1-new['t4']) for old,new in pairs],k)
    actual,counts = exact([(engine_prefixes(x),engine_prefixes(y)) for x,y in pairs],k)
    assert np.array_equal(actual,target)
    return counts


def exact(streams,k):
    """Max-upper-bound search. Leave ties eligible. No ground truth, full scores or labels."""
    n = len(streams)
    lo = np.zeros((n,2))
    hi = np.ones((n,2))
    product = np.full(n,-1.)
    spent = [0,0]
    while True:
        bound = hi[:,0]*(1-lo[:,1])
        bound[product>=0] = -1.
        i = int(bound.argmax())
        edge = np.partition(product,-k)[-k]
        if bound[i]<0 or (edge>=0 and bound[i]+1e-12<edge):
            break
        # Refine the side with larger interval width, choosing the incumbent first at a tie.
        j = int(np.argmax(hi[i]-lo[i]))
        x,y,c = next(streams[i][j])
        assert lo[i,j]-1e-12<=x<=y<=hi[i,j]+1e-12
        lo[i,j],hi[i,j] = x,y
        spent[j] += c
        if hi[i,0]==0 or lo[i,1]==1 or np.array_equal(lo[i],hi[i]):
            product[i] = lo[i,0]*(1-lo[i,1])
    return weights(product,k),spent


def cost(pairs,k):
    base = [sum(pair[j]['probes'] for pair in pairs) for j in (0,1)]
    expected = weights([a['t4']*(1-b['t4']) for a,b in pairs],k)
    # v10 comparator. Finish every incumbent, then visit candidates by old headroom.
    lazy = [base[0],0]
    known = np.full(len(pairs),-1.)
    for i in sorted(range(len(pairs)),key=lambda i:-pairs[i][0]['t4']):
        a,b = pairs[i]
        if a['t4'] < np.partition(known,-k)[-k]:
            break
        lazy[1] += b['probes']
        known[i] = a['t4']*(1-b['t4'])
    assert np.array_equal(expected,weights(known,k))
    actual,spent = exact([(prefixes(x),prefixes(y)) for x,y in pairs],k)
    assert np.array_equal(expected,actual)
    assert all(x<=y for x,y in zip(spent,base))
    return dict(full=base,lazy=lazy,progressive=spent,exact_weights=True,
                calls_saved=sum(base)-sum(spent),saved_pct=round(100*(1-sum(spent)/sum(base)),4))


def review(rows):
    q = [x for x in rows if x['disagree']]
    assert all(x['disagree'] or x['ok'][0]==x['ok'][1] for x in rows)
    assert all(not all(x['ok']) for x in q)
    n = len(q)
    if not n:
        return dict(n=0,regressions=0,reviews=0)
    k = max(1,round(n/5))
    pairs = [(r['old'],r['new']) for r in q]
    charges = cost(pairs,k) if 'lower' in q[0]['old'] else None
    y = np.array([x['ok'][0] for x in q],bool)
    out = {}
    for key in ('conf','minimum','entropy','gini','margin','t2','t4'):
        a,b = np.array([(x[key],z[key]) for x,z in pairs]).T
        assert np.isfinite(a+b).all() and min(a.min(),b.min())>=0 and max(a.max(),b.max())<=1.00001
        if key in ('entropy','gini'):
            a,b = 1-a,1-b
        out[key] = [hits(y,v,k) for v in (a,1-b,a*(1-b))]
    p = int(y.sum())
    joint = np.array([x['t4']*(1-z['t4']) for x,z in pairs])
    delta = {}
    for label,key in [('A1','conf'),('A3','t4')]:
        diff = weights(joint,k)-weights([x[key] for x,z in pairs],k)
        delta[label] = round(100*float(diff[y].sum())/p,6) if p else None
    return dict(n=n,regressions=p,reviews=k,hits=out,calls=charges,delta_recall_pp=delta,
                uniform_hits=round(p*k/n,4))


def doc(data):
    assert [r['unit'] for r in data]==list(range(1800))
    templates = sorted({r['template'] for r in data})
    assert len(templates)==9
    complete = [r['primary'] for r in data]
    res = dict(total=changes(complete),outside=sum(r['outside'] for r in data),
               distinct_scenes=len({r['scene'] for r in data}),queue=review(complete))
    cells = {}
    for t in templates:
        group = [r['primary'] for r in data if r['template']==t]
        rem = [r['primary']['ok'] for r in data if r['template']!=t]
        assert len(group)==200 and len(rem)==1600
        cells[t] = dict(**changes(group),without=ratios(rem)['delta_pp'],
                        outside=sum(r['outside'] for r in data if r['template']==t),
                        queue=review(group))
    res['by_template'] = cells
    res['range_without_one'] = [func(v['without'] for v in cells.values()) for func in (min,max)]
    controls = [r for r in data if 'other' in r]
    assert [r['unit'] for r in controls]==[i for i in range(1800) if i%200<40]
    common = [r for r in controls if r['detector'] is not None]
    res['controls'] = {arm:changes([r[arm] for r in controls]) for arm in ('primary','other','narrow')}
    res['controls']['missing'] = len(controls)-len(common)
    for arm,group in [('narrow',controls),('detector',common)]:
        res[arm] = dict(arm=changes([r[arm] for r in group]),original=changes([r['primary'] for r in group]),
            flips=[ratios([(r['primary']['ok'][j],r[arm]['ok'][j]) for r in group]) for j in range(2)])
    res['inside'] = changes([r['primary'] for r in data if not r['outside']])
    return res


def midv(data):
    assert len(data)==192 and sum('old' in r for r in data)==190
    assert all(r['split']==('dev' if r['unit']<12 else 'test') for r in data)
    assert len({(r['unit'],r['mode'],r['arm']) for r in data})==192
    report = {}
    for mode in ('photo','scan_upright'):
        for arm in ('window','detector'):
            group = [r for r in data if (r['mode'],r['arm'])==(mode,arm) and 'old' in r]
            dev,test = [[r for r in group if r['split']==s] for s in ('dev','test')]
            assert len(test)==36 and len(dev)==(10 if (mode,arm)==('photo','detector') else 12)
            cell = dict(dev=len(dev),**changes(test),queue=review(test))
            for side in ('old','new'):
                n,x = cutoff([r[side]['conf'] for r in dev])
                keep = [r for r in test if r['new']['conf']>=x]
                cell[side] = dict(dev_accepted=n,threshold=x,accepted=len(keep),
                                  wrong=sum(not r['ok'][1] for r in keep))
            report[mode+'_'+arm] = cell
    return report


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path,nargs='?',default=HERE/'results')
    p.add_argument('--save',action='store_true')
    args = p.parse_args()
    for k,fn in [('midv',midv),('doc',doc)]:
        results = fn(json.loads((args.root/(k+'_scores.json')).read_bytes()))
        if args.save:
            with (args.root/(k+'_summary.json')).open('x') as out:
                json.dump(results,out,indent=2,allow_nan=False)
                out.write('\n')
        else:
            assert results==json.loads((HERE/'results'/(k+'_summary.json')).read_bytes()), k
        print('Verified',k)
