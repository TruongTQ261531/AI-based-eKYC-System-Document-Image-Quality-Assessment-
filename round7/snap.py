"""Within OpenCV 5 control: change only the subpixel grid sent to remap."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
import cv2
from interpolation import ROOT,roster


def compare(im,p,old,new):
    q=np.float32([[float(p[k]['x'])*im.shape[1],float(p[k]['y'])*im.shape[0]] for k in ('p1','p2','p3','p4')])
    e=np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1)
    w,h=[int(round(max(e[i],e[i+2]))) for i in (0,1)]
    pad=round(.14*h)
    dst=np.float32([[pad,pad],[w-1+pad,pad],[w-1+pad,h-1+pad],[pad,h-1+pad]])
    m=np.linalg.inv(cv2.getPerspectiveTransform(q,dst))
    w,h=w+2*pad,h+2*pad
    native=cv2.warpPerspective(im,m,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
    assert np.array_equal(new,native)
    j,i=np.ogrid[:h,:w]
    def project(t):
        return m[t,0]*i+m[t,1]*j+m[t,2]
    scale=project(2)
    xy=[(project(t)/scale).astype(np.float32) for t in (0,1)]
    def remap(coords):
        return cv2.remap(im,*coords,cv2.INTER_LINEAR,borderValue=(255,255,255))
    a=remap(xy)
    b=remap([np.rint(c*32)/32 for c in xy])
    return [int(np.count_nonzero(u!=v)) for u,v in [(old,new),(a,old),(b,old),(a,new),(b,new)]]+[int(old.size)]


if __name__=='__main__':
    assert __debug__ and cv2.__version__=='5.0.0' and np.__version__=='2.4.6'
    cv2.setNumThreads(1)
    root,cache,out=map(Path,sys.argv[1:])
    pins=json.loads((ROOT/'reviewer_artifact_v12/images.json').read_bytes())
    with out.open('x') as f:
        for i,(row,pin) in enumerate(zip(roster(root/'test.json'),pins,strict=True)):
            raw=(root/'front'/f'{i:04d}.jpg').read_bytes()
            assert hashlib.sha256(raw).hexdigest()==pin and i==row['unit']
            im=cv2.imdecode(np.frombuffer(raw,np.uint8),129)
            old,new=[np.load(cache/v/f'{i+48}.npy',allow_pickle=False) for v in ('4.11.0','5.0.0')]
            print(json.dumps(compare(im,row['position'],old,new)),file=f,flush=True)
    assert i==1799
