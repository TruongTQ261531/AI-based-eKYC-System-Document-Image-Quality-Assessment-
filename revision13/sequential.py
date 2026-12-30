"""Live S35. Single process, one policy at a time. Write only numeric observations."""
import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[name]='1'
import json
import platform
import random
import sys
import time
from pathlib import Path
import importlib.metadata as md

SEED=13035
POLICIES=['full','old','symmetric','cost']


def orders():
    rng=random.Random(SEED)
    return [rng.sample(POLICIES,len(POLICIES)) for _ in range(3)]


def environment(readers):
    import cv2
    for r in readers:
        ort=r.session.session
        opts=ort.get_session_options()
        assert (opts.intra_op_num_threads,opts.inter_op_num_threads,cv2.getNumThreads())==(1,1,1)
        assert ort.get_providers()==['CPUExecutionProvider']
    def info(path):
        return Path(path).read_text().strip() if Path(path).exists() else 'unknown'
    cpu=next((l.split(':',1)[1].strip() for l in info('/proc/cpuinfo').splitlines()
              if l.startswith('model name')),platform.machine())
    return dict(cpu=cpu,quota=info('/sys/fs/cgroup/cpu.max'),memory=info('/sys/fs/cgroup/memory.max'),
        os=platform.freedesktop_os_release()['PRETTY_NAME'] if sys.platform=='linux' else platform.system(),
        kernel=platform.release(),python=platform.python_version(),cv2=cv2.__version__,
        versions={n:md.version(n) for n in ('numpy','onnxruntime','rapidocr-onnxruntime')},
        affinity=len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,
        provider='CPU',intra=1,inter=1,opencv_threads=1,lanes=1,seed=SEED,warmup=8,pilot=24)


def clocks():
    return time.perf_counter(),time.process_time()


def main(root,dest):
    from common import run,cv2,photos,core,live,np,BASE
    from schedule import solve
    from analyze import weights
    cv2.setNumThreads(1)
    run.prepare(root)
    run.setup(root)
    readers=[e.text_rec for e in run.engines]
    dest.mkdir(exist_ok=False)
    (dest/'host.json').write_text(json.dumps(environment(readers),indent=2)+'\n')
    data=json.loads((BASE/'results/doc_scores.json').read_bytes())
    cases=[]
    products=[]
    for row,crop in photos(root):
        s=data[row['unit']]['primary']
        if not s['disagree']: continue
        texts=[core.norm_text(r([crop])[0][0][0]) for r in readers]
        assert texts[0]!=texts[1]
        cases.append((crop,texts))
        products.append(s['old']['t4']*(1-s['new']['t4']))
    assert len(cases)==503
    expected=weights(products,101)
    print('Queue ready',orders(),flush=True)
    with (dest/'runs.jsonl').open('x') as log:
        for rnd,order in enumerate(orders(),1):
            for slot,policy in enumerate(order,1):
                pilots=[]
                for reader in readers:
                    for crop,_ in cases[:8]: reader([crop])
                    t=clocks()
                    for crop,_ in cases[:24]: reader([crop])
                    pilots.append([(v-u)/24 for u,v in zip(t,clocks())])
                ratio=pilots[1][0]/pilots[0][0]
                print('start',rnd,slot,policy,pilots,flush=True)
                t=clocks()
                streams=[[live.progressive(crop,r,txt) for r,txt in zip(readers,texts)]
                         for crop,texts in cases]
                w,c=solve(streams,101,policy,ratio)
                wall,cpu=[v-u for u,v in zip(t,clocks())]
                assert np.array_equal(w,expected)
                rec=dict(round=rnd,slot=slot,policy=policy,pilot=pilots,wall=wall,cpu=cpu,
                         calls=c,exact=len(w),weights=w.tolist())
                print(json.dumps(rec,allow_nan=False),file=log,flush=True)
                print('done',rnd,slot,policy,wall,cpu,c,flush=True)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    main(*map(Path,sys.argv[1:]))
