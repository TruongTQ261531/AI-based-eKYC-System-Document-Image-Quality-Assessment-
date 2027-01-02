"""Maintainer regression check: expand sampled clusters instead of weighting ties."""
from pathlib import Path
import json
import numpy as np
from analyze import load, HERE, SEED, DRAWS


def evaluate(expanded, k):
    y=expanded[:,1]*(1-expanded[:,2])
    if not y.sum() or len(y)<k:
        return None
    if not k:
        return 0.
    def retrieve(scores):
        edge=np.sort(scores)[-k]
        high=scores>edge
        return y[high].sum()+(k-high.sum())*y[scores==edge].mean()
    return (retrieve(expanded[:,3])-retrieve(expanded[:,4]))*100/y.sum()


def check(data,groups,crossed,seed,ref):
    rng=np.random.default_rng(seed)
    which=[groups[k] for k in ("layout","scene")] if crossed else [groups]
    indices=[np.unique(group,return_inverse=True)[1] for group in which]
    rows=data[data[:,0]==1]
    results={name:[] for name in ref}
    for offset in range(0,DRAWS,128):
        count=min(128,DRAWS-offset)
        weights=np.ones((count,len(rows)),dtype=int)
        for group in indices:
            n=int(group.max()+1)
            weights*=rng.multinomial(n,np.full(n,1/n),size=count)[:,group[data[:,0]==1]]
        for w in weights:
            expanded=np.repeat(rows,w,axis=0)
            for name,values in results.items():
                v=evaluate(expanded,68 if name=="fixed68" else round(len(expanded)/5))
                if v is not None:
                    values.append(v)
    for name,v in results.items():
        assert DRAWS-len(v)==ref[name]["undefined"]
        np.testing.assert_allclose(np.quantile(v,[.025,.975]),ref[name]["interval_pp"],rtol=0,atol=1e-10)
    return len(results)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    total=0
    expected=json.loads((HERE/"CLUSTER_DEPENDENCE.json").read_text())["results"]
    for name,(rows,groups) in load().items():
        ref=expected[name]
        for i,(key,g) in enumerate(groups.items()):
            info=ref["grouping"][key]
            # Cluster means and direct between-cluster variance for equal-size strata
            if len(set(info["sizes"]))==1:
                p=rows[:,1]*(1-rows[:,2])
                means=[p[np.asarray(g)==k].mean() for k in set(g)]
                deff=np.var(means,ddof=1)/len(means)/(np.var(p,ddof=1)/len(p))
                np.testing.assert_allclose(deff,info["design_effect"])
            total+=check(rows,g,False,SEED+i,info["paired"])
        if "crossed" in ref:
            total+=check(rows,groups,True,SEED+2,ref["crossed"])
    assert total==7
    print("PASS direct row expansion: 7/7 paired ranges and missing counts, absolute tolerance 1e-10")
    print("PASS incidence variance via independent equal-size group means for ID and layout")
