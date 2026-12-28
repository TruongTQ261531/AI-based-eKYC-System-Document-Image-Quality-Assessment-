"""Optional CPU image experiment. Keep all downloaded material outside the artifact."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.request
import zipfile

import cv2
import numpy as np
import rapidocr_onnxruntime as rapid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'src'))
import codh_core as core

PINS = json.loads((HERE/'pins.json').read_bytes())
REFS = {'photo':'087b9d4dc2ee7b372b80c37d0b55da87f53f2b7f',
        'scan_upright':'10453cb3e4191172c9c4d62f423e525a46deef80'}
WINDOWS = {'aze':(625,76,770,108),'lva':(662,118,832,149),'srb':(628,89,760,120)}
WEIGHTS = {'3':'897a3ededb38fee0dae2c1ccee38241f37df202c9509e3abca02e9217c5ee615',
           '4':'48fc40f24f6d2a207a2b1091d3437eb3cc3eb6b676dc3ef9c37384005483683b'}
DET = 'd2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fetch(root, download):
    for key, sha in PINS.items():
        if key == 'labels':
            continue
        p = root/key
        if download and not p.exists():
            mode, suffix = key.split('/',1)
            prefix = 'photo/' if mode == 'photo' else ''
            url = f'https://raw.githubusercontent.com/chloe-dynamsoft/midv-2020-{mode}-clone/{REFS[mode]}/{prefix}{suffix}'
            with urllib.request.urlopen(url,timeout=60) as r:
                b = r.read()
            if digest(b) != sha:
                raise ValueError(key)
            p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes(b)
        if digest(p.read_bytes()) != sha:
            raise ValueError(key)


def warp(root, mode, kind, i):
    t = kind+'_passport'
    ann = json.loads((root/mode/'annotations'/(t+'.json')).read_bytes())
    name = f'{i:02d}.jpg'
    a, = [v for v in ann['_via_img_metadata'].values() if v['filename']==name]
    q, = [r['shape_attributes'] for r in a['regions'] if r['region_attributes'].get('field_name')=='doc_quad']
    quad = np.float32([q['all_points_x'],q['all_points_y']]).T.copy()
    assert quad.shape==(4,2) and cv2.isContourConvex(quad)
    m = cv2.getPerspectiveTransform(quad,np.float32([[0,0],[999,0],[999,689],[0,689]]))
    img = cv2.imdecode(np.frombuffer((root/mode/'images'/t/name).read_bytes(),np.uint8),1)
    return cv2.warpPerspective(img,m,(1000,690))


def readers(root):
    folder = Path(rapid.__file__).parent/'models'
    det = folder/'ch_PP-OCRv4_det_infer.onnx'
    assert digest(det.read_bytes())==DET
    engines = []
    for v,sha in WEIGHTS.items():
        name = f'ch_PP-OCRv{v}_rec_infer.onnx'
        src = folder/name
        if v=='3':
            with zipfile.ZipFile(root/'rapidocr_onnxruntime-1.2.1-py3-none-any.whl') as z:
                b = z.read('rapidocr_onnxruntime/models/'+name)
            assert digest(b)==sha
            src = root/name
            if not src.exists() or digest(src.read_bytes())!=sha:
                src.write_bytes(b)
        assert digest(src.read_bytes())==sha
        engines.append(rapid.RapidOCR(rec_model_path=str(src),det_model_path=str(det),
                         rec_batch_num=1,intra_op_num_threads=1,inter_op_num_threads=1))
    vocab = [e.text_rec.postprocess_op.character for e in engines]
    assert vocab[0]==vocab[1] and len(vocab[0])==6625
    return engines


def ctc(p):
    assert p.ndim==2 and np.isfinite(p).all() and p.min()>=0 and np.allclose(p.sum(1,dtype=np.float64),1,atol=1e-4,rtol=0)
    ids = p.argmax(1)
    a = p[(ids!=0) & (ids!=np.r_[-1,ids[:-1]])].astype(float)
    if not len(a):
        return 1.,0.,1.,0.
    top = np.partition(a,-2,axis=1)[:,-2:]
    return (float(-(a*np.log(np.maximum(a,1e-40))).sum(1).mean()/np.log(p.shape[1])),
            float((top[:,1]-top[:,0]).mean()),float(1-(a*a).sum(1).mean()),float(top[:,1].min()))


def predict(rec,crop):
    def batch(xs):
        return [(core.norm_text(t),float(c) if core.norm_text(t) else 0.) for t,c in rec(xs)[0]]
    start = time.perf_counter_ns()
    base = batch([crop])
    mid = time.perf_counter_ns()
    null = batch([core.make_null_canvas(crop)])
    raw = core.ab_codh_batch([crop],batch,n_steps=4,base_outputs=base)
    end = time.perf_counter_ns()
    x = rec.resize_norm_img(crop,max(320/48,crop.shape[1]/crop.shape[0]))
    p = rec.session(x[None].astype('float32'))[0]
    t,c = rec.postprocess_op(p)[0]
    assert core.norm_text(t)==base[0][0] and (not base[0][0] or abs(c-base[0][1])<1e-6)
    e,m,g,least = ctc(p[0])
    def anchored(x):
        return float(core.null_anchor_scores(raw['base_txts'],null,x)[0][0])
    return base[0][0],dict(conf=base[0][1],entropy=e,margin=m,gini=g,minimum=least,
               t2=anchored(raw['step_means'][2]),t4=anchored(raw['h_opt'])),[mid-start,end-mid]


def detect(engine,view,win):
    a,b,c,d = win
    best = .25
    box = None
    for q in engine.text_det(view)[0]:
        x,y = np.floor(q.min(0)).astype(int)
        r,s = np.ceil(q.max(0)).astype(int)
        overlap = max(0,min(c,r)-max(a,x))*max(0,min(d,s)-max(b,y))
        iou = overlap/((c-a)*(d-b)+(r-x)*(s-y)-overlap)
        if iou >= best:
            best = iou
            dx,dy = round(.08*(r-x)),round(.08*(s-y))
            box = (max(0,x-dx),max(0,y-dy),min(view.shape[1],r+dx),min(view.shape[0],s+dy))
    return box


def cases(root,engine):
    fields = (root/'labels').read_text().split()
    assert digest((''.join(' '.join(fields[i:i+3])+'\n' for i in range(0,len(fields),3))).encode())==PINS['labels']
    assert len(set(fields))==len(fields)==48
    for j,gt in enumerate(fields):
        i, col = divmod(j,3)
        kind = list(WINDOWS)[col]
        win = WINDOWS[kind]
        for mode in REFS:
            view = warp(root,mode,kind,i+1)
            for arm,coords in [('window',win),('detector',detect(engine,view,win))]:
                crop = None
                if coords:
                    a,b,c,d = coords
                    crop = view[b:d,a:c].copy()
                yield j, 'dev' if i<4 else 'test',mode,arm,gt,crop


def synthetic():
    rng = np.random.default_rng(119)
    for i in range(360):
        gt = ''.join(rng.choice(list('ABCDEFGHJKLMNPQRSTUVWXYZ0123456789'),9))
        font = int(rng.choice([0,2,3,4]))
        thick = int(rng.integers(1,4))
        w,h = cv2.getTextSize(gt,font,1,thick)[0]
        a = np.full((h+18,w+18,3),242,np.uint8)
        cv2.putText(a,gt,(9,h+7),font,1,(16,)*3,thick,cv2.LINE_AA)
        height = int(rng.integers(13,39))
        crop = cv2.resize(a,(round(height*a.shape[1]/a.shape[0]),height),interpolation=cv2.INTER_AREA)
        yield i,'dev' if i<72 else 'test','render','window',gt,crop


def experiment(root,render):
    engines = readers(root)
    rows,times = [],[]
    for j,split,mode,arm,gt,crop in synthetic() if render else cases(root,engines[0]):
        row = dict(unit=j,split=split,mode=mode,arm=arm)
        if crop is not None:
            (a,x,ta),(b,y,tb) = [predict(e.text_rec,crop) for e in engines]
            clean = lambda s: ''.join(s.upper().split())
            row.update(old=x,new=y,disagree=a!=b,ok=[a==gt,b==gt],fold=[clean(a)==gt,clean(b)==gt],
                       fold_disagree=clean(a)!=clean(b))
            times.append(dict(row=len(rows),old_ns=ta,new_ns=tb))
        rows.append(row)
    tag = 'render' if render else 'paired'
    for name,data in [(tag,rows),(tag+'_times',times)]:
        (root/(name+'.json')).write_text(json.dumps(data,sort_keys=True)+'\n')
    print(tag,len(rows),len(times))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('mode',choices=['sheet','paired','render'])
    p.add_argument('--download',action='store_true')
    args = p.parse_args()
    cv2.setNumThreads(1)
    if args.mode!='render':
        fetch(args.cache,args.download)
    if args.mode=='sheet':
        sheet = np.vstack([np.hstack([warp(args.cache,'scan_upright',kind,i)[b-7:b+38,a:a+185]
                           for kind,(a,b,c,d) in WINDOWS.items()]) for i in range(1,17)])
        assert cv2.imwrite(str(args.cache/'private.png'),sheet)
    else:
        experiment(args.cache,args.mode=='render')
