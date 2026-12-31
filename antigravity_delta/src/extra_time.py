"""Repeat the base, T2 and T4 timings on the same fields for three additional readers."""
from english import *
from bench import order
from sequential import clocks
import subprocess
def one(root,aux,dest,rnd):
    assert len(os.sched_getaffinity(0))==1
    cv2.setNumThreads(1)
    run.prepare(root)
    engine=setup(root)[0]
    def v4(x):
        (s,c),=engine([x])[0]
        return core.norm_text(s),float(c)
    engines=[v4,easy(aux)[0],tess()]
    crops=[im for r,im in photos(root) if r['unit']%200<4]
    assert len(crops)==36
    for policy in order(rnd):
        if policy not in ('base','T2','T4'):continue
        p=dest/f'extra_{rnd:02}_{policy}.json'
        if p.exists():continue
        cells=[]
        for fn in engines:
            for im in crops[:8]:fn(im)
            t=clocks()
            n=sum(compute(fn,im,{'base':0,'T2':2,'T4':4}[policy])[3] for im in crops)
            cells.append([n,*[b-a for a,b in zip(t,clocks())]])
        save(p,dict(block=rnd,policy=policy,fields=cells))
        print(rnd,policy,flush=True)
if __name__=='__main__':
    if len(sys.argv)==5:one(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
    else:
        for r in range(1,11):subprocess.run([sys.executable,'-B',__file__,*sys.argv[1:],str(r)],check=True)
