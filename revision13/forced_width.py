"""Post-hoc positive manipulation of padded width. No pixels in the source crop change."""
from padding import *
from concurrent.futures import ProcessPoolExecutor


def compare_width(rec,crops):
    original=rec.rec_image_shape
    def arm(batch,width):
        rec.rec_batch_num=batch
        rec.rec_image_shape=[3,48,width]
        def call(images):
            assert all(im.shape[1]/im.shape[0]<=320/48 for im in images)
            return [(core.norm_text(t),float(c)) for t,c in rec(images)[0]]
        bases=call(crops)
        nulls=call([core.make_null_canvas(x) for x in crops])
        h=core.ab_codh_batch(crops,call,n_steps=4,base_outputs=bases)['h_opt']
        texts=[x[0] for x in bases]
        return texts,core.null_anchor_scores(texts,nulls,h)[0]
    try:
        a,b,c=arm(1,320),arm(32,480),arm(1,480)
    finally:
        rec.rec_image_shape=original
        rec.rec_batch_num=1
    return [[[a!=b,float(abs(c-d))] for a,b,c,d in zip(x[0],y[0],x[1],y[1],strict=True)] for x,y in [(a,b),(a,c),(c,b)]]


def job(crops):
    return [compare_width(measure.engines[k],crops) for k in (1,3)]


if __name__=='__main__':
    root,cache=map(Path,sys.argv[1:])
    prepare(root)
    panels=[list(midv(cache)),[im for r,im in photos(root) if r['unit']%200<32]]
    for crops in panels:
        np.random.default_rng(1313).shuffle(crops)
    with ProcessPoolExecutor(2,mp_context=__import__('multiprocessing').get_context('spawn'),initializer=measure.init,initargs=(root,)) as pool:
        for name,val in zip(('midv','doc'),pool.map(job,[p[:32] for p in panels])):
            print(json.dumps([name,val],allow_nan=False),flush=True)
