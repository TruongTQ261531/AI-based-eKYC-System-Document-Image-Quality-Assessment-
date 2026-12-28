"""Second pass over the full primary roster via the native RapidOCR wrapper."""
import json
from pathlib import Path
import sys
import run
import numpy as np
import cv2


class Inspect:
    def __init__(self,session):
        self.session = session
        self.maximum = None

    def __call__(self,batch):
        out = self.session(batch)
        p = out[0]
        assert p.ndim==3 and np.isfinite(p).all() and p.min()>=0
        self.maximum = float(abs(p.sum(2,dtype=np.float64)-1).max())
        assert self.maximum<=1e-4
        return out


def direct(task):
    root,r,pin = task
    b = (root/'front'/('{:04}.jpg'.format(r['unit']))).read_bytes()
    assert run.sha(b)==pin
    im = cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    crop = run.rectify(im,r['position'],.14)[0]
    results = []
    for engine in run.engines:
        rec = engine.text_rec
        if not isinstance(rec.session,Inspect):
            rec.session = Inspect(rec.session)
        (t,c), = rec([crop])[0]
        text = run.core.norm_text(t)
        results.append((text,float(c) if text else 0.,rec.session.maximum))
    truth = run.core.norm_text(r['truth'])
    return dict(ok=[v[0]==truth for v in results],disagree=results[0][0]!=results[1][0],
                conf=[v[1] for v in results],residual=[v[2] for v in results])


def main(root,workers):
    run.prepare(root)
    rows = run.roster(root/'test.json')
    pins = json.loads((run.HERE/'images.json').read_bytes())
    with run.ProcessPoolExecutor(workers,mp_context=run.mp.get_context('spawn'),
                                 initializer=run.setup,initargs=(root,)) as pool:
        trace = []
        for item in pool.map(direct,[(root,r,pin) for r,pin in zip(rows,pins,strict=True)]):
            trace.append(item)
            if len(trace)%200==0:
                print('Native wrapper',len(trace),flush=True)
    (root/'native.json').write_text(json.dumps(trace,allow_nan=False)+'\n')


def compare(root):
    trace = json.loads((root/'native.json').read_bytes())
    scores = json.loads((root/'doc_scores.json').read_bytes())
    assert len(trace)==len(scores)==1800
    for a,b in zip(trace,scores):
        x = b['primary']
        assert (x['ok'],x['disagree'])==(a['ok'],a['disagree'])
        assert [x[s]['conf'] for s in ('old','new')]==a['conf']
    errors = np.array([x['residual'] for x in trace])
    receipt = dict(scores_compared=3600,identical_flags_and_confidence=True,
                   max_absolute_probability_sum_residual=errors.max(axis=0).tolist(),
                   items_above_2e_minus_5_per_reader=(errors>2e-5).sum(axis=0).tolist())
    (root/'wrapper.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(receipt)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    root = Path(sys.argv[1])
    if '--compare-only' not in sys.argv:
        main(root,2)
    compare(root)
