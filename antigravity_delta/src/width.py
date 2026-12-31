"""No OCR strings leave the inference process. Width means the minimum padded width."""
from paths import *
from common import run,cv2,core,photos,setup,prepare,np
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
def recognize(rec,im,width=320,probe=True):
    rec.rec_image_shape=[3,48,width]
    (raw,c),=rec([im])[0]
    text=core.norm_text(raw)
    score=dict(conf=float(c) if text else 0.)
    if probe:run.probe(rec,im,text,score)
    return raw,text,score['conf'],score.get('t4')
def contrast(a,b,t):
    return [int(a[0]!=b[0]),int(a[1]!=b[1]),int(a[1]==t) if t else None,int(b[1]==t) if t else None,*a[2:],*b[2:]]
def mid(cache):
    r=run.replay
    r.fetch(cache,False)
    labels=(cache/'labels').read_text().split()
    assert len(labels)==48
    for i,label in enumerate(labels):
        key=list(r.WINDOWS)[i%3]
        a,b,c,d=r.WINDOWS[key]
        for mode in r.REFS:
            yield dict(truth=label),r.warp(cache,mode,key,i//3+1)[b:d,a:c].copy()
def worker(root,extra):
    global engines
    engines=setup(root)
    assert engines[2].postprocess_op.character==engines[3].postprocess_op.character
    if extra:
        assert sha(extra)=='eef444829dbbe18d7fea59a3f6eb75647518d2b3a9568d27c92e42940204894b'
        e=run.RapidOCR(rec_model_path=str(extra),rec_keys_path=str(root/'keys.txt'),intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1).text_rec
        assert e.postprocess_op.character==engines[3].postprocess_op.character
        engines.append(e)
def unit(arg):
    row,im=arg
    t=core.norm_text(row['truth'])
    a=[recognize(e,im) for e in engines]
    onnx=contrast(a[3],a[4],t) if len(a)==5 else []
    a=a[:4]
    b=[recognize(e,im,480) for e in engines[:4]] if im.shape[1]/im.shape[0]<10 else a
    return [int(row['truth'].isascii()),int(im.shape[1]/im.shape[0]<10),[contrast(x,y,t) for x,y in zip(a,b)],
        [[int(v[i][1]!=v[j][1]) for i,j in ((0,1),(1,2),(1,3),(2,3))] for v in [a,b]],onnx]
def execute(root,cache,dest,n,extra=None):
    prepare(root);cv2.setNumThreads(1)
    old=[json.loads(x) for x in dest.read_text().splitlines()] if dest.exists() else []
    with ProcessPoolExecutor(int(n),mp_context=__import__("multiprocessing").get_context("spawn"),initializer=worker,initargs=(root,extra)) as pool,dest.open('a') as out:
        images=chain(mid(cache),photos(root))
        for i,r in enumerate(pool.map(unit,(item for k,item in enumerate(images) if k>=len(old))),len(old)):
            print(json.dumps(r,allow_nan=False,separators=(',',':')),file=out,flush=True)
            if i%50==0:print(i,flush=True)
if __name__=='__main__':execute(*map(Path,sys.argv[1:4]),*sys.argv[4:])
