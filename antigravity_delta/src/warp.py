"""Vary warp build only. Identical forward matrix bytes, image arrays and downstream OCR."""
from paths import *
import subprocess,numpy as np,cv2
def worker(src,dest):
    cv2.setNumThreads(1)
    assert np.__version__=='2.4.6' and cv2.__version__==dest.name
    dest.mkdir(exist_ok=True)
    for file in src.glob('*.npz'):
        with np.load(file,allow_pickle=False) as f:
            im=cv2.warpPerspective(f['image'],f['inv'],tuple(map(int,f['size'])),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255) if f['white'] else (0,0,0))
            np.save(dest/(file.stem+'.npy'),im)
def prepare(root,cache,scratch):
    from width import run,core
    cv2.setNumThreads(1)
    scratch.mkdir(exist_ok=True)
    r=run.replay
    r.fetch(cache,False)
    keys=sorted(k for k in read(B/'image_check/pins.json') if k.startswith('photo/images/') and k.endswith('.jpg'))[:48]
    for i,key in enumerate(keys):
        im=cv2.imread(str(cache/key),1)
        h,w=im.shape[:2]
        inv=np.array([[.81*w/512,.09*w/512,3.25],[.03*h/384,.91*h/384,7.75],[.000065,.00006,1]])
        kind=Path(key).parent.name
        ann=read(cache/'photo/annotations'/(kind+'.json'))
        rec,=[v for v in ann['_via_img_metadata'].values() if v['filename']==Path(key).name]
        q,=[z['shape_attributes'] for z in rec['regions'] if z['region_attributes'].get('field_name')=='doc_quad']
        m=cv2.getPerspectiveTransform(np.float32([q['all_points_x'],q['all_points_y']]).T.copy(),np.float32([[0,0],[999,0],[999,689],[0,689]]))
        np.savez(scratch/f'{i}.npz',image=im,inv=inv,size=(512,384),white=False,correction=m@inv)
    rows=run.roster(root/'test.json')
    for i,row in enumerate(rows,48):
        im=cv2.imread(str(root/'front'/('%04d.jpg'%row['unit'])),129)
        p=row['position']
        q=np.float32([[float(p[k]['x'])*im.shape[1],float(p[k]['y'])*im.shape[0]] for k in ('p1','p2','p3','p4')])
        _,(pad,_,w,h),_=run.rectify(im,p,.14)
        dst=np.float32([[pad,pad],[w-1,pad],[w-1,h-1],[pad,h-1]])
        np.savez(scratch/f'{i}.npz',image=im,inv=np.linalg.inv(cv2.getPerspectiveTransform(q,dst)),size=(w+pad,h+pad),white=True)
def evaluate(root,cache,scratch):
    from width import recognize,contrast,setup,run,core
    engines=setup(root)
    labels=(cache/'labels').read_text().split()
    keys=sorted(k for k in read(B/'image_check/pins.json') if k.startswith('photo/images/') and k.endswith('.jpg'))[:48]
    rows=run.roster(root/'test.json')
    file=scratch/'warp.jsonl'
    with file.open('a') as out:
        for i in range(len(file.read_text().splitlines()),1848):
            x,y=[np.load(scratch/ver/f'{i}.npy',allow_pickle=False) for ver in ('4.11.0','5.0.0')]
            delta=cv2.absdiff(x,y)
            if i<48:
                kind=Path(keys[i]).parent.name.split('_')[0]
                idx=int(Path(keys[i]).stem)
                a,b,c,d=run.replay.WINDOWS[kind]
                tr=np.load(scratch/f'{i}.npz')['correction']
                x,y=[cv2.warpPerspective(z,tr,(1000,690))[b:d,a:c].copy() for z in [x,y]]
                t=labels[(idx-1)*3+list(run.replay.WINDOWS).index(kind)] if idx else None
            else:t=rows[i-48]['truth']
            t=core.norm_text(t) if t else None
            changed=not np.array_equal(x,y)
            results=[]
            for k in (0,1,3):
                u=recognize(engines[k],x)
                v=recognize(engines[k],y) if changed else u
                results.append(contrast(u,v,t))
            print(json.dumps([int(delta.max()),int(delta.sum()),int(delta.size),int(changed),results],allow_nan=False),file=out,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='worker':worker(*map(Path,sys.argv[2:]))
    else:
        root,cache,scratch=map(Path,sys.argv[1:4])
        if len(sys.argv)>4:
            prepare(root,cache,scratch)
            for exe,ver in zip(sys.argv[4:],('4.11.0','5.0.0'),strict=True):
                subprocess.run([exe,'-B',__file__,'worker',scratch,scratch/ver],check=True)
        evaluate(root,cache,scratch)
