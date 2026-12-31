"""Authorized local checkout only. No downloads. Save aggregate numeric evidence only."""
import hashlib,json,math,os,sys,tarfile,tempfile,traceback
from pathlib import Path
from collections import Counter,defaultdict
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import cv2,numpy as np,yaml
from scipy.stats import spearmanr
from rapidocr_onnxruntime import RapidOCR
import codh_core as core
HERE=Path(__file__).resolve().parent
LM=HERE/'confirmatory_lock.json'
PIN='e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e'
MODEL={'v6_rec.onnx':'9c09abf0957f7968c7586464b7397b84ad2387a0497a351af40e9acc71b673ba',
'v6_rec.yml':'991b700facf5b50a7de193468207d5f4255b538dde0d312ae3b7c7a9b6873129',
'latin_PP-OCRv5_rec_mobile.onnx':'b20bd37c168a570f583afbc8cd7925603890efbcdc000a59e22c269d160b5f5a'}
def require(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(path):return sha(path.read_bytes())
def read(path):return json.loads(path.read_bytes())
def check_numbers(value):
    if isinstance(value,dict):return all(check_numbers(x) for x in value.values())
    if isinstance(value,list):return all(check_numbers(x) for x in value)
    return value is None or type(value) in (int,float) and math.isfinite(value)
def atomic(path,report):
    assert check_numbers(report)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,sort_keys=True,indent=1,allow_nan=False)+'\n')
    tmp.replace(path)
# v12 replay primitives. Every reconstructed view must match the stored bytes.
def crops(arms,roles,w,h,prefer_old=False):
    from codh_core import locate_emitted_field_boxes
    a,b = [locate_emitted_field_boxes(r['tokens'],r['predictions']) for r in arms]
    for role in sorted(roles):
        x,y = a.get(role),b.get(role)
        both = False
        if x and y:
            area = lambda z:max(1,(z[2]-z[0])*(z[3]-z[1]))
            inter = math.prod(max(0,min(x[i+2],y[i+2])-max(x[i],y[i])) for i in (0,1))
            both = inter/(area(x)+area(y)-inter)>=.55
        opts = [('shared',x if prefer_old else y)] if both else [('rapid-v5_only',x),('pp-v6_only',y)]
        for owner,z in opts:
            if z is None:
                continue
            p = .08*max(4,z[3]-z[1])
            l,t = max(0,math.floor(z[0]-p)),max(0,math.floor(z[1]-p))
            r,d = min(w,math.ceil(z[2]+p)),min(h,math.ceil(z[3]+p))
            if r-l>=8 and d-t>=6:
                yield role,owner,(l,t,r,d)

def restore(image,g,arms,counts):
    """Use only recorded geometry. No OCR outputs or labels select a view."""
    import cv2
    import numpy as np
    target = g['view_sha256']
    require(len(arms)==2 and all(r['view_sha256']==target for r in arms),'Reader view digest')
    h,w = g['shape'][:2]
    inv = np.asarray(g['inverse_transform'],dtype=np.float64)
    require(inv.shape==(3,3) and np.isfinite(inv).all(),'Invalid inverse')
    def matches(value):
        return list(value.shape)==g['shape'] and hashlib.sha256(np.ascontiguousarray(value)).hexdigest()==target
    # The historical M20 replay uses the saved inverse with default (black) padding.
    flags = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
    view = cv2.warpPerspective(image,inv,(w,h),flags=flags)
    if matches(view):
        counts['stored_inverse']+=1
        return view
    # The pinned G13 producer uses white padding and saves inv(forward).
    # Both inverse-map and reconstructed forward calls must meet the same byte check.
    if g['mode'] in ('four_corner_warp','completed_expanded_warp'):
        args = dict(borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
        view = cv2.warpPerspective(image,inv,(w,h),flags=flags,**args)
        if matches(view):
            counts['white_inverse']+=1
            return view
        view = cv2.warpPerspective(image,np.linalg.inv(inv),(w,h),**args)
        if matches(view):
            counts['white_forward']+=1
            return view
    elif g['mode']=='raw_fallback' and np.array_equal(inv,np.eye(3)) and matches(image):
        counts['unwarped']+=1
        return image
    raise ValueError('Reconstructed view digest')

def audit(index):
    assert digest(LM)==PIN
    lock=read(LM); en=lock['enrollment']
    roster=read(index('roster.json',en['roster_sha256']))
    assert len(roster)==720
    ids={r['physical_document_id'] for r in roster}
    encoded=(json.dumps(sorted(ids),indent=2,sort_keys=True)+'\n').encode()
    assert sha(encoded)==en['selected_ids_sha256'] and len(ids)==360
    assert all({x['capture_modality'] for x in roster if x['physical_document_id']==p}=={'scan','photo'} for p in ids)
    meta=read(index('m20_metadata.json'))
    assert len(meta['capture_meta'])==meta['sha_matches']==720
    assert all((c['physical_id'],c['modality'])==(roster[c['capture_idx']]['physical_document_id'],roster[c['capture_idx']]['capture_modality']) for c in meta['capture_meta'])
    assert {c['capture_idx'] for c in meta['capture_meta']}==set(range(720))
    fields=[x for x in meta['field_records'] if x['split']=='conf']
    shared=[x for x in fields if x['box_owner']=='shared']
    assert (len(fields),len(shared))==(1644,1492)
    assert all(roster[f['capture_idx']]['physical_document_id']==f['physical_id'] for f in fields)
    shared_ids={x['physical_id'] for x in shared}
    assert len(shared_ids)==319 and shared_ids<=ids
    ranked=read(index('plan.json',lock['private_plan_sha256']))['ranked']
    frame={'midv2020/'+k+'/'+Path(n).stem for k,v in ranked.items() for n in v}
    assert sha(json.dumps(sorted(frame)).encode())==lock['eligible_frame_sha256']
    assert len(frame)==778 and ids<=frame
    fixed={'midv2020/'+k+'_passport/'+format(i,'02d') for k in ('aze','lva','srb') for i in range(1,17)}
    controls={p for p in fixed if int(p.split('/')[-1])>4}
    assert len(controls)==36
    # Include all skipped candidates before the last enrollee as prior geometry exposures.
    inspected=set()
    for k,names in ranked.items():
        ordered=['midv2020/'+k+'/'+Path(n).stem for n in names]
        idx=[i for i,p in enumerate(ordered) if p in ids]
        assert len(idx)==36
        inspected.update(ordered[:max(idx)+1])
    assert len(inspected)==368
    new=frame-inspected-fixed
    overlap=dict(archive=1000,pre_exposed=en['historical_exposed'],development=en['development_additional'],
        eligible=len(frame),locked=len(ids),geometry_rejected=len(inspected-ids),other_window_ids=len((fixed-inspected)&frame),
        controls=len(controls),in_CAP=len(controls&ids),in_SHARED=len(controls&shared_ids),
        in_both=len(controls&shared_ids&ids),in_neither=len(controls-ids-shared_ids),remaining=len(new))
    return overlap,roster,meta,new
def annotation(archive):
    result={}
    for info in archive:
        if info.name.rstrip('/')=='images':break
        if not info.name.endswith('.json'):continue
        rows=json.load(archive.extractfile(info))['_via_img_metadata']
        kind=Path(info.name).stem
        for row in rows.values():result['midv2020/'+kind+'/'+Path(row['filename']).stem]=row
    assert len(result)==1000
    return result
def recognize(e,x,width=320,probe=False):
    e.rec_image_shape=[3,48,width]
    def batch(xs):return [(core.norm_text(s),float(c) if core.norm_text(s) else 0.) for s,c in e(xs)[0]]
    base=batch([x])
    s,c=base[0]
    if not probe:return ''.join(s.split())
    null=batch([core.make_null_canvas(x)])
    raw=core.ab_codh_batch([x],batch,n_steps=4,base_outputs=base)
    return s,c,float(core.null_anchor_scores([s],null,raw['h_opt'])[0][0])
def expansion(index,new,engines):
    # Paired recognition on author number boxes only. One event per ID if either view regresses.
    data={}; malformed=0
    with tarfile.open(index('templates.tar'),'r:') as tar:
        templates=annotation(tar)
        for pid in new:
            r=templates[pid]
            regions=[z for z in r['regions'] if z['region_attributes'].get('field_name')=='number' and z['region_attributes'].get('value')]
            if len(regions)!=1 or regions[0]['shape_attributes']['name']!='rect':
                malformed+=1;continue
            rect=regions[0]['shape_attributes']
            truth=''.join(regions[0]['region_attributes']['value'].split())
            im=cv2.imdecode(np.frombuffer(tar.extractfile('images/'+pid.split('/',1)[1]+'.jpg').read(),np.uint8),1)
            h,w=im.shape[:2]
            data[pid]=[truth,rect,w,h,[]]
    for arc in ['photo.tar','scan_upright.tar']:
        with tarfile.open(index(arc),'r:') as tar:
            ann=annotation(tar)
            for pid,(truth,rect,w,h,res) in sorted(data.items()):
                qs=[r['shape_attributes'] for r in ann[pid]['regions'] if r['region_attributes'].get('field_name')=='doc_quad']
                if len(qs)!=1:continue
                im=cv2.imdecode(np.frombuffer(tar.extractfile('images/'+pid.split('/',1)[1]+'.jpg').read(),np.uint8),1)
                quad=np.float32([qs[0]['all_points_x'],qs[0]['all_points_y']]).T.copy()
                if quad.shape!=(4,2) or not cv2.isContourConvex(quad) or (quad < -1).any() or (quad>np.array(im.shape[:2][::-1])+1).any():continue
                x,y,a,b=[int(rect[k]) for k in ['x','y','width','height']]
                p=round(.14*b)
                m=cv2.getPerspectiveTransform(quad,np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]))
                crop=cv2.warpPerspective(im,m,(w,h))[max(0,y-p):y+b+p,max(0,x-p):x+a+p]
                if min(crop.shape[:2])<3:continue
                u,v=[recognize(e,crop) for e in engines]
                res.append([u==truth,v==truth,u!=v,u==truth and v!=truth])
    pairs=[v[-1] for v in data.values() if len(v[-1])==2]
    assert pairs
    x=np.array(pairs,dtype=int)
    y=x[:,:,3].max(1)
    # Exact binomial illustration for ID events, conditional on independence. Also report type support.
    from scipy.stats import binomtest
    ci=binomtest(int(y.sum()),len(y)).proportion_ci()
    return dict(candidate=len(new),invalid_label=malformed,incomplete=len(data)-len(pairs),paired=len(y),
        old_correct=int(x[:,:,0].sum()),new_correct=int(x[:,:,1].sum()),changed=int(x[:,:,2].sum()),
        regressions=int(x[:,:,3].sum()),event_ids=int(y.sum()),ci=[float(ci.low),float(ci.high)],
        event_types=len({k.split('/')[1] for k,v in data.items() if len(v[-1])==2 and any(a[3] for a in v[-1])}))
def historical(root,index,roster,meta,engines):
    obs=index('roster.json',read(LM)['enrollment']['roster_sha256']).parent/'observations'
    lookup=defaultdict(list)
    for f in meta['field_records']:
        if f['split']=='conf':lookup[f['capture_idx']].append(f)
    scores=[];counts=Counter()
    for cap in meta['capture_meta']:
        if cap['split']!='conf':continue
        i=cap['capture_idx']; row=roster[i]
        image=(root/row['image_path']).resolve()
        assert image.is_relative_to(root) and digest(image)==row['sha256']
        saved=read(obs/f'{i:03d}.json');payload=saved['observation']
        assert saved['provenance']==dict(lock_sha256=PIN,capture_index=i,image_sha256=row['sha256'])
        assert saved['payload_sha256']==sha((json.dumps(payload,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
        arms=[payload['readers'][k] for k in ['rapid-v5','pp-v6-medium']]
        view=restore(cv2.imdecode(np.frombuffer(image.read_bytes(),np.uint8),1),payload['geometry'],arms,counts)
        for (role,owner,(l,t,r,b)),f in zip(crops(arms,cap['eligible_roles'],view.shape[1],view.shape[0]),lookup[i],strict=True):
            assert (role,owner)==(f['role'],f['box_owner'])
            results=[[recognize(e,view[t:b,l:r].copy(),w,True) for e in engines] for w in [320,480]]
            scores.append((owner=='shared',results))
    assert len(scores)==1644 and sum(x for x,_ in scores)==1492
    return {label:width_summary([row for flag,row in scores if flag or all_]) for label,all_ in [('shared',False),('all',True)]}
def weights(v):
    k=max(1,round(len(v)/5))
    t=np.sort(v)[-k]
    return (v>t).astype(float)+(v==t)*(k-sum(v>t))/sum(v==t)
def width_summary(rows):
    result={}
    for i,t in enumerate([.8694,.9018]):
        pairs=[(r[0][i],r[1][i]) for r in rows]
        result[['old','new'][i]]=dict(n=len(rows),flip=sum(x[0]!=y[0] for x,y in pairs),
            stable_T4_change=sum(x[0]==y[0] and abs(x[2]-y[2])>1e-7 for x,y in pairs),
            flips_at_capture_cut=sum((x[1]>=t)!=(y[1]>=t) for x,y in pairs))
    q=[r for r in rows if all(u[0][0]!=u[1][0] for u in r)]
    result['common']=len(q)
    if len(q)>1:
        a,b=np.array([[v[0][2]*(1-v[1][2]) for v in r] for r in q]).T
        result['rho']=float(spearmanr(a,b).statistic) if np.ptp(a)*np.ptp(b)>0 else None
        result['turnover']=float(abs(weights(a)-weights(b)).sum()/2/weights(a).sum())
    return result
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    root=Path(sys.argv[1]).resolve()
    dest=Path(sys.argv[2]).resolve()
    assert root.is_dir() and not dest.is_relative_to(root)
    dest.mkdir(parents=True,exist_ok=True)
    paths=defaultdict(list)
    names=set(MODEL)|{'plan.json','roster.json','m20_metadata.json','photo.tar','templates.tar','scan_upright.tar'}
    for base,dirs,files in os.walk(root):
        dirs[:]=[d for d in dirs if d not in ('.git','.venv','__pycache__')]
        for name in names.intersection(files):paths[name].append(Path(base)/name)
    def index(name,pin=None):
        if name=='plan.json' and not any(digest(p)==pin for p in paths[name]):
            raise FileNotFoundError(name)
        valid=[p for p in paths[name] if pin is None or digest(p)==pin]
        if not valid:raise FileNotFoundError(name)
        if len(valid)>1:assert len(set(map(digest,valid)))==1
        return valid[0]
    report={}
    report['overlap'],roster,meta,new=audit(index)
    fn=dest/'midv_aggregates.json'
    atomic(fn,report)
    print('Overlap verified',flush=True)
    if '--audit-only' in sys.argv:return
    cv2.setNumThreads(1)
    with tempfile.TemporaryDirectory() as t:
        keys=Path(t)/'keys.txt'
        y=yaml.safe_load(index('v6_rec.yml',MODEL['v6_rec.yml']).read_bytes())
        keys.write_bytes(('\n'.join(y['PostProcess']['character_dict'])+'\n').encode())
        readers=[RapidOCR(rec_model_path=str(index(name,MODEL[name])),intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1,
            **(dict(rec_keys_path=str(keys),rec_img_shape=[3,48,320]) if j else {})).text_rec for j,name in enumerate(['latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx'])]
        for key,job in [('expansion',lambda:expansion(index,new,readers)),('width',lambda:historical(root,index,roster,meta,readers))]:
            if '--width-only' in sys.argv and key=='expansion':continue
            if '--expansion-only' in sys.argv and key=='width':continue
            try: report[key]=job()
            except Exception as exc:
                report[key+'_error_line']=traceback.extract_tb(exc.__traceback__)[-1].lineno
                print(key,'incomplete',type(exc).__name__,flush=True)
            atomic(fn,report)
    if any(k.endswith('_error_line') for k in report):raise SystemExit(2)
if __name__=='__main__':
    try:main()
    except Exception as exc:
        if type(exc)==FileNotFoundError and exc.args[0] in (set(MODEL)|{'plan.json','roster.json','m20_metadata.json','photo.tar','templates.tar','scan_upright.tar'}):print('Missing or digest mismatch',exc.args[0])
        print('Incomplete',type(exc).__name__,'at',traceback.extract_tb(exc.__traceback__)[-1].lineno)
        raise SystemExit(2)
