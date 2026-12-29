"""Post-hoc DocXPand v4 to v5 comparison, separate from the frozen v12 ZIP."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import json
import sys

ART = next(p/'reviewer_artifact_v12' for p in Path(__file__).resolve().parents if (p/'reviewer_artifact_v12/run.py').is_file())
sys.path.insert(0,str(ART))
import run
from analyze import review,changes


def select(root):
    run.setup(root)
    assert list(run.replay.WEIGHTS)==['3','4']
    run.engines = [run.control[1],run.engines[0]]


def main(root):
    run.prepare(root)
    refs = run.roster(root/'test.json')
    pins = json.loads((ART/'images.json').read_bytes())
    previous = json.loads((ART/'results/doc_scores.json').read_bytes())
    tasks = [(root,dict(x,control=False),pin) for x,pin in zip(refs,pins,strict=True)]
    assert len(tasks)==1800
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn'),initializer=select,initargs=(root,)) as pool:
        with (root/'doc45.jsonl').open('x') as out:
            for i,(row,ref) in enumerate(zip(pool.map(run.doc,tasks),previous,strict=True)):
                assert row['unit']==ref['unit']==i
                assert all(row[k]==ref[k] for k in ('template','scene','outside'))
                r,p = row['primary'],ref['primary']
                assert r['ok'][1]==p['ok'][0]
                assert all(r['new'][k]==p['old'][k] for k in ('conf','margin','entropy','minimum','gini'))
                print(json.dumps(r,allow_nan=False),file=out,flush=True)
                if (i+1)%200==0:
                    print(i+1,flush=True)
    data = list(map(json.loads,(root/'doc45.jsonl').read_bytes().splitlines()))
    print(json.dumps(dict(changes=changes(data),review=review(data)),indent=2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
