"""Reconstruct frozen cutoffs and streaming ranks from the numeric operator return."""
import csv
import gzip
import hashlib
from release_stats import archive, HERE, np, read, save, json
from stats13 import sys, t
from probe_analysis import auc, midrank, streaming_ecdf_hybrid
from temperature import emit
sys.path.insert(0,str(HERE.parent/'tools'))
from export_private_numeric_only import validate, READERS, refit

PIN='b8c1e9417594e28d7560ec082b6c53a70ab15c8d59209099e505c0e79e369ecc'


def inputs():
    src=HERE/'numeric_only.json'
    assert hashlib.sha256(src.read_bytes()).hexdigest()==PIN
    data=read(src)
    assert validate(data)==10 and len(data[0])==2 and data[1]==[]
    return data


def cutoffs(confidence):
    models=[]
    for dev,pilot in confidence:
        pool=dev+pilot
        _,n,cut=refit(pool)
        assert len(pool)==100 and cut==sorted(pool,reverse=True)[79] and pool.count(cut)==1
        models.append(dict(cut=cut,accepted=n,dev=sum(x>=cut for x in dev),pilot=sum(x>=cut for x in pilot)))
    return models


def scores():
    with archive() as z:
        def fetch(path):
            data=z.read('reviewer_artifact_v11/'+path)
            if path.endswith('.gz'):data=gzip.decompress(data)
            return data.decode().replace('M519-'+'PROSP','M519-REUSE').splitlines()
        obs=[json.loads(line) for line in fetch('data/deidentified_field_scores_v2.jsonl.gz')]
        targets=list(csv.DictReader(fetch('expected_outputs/hybrid_batch_sensitivity.csv')))
    assert len(obs)==15720 and len(targets)==20
    return obs,targets


def deletes(y,s,g):
    """Remove within-cluster and cross-cluster pairs exactly once per deletion."""
    pos=np.flatnonzero(y)
    neg=np.flatnonzero(~y)
    diff=s[pos,None]-s[None,neg]
    credit=(diff>0)+.5*(diff==0)
    groups=np.unique(g)
    a,b=g[pos],g[neg]
    counts=np.zeros((len(groups),len(groups)))
    np.add.at(counts,(a[:,None],b[None,:]),credit)
    rem=credit.sum()-counts.sum(0)-counts.sum(1)+counts.diagonal()
    return rem/((len(pos)-np.bincount(a,minlength=len(groups)))*(len(neg)-np.bincount(b,minlength=len(groups))))


def jack(delta,diffs):
    n=len(diffs)
    se=np.sqrt(n-1)*np.std(diffs)
    width=t.ppf(.975,n-1)*se
    return dict(delta=delta,lo=delta-width,hi=delta+width,p=2*t.sf(abs(delta/se),n-1) if se else 1.)


def run():
    confidence,delta,panels=inputs()
    obs,targets=scores()
    result=[]
    rows=[]
    for ref in targets:
        panel=ref['panel']
        m=READERS.index(ref['reader'])
        sub=[r for r in obs if r['reader']==ref['reader'] and (r['suite']==panel or
             (panel=='M20-SHARED' and r['in_m20_shared'] and r['suite']=='M20-ALL'))]
        n=len(sub)
        assert n==int(ref['fields'])
        col=lambda k:np.asarray([r[k] for r in sub])
        g=np.unique(col('cluster_id'),return_inverse=True)[1]
        assert len(set(g))==int(ref['clusters'])
        y=col('is_correct').astype(bool)
        c=col('native_conf')
        rc,r4,r2=panels[int(panel.startswith('M20'))][m]
        fc=midrank(rc,c)
        raw=auc(y,c)
        base=deletes(y,c,g)
        d=dict(panel=panel,reader=ref['reader'],n=n,confidence=raw)
        components=[]
        for depth,rh in ((4,r4),(2,r2)):
            h=col('h_opt_t'+str(depth))
            fh=midrank(rh,h)
            hyb=streaming_ecdf_hybrid(rh,rc,h,c)
            np.testing.assert_array_equal((fh+fc)/2,hyb)
            value=auc(y,hyb)
            d['t'+str(depth)]=dict(auc=value,**jack(100*(value-raw),100*(deletes(y,hyb,g)-base)))
            components.extend([fh,hyb])
        diff=d['t4']['delta']-float(ref['streaming_historical_delta_pp'])
        assert abs(diff)<1e-8
        d['diff_pp']=diff
        result.append(d)
        rows.extend([panel,m,i,*v] for i,v in enumerate(zip(fc,*components)))
    for p in set(d['panel'] for d in result):
        group=[r for r in result if r['panel']==p]
        assert len(group)==5
        for depth in ('t4','t2'):
            ph=0.
            for j,r in enumerate(sorted((d[depth] for d in group),key=lambda d:d['p'])):
                ph=min(1.,max(ph,r['p']*(5-j)))
                r['holm']=ph
    emit('midv_ranks.csv',['panel','reader','ordinal','cdf_conf','cdf_t4','hyb4','cdf_t2','hyb2'],rows)
    return dict(fits=cutoffs(confidence),distances=len(delta),results=result)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    data=run()
    print('Max absolute gap (pp)',max(abs(r['diff_pp']) for r in data['results']))
    save('refit',data)
