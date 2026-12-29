"""Rank a fixed queue by the exact upper bounds. Labels never enter selection."""
import numpy as np
from stats13 import BASE
import analyze
from time import perf_counter
import random,platform,importlib.metadata as md
from concurrent.futures import ProcessPoolExecutor


def solve(streams,k,policy,ratio):
    n=len(streams)
    lo=np.zeros((n,2))
    hi=np.ones_like(lo)
    calls=[0,0]
    prod=np.full(n,-1.)
    def advance(i,j):
        x,y,c=next(streams[i][j])
        assert lo[i,j]-1e-12<=x<=y<=hi[i,j]+1e-12
        lo[i,j],hi[i,j]=x,y
        calls[j]+=c
    def finish(i,j):
        while lo[i,j]!=hi[i,j]:
            advance(i,j)
    if policy in ('full','old'):
        for i in range(n):
            finish(i,0)
        for i in np.argsort(-lo[:,0],kind='stable'):
            if policy=='old' and lo[i,0]<np.partition(prod,-k)[-k]:
                break
            finish(i,1)
            prod[i]=lo[i,0]*(1-lo[i,1])
    else:
        while True:
            ub=hi[:,0]*(1-lo[:,1])
            ub[prod>=0]=-1
            i=int(ub.argmax())
            if ub[i]<0 or ub[i]+1e-12<np.partition(prod,-k)[-k]:
                break
            a,b=hi[i]-lo[i]
            if policy=='cost':
                a*=1-lo[i,1]
                b*=hi[i,0]/ratio
            advance(i,int(b>a))
            if hi[i,0]==0 or lo[i,1]==1 or np.array_equal(lo[i],hi[i]):
                prod[i]=lo[i,0]*(1-lo[i,1])
    return analyze.weights(prod,k),calls


def runpass(args):
    from common import run,cv2,core,live,json
    root,order=args
    run.setup(root)
    readers=[e.text_rec for e in run.engines]
    cases=[]
    for i,f in enumerate(sorted((root/'queue13').glob('*.png'))):
        crop=cv2.imread(str(f))
        texts=[core.norm_text(r([crop])[0][0][0]) for r in readers]
        assert texts[0]!=texts[1]
        cases.append((crop,texts))
    assert len(cases)==503
    costs=[]
    for reader in readers:
        start=perf_counter()
        for crop,_ in cases[:24]:
            reader([crop])
        costs.append((perf_counter()-start)/24)
    ratio=costs[1]/costs[0]
    q=[r['primary'] for r in json.loads((BASE/'results/doc_scores.json').read_bytes()) if r['primary']['disagree']]
    expected=analyze.weights([r['old']['t4']*(1-r['new']['t4']) for r in q],101)
    for policy in order:
        start=perf_counter()
        streams=[[live.progressive(crop,r,t) for r,t in zip(readers,texts)] for crop,texts in cases]
        w,c=solve(streams,101,policy,ratio)
        seconds=perf_counter()-start
        assert np.array_equal(w,expected)
        rec=dict(order=order,policy=policy,seconds=seconds,calls=c,base_seconds=costs,exact=len(w))
        print(json.dumps(rec),flush=True)


if __name__=='__main__':
    from common import run,cv2,photos,json,sys,Path
    root=Path(sys.argv[1])
    run.prepare(root)
    cv2.setNumThreads(1)
    out=root/'queue13'
    out.mkdir(exist_ok=True)
    scores=json.loads((BASE/'results/doc_scores.json').read_bytes())
    for row,img in photos(root):
        i=row['unit']
        if scores[i]['primary']['disagree']:
            assert cv2.imwrite(str(out/f'{i:04}.png'),img)
    rng=random.Random(13027)
    names=['full','old','symmetric','cost']
    rng.shuffle(names)
    # Four simultaneous CPU lanes, each method appears once per round.
    orders=[names[i:]+names[:i] for i in range(4)]
    rng.shuffle(orders)
    with ProcessPoolExecutor(4,mp_context=__import__("multiprocessing").get_context("spawn")) as pool:
        list(pool.map(runpass,[(root,a[:3]) for a in orders]))
