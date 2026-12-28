"""Run a finite paired recognizer study outside the historical datasets."""
import argparse
import json
import os
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable] = '1'
import cv2
import numpy as np
import yaml
from rapidocr_onnxruntime import RapidOCR
from inputs import roster,check_models,sha

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'image_check'))
import replay
from replay import core


def setup(root):
    global engines,control
    cv2.setNumThreads(1)
    check_models(root)
    engines = [RapidOCR(rec_model_path=str(root/fn),rec_batch_num=1,
        intra_op_num_threads=1,inter_op_num_threads=1,
        **(dict(rec_keys_path=str(root/'keys.txt'),rec_img_shape=[3,48,320]) if i else {}))
        for i,fn in enumerate(('v5.onnx','med.onnx'))]
    control = replay.readers(root)
    assert [len(e.text_rec.postprocess_op.character) for e in engines]==[504,18710]


def prepare(root):
    check_models(root)
    keys = yaml.safe_load((root/'med.yml').read_bytes())['PostProcess']['character_dict']
    (root/'keys.txt').write_bytes(('\n'.join(keys)+'\n').encode())
    # Extract and validate before read-only worker setup.
    replay.readers(root)


def read(rec,crop):
    x = rec.resize_norm_img(crop,max(320/48,crop.shape[1]/crop.shape[0]))
    p = rec.session(x[None].astype('float32'))[0]
    text,c = rec.postprocess_op(p)[0]
    text = core.norm_text(text)
    e,m,g,l = replay.ctc(p[0])
    return text,dict(conf=float(c) if text else 0.,entropy=e,margin=m,gini=g,minimum=l)


def probe(rec,crop,text,score,trace=False):
    matches = []
    def batch(images):
        readings = [(core.norm_text(t),float(c) if core.norm_text(t) else 0.) for t,c in rec(images)[0]]
        matches.extend(t==text for t,_ in readings)
        return readings
    null = batch([core.make_null_canvas(crop)])
    raw = core.ab_codh_batch([crop],batch,n_steps=4,base_outputs=[(text,score['conf'])])
    def value(x):
        return float(core.null_anchor_scores([text],null,x)[0][0])
    score.update(t2=value(raw['step_means'][2]),t4=value(raw['h_opt']),
                 probes=1+int(raw['probes_per_field']))


    if trace:
        # Null then four bisections per axis. Each equality chooses the upper half.
        assert len(matches)==score['probes']==(13 if text else 1)
        score['null_stop'] = bool(not text or matches[0])
        lo = []
        for depth in (1,2,3):
            lower = [sum(matches[1+4*i+j]*2**(-j-1) for j in range(depth)) for i in range(3)] if text else [0.]
            lo.append(0. if score['null_stop'] else sum(lower)/3)
        score['lower'] = lo
        for d,x in enumerate(lo,1):
            assert x-1e-10<=score['t4']<=x+2**(-d)+1e-10


def evaluate(crop,truth,which='locked',probes='none'):
    if crop is None:
        return None
    readers = [e.text_rec for e in (control if which=='other' else engines)]
    (a,x),(b,y) = [read(r,crop) for r in readers]
    if probes=='all' or (probes=='queue' and a!=b):
        for r,t,z in zip(readers,[a,b],[x,y]):
            probe(r,crop,t,z,probes=="queue")
    def fold(t):
        return ''.join(t.upper().split())
    return dict(old=x,new=y,ok=[a==truth,b==truth],fold=[fold(a)==fold(truth),fold(b)==fold(truth)],
                disagree=a!=b,fold_disagree=fold(a)!=fold(b),empty=[not a,not b])


def rectify(im,position,padding):
    q = np.float32([[float(position[k]['x'])*im.shape[1],float(position[k]['y'])*im.shape[0]]
                    for k in ('p1','p2','p3','p4')])
    assert cv2.isContourConvex(q)
    edges = np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1)
    w,h = [int(round(max(edges[i],edges[i+2]))) for i in (0,1)]
    assert w>=2 and h>=2 and max(h,w)<10000
    p = round(h*padding)
    dst = np.float32([[p,p],[w-1+p,p],[w-1+p,h-1+p],[p,h-1+p]])
    return cv2.warpPerspective(im,cv2.getPerspectiveTransform(q,dst),(w+2*p,h+2*p),
             borderValue=(255,255,255)),(p,p,p+w,p+h),bool((q<0).any() or (q>im.shape[:2][::-1]).any())


def doc(arg):
    root,row,expected = arg
    i = row['unit']
    data = (root/'front'/f'{i:04}.jpg').read_bytes()
    if sha(data)!=expected:
        raise ValueError('Image mismatch')
    img = cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    crop,_,outside = rectify(img,row['position'],.14)
    truth = core.norm_text(row['truth'])
    result = dict(unit=i,template=row['template'],outside=outside,scene=sha(str(row['scene']).encode()),
                  primary=evaluate(crop,truth,probes='queue'))
    if row['control']:
        patch,win,_ = rectify(img,row['position'],1.)
        coords = replay.detect(control[0],patch,win)
        det = None
        if coords:
            a,b,c,d = coords
            det = patch[b:d,a:c].copy()
        result.update(narrow=evaluate(rectify(img,row['position'],.08)[0],truth),
                      detector=evaluate(det,truth),other=evaluate(crop,truth,'other'))
    return result


def midv(case):
    j,split,mode,arm,gt,crop = case
    outcome = evaluate(crop,gt,probes='all')
    return dict(unit=j,split=split,mode=mode,arm=arm,**(outcome or {}))


def main(root,mode,workers,cache):
    cv2.setNumThreads(1)
    prepare(root)
    if mode=='midv':
        replay.fetch(cache,False)
        items = list(replay.cases(cache,replay.readers(root)[0]))
    else:
        rows = roster(root/'test.json')
        pins = json.loads((HERE/'images.json').read_bytes())
        assert len(pins)==len(rows)==1800
        items = [(root,row,pin) for row,pin in zip(rows,pins)]
    tmp = root/(mode+'.partial')
    results = []
    with ProcessPoolExecutor(workers,mp_context=mp.get_context("spawn"),initializer=setup,initargs=(root,)) as pool, tmp.open('w') as out:
        for x in pool.map(midv if mode=='midv' else doc,items):
            results.append(x)
            print(json.dumps(x,allow_nan=False),file=out,flush=True)
            if len(results)%50==0:
                print(mode,len(results),'of',len(items),flush=True)
    assert len(results)==len(items)
    (root/(mode+'_scores.json')).write_text(json.dumps(results,allow_nan=False,sort_keys=True)+'\n')
    tmp.unlink()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=['doc','midv'])
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--midv',type=Path)
    a = p.parse_args()
    main(a.root,a.mode,a.workers,a.midv)
