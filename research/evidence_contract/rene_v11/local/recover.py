"""Historical checks on an authorized private checkout. No change to source files."""
from collections import Counter,defaultdict
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
from statistics import mean
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
B = HERE if (HERE/'linkage').exists() else HERE.parents[3]/'reviewer_artifact_v11'
sys.path[:0] = [str(B/'linkage'),str(B/'src'),str(B/'image_check')]
import build_private_crosswalk as cross
from build_private_crosswalk import digest,read,require
LOCK = HERE/'confirmatory_lock.json'
if not LOCK.is_file():
    LOCK = HERE.parents[1]/'g13/confirmatory_lock.json'


def recover_scores(dirs, panel, suffix):
    for folder in dirs:
        files = [folder/f'{j:03d}{suffix}' for j in range(panel['captures'])]
        if not all(p.is_file() for p in files):
            continue
        chain = hashlib.sha256(b''.join(bytes.fromhex(digest(f)) for f in files)).hexdigest()
        if chain==panel['raw_chains'][cross.CUTS[int(suffix=='.json')]]:
            return [mean(t['confidence'] for t in tokens) if tokens else 0.
                    for tokens in [read(f)['tokens'] for f in files]]


def refit(values):
    _,n,x = min((abs(5*n-4*len(values)),n,x) for x in set(values)
                for n in [sum(v>=x for v in values)])
    return dict(accepted=n,cutoff=x,ties=values.count(x))


def calibration(paths,spec):
    t = spec['thresholds']
    out = {}
    for arm,suffix in zip(cross.CUTS,['_predicted.json','.json']):
        data = {k:recover_scores([p.parent for p in paths['000'+suffix]],v,suffix)
                for k,v in t['calibration'].items()}
        missing = [k for k in data if data[k] is None]
        if missing:
            out[arm] = dict(status='BLOCKED_INPUT',missing_chains=missing)
            continue
        values = sum(data.values(),[])
        result = refit(values)
        require(len(values)==t[arm]['available'] and all(result[k]==t[arm][k] for k in ('accepted','cutoff')),
                'Calibration mismatch')
        out[arm] = dict(status='REFIT_FROM_PINNED_CHAINS',**result)
    return out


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


def geometry(root,tmp,models,execute):
    import cv2
    import numpy as np
    obs = root/'research/evidence_contract/local/g13/confirmatory/observations'
    if not obs.is_dir():
        return dict(status='BLOCKED_INPUT',missing='observations')
    roster = read(tmp/'roster.json')
    meta = read(tmp/'m20_metadata.json')
    by_cap = defaultdict(list)
    for f in meta['field_records']:
        if f['split']=='conf':
            by_cap[f['capture_idx']].append(f)
    counts = Counter()
    report_cells = defaultdict(list)
    from field_adapter import parse_date_candidate
    from score import summarize
    if execute and len(models)==3:
        import yaml
        from rapidocr_onnxruntime import RapidOCR
        from replay import predict
        config = yaml.safe_load(models['v6_rec.yml'].read_bytes())
        keys = tmp/'keys.txt'
        keys.write_bytes(('\n'.join(config['PostProcess']['character_dict'])+'\n').encode())
        readers = [RapidOCR(rec_model_path=str(models[name]),rec_batch_num=1,
                   intra_op_num_threads=1,inter_op_num_threads=1,
                   **(dict(rec_keys_path=str(keys),rec_img_shape=[3,48,320]) if i else {})).text_rec
                   for i,name in enumerate(('latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx'))]
        cache = [read(tmp/p)['per_field'] for p in cross.SOURCES[3:]]
    else:
        readers = []
    for cap in meta['capture_meta']:
        i = cap['capture_idx']
        row = roster[i]
        path = (root/row['image_path']).resolve()
        require(path.is_relative_to(root) and digest(path)==row['sha256'],'Image provenance')
        saved = read(obs/f'{i:03d}.json')
        payload = saved['observation']
        encoded = (json.dumps(payload,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
        require(saved['provenance']==dict(lock_sha256=digest(LOCK),capture_index=i,image_sha256=row['sha256'])
                and saved['payload_sha256']==hashlib.sha256(encoded).hexdigest(),'Checkpoint')
        g = payload['geometry']
        h,w = g['shape'][:2]
        view = cv2.warpPerspective(cv2.imread(str(path)),np.array(g['inverse_transform'],float),
                                   (w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        arms = [payload['readers'][key] for key in cross.CUTS]
        require(all(r['view_sha256']==g['view_sha256']==hashlib.sha256(view).hexdigest() for r in arms),'View')
        counts['views']+=1
        for key,arm in zip(cross.CUTS,arms):
            stored = cap['g13'][key]
            require(abs((arm['confidence'] or 0.)-stored['confidence'])<1e-10 and
                    stored['gates']==arm['gates'] and
                    all(arm['predictions'][role].get('value')==item['pred_val']
                        for role,item in stored['fields'].items()),'Capture metadata')
        alternative = {role:box for role,owner,box in crops(arms,cap['eligible_roles'],w,h,True)
                       if owner=='shared'}
        for (role,owner,(a,b,c,d)),f in zip(crops(arms,cap['eligible_roles'],w,h),by_cap[i],strict=True):
            require((f['role'],f['box_owner'])==(role,owner),'Crop lineage')
            counts['boxes']+=1
            if not readers:
                continue
            def measure(box,reference):
                l,t,r,u = box
                tests = [predict(reader,view[t:u,l:r].copy()) for reader in readers]
                canon = [(parse_date_candidate(text,expanded=True) or text)
                         if role in ('dob','expiry_date') else ''.join(text.split())
                         for text,_,_ in tests]
                truth = f['truth_norm']
                if reference:
                    for j,(text,scores,_) in enumerate(tests):
                        prior = cache[j][f['fidx']]
                        counts['reads']+=1
                        counts['same_prediction']+=int(text==prior['raw_pred'])
                        counts['same_correctness']+=int((canon[j]==truth)==bool(prior['correct']))
                        counts['same_t4']+=int(abs(scores['t4']-(0 if prior['null_exact_fp'] else prior['h_opt']))<1e-7)
                return dict(old=tests[0][1],new=tests[1][1],ok=[x==truth for x in canon],
                            disagree=canon[0]!=canon[1],fold=[x.upper()==truth.upper() for x in canon],
                            fold_disagree=canon[0].upper()!=canon[1].upper())
            base = measure((a,b,c,d),True)
            report_cells['all'].append(base)
            if owner=='shared':
                report_cells['shared_v6_box'].append(base)
                if role in alternative:
                    alt = alternative[role]
                    compared = base if alt==(a,b,c,d) else measure(alt,False)
                    report_cells['common_v5_box'].append(compared)
                    report_cells['common_v6_box'].append(base)
                    for j,v in enumerate(('v5','v6')):
                        counts[v+'_gains_on_v5_box']+=int(not base['ok'][j] and compared['ok'][j])
                        counts[v+'_losses_on_v5_box']+=int(base['ok'][j] and not compared['ok'][j])
    cells = {k:dict(n=len(v),strict=summarize(v),fold=summarize(v,True)) for k,v in report_cells.items()}
    if readers:
        require(counts['reads']==3288 and len(report_cells['shared_v6_box'])==1492,'Reader coverage')
    require(counts['views']==720 and counts['boxes']==1644,'Incomplete reconstruction')
    return dict(status='GEOMETRY_CHECKED',recognition='CROP_REPLAY' if readers else 'NOT_RUN',counts=counts,comparison=cells)


def main(root,tmp,execute):
    require(not tmp.exists() and not tmp.is_relative_to(root),'Choose a fresh private output')
    tmp.mkdir(parents=True)
    cross.private_dir(tmp)
    require(digest(LOCK)==read(B/'threshold/locked_inputs.json')['lock_sha256'],'Lock mismatch')
    spec = read(LOCK)
    paths = defaultdict(list)
    assets = ('latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx','v6_rec.yml')
    files = set(cross.SOURCES[1:])|set(assets)|{'000_predicted.json','000.json'}
    for p in root.rglob('*'):
        if p.name in files and p.is_file() and p.resolve().is_relative_to(root):
            paths[p.name].append(p)
    for k in cross.SOURCES[2:]:
        canonical = root/'research/evidence_contract/local/novelty_expansion/m20'/k
        if canonical in paths[k]:
            paths[k] = [canonical]
    models = {k:p for k in assets for p in paths[k] if digest(p)==spec['pins']['assets_sha256'][k]}
    report = dict(lock=digest(LOCK),pinned_assets={k:k in models for k in assets},
                  dev=calibration(paths,spec),linkage='BLOCKED_INPUT',geometry='BLOCKED_INPUT')
    paths['roster.json'] = [p for p in paths['roster.json'] if digest(p)==spec['enrollment']['roster_sha256']]
    report['missing_or_ambiguous'] = [k for k in cross.SOURCES[1:] if len(set(map(digest,paths[k])))!=1]
    if not report['missing_or_ambiguous']:
        shutil.copyfile(LOCK,tmp/LOCK.name)
        for k in cross.SOURCES[1:]:
            shutil.copyfile(paths[k][0],tmp/k)
        receipt = cross.freeze(tmp)
        report['freeze'] = receipt
        report['linkage'] = cross.verify(tmp,receipt['receipt'])
        try:
            report['geometry'] = geometry(root,tmp,models,execute)
        except Exception as e:
            report['geometry'] = dict(status='INCOMPLETE',error_type=type(e).__name__)
            import traceback
            (tmp/'private_error.log').write_text(traceback.format_exc(),encoding='utf8')
    report['environment'] = dict(python=sys.version.split()[0])
    from importlib.metadata import version, PackageNotFoundError
    for name in ['numpy','opencv-python','rapidocr-onnxruntime','onnxruntime','scipy']:
        try:
            report['environment'][name] = version(name)
        except PackageNotFoundError:
            report['environment'][name] = 'MISSING'
    report['runner_sha256'] = digest(Path(__file__))
    payload = json.dumps(report,indent=2,allow_nan=False).encode()
    with ZipFile(tmp/'return11.zip','x') as z:
        z.writestr('receipt.json',payload)
        z.writestr('SHA256',hashlib.sha256(payload).hexdigest()+'  receipt.json\n')
    print(payload.decode(),digest(tmp/'return11.zip'))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('checkout',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--ocr',action='store_true')
    args = parser.parse_args()
    main(args.checkout.resolve(strict=True),args.out.resolve(),args.ocr)
