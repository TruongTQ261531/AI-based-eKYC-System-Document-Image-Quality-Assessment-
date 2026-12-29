"""Replay the two frozen readers on all enrolled XFUND rectangles."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing as mp
import sys
import os

for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from cohort import HERE, sha
import run
from inputs import check_models


def setup(root):
    run.cv2.setNumThreads(1)
    check_models(root)
    run.engines = [run.RapidOCR(rec_model_path=str(root/fn),rec_batch_num=1,
        intra_op_num_threads=1,inter_op_num_threads=1,
        **(dict(rec_keys_path=str(root/'keys.txt'),rec_img_shape=[3,48,320]) if i else {}))
        for i,fn in enumerate(('v5.onnx','med.onnx'))]
    assert [len(e.text_rec.postprocess_op.character) for e in run.engines]==[504,18710]


def infer(args):
    work,i,(page,text,digest) = args
    im = run.cv2.imread(str(work/'cache'/f'{i}.png'))
    assert im is not None and sha(im.tobytes())==digest
    assert text==run.core.norm_text(text)
    x = run.evaluate(im,text,probes='queue')
    return dict(i=i,page=page,**x)


def main(work,models):
    rows = json.loads((work/'private.json').read_bytes())
    record = json.loads((HERE/'roster.json').read_bytes())
    assert sha(json.dumps(rows,ensure_ascii=True).encode())==record['roster']
    check_models(models,'--fetch' in sys.argv)
    keys = run.yaml.safe_load((models/'med.yml').read_bytes())['PostProcess']['character_dict']
    (models/'keys.txt').write_bytes(('\n'.join(keys)+'\n').encode())
    path = work/'progress.jsonl'
    start = 0
    if path.exists():
        for line in path.read_bytes().splitlines():
            x = json.loads(line)
            assert x['i']==start and x['page']==rows[start][0]
            start+=1
    tasks = ((work,i,rows[i]) for i in range(start,len(rows)))
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn'),initializer=setup,
                             initargs=(models,)) as pool,path.open('a') as f:
        for x in pool.map(infer,tasks):
            print(json.dumps(x,allow_nan=False),file=f,flush=True)
            if (x['i']+1)%100==0:
                print(x['i']+1,len(rows),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
