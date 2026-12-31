"""Collect only complete randomized blocks. Recheck priorities, call counts and host invariants."""
from paths import *
from bench import order,SEED
import numpy as np
from analyze import weights
def collect(dest):
    rows=[read(p) for p in sorted(dest.glob('*.json')) if p.name!='host.json']
    hp=read(dest/'host.json')
    candidate=dict(host=hp,observations=rows)
    summarize(candidate)
    save(OUT/'timing_raw.json',candidate)
def stats(xs):
    assert len(xs)==10 and min(xs)>0 and np.all(np.isfinite(xs))
    x=np.quantile(xs,[0,.25,.5,.75,1],method='linear')
    return dict(min=x[0],q1=x[1],median=x[2],q3=x[3],max=x[4],iqr=x[3]-x[1])
def summarize(d=None):
    if d is None:d=read(OUT/'timing_raw.json')
    h=d['host']
    assert h['seed']==SEED and h['blocks']==10 and h['warmup']==8
    assert h['affinity']==h['inter']==h['intra']==h['lanes']==h['opencv_threads']==1
    assert len(d['observations'])==100
    obs={}; fields={}
    for r in d['observations']:
        k=r['policy'];i=r['block']; assert 1<=i<=10
        if 'slot' in r:
            assert 0<=r['slot']<7 and order(i)[r['slot']]==k
            assert all(x>0 for z in r['pilot'] for x in z)
        if k in ('T2','T4','base'):
            engines=['v5','Medium'] if 'slot' in r else ['v4','Easy','Tess']
            for name,cell in zip(engines,r['fields'],strict=True):
                f=fields.setdefault((name,k),{})
                assert i not in f and 36<=cell[0]<=36*dict(base=1,T2=8,T4=14)[k]
                f[i]=cell
        else:
            x=obs.setdefault(k,{})
            assert i not in x
            x[i]=r
    assert len(fields)==15 and set(obs)=={'full','cost','symmetric','old'}
    data=read(B/'results/doc_scores.json')
    products=[s['old']['t4']*(1-s['new']['t4']) for r in data if (s:=r['primary'])['disagree']]
    ref=weights(products,101)
    assert len(products)==503 and np.isclose(sum(ref),101)
    sched={}
    for k,v in obs.items():
        calls=[]
        for i,r in v.items():
            assert np.array_equal(ref,r['weights'])
            assert len(r['calls'])==2 and all(type(x)==int and 0<x<=6539 for x in r['calls'])
            if k=='full':assert r['calls']==[6539]*2
            calls.append(r['calls'])
        sched[k]=dict(wall=stats([r['wall'] for r in v.values()]),cpu=stats([r['cpu'] for r in v.values()]),
            call_vectors=sorted({tuple(c) for c in calls}),weight_matches=len(v)*len(products))
    perf={}
    for (name,k),v in fields.items():
        assert len({c[0] for c in v.values()})==1
        perf.setdefault(name,{})[k]=dict(calls=v[1][0],wall=stats([r[1]/36 for r in v.values()]),cpu=stats([r[2]/36 for r in v.values()]))
    for name,r in perf.items():
        r['T4_over_base_cpu']=r['T4']['cpu']['median']/r['base']['cpu']['median']
    return dict(schedule=sched,seconds_per_field=perf)
if __name__=='__main__':
    if len(sys.argv)>1:collect(Path(sys.argv[1]))
    save(OUT/'timing.json',summarize())
