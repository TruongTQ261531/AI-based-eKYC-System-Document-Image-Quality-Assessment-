"""Controlled geometry diagnostic. Keep individual digests in memory only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PINS = HERE.parents[2]/'reviewer_artifact_v12/image_check/pins.json'


def evaluate(root):
    import cv2
    import numpy as np

    pins = json.loads(PINS.read_bytes())
    keys = sorted(k for k in pins if k.startswith('photo/images/') and k.endswith('.jpg'))
    assert len(keys)==51
    keys = keys[:48]  # First 48 pinned JPEGs in lexical order, including index 00.
    values = []
    for key in keys:
        path = root/key
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pins[key]:
            raise ValueError('Unexpected control input')
        image = cv2.imread(str(path),cv2.IMREAD_COLOR)
        h,w = image.shape[:2]
        # Fixed artificial transform from the initial debugging check.
        inverse = np.array([[.81*w/512,.09*w/512,3.25],[.03*h/384,.91*h/384,7.75],
                            [.000065,.00006,1]],dtype=np.float64)
        raw = cv2.warpPerspective(image,inverse,(512,384),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        # Emulate the pinned G13 producer with the same synthetic transform.
        forward = np.linalg.inv(inverse)
        target = cv2.warpPerspective(image,forward,(512,384),borderMode=cv2.BORDER_CONSTANT,
                                     borderValue=(255,255,255))
        saved = np.linalg.inv(forward)
        legacy = cv2.warpPerspective(image,saved,(512,384),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        def digest(x):
            return hashlib.sha256(np.ascontiguousarray(x)).hexdigest()
        values.append([digest(x) for x in (image,raw,target,legacy)])
    return dict(opencv=cv2.__version__,numpy=np.__version__,values=values)


def compare(cache,old,new):
    def run(exe):
        return json.loads(subprocess.check_output([exe,'-B',__file__,'--worker',cache]))
    x,y = run(old),run(new)
    assert (x['opencv'],y['opencv'])==('4.11.0','5.0.0')
    assert x['numpy']==y['numpy']=='2.4.6'
    pairs = list(zip(x.pop('values'),y.pop('values'),strict=True))
    assert len(pairs)==48
    return dict(scope='Controlled transform on first 48 pinned photos in lexical order. No historical G13 observations.',
                earlier=x,locked=y,images=len(pairs),
                identical_decodes=sum(a[0]==b[0] for a,b in pairs),
                identical_inverse_warps=sum(a[1]==b[1] for a,b in pairs),
                matches_to_synthetic_locked_forward={
                    'earlier_inverse':sum(a[3]==b[2] for a,b in pairs),
                    'locked_inverse':sum(b[3]==b[2] for _,b in pairs)},
                historical_pixel_links_verified=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    if sys.argv[1]=='--worker':
        print(json.dumps(evaluate(Path(sys.argv[2]))))
    else:
        print(json.dumps(compare(*sys.argv[1:]),indent=2))
