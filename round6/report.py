"""Reproduce the external evidence from anonymous, paired numeric rows."""
import csv, hashlib, io, json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
B=10000
SEED=20270601


def weight(score,k):
    if k==0:
        return np.zeros(len(score))
    edge=np.sort(score)[-k]
    return (score>edge)+(score==edge)*((k-(score>edge).sum())/(score==edge).sum())


def queued(rows):
    q=[r for r in rows if r[2]]
    return (np.array([r[3] for r in q],float),np.array([r[5] for r in q]),
            np.array([r[6]*(1-r[7]) for r in q]))


def stats(rows):
    y,c,j=queued(rows)
    q=len(y)
    r=int(sum(y))
    k=round(q/5)
    a,b=weight(c,k),weight(j,k)
    h,t=float(a@y),float(b@y)
    shared=float((a*b)@y)
    fix=sum(x[4] for x in rows if x[2])
    return dict(documents=len({x[0] for x in rows}),fields=len(rows),changes=q,regressions=r,
                event_documents=len({x[0] for x in rows if x[3]>x[4]}),recoveries=fix,both_wrong=q-r-fix,
                same_wrong=sum(1 for x in rows if not x[2] and not x[3]),
                same_correct=sum(1 for x in rows if not x[2] and x[3]),
                budget=k,old=h,joint=t,old_only=h-shared,joint_only=t-shared,shared=shared,
                old_pct=100*h/r if r else None,joint_pct=100*t/r if r else None,
                delta_pp=100*(h-t)/r if r else None,base_calls=2*len(rows),
                small_extra=sum(x[8] for x in rows),medium_extra=sum(x[9] for x in rows),
                **{key:round(sum(x[i] for x in rows),6) for i,key in enumerate(
                    ("base_wall","base_cpu","probe_wall","probe_cpu"),10)})


def ranked(w,y,s,k):
    order=np.argsort(-s,kind="stable")
    starts=np.r_[0,np.flatnonzero(np.diff(s[order]))+1]
    size=np.add.reduceat(w[:,order],starts,axis=1)
    hits=np.add.reduceat((w*y)[:,order],starts,axis=1)
    left=k[:,None]-np.cumsum(size,axis=1)+size
    return (hits*np.clip(left/np.maximum(1,size),0,1)).sum(axis=1)


def draws(rows,nested,draws=B):
    docs=sorted({r[0] for r in rows})
    index={d:i for i,d in enumerate(docs)}
    groups=defaultdict(set)
    for d,g,*_ in rows:
        groups[g.split("_")[0] if nested else "all"].add(index[d])
    assert sum(map(len,groups.values()))==len(docs)
    clusters=[sorted(v) for _,v in sorted(groups.items())]
    rng=np.random.default_rng(SEED)
    n=len(clusters)
    weights=np.zeros((draws,len(docs)),np.int32)
    chosen=rng.multinomial(n,[1/n]*n,size=draws) if nested else np.ones((draws,1),int)
    for i,units in enumerate(clusters):
        m=len(units)
        for count in np.unique(chosen[:,i]):
            at=np.flatnonzero(chosen[:,i]==count)
            weights[np.ix_(at,units)]=rng.multinomial(m*int(count),[1/m]*m,size=len(at))
    return weights,index


def uncertainty(rows,nested=False,reps=B):
    w,index=draws(rows,nested,reps)
    y,c,j=queued(rows)
    mult=w[:,[index[x[0]] for x in rows if x[2]]]
    regressions=mult@y
    total=mult.sum(axis=1)
    out={}
    for method in (["pct20","fixed68"] if len(y)>=68 else ["pct20"]):
        k=np.rint(total/5).astype(int) if method=="pct20" else np.full(reps,68)
        ok=(regressions>0)&(total>=k)
        values=[]
        if ok.any():
            a,b=(ranked(mult[ok],y,s,k[ok]) for s in (c,j))
            values=100*(a-b)/regressions[ok]
        n=len({x[1].split("_")[0] if nested else x[0] for x in rows})
        out[method]=dict(valid=int(ok.sum()),undefined=int((~ok).sum()),
             interval_pp=np.percentile(values,[2.5,97.5]).tolist() if n>=2 and ok.mean()>=.95 else None,
             zero_review_draws=int((k==0).sum()))
    return out


def evidence(name):
    p=HERE/"data"/name
    lock=json.loads((p/"lock.json").read_bytes())
    rows=[json.loads(l) for l in (p/"scores.jsonl").read_bytes().splitlines()]
    assert len(rows)==lock["eligible"] and Counter(x[1] for x in rows)==lock["counts"]
    assert len({x[0] for x in rows})==lock["represented"]
    for d,g,q,a,b,c,s,m,i,j,*cost in rows:
        assert type(d) is int and 0<=d<lock["documents"] and 0<=c<=1
        assert {q,a,b}<={0,1} and (not q or not a*b) and (q or a==b)
        assert len(cost)==4 and all(np.isfinite(t) and t>=0 for t in cost)
        if q:
            assert 0<=s<=1 and 0<=m<=1 and i==j==13
        else:
            assert i==j==0 and s is None and m is None and sum(cost[2:])==0
    return rows


def analyze(name):
    rows=evidence(name)
    facts=stats(rows)
    support=Counter(x[0] for x in rows if x[3]>x[4])
    sizes=Counter(x[0] for x in rows)
    reg=facts["regressions"]
    n=len(sizes)
    p=reg/len(rows)
    deff=(n/(n-1)*sum((support[i]-p*m)**2 for i,m in sizes.items())/len(rows)**2/
          (p*(1-p)/(len(rows)-1))) if n>1 and 0<p<1 else None
    result=dict(pooled=facts,doc_resampling=uncertainty(rows),event_histogram=dict(sorted(Counter(
             support[i] for i in sizes).items())),incidence_design_effect=deff)
    for attr,split in [("roles",-1),("layouts",0)]:
        if name=="cord" and attr=="layouts":
            continue
        groups=defaultdict(list)
        for row in rows:
            groups[row[1].split("_")[split]].append(row)
        result[attr]={k:stats(v) for k,v in sorted(groups.items())}
    if name=="idspace":
        result["layout_document"]=uncertainty(rows,True)
    # Exploratory influence diagnostic. Recompute both cutoffs after deletion.
    gaps=[stats([x for x in rows if x[0]!=doc])["delta_pp"] for doc in support]
    estimable=[x for x in gaps if x is not None]
    result["omit_one_event_document"]=dict(defined=len(estimable),attempted=len(gaps),
        range_pp=[min(estimable),max(estimable)] if estimable else None)
    if facts["changes"]>=68:
        y,c,j=queued(rows)
        result["fixed68_hits"]=[float(weight(s,68)@y) for s in (c,j)]
    return result


def generate(names):
    results={name:analyze(name) for name in names}
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=["cohort",*results[names[0]]["pooled"]],lineterminator="\n")
    writer.writeheader()
    for name,r in results.items():
        writer.writerow(dict(cohort=name,**r["pooled"]))
    return {"RESULT_BY_DATASET.csv":out.getvalue(),"CLUSTER_ANALYSIS.json":json.dumps(
        dict(draws=B,seed=SEED,results=results),indent=2,allow_nan=False)+"\n"}


if __name__=="__main__":
    for f,s in generate(sorted(d.name for d in (HERE/"data").iterdir() if d.is_dir())).items():
        (HERE/f).write_text(s)
