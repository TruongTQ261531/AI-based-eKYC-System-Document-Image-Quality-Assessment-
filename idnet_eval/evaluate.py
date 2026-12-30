"""Local IDNet fallback. Network access is limited to public dataset and pinned model files."""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
import os,sys,json,hashlib,re,urllib.request,shutil,subprocess
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
if ROOT.name=='optional': ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'revision13'))
from valid import sha,BASE
sys.path.insert(0,str(BASE/"src"))
import cv2,numpy as np,codh_core as core
from baselines import PAIRS,NAMES,aggregate,rules,frozen,jk,BASE
US='AZ WI CA DC UT NC NV PA SD WV'.split()
CODES=US+'ALB AZE ESP EST FIN GRC LVA RUS SRB SVK'.split()
# September 2024 release. Bind each type to a specific source instead of a title search.
RECORDS={
    '13854897':'ALB EST CA', '13852263':'SRB AZE', '13852734':'ESP FIN SVK LVA SD',
    '13852757':'AZ WI', '13855052':'PA', '13855175':'NC NV', '13854938':'GRC RUS WV',
    '13852274':'UT DC',
}
SMALL='https://raw.githubusercontent.com/oaustegard/PP-OCRv6_small_rec_onnx/b8bf7284a7ae271ce31cec691ba9343d7ca3dbb8/'


def digest(path,alg='sha256'):
    h=hashlib.new(alg,usedforsecurity=False)
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):
            h.update(b)
    return h.hexdigest()


def catalog():
    files={}
    for rec,codes in RECORDS.items():
        with urllib.request.urlopen('https://zenodo.org/api/records/'+rec,timeout=90) as resp:
            data=json.load(resp)
        title=re.sub(r'[^a-z0-9]','',data['metadata']['title'].lower())
        if str(data['id'])!=rec or 'idnet' not in title:
            raise ValueError('Unexpected record '+rec)
        for code in codes.split():
            entries=[f for f in data['files'] if f['key'].upper()==code+'.ZIP']
            if len(entries)!=1 or code in files or not entries[0].get('checksum') or entries[0]['size']<=0:
                raise ValueError('Ambiguous or incomplete archive metadata for '+code)
            files[code]=(rec,entries[0])
    if set(files)!=set(CODES):raise ValueError('Unexpected IDNet type roster')
    return files


def download(work,files):
    need=sum(max(0,f['size']-((work/(c+'.part')).stat().st_size if (work/(c+'.part')).exists() else 0))
             for c,(_,f) in files.items() if not (work/(c+'.zip')).exists())
    if shutil.disk_usage(work).free<need+2*1024**3:
        raise OSError('Not enough space to retain all verified archives and model files')
    report={}
    for c in CODES:
        rec,f=files[c]
        dst=work/(c+'.zip')
        url='https://zenodo.org/api/records/'+rec+'/files/'+f['key']+'/content'
        if not dst.exists():
            tmp=dst.with_suffix('.part')
            subprocess.run(['curl','-q','-fLsS','--retry','4','-C','-',url,'-o',str(tmp)],check=True)
            dst=tmp
        alg,h=f['checksum'].split(':')
        if dst.stat().st_size!=f['size'] or digest(dst,alg)!=h:
            raise ValueError('Publisher checksum mismatch '+c)
        if dst.suffix=='.part':
            final=work/(c+'.zip')
            dst.rename(final)
            dst=final
        # Fail on a schema change before downloading any further archives.
        with ZipFile(dst) as z:
            chosen=sample(z,250)
            region(z.read(chosen[0][1]),chosen[0][2])
        report[c]=[url,f['checksum'],digest(dst)]
        print('Archive verified',c,flush=True)
    return report


def identifier(row):
    for field in ['list_4d','document_number','document_no','passport_number','license_number',
                  'id_number','number','4d','Document Number','Document No']:
        entry=row.get(field)
        if not isinstance(entry,dict): continue
        label=entry.get('value',entry.get('text',entry.get('transcription',entry.get('content'))))
        if not isinstance(label,str): continue
        label=core.norm_text(label)
        if not 4<=len(label)<=24 or not re.search('[0-9]',label):continue
        box=next((entry[k] for k in ['quad','polygon','points','coordinates','bbox','box','bounding_box'] if k in entry),None)
        if box is None and {'x','y','width','height'}<=set(entry): box=entry
        if isinstance(box,dict):
            if 'x' in box and 'width' in box:
                box=[box['x'],box['y'],box['x']+box['width'],box['y']+box['height']]
            elif 'x_min' in box: box=[box[k] for k in ('x_min','y_min','x_max','y_max')]
            elif 'x1' in box: box=[box[k] for k in ('x1','y1','x2','y2')]
            else:continue
        if box is None:continue
        if isinstance(box[0],dict):box=[[v['x'],v['y']] for v in box]
        q=np.asarray(box,float)
        if q.shape==(4,):
            a,b,x,y=q
            q=np.array([[a,b],[x,b],[x,y],[a,y]])
        if q.size!=8:continue
        q=q.reshape(4,2)
        if np.isfinite(q).all() and cv2.isContourConvex(q.astype('float32')):
            return field,label,q.tolist()
    return None


def sample(z,count):
    names=[n for n in z.namelist() if n.lower().endswith('_original_annotation.json')]
    if len(names)!=1: raise ValueError('Need one original annotation mapping per archive')
    metadata=json.loads(z.read(names[0]))
    found=[]
    for n in z.namelist():
        p=PurePosixPath(n)
        if 'positive' not in p.parts or p.suffix.lower() not in ('.jpg','.jpeg','.png'): continue
        row=metadata.get(p.name,metadata.get(p.stem,{}))
        entry=identifier(row)
        if entry:
            found.append([sha(n.encode()),n,entry])
    if len(found)<count:raise ValueError('Insufficient original identifiers with supported geometry. Check source schema.')
    return sorted(found)[:count]


# Same rectification as the reference DocXPand runner.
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


def region(blob,entry):
    im=cv2.imdecode(np.frombuffer(blob,np.uint8),129)
    h,w=im.shape[:2]
    q=np.array(entry[2])
    if q.max()>1:q=q/[w,h]
    assert (q>=0).all() and (q<=1).all()
    pos={f'p{i+1}':dict(x=a,y=b) for i,(a,b) in enumerate(q)}
    return rectify(im,pos,.14)[0]


def lock(work,source):
    from common import run
    rows=[]
    seen=set()
    for g,c in enumerate(CODES):
        with ZipFile(work/(c+'.zip')) as z:
            for i,(key,n,entry) in enumerate(sample(z,250)):
                data=z.read(n)
                h=sha(data)
                assert h not in seen
                seen.add(h)
                crop=region(data,entry)
                rows.append(dict(g=g,part='valid' if i<50 else 'test',key=key,path=n,entry=entry,
                                 image=h,pixels=sha(crop.tobytes()),annotation=sha(json.dumps(entry).encode())))
    manifest=dict(sources=source,rows=rows,models={k:digest(work/k) for k in
                   ['v5.onnx','med.onnx','med.yml','inference.onnx','inference.yml']},
                   v4=run.replay.WEIGHTS['4'],script=digest(Path(__file__)))
    payload=json.dumps(manifest,sort_keys=True).encode()
    file=work/'private_manifest.json'
    if not file.exists():
        with file.open('xb') as f:f.write(payload)
    assert file.read_bytes()==payload
    print('Locked before inference',sha(payload),flush=True)
    return rows,sha(payload)


def bootstrap(groups,y,x,draws):
    idx=np.argsort(-x,kind='stable')
    st=np.r_[0,1+np.flatnonzero(np.diff(x[idx]))]
    results=[]
    for start in range(0,len(draws),64):
        w=draws[start:start+64,groups[idx]]
        freq=np.add.reduceat(w,st,axis=1)
        hits=np.add.reduceat(w*y[idx],st,axis=1)
        n=freq.cumsum(1)
        tp=hits.cumsum(1)
        den=np.where(tp[:,-1]>0,tp[:,-1],np.nan)
        vals=[]
        for pct in (1,2,3):
            k=np.maximum(1,np.rint(n[:,-1]*pct/10))
            vals.append((hits*np.clip((k[:,None]-n+freq)/np.maximum(freq,1),0,1)).sum(1)/den)
        # Sum the historical uniform-tie formula for each resampled block.
        # Conditional on a hit, preceding positives are linear in offset.
        H=np.r_[0.,np.cumsum(1./np.arange(1,int(n.max())+1))]
        before=n-freq
        harmonic=H[n]-H[before]
        slope=(hits-1)/np.maximum(freq-1,1)
        gains=(tp-hits+1)*harmonic+slope*(freq-(before+1)*harmonic)
        vals.append((hits/np.maximum(freq,1)*gains).sum(1)/den)
        results.extend(np.stack(vals,axis=1))
    return np.array(results)


def inference(train,test):
    result=aggregate(train,test)
    rng=np.random.default_rng(20261226)
    boot=rng.multinomial(20,[.05]*20,5000)
    draws=np.vstack([np.ones((1,20),int),1-np.eye(20,dtype=int),boot])
    for j,name in enumerate(NAMES):
        model,_=frozen(train,j)
        q,y,scores=rules(test,j,model)
        groups=np.array([r['g'] for r in q])
        supported=min(len(set(groups[y==i])) for i in [0,1])>=10
        data={k:bootstrap(groups,y,v,draws) for k,v in scores.items()}
        for k in ('conf','entropy','fusion'):
            data['joint_minus_'+k]=data['joint_t4']-data[k]
        out={}
        for k,v in data.items():
            support=np.isfinite(v[21:]).all(1).sum()
            ok=supported and support>=4950 and np.isfinite(v[:21]).all()
            out[k]=dict(valid=int(support),interval=np.nanpercentile(v[21:],[2.5,97.5],axis=0).tolist() if ok else None,
                        jackknife=jk(v[0],v[1:21]) if ok else None)
        result[name]['intervals']=out
    return result


def main(work):
    if not __debug__: raise RuntimeError('Assertions required')
    work=work.resolve()
    assert ROOT not in work.parents and work!=ROOT and not any((d/'.git').exists() for d in [work,*work.parents])
    work.mkdir(mode=0o700,parents=True,exist_ok=True)
    from common import run,prepare
    files=catalog()
    print('Verified metadata for 20 archives, total bytes',sum(x['size'] for _,x in files.values()),flush=True)
    source=download(work,files)
    run.check_models(work,True)
    for ext in ('onnx','yml'):
        file=work/('inference.'+ext)
        if not file.exists(): urllib.request.urlretrieve(SMALL+file.name,file)
    if not list(work.glob('rapidocr_onnxruntime-1.2.1*.whl')):
        subprocess.run([sys.executable,'-m','pip','download','--no-deps','rapidocr-onnxruntime==1.2.1','-d',str(work)],check=True)
    prepare(work)
    rows,h=lock(work,source)
    import measure
    measure.init(work)
    split={'test':[],'valid':[]}
    for g,c in enumerate(CODES):
        with ZipFile(work/(c+'.zip')) as z:
            for i,row in enumerate(rows[g*250:(g+1)*250]):
                blob=z.read(row['path'])
                crop=region(blob,row['entry'])
                assert sha(blob)==row['image'] and sha(crop.tobytes())==row['pixels']
                path=work/f'{h}-{g}-{i}.json'
                if not path.exists():
                    r=measure.field((i,g,crop,row['entry'][1],row['part']))
                    temp=path.with_suffix('.tmp')
                    temp.write_text(json.dumps(r,allow_nan=False))
                    temp.replace(path)
                split[row['part']].append(json.loads(path.read_bytes()))
        print('Completed',c,flush=True)
    out=inference(split['valid'],split['test'])
    (work/'report.json').write_text(json.dumps(dict(lock=h,source=source,results=out,types=CODES,counts={k:len(v) for k,v in split.items()},scope='IDNet only. Cross-dataset or physical independence not established.'),default=lambda x:x.item(),allow_nan=False,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
