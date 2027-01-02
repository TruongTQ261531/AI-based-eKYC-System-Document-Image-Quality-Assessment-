"""New retrospective cluster diagnostics from frozen scores, without OCR."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DRAWS, SEED = 10000, 20270501
INPUTS = ["revision13/test.json","revision13/scene_groups.json",
          "reviewer_artifact_v12/results/doc_scores.json","antigravity_delta/data/width.jsonl",
          "antigravity_factorial/data/p0_factorial_records.jsonl","round2/out/queues.csv"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(i):
    return (ROOT / INPUTS[i]).read_text()


def load():
    tests=json.loads(read(0))
    scenes=json.loads(read(1))[1]
    docs=json.loads(read(2))
    widths=[json.loads(s) for s in read(3).splitlines()][96:]
    assert len(widths)==1800 and len(set(scenes))==1568
    assert len(set((d["scene"],g) for d,g in zip(docs,scenes)))==len({d["scene"] for d in docs})==1568
    doc=[]
    for i,(w,t,d) in enumerate(zip(widths,tests,docs,strict=True)):
        assert i==t["i"]==d["unit"]
        u,v=w[2][2:4]
        for j,a in enumerate((u,v),2):
            b=t["r"][j]
            assert a[2]==b["ok"] and abs(a[4]-b["conf"])<2e-6
        doc.append([w[3][0][3],u[2],v[2],u[4],u[5]*(1-v[5])])
    mid=[]
    ids=[]
    for line in read(4).splitlines():
        r=json.loads(line)
        ids.append(r["physical_id"])
        x=r["conditions"]["C00"]
        a,b=(x["readers"][k] for k in ("small","medium"))
        mid.append([x["pairs"]["small_to_medium"]["disagree"],a["ok"],b["ok"],a["conf"],a["t4"]*(1-b["t4"])])
    assert len(mid)==198 and len(set(ids))==33
    return {"doc_SM":(np.array(doc,float),{"scene":scenes,"layout":[d["template"] for d in docs]}),
            "fact_SM_C00":(np.array(mid,float),{"ID":ids})}


def groups(y,g):
    """CR1 intercept-only variance ratio for incidence, not retrieval."""
    y=np.asarray(y,float)
    _,inv,n=np.unique(g,return_inverse=True,return_counts=True)
    e=np.bincount(inv,weights=y).astype(int)
    m=len(n)
    p=y.mean()
    pairs=int((n*(n-1)).sum())
    positive=int((e*(e-1)).sum())
    den=int((e*(n-1)).sum())
    out=dict(clusters=m,sizes=n.tolist(),events=e.tolist(),support=int((e>0).sum()),
             max_events=int(e.max()),unordered_pairs=pairs//2,both_events=positive//2,
             conditional_event=positive/den if den else None,design_effect=None,precision_equivalent_fields=None)
    if m>1 and 0<p<1:
        var_cluster=m/(m-1)*np.sum((e-p*n)**2)/len(y)**2
        deff=float(var_cluster/(y.var(ddof=1)/len(y)))
        out.update(design_effect=deff,precision_equivalent_fields=len(y)/deff if deff else None)
    return out


def rank_blocks(s):
    order=np.argsort(-s,kind="stable")
    start=np.r_[0,np.flatnonzero(np.diff(s[order]))+1]
    return order,start


def hits(blocks,weights,y,k):
    order,start=blocks
    size=np.add.reduceat(weights[:,order],start,axis=1)
    reg=np.add.reduceat((weights*y)[:,order],start,axis=1)
    residual=k[:,None]-np.cumsum(size,axis=1)+size
    return (np.clip(residual/np.maximum(size,1),0,1)*reg).sum(axis=1)


def resample(q,g,seed,draws=DRAWS,second=None):
    # Draw all clusters, including clusters with no disagreements.
    rng=np.random.default_rng(seed)
    n=len(np.unique(g))
    keys=np.unique(g,return_inverse=True)[1][q[:,0]==1]
    if second is not None:
        m=len(np.unique(second))
        other=np.unique(second,return_inverse=True)[1][q[:,0]==1]
    x=q[q[:,0]==1]
    y=x[:,1]*(1-x[:,2])
    ranks=[rank_blocks(x[:,i]) for i in (3,4)]
    values={"pct20":[]}
    if len(x)>=68:
        values["fixed68"]=[]
    for i in range(0,draws,128):
        w=rng.multinomial(n,[1/n]*n,size=min(128,draws-i))[:,keys]
        if second is not None:
            w*=rng.multinomial(m,[1/m]*m,size=len(w))[:,other]
        r=w@y
        total=w.sum(axis=1)
        for scenario,v in values.items():
            k=np.rint(total/5).astype(int) if scenario=="pct20" else np.full(len(r),68)
            ok=(r>0)&(total>=k)
            a,b=(hits(block,w,y,k) for block in ranks)
            v.extend((100*(a-b)[ok]/r[ok]).tolist())
    out={}
    for name,v in values.items():
        ci=np.percentile(v,[2.5,97.5]).tolist() if len(v)>=.95*draws and n>=2 else None
        out[name]=dict(undefined=draws-len(v),interval_pp=ci,
                       lower_above_minus10=None if ci is None else bool(ci[0]>-10))
    return out


def estimate(data,g,draws=DRAWS):
    q,a,b,c,j=data.T
    assert np.isfinite(data).all() and np.isin(data[:,:3],[0,1]).all()
    assert np.all((a==b)|(q==1)) and not np.any(q*a*b)
    y=a*(1-b)
    mask=q==1
    k=round(int(q.sum())/5)
    def weight(s):
        if not k:
            return np.zeros(len(s))
        t=np.sort(s[mask])[-k]
        high=mask&(s>t)
        tie=mask&(s==t)
        return high+tie*((k-high.sum())/tie.sum())
    u,v=weight(c),weight(j)
    r=int(y.sum())
    Q=int(q.sum())
    shared=float((u*v)@y)
    old,joint=float(u@y),float(v@y)
    result=dict(fields=len(y),Q=Q,R=r,F=int((b*(1-a)).sum()),D=int((q*(1-a)*(1-b)).sum()),k=k,
                yield_rate=r/len(y),queue_rate=Q/len(y),queue_regression=r/Q if Q else None,
                double_share=None,old=old,joint=joint,shared=shared,old_only=old-shared,
                joint_only=joint-shared,old_recall=old/r if r else None,joint_recall=joint/r if r else None,
                delta_pp=100*(old-joint)/r if r else None)
    assert result["F"]+result["D"]+r==Q
    if Q:
        result["double_share"]=result["D"]/Q
    result["grouping"]={}
    for i,(name,group) in enumerate(g.items()):
        info=groups(y,group)
        if Q and r:
            info["paired"]=resample(data,group,SEED+i,draws)
        result["grouping"][name]=info
    if "layout" in g and "scene" in g and r:
        result["crossed"]=resample(data,g["layout"],SEED+2,draws,g["scene"])
    return result


def calculate():
    if not __debug__:
        raise RuntimeError("assertions required")
    inputs={x:digest(ROOT/x) for x in INPUTS}
    pins={p:h for h,p in (line.split("  ") for line in (ROOT/"round2/SHA256SUMS").read_text().splitlines())}
    assert all(pins[x]==h for x,h in inputs.items())
    queues={row["queue"]:row for row in csv.DictReader(read(5).splitlines())}
    results={}
    for key,(data,group) in load().items():
        r=estimate(data,group)
        assert all(r[k]==int(queues[key][k]) for k in ("Q","R","F","D","k"))
        if key=="doc_SM":
            assert [r[k] for k in ("old","joint","shared")]==[48,32,23]
            r["scenes_crossing_layouts"]=sum(len(s)>1 for s in scene_layout(group).values())
        if key=="fact_SM_C00":
            records=[json.loads(s) for s in read(4).splitlines()]
            assert len({d["clip"] for d in records})==len({d["uid_hash"] for d in records})==198
            labels=[(d["physical_id"],d["field_key"]) for d in records]
            index={label:i for i,label in enumerate(sorted(set(labels)))}
            r["within_ID_field"]=groups(data[:,1]*(1-data[:,2]),[index[label] for label in labels])
        results[key]=r
    return dict(status="RETROSPECTIVE",sha256=inputs,draws=DRAWS,seed=SEED,results=results)


def scene_layout(group):
    d={}
    for s,l in zip(group["scene"],group["layout"],strict=True):
        d.setdefault(s,set()).add(l)
    return d


if __name__=="__main__":
    result=calculate()
    (HERE/"CLUSTER_DEPENDENCE.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for key,x in result["results"].items():
        print(key,{k:v for k,v in x.items() if k!="grouping"})
        for g,val in x["grouping"].items():
            print(g,{k:v for k,v in val.items() if k not in ("sizes","events")})
