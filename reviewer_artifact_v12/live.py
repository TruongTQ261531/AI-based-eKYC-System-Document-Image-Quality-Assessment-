"""Online product queue. No labels, precomputed confidence or final T4 inputs."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from analyze import exact,weights
import run
from run import core,sha,roster,rectify


def progressive(crop,reader,base):
    def read(img):
        return core.norm_text(reader([img])[0][0][0])
    if read(core.make_null_canvas(crop))==base or not base:
        yield 0.,0.,1
        return
    yield 0.,1.,1
    lo,hi,ned = np.zeros(3),np.ones(3),np.ones(3)
    for depth in range(1,5):
        for j,key in enumerate(core.AXES):
            mid = (lo[j]+hi[j])/2.
            txt = read(core.OP_FNS[key](crop,float(mid)))
            if txt==base:
                lo[j] = mid
            else:
                hi[j] = mid
                ned[j] = core.ned(base,txt)
        if depth==4:
            value = float(np.mean(lo+(hi-lo)*(1-ned)))
            yield value,value,3
        else:
            yield float(lo.mean()),float(hi.mean()),3


def online(crops,engines,k):
    streams = []
    for crop in crops:
        pair = [r.text_rec for r in engines]
        text = [core.norm_text(rec([crop])[0][0][0]) for rec in pair]
        if text[0]==text[1]:
            raise ValueError('Expected a disagreement queue')
        streams.append([progressive(crop,reader,t) for reader,t in zip(pair,text)])
    return exact(streams,k)


def validate(root,full=False):
    # A small smoke test uses the first disagreement of each layout.
    # The all-queue check retains the same within-layout roster order.
    scores = json.loads((root/'doc_scores.json').read_bytes())
    rows = roster(root/'test.json')
    pins = json.loads((run.HERE/'images.json').read_bytes())
    pick = {}
    for r in scores:
        if r['primary']['disagree']:
            pick.setdefault(r['unit'] if full else r['template'],r['unit'])
    run.prepare(root)
    run.setup(root)
    crops = []
    for i in pick.values():
        b = (root/'front'/f'{i:04}.jpg').read_bytes()
        assert sha(b)==pins[i]
        im = cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
        crops.append(rectify(im,rows[i]['position'],.14)[0])
    k = max(1,round(len(crops)/5))
    result,calls = online(crops,run.engines,k)
    ref = [scores[i]['primary'] for i in pick.values()]
    expected = weights([r['old']['t4']*(1-r['new']['t4']) for r in ref],k)
    assert np.array_equal(result,expected)
    receipt = dict(software_test_only=True,units=list(pick.values()),reviews=k,
        progressive_extra_calls=calls,full_extra_calls=[sum(r[side]['probes'] for r in ref)
        for side in ('old','new')],same_weights=True)
    (root/('live_all.json' if full else 'live_check.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    print(receipt)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--all',action='store_true',help='Check all disagreements against the engines')
    args = parser.parse_args()
    validate(args.root,args.all)
