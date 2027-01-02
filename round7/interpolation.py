"""Reconstruct both archived builds, compare with explicit bilinear sampling.
No recognizer runs. Cached matrices are rebuilt from the frozen annotations.
"""
import sys, json, hashlib
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'reviewer_artifact_v12'))
from inputs import roster


def reference(im,x,y):
    """All coordinates have an in-bounds 2x2 neighborhood."""
    i=x.astype(int)
    j=y.astype(int)
    u=(x-i)[:,None]
    v=(y-j)[:,None]
    a=im[j,i]*(1-u)+im[j,i+1]*u
    b=im[j+1,i]*(1-u)+im[j+1,i+1]*u
    return np.floor(a*(1-v)+b*v+.5).astype('uint8')


def check(im,p,old,new):
    q=np.float32([[float(p[k]['x'])*im.shape[1],float(p[k]['y'])*im.shape[0]] for k in ('p1','p2','p3','p4')])
    e=np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1)
    w,h=[int(round(max(e[i],e[i+2]))) for i in (0,1)]
    pad=round(.14*h)
    dst=np.float32([[pad,pad],[w-1+pad,pad],[w-1+pad,h-1+pad],[pad,h-1+pad]])
    m=np.linalg.inv(cv2.getPerspectiveTransform(q,dst))
    w,h=w+2*pad,h+2*pad
    original=cv2.warpPerspective(im,m,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
    assert np.array_equal(original,old) and old.shape==new.shape
    # Sample the same raster phase in each crop, before examining any differences.
    yy,xx=np.divmod(np.arange(0,h*w,37),w)
    a,b,c=m @ np.array([xx,yy,np.ones_like(xx)])
    x,y=a/c,b/c
    ok=(x>=0)&(y>=0)&(x<im.shape[1]-2)&(y<im.shape[0]-2)
    x,y,xx,yy=x[ok],y[ok],xx[ok],yy[ok]
    grid=reference(im,np.rint(32*x)/32,np.rint(32*y)/32)
    exact=reference(im,x,y)
    before,after=old[yy,xx],new[yy,xx]
    split=before!=after
    return [int(k) for k in (grid.size,split.sum(),(grid==before).sum(),(grid==after).sum(),
                             (exact==before).sum(),(exact==after).sum(),
                             ((grid==before)&(exact==after)&split).sum())]


def stream(root,cache):
    pins=json.loads((ROOT/'reviewer_artifact_v12/images.json').read_bytes())
    frozen=(ROOT/'antigravity_delta/data/warp.jsonl').read_text().splitlines()[48:]
    for i,(r,digest,row) in enumerate(zip(roster(root/'test.json'),pins,frozen,strict=True)):
        file=(root/'front'/f'{i:04d}.jpg').read_bytes()
        assert i==r['unit'] and hashlib.sha256(file).hexdigest()==digest
        im=cv2.imdecode(np.frombuffer(file,np.uint8),129)
        old,new=[np.load(cache/v/f'{i+48}.npy',allow_pickle=False) for v in ('4.11.0','5.0.0')]
        diff=cv2.absdiff(old,new)
        assert [int(diff.max()),int(diff.sum()),int(diff.size),int(diff.any())]==json.loads(row)[:4]
        yield check(im,r["position"],old,new)


if __name__=='__main__':
    assert __debug__ and cv2.__version__=='4.11.0' and np.__version__=='2.4.6'
    cv2.setNumThreads(1)
    root,cache,out=map(Path,sys.argv[1:])
    with out.open('x') as f:
        for count,record in enumerate(stream(root,cache),1):
            print(json.dumps(record),file=f,flush=True)
            if count%300==0:print(count,flush=True)
    assert count==1800
