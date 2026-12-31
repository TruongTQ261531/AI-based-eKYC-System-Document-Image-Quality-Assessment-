"""Ten randomized complete blocks, one OCR lane. Fresh runtime per block."""
from paths import *
import time,subprocess,random
from sequential import environment,clocks
SEED=271031
POLICIES=['full','old','symmetric','cost','base','T2','T4']
def order(r):
    return random.Random(SEED+r).sample(POLICIES,len(POLICIES))
def one(root,dest,rnd):
    from common import run,cv2,photos,core,live,np
    from schedule import solve
    from analyze import weights
    assert len(os.sched_getaffinity(0))==1
    cv2.setNumThreads(1)
    run.prepare(root)
    run.setup(root)
    readers=[e.text_rec for e in run.engines]
    host=environment(readers)
    host.update(seed=SEED,blocks=10,per_layout=4,physical_exclusivity='not established')
    hp=dest/'host.json'
    if not hp.exists():save(hp,host)
    assert read(hp)==host
    data=read(B/'results/doc_scores.json')
    single=[]; cases=[]; products=[]
    for row,crop in photos(root):
        s=data[row['unit']]['primary']
        if row['unit']%200<4:single.append(crop)
        if not s['disagree']:continue
        texts=[core.norm_text(rec([crop])[0][0][0]) for rec in readers]
        assert texts[0]!=texts[1]
        cases.append((crop,texts))
        products.append(s['old']['t4']*(1-s['new']['t4']))
    assert (len(cases),len(single))==(503,36)
    expected=weights(products,101)
    for slot,policy in enumerate(order(rnd)):
        file=dest/f'{rnd:02}_{slot}.json'
        if file.exists():
            assert read(file)['policy']==policy
            continue
        print('start',rnd,slot,policy,flush=True)
        pilots=[]
        for rec in readers:
            for c,_ in cases[:8]:rec([c])
            t=clocks()
            for c,_ in cases[:24]:rec([c])
            pilots.append([(b-a)/24 for a,b in zip(t,clocks())])
        out=dict(block=rnd,slot=slot,policy=policy,pilot=pilots)
        ratio=pilots[1][0]/pilots[0][0]
        if policy in ('full','old','symmetric','cost'):
            t=clocks()
            streams=[[live.progressive(crop,rec,txt) for rec,txt in zip(readers,txts)] for crop,txts in cases]
            w,c=solve(streams,101,policy,ratio)
            wall,cpu=[b-a for a,b in zip(t,clocks())]
            assert np.array_equal(w,expected)
            out.update(wall=wall,cpu=cpu,calls=c,weights=w.tolist())
        else:
            stats=[]
            for rec in readers:
                def batch(imgs):
                    return [(core.norm_text(s),float(c)) for s,c in rec(imgs)[0]]
                t=clocks()
                n=0
                for crop in single:
                    b=batch([crop]);n+=1
                    assert b[0][0]
                    if policy!='base':
                        null=batch([core.make_null_canvas(crop)])
                        d=int(policy[1])
                        raw=core.ab_codh_batch([crop],batch,n_steps=d,base_outputs=b)
                        core.null_anchor_scores([b[0][0]],null,raw['h_opt'])
                        n+=1+int(raw['probes_per_field'])
                stats.append([n,*[b-a for a,b in zip(t,clocks())]])
            out['fields']=stats
        tmp=file.with_suffix('.tmp')
        save(tmp,out);tmp.replace(file)
        print('done',rnd,policy,out.get('wall',out.get('fields')),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    root,dest=map(Path,sys.argv[1:3])
    if len(sys.argv)==4:one(root,dest,int(sys.argv[3]))
    else:
        dest.mkdir(exist_ok=True)
        for r in range(1,11):
            files=[dest/f'{r:02}_{i}.json' for i in range(len(POLICIES))]
            if all(p.exists() for p in files):
                assert [read(p)['policy'] for p in files]==order(r)
                continue
            if any(p.exists() for p in files):
                raise RuntimeError('Move the interrupted block outside the timing folder and restart this entire block')
            subprocess.run([sys.executable,'-B',__file__,root,dest,str(r)],check=True)
