"""Release decisions under matched review counts, disjoint fitting and joint inference."""
from io import BytesIO
from zipfile import ZipFile
from baselines import (HERE, BASE, PAIRS, NAMES, np, read, save, arrays, fit,
                       rules, weights, threshold, json)
import temperature as wide
from scipy.stats import t


def archive():
    if (BASE/'historical.zip').exists():
        data=(BASE/'historical.zip').read_bytes()
    else:
        source=HERE.parent/'research/evidence_contract/rene_v12/artifact/reviewer_artifact_v12.zip'
        with ZipFile(source) as z:
            data=z.read('reviewer_artifact_v12/historical.zip')
    return ZipFile(BytesIO(data))


def evidence():
    with archive() as z:
        def fetch(name):
            return z.read('reviewer_artifact_v11/reference/'+name).decode().replace('M519-'+'PROSP','M519-REUSE')
        queue=json.loads(fetch('audit11.json'))['queue']
        import csv
        strict,folded=list(csv.DictReader(fetch('hidden_regression_sensitivity.csv').splitlines()))
    assert strict['scenario']=='as_reported' and folded['scenario']=='exclude_case_only'
    assert [int(x['retained']) for x in (strict,folded)]==[6,4]
    categories=[int(strict[k]) for k in ('homoglyph_confusion','truncation_or_extra_token','case_only')]
    assert categories==[3,1,2] and sum(categories[:2])==int(folded['retained'])
    assert len(queue)==len(set(tuple(x[k] for k in ('panel','src','tgt','pct','contrast')) for x in queue))==138
    ph=0.
    for j,r in enumerate(sorted(queue,key=lambda x:x['p'])):
        ph=min(1.,max(ph,(len(queue)-j)*r['p']))
        assert abs(ph-r['holm'])<1e-6
        if not r["se"]:
            assert (r["lo"],r["hi"],r["p"])==(-100,100,1.)
            continue
        h=t.ppf(1-.025/len(queue),r['m']-1)*r['se']
        assert abs(max(-100,r['delta']-h)-r['lo'])<.0001
        assert abs(min(100,r['delta']+h)-r['hi'])<.0001
    focal=[r for r in queue if r['panel']=='M519-REUSE' and r['pct']==20 and
           (r['src'],r['tgt']) in [('rapid_v4','rapid_v5'),('rapid_v5','pp_v6')]]
    assert len(focal)==4
    hits=next(r for r in focal if r['src']=='rapid_v5' and r['contrast']=='A1')
    events=hits['events']
    assert events==12 and hits['event_clusters']==10
    assert abs(hits['delta']-100*(9-10)/events)<1e-6
    cost=327*2*(1+3*4)
    return dict(cases=categories,family=len(queue),holm_pass=sum(r['holm']<.05 for r in queue),
                matrix=focal,economics=dict(events=events,rate=events/327,hits_gain=.10*events,
                                          residual=events-10,calls=cost,ratio=cost/(.10*events)))


def fixed(rows):
    meta=read(BASE/'results/doc_scores.json')
    assert len(meta)==len(rows)==1800 and all(a['unit']==b['i'] for a,b in zip(meta,rows))
    assert all((a['template']=='ID_CARD_TD2_B')==(b['g']==3) for a,b in zip(meta,rows))
    panels=[rows,[r for r in rows if r['g']!=3],[r for r,m in zip(rows,meta) if not m['outside']]]
    out={}
    for j,name in enumerate(NAMES):
        data=[rules(sub,j) for sub in panels]
        counts=[round(len(d[0])/5) for d in data[:2]]
        rec=[]
        for key,(q,y,s) in zip(('all','omit','inside'),data):
            for k in counts:
                assert 0<k<=len(y) and y.sum()>0
                hits=np.array([weights(s[m],k)@y for m in ('joint_t4','conf','entropy')])
                rec.append(dict(panel=key,n=len(q),events=y.sum(),k=k,hits=hits.tolist(),
                                delta=(100*(hits[0]-hits[1:])/y.sum()).tolist()))
        out[name]=rec
    return out


def admission(train,held,valid,test,ix,jx):
    """Fit cut and both temperature pairs before evaluating held-out outcomes."""
    def values(data,k,idx,key,dtype):
        return np.array([data[i]['r'][k+1][key] for i in idx],dtype)
    y=values(train,0,ix,'ok',bool)
    parts=[tuple(a[ix] for a in key) for key in valid]
    temps=[wide.fit(x,values(train,k,ix,'ok',bool))[0] for k,x in enumerate(parts)]
    cuts=[threshold(values(train,0,ix,'conf',float),y)]
    for pair in temps[0]:
        cuts.append(threshold(wide.select(parts[0],pair),y))
    results=[]
    for k in (1,2):
        scores=[values(held,k,jx,'conf',float)]+[wide.select(test[k],pair)[jx] for pair in temps[k]]
        accept=np.array(scores)>=np.array(cuts)[:,None]
        correct=values(held,k,jx,'ok',bool)
        results.append(np.stack([accept.sum(1),(accept&~correct).sum(1)],axis=1).tolist())
    return dict(cuts=cuts,grid_indices=temps,results=results)


def decision(train,held,j):
    _,x,events=arrays(train,j)
    model=fit(x,events)
    q,y,s=rules(held,j,model)
    k=round(len(q)/5)
    assert 0<k<len(q)
    return [len(q),y.sum(),k,*[weights(s[m],k)@y for m in ('conf','entropy','joint_t4','fusion')]]


def crossfit(train,held):
    a,b=map(np.asarray,read(HERE/'scene_groups.json'))
    assert len(a)==len(b)==len(train)==len(held)==1800 and len(set(a)&set(b))==433
    valid,test=wide.load('valid',train),wide.load('test',held)
    g,h=[np.array([r['g'] for r in rows]) for rows in (train,held)]
    keep=~np.isin(a,b)
    folds=[]
    for group in range(9):
        ix=np.flatnonzero(keep&(g!=group))
        jx=np.flatnonzero(h==group)
        assert len(jx)==200 and not set(a[ix])&set(b) and not set(g[ix])&set(h[jx])
        subset=[train[i] for i in ix]
        target=[held[i] for i in jx]
        counts=[decision(subset,target,j) for j in range(3)]
        base=[decision(train,target,j) for j in range(3)]
        assert all(x[:-1]==y[:-1] for x,y in zip(counts,base))
        folds.append(dict(layout=group,n=len(ix),groups=len(set(a[ix])),queue=counts,full=base,
                          **admission(train,held,valid,test,ix,jx)))
    def total(key):
        return np.sum([r[key] for r in folds],axis=0).tolist()
    full=admission(train,held,valid,test,np.arange(len(train)),np.arange(len(held)))
    return dict(shared=len(set(a)&set(b)),removed=len(a)-sum(keep),folds=folds,
                queue=total('queue'),reference=total('full'),admitted=total('results'),base=full)


if __name__=='__main__':
    valid,test=(read(HERE/(s+'.json')) for s in ('valid','test'))
    save('release_stats',dict(**evidence(),fixed=fixed(test),disjoint=crossfit(valid,test)))
