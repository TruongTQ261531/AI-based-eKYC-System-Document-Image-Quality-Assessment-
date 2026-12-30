"""Fresh recognition on fixed test rectangles. Export numeric traces, never strings."""
from common import run,core,photos,cv2,Path,sys,HERE,BASE,json,np
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from time import perf_counter
from probe_scores import check_digit,canon


def setup(root):
    global readers
    run.setup(root)
    readers=[e.text_rec for e in run.engines]


def warps(img):
    # Elastic displacement field on a coarse lattice, with anchored borders.
    h,w=img.shape[:2]
    y,x=np.mgrid[:h,:w].astype('float32')
    rng=np.random.default_rng(1401)
    for _ in range(5):
        d=np.zeros((4,9,2),dtype='float32')
        d[1:-1,1:-1]=rng.uniform(-.07,.07,(2,7,2))*h
        dx,dy=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC).transpose(2,0,1)
        yield cv2.remap(img,x+dx,y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def measure(rec,img,base):
    def read(x):
        t,c=rec([x])[0][0]
        t=core.norm_text(t)
        return t,float(c) if t else 0.
    def views(images):
        pairs=[read(x) for x in images]
        return [[float(core.ned(base,t)),c] for t,c in pairs]
    null=int(read(core.make_null_canvas(img))[0]==base)
    return dict(null=null,tta=views(core.make_fixed_tta_views(img)),warp=views(warps(img)),
                axis=[[float(core.ned(base,read(core.OP_FNS[k](img,t))[0]))
                       for t in [*[j/16 for j in range(1,17)],1/3,2/3]] for k in core.AXES])


def execute(item):
    idx,img,truth,expected,check=item
    t=perf_counter()
    a,b=[run.read(rec,img) for rec in readers]
    assert (a[0]!=b[0])==expected[0]
    out=[]
    for rec,(s,x),old in zip(readers,(a,b),expected[1:]):
        assert s and (s==truth)==old['ok'] and abs(x['conf']-old['conf'])<1e-6
        r=measure(rec,img,s)
        r.update(ok=int(s==truth),conf=x['conf'],fold=int(canon(s)==canon(truth)),
                 checksum=None if check is None else int(check_digit(canon(s))==check))
        out.append(r)
    return dict(i=idx,readers=out,elapsed=perf_counter()-t)


def tasks(root,midv):
    replay=run.replay
    replay.fetch(midv,False)
    gt=(midv/'labels').read_text().split()
    assert replay.digest(''.join(' '.join(gt[i:i+3])+'\n' for i in range(0,48,3)).encode())==replay.PINS['labels']
    frozen=json.loads((BASE/'results/midv_scores.json').read_bytes())
    for j in range(12,48):
        for k,mode in enumerate(('photo','scan_upright')):
            kind=list(replay.WINDOWS)[j%3]
            a,b,c,d=replay.WINDOWS[kind]
            im=replay.warp(midv,mode,kind,j//3+1)[b:d,a:c].copy()
            obs=frozen[4*j+2*k]
            assert (obs['unit'],obs['mode'],obs['arm'],obs['split'])==(j,mode,'window','test')
            yield (j-12)*2+k,im,gt[j],[obs['disagree'],*[dict(ok=y,conf=obs[key]['conf'])
                for key,y in zip(('old','new'),obs['ok'])]],None
    raw=json.loads((root/'test.json').read_bytes())['documents']
    annotations={r['filename']:r['annotations'][0] for r in raw}
    frozen=json.loads((HERE/'test.json').read_bytes())
    for i,(row,crop) in enumerate(photos(root)):
        a=frozen[i]
        assert row['unit']==a['i']==i
        truth=core.norm_text(row['truth'])
        mrz=annotations[row['file']]['fields']['front'].get('mrz')
        check=None
        if mrz:
            line=mrz['value'][1]
            if (isinstance(line,str) and len(line) in (36,44) and line[9] in '0123456789'
                    and line[:9]==canon(truth).ljust(9,'<') and check_digit(line[:9])==int(line[9])):
                check=int(line[9])
        yield i+72,crop,truth,[a['pairs'][2][0],a['r'][1],a['r'][3]],check


def main(root,midv,output):
    run.prepare(root)
    cv2.setNumThreads(1)
    done=0
    if output.exists():
        for line in output.read_text().splitlines():
            assert json.loads(line)['i']==done
            done+=1
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn'),initializer=setup,initargs=(root,)) as pool, output.open('a') as log:
        for item in pool.map(execute,(item for item in tasks(root,midv) if item[0]>=done)):
            assert item['i']==done
            print(json.dumps(item,allow_nan=False,separators=(',',':')),file=log,flush=True)
            done+=1
            if done%50==0:print(done,flush=True)
    assert done==1872


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main(*map(Path,sys.argv[1:]))
