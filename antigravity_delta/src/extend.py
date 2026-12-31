"""Scene-purged classification split. Entire validation sets are forbidden, including backs."""
from paths import *
import tarfile,gzip,collections
import inputs
FIELDS=['document_number','birth_date','expires','mrz']
def load(cache):
    rows={}
    for panel in ['classification_localization','text_fields_recognition']:
        for split in ['valid','test']:
            name=panel+'_DocXPand-25k_'+split+'.json'
            raw=(cache/name).read_bytes()
            rows[panel,split]=[(d['filename'],d['annotations'][0]) for d in json.loads(raw)['documents']]
    return rows
def roster(cache):
    a=load(cache)
    (ct,cv,rt,rv)=[a[p,s] for p in ['classification_localization','text_fields_recognition'] for s in ['test','valid']]
    def scenes(x,front=False):return {i['scene_image'] for _,i in x if not front or i['template'].endswith('-front')}
    shared=scenes(rt,True)&scenes(rv,True)
    assert len(shared)==433 and len(ct)==3446
    ban=scenes(cv+rv)
    keep=[(fn,x) for fn,x in ct if x['scene_image'] not in ban]
    assert not scenes(keep)&(ban|shared)
    keep.sort(key=lambda row:inputs.sha(row[0].encode()))
    return keep,{fn for fn,_ in cv+rv},dict(test=len(ct),recognition_overlap=len(shared),excluded=len(ct)-len(keep),retained=len(keep),scene_overlap=len(scenes(keep)&ban),distinct_scenes=len(scenes(keep)),added_files=len(set(dict(keep))-set(dict(rt))))
def extract(root,cache):
    cache.mkdir(exist_ok=True)
    chosen=None; test={}; valid=set()
    labels={inputs.LABEL.replace('text_fields_recognition',p).replace('_test.json','_'+s+'.json') for p in ('classification_localization','text_fields_recognition') for s in ('valid','test')}
    with gzip.GzipFile(fileobj=inputs.Stream(root,0)) as gz,tarfile.open(fileobj=gz,mode='r|',bufsize=2**20) as tar:
        for info in tar:
            if info.name in labels:
                (cache/('_'.join(info.name.split('/')[-2:]))).write_bytes(tar.extractfile(info).read())
                labels.remove(info.name)
                if not labels:
                    keep,control,meta=roster(cache)
                    chosen={fn:i for i,(fn,_) in enumerate(keep)}
                    print(meta,flush=True)
            if not chosen:continue
            name=info.name.removeprefix('DocXPand-25k/documents/')
            if name in control or name in chosen:
                data=tar.extractfile(info).read()
                h=inputs.sha(data)
                if name in control:valid.add(h)
                if name in chosen:
                    i=chosen[name]; assert i not in test
                    (cache/f'{i}.jpg').write_bytes(data);test[i]=h
        while gz.read(2**20):pass
    assert len(valid)==len(control) and len(test)==len(keep)==len(set(test.values())) and not valid.intersection(test.values())
    meta.update(validation_hashes=len(valid),image_overlap=0,manifest={p.name:sha(p) for p in cache.glob('*.json') if 'DocXPand' in p.name},image_chain=inputs.sha(''.join(test[i] for i in range(len(test))).encode()))
    save(cache/'purge.json',meta)
def evaluate(root,cache):
    from common import run,core,cv2,np
    keep,_,meta=roster(cache)
    assert read(cache/'purge.json')['image_chain']==inputs.sha(''.join(sha(cache/f'{i}.jpg') for i in range(len(keep))).encode())
    run.prepare(root);run.setup(root)
    readers=[r.text_rec for r in run.engines]
    out=cache/'scores.jsonl'
    start=len(out.read_text().splitlines()) if out.exists() else 0
    labels=sorted({x['template'] for _,x in keep})
    groups={}
    with out.open('a') as f:
        for i,(_,x) in enumerate(keep):
            g=groups.setdefault(x['scene_image'],len(groups))
            if i<start:continue
            img=cv2.imread(str(cache/f'{i}.jpg'),129)
            row=[labels.index(x['template']),g,[]]
            for field in FIELDS:
                matches=[side[field] for side in x['fields'].values() if field in side]
                if not matches:continue
                obj,=matches
                truth=obj['value']
                lines=truth if isinstance(truth,list) else [truth]
                assert all(isinstance(s,str) and s.strip() for s in lines)
                try:crop,box,outside=run.rectify(img,obj['position'],.14)
                except (AssertionError,TypeError,KeyError,cv2.error):
                    row[-1].append([FIELDS.index(field),-1]);continue
                p=box[1];bounds=np.rint(np.linspace(p,box[3],len(lines)+1)).astype(int)
                # MRZ is one block. Split its annotated height uniformly, no labels used for boundaries except line count.
                strips=[crop] if len(lines)==1 else [crop[a:b] for a,b in zip(bounds,bounds[1:])]
                predictions=[[run.read(e,strip)[0] for strip in strips] for e in readers]
                reference=[core.norm_text(s) for s in lines]
                row[-1].append([FIELDS.index(field),int(outside),int(predictions[0]==reference),int(predictions[1]==reference),int(predictions[0]!=predictions[1])])
            print(json.dumps(row),file=f,flush=True)
if __name__=='__main__':dict(extract=extract,evaluate=evaluate)[sys.argv[1]](*map(Path,sys.argv[2:]))
