"""Acquire numeric validation scores for a fresh, independent-of-test rank transform."""
from common import run,core,photos,Path,sys,HERE,BASE,json,valid,np
from time import perf_counter


def generate(root,dest):
    test=run.roster(root/'test.json')
    assert len(test)==1800
    val=valid.roster(root)
    rows=json.loads((HERE/'valid.json').read_bytes())
    scenes={}
    groups=[[scenes.setdefault(r['scene'],len(scenes)) for r in panel] for panel in (val,test)]
    assert len(set(groups[0])&set(groups[1]))==433
    assert not any(set(a[k] for a in val)&set(a[k] for a in test) for k in ('key','file','truth'))
    with (dest/'scene_groups.json').open('w') as f:
        print(json.dumps(groups,separators=(',',':')),file=f)
    run.prepare(root)
    run.setup(root)
    readers=[e.text_rec for e in run.engines]
    path=dest/'dev.jsonl'
    start=0
    if path.exists():
        for i,line in enumerate(path.read_text().splitlines()):
            assert i==json.loads(line)['i']
            start=i+1
    with path.open('a') as log:
        for i,(meta,crop) in enumerate(photos(root,'valid')):
            if i<start:continue
            assert meta['unit']==i==rows[i]['i']
            truth=core.norm_text(meta['truth'])
            vals=[]
            for k,rec in zip((1,3),readers):
                begin=perf_counter()
                base,x=run.read(rec,crop)
                old=rows[i]['r'][k]
                assert (base==truth)==old['ok'] and abs(x['conf']-old['conf'])<1e-6
                run.probe(rec,crop,base,x)
                vals.append(dict(conf=x['conf'],t2=x['t2'],t4=x['t4'],ok=int(base==truth),
                                 calls=x['probes'],elapsed=perf_counter()-begin))
            print(json.dumps(dict(i=i,readers=vals),allow_nan=False,separators=(',',':')),file=log,flush=True)
            if (i+1)%100==0:print(i+1,flush=True)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    generate(*map(Path,sys.argv[1:]))
