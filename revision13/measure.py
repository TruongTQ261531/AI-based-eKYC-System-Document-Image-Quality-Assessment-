"""Run all test and validation fields. No strings or posterior vectors are exported."""
from common import *
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter as clock

TEMPS=[.5,.75,1.,1.25,1.5,2.,3.]

def init(root):
    global engines
    engines=setup(root)


def scaling(rec,crop):
    x=rec.resize_norm_img(crop,max(320/48,crop.shape[1]/crop.shape[0]))
    p=rec.session(x[None].astype('float32'))[0][0]
    ids=p.argmax(1)
    a=p[(ids!=0)&(ids!=np.r_[-1,ids[:-1]])].astype(float)
    def maxima(t):
        z=a**(1/t)
        return z.max(1)/z.sum(1)
    values=[maxima(t) for t in TEMPS]
    return [float((x[:4].sum()+y[4:].sum())/max(1,len(a))) for x in values for y in values]


def probe(rec,img,text):
    t=clock()
    gen=live.progressive(img,rec,text)
    z=next(gen)
    if z[0]==z[1]:
        return 0.,0.,clock()-t,clock()-t
    next(gen)
    next(gen)
    t2=clock()-t
    next(gen)
    val=next(gen)[0]
    return val,None,t2,clock()-t


def jitter(rec,img,txt):
    h,w=img.shape[:2]
    hits=0
    t=clock()
    for dx,dy,k in [(-.05,0,1),(.05,0,1),(0,-.05,1),(0,.05,1),(0,0,1.05)]:
        m=np.float32([[k,0,(1-k)*w/2+dx*h],[0,k,(1-k)*h/2+dy*h]])
        c=cv2.warpAffine(img,m,(w,h),borderValue=(255,255,255))
        hits+=core.norm_text(rec([c])[0][0][0])==txt
    return hits/5,clock()-t


def field(arg):
    i,g,img,truth,split=arg
    out=dict(i=i,g=g,r=[],pairs=[])
    texts=[]
    for k,r in enumerate(engines):
        start=clock()
        text,x=run.read(r,img)
        x.update(base=clock()-start,ok=text==truth,empty=not text)
        if k:
            x['ts']=scaling(r,img) if text else [0.]*49
        texts.append(text)
        out['r'].append(x)
    for j,k in [(0,1),(1,2),(1,3)]:
        a,b=texts[j],texts[k]
        out['pairs'].append([a!=b,core.ned(a,b),abs(len(a)-len(b))])
    if split!='valid':
        for k,rec in enumerate(engines):
            if k==0 and texts[0]==texts[1]:continue
            x=out['r'][k]
            val,_,t2,t4=probe(rec,img,texts[k])
            x.update(t4=val,dt2=t2,dt4=t4)
            x['geo'],x['dg']=jitter(rec,img,texts[k])
    return out


def ablation(arg):
    crops=arg
    out=[]
    for k in (1,3):
        r=engines[k]
        runs=[]
        for batch in (1,32):
            r.rec_batch_num=batch
            def call(cs):
                return [(core.norm_text(t),float(c)) for t,c in r(cs)[0]]
            bases=call(crops)
            nulls=call([core.make_null_canvas(x) for x in crops])
            values=core.ab_codh_batch(crops,call,n_steps=4,base_outputs=bases)
            txt=[x[0] for x in bases]
            runs.append((txt,core.null_anchor_scores(txt,nulls,values['h_opt'])[0]))
        r.rec_batch_num=1
        out.append([[a!=b,float(abs(c-d))] for a,b,c,d in zip(*runs[0][:1],runs[1][0],runs[0][1],runs[1][1])])
    return out


def main(root,work,mode):
    prepare(root)
    with ProcessPoolExecutor(3,mp_context=__import__("multiprocessing").get_context("spawn"),initializer=init,initargs=(root,)) as pool:
        for split in mode:
            path=work/(split+'.jsonl')
            done=sum(1 for x in path.open()) if path.exists() else 0
            if split=='batch':
                crops=[im for row,im in photos(root) if row['unit']%200<32]
                np.random.default_rng(1313).shuffle(crops)
                tasks=[crops[i:i+32] for i in range(0,len(crops),32)][done:]
            else:
                tasks=[(x['unit'],x['unit']//200,img,core.norm_text(x['truth']),split)
                       for x,img in photos(root,split) if x['unit']>=done]
            with path.open('a') as f:
                for row in pool.map(ablation if split=='batch' else field,tasks):
                    print(json.dumps(row,allow_nan=False),file=f,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
