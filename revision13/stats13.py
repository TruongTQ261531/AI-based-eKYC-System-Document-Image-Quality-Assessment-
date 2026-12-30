"""Independent fixed-budget statistics. Uniform permutations within score ties."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.stats import t,beta
from scipy.optimize import minimize
from scipy.special import expit

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'reviewer_artifact_v12'
sys.path.insert(0,str(BASE))
from analyze import weights
D45=HERE.parent/'doc45'
if not D45.exists(): D45=HERE.parent/'research/evidence_contract/rene_v12/doc45'


def read(p):
    return json.loads(p.read_bytes())


def save(name,d):
    s=json.dumps(d,allow_nan=False,default=lambda x:x.item())
    out=json.loads(s,parse_float=lambda x:round(float(x),7))
    p=HERE/(name+'.json')
    if '--write' in sys.argv:
        p.write_text(json.dumps(out,indent=1)+'\n')
    assert read(p)==out,name
    return out


def rank(score):
    order = np.argsort(-score, kind="stable")
    values = score[order]
    return order, np.r_[0, np.flatnonzero(np.diff(values))+1]


def ap(y, ranking):
    """Exact expected AP under a uniform permutation within each tied block."""
    order, starts = ranking
    pos = np.add.reduceat(y[order], starts)
    n = np.diff(np.r_[starts, len(y)])
    before = np.cumsum(pos)-pos
    slope = (pos-1)/np.maximum(n-1, 1)
    offset = np.arange(len(y))-np.repeat(starts, n)
    expected = np.repeat(pos/n, n)*(np.repeat(before+1, n)+np.repeat(slope, n)*offset)
    return (expected/np.arange(1, len(y)+1)).sum()/y.sum()


def metrics(y,x):
    y=np.asarray(y,int)
    x=np.asarray(x,float)
    expected=ap(y,rank(x)) if y.sum() else None
    hits=[weights(x,max(1,round(len(x)*b/10)))@y for b in (1,2,3)]
    return dict(ap=expected,hits=hits,recall=[i/y.sum() if y.sum() else None for i in hits])


def census(rows):
    old,new=np.array([r['ok'] for r in rows]).T
    n=sum(r['disagree'] for r in rows)
    e=int(sum(old&~new))
    f=int(sum(~old&new))
    assert all((r['ok'][0]==r['ok'][1] or r['disagree']) and not (all(r['ok']) and r['disagree']) for r in rows)
    return dict(n=len(rows),old=int(sum(old)),new=int(sum(new)),q=n,events=e,fixes=f,double=n-e-f)


def panel(rows):
    d=census(rows)
    q=[r for r in rows if r['disagree']]
    y=np.array([r['ok'][0] for r in q])
    k=max(1,round(len(q)/5))
    scores=np.array([[x['old']['t4']*(1-x['new']['t4']),x['old']['conf'],1-x['old']['entropy']] for x in q])
    hits=np.array([weights(v,k)@y for v in scores.T])
    rand=k*y.mean()
    return dict(**d,k=k,hits=hits.tolist(),random=rand,lift=(hits/rand).tolist() if rand else None,
                delta=(100*(hits[0]-hits[1:])/y.sum()).tolist() if y.sum() else None)


def jk(est,delvalues):
    a=np.array(delvalues)
    n=len(a)
    se=np.std(a,axis=0)*np.sqrt(n-1)
    w=se*t.ppf(.975,n-1)
    return [dict(estimate=d,se=s,lo=d-z,hi=d+z,p=2*t.sf(abs(d/s),n-1) if s else None)
            for d,s,z in zip(est,se,w)]


def layouts(rows,meta):
    out={}
    for i in range(9):
        sub=slice(i*200,i*200+200)
        out[meta[200*i]['template']]=dict(**census(rows[sub]),outside=sum(r['outside'] for r in meta[sub]))
    for label,skip in [('all',[]),('eight',[3])]:
        sub=lambda drop:[x for i,x in enumerate(rows) if i//200 not in drop]
        p=panel(sub(skip))
        dels=[panel(sub(skip+[i]))['delta'] for i in range(9) if i not in skip]
        out[label]=dict(**p,delete=dels,jack=jk(p['delta'],dels))
    out['in_frame']=panel([x for x,m in zip(rows,meta) if not m['outside']])
    return out


def historical():
    meta=read(BASE/'results/doc_scores.json')
    assert all(r['unit']==i for i,r in enumerate(meta))
    a=read(D45/'scores.json')
    b=[m['primary'] for m in meta]
    assert all(x['ok'][1]==y['ok'][0] for x,y in zip(a,b,strict=True))
    return {'v45':layouts(a,meta),'v56':layouts(b,meta)}


if __name__=='__main__':
    d=save('layouts',historical())
    for k,v in d.items():
        print(k,v['ID_CARD_TD2_B'])
        for s in ('all','eight'):
            print(s,v[s]['hits'],v[s]['jack'])
