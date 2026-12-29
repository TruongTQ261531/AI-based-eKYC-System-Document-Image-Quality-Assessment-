"""Intervene on padding while keeping singleton inference, plus a second corpus."""
from common import *
import measure


def compare(reader,crops):
    original=reader.resize_norm_img
    def run_mode(batch,match):
        reader.rec_batch_num=batch
        def call(images):
            assert len(images)<=32
            width=max([320/48]+[x.shape[1]/x.shape[0] for x in images])
            if match:reader.resize_norm_img=lambda img,_:original(img,width)
            try:
                return [(core.norm_text(t),float(c)) for t,c in reader(images)[0]]
            finally:
                reader.resize_norm_img=original
        bases=call(crops)
        nulls=call([core.make_null_canvas(x) for x in crops])
        h=core.ab_codh_batch(crops,call,n_steps=4,base_outputs=bases)['h_opt']
        texts=[x[0] for x in bases]
        return texts,core.null_anchor_scores(texts,nulls,h)[0]
    x=run_mode(1,False)
    y=run_mode(32,False)
    z=run_mode(1,True)
    return [[[a!=b,float(abs(c-d))] for a,b,c,d in zip(u[0],v[0],u[1],v[1],strict=True)] for u,v in [(x,y),(x,z),(z,y)]]


def midv(cache):
    r=run.replay
    r.fetch(cache,False)
    for i in range(1,17):
        for key,(a,b,c,d) in r.WINDOWS.items():
            for mode in r.REFS:
                yield r.warp(cache,mode,key,i)[b:d,a:c].copy()


if __name__=='__main__':
    root,cache,output=map(Path,sys.argv[1:])
    prepare(root)
    measure.init(root)
    for name,crops in [('midv',list(midv(cache))),('doc',[im for r,im in photos(root) if r['unit']%200<32])]:
        np.random.default_rng(1313).shuffle(crops)
        p=output/(name+'pad.jsonl')
        done=len(p.read_text().splitlines()) if p.is_file() else 0
        with p.open('a') as f:
            for i in range(done*32,len(crops),32):
                result=[compare(measure.engines[k],crops[i:i+32]) for k in (1,3)]
                print(json.dumps(result,allow_nan=False),file=f,flush=True)
