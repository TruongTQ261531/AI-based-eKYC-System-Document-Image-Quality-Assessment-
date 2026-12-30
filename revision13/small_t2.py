"""Read the fixed v5/Small disagreements and measure only the additional T2 reads."""
from common import Path,sys,core,cv2,photos,prepare,setup,run,json,HERE
from time import perf_counter


def replay(root,output):
    prepare(root)
    cv2.setNumThreads(1)
    a,b=setup(root)[1:3]
    rows=json.loads((HERE/'test.json').read_bytes())
    count=0
    with output.open('x') as stream:
        for row,img in photos(root):
            i=row['unit']
            entry=rows[i]
            if not entry['pairs'][1][0]:continue
            fields=[run.read(r,img) for r in (a,b)]
            assert fields[0][0]!=fields[1][0]
            record=dict(i=i,t2=[],seconds=[],calls=[])
            for k,(reader,(text,data)) in enumerate(zip((a,b),fields),1):
                old=entry['r'][k]
                assert text and abs(data['conf']-old['conf'])<1e-6
                calls=0
                def batch(images):
                    nonlocal calls
                    calls+=len(images)
                    return [(core.norm_text(v),float(c)) for v,c in reader(images)[0]]
                t=perf_counter()
                null=batch([core.make_null_canvas(img)])
                if null[0][0]==text:
                    score=0.
                else:
                    res=core.ab_codh_batch([img],batch,n_steps=2,base_outputs=[(text,data['conf'])])
                    score=float(core.null_anchor_scores([text],null,res['step_means'][2])[0][0])
                record['seconds'].append(perf_counter()-t)
                record['t2'].append(score)
                record['calls'].append(calls)
            print(json.dumps(record,allow_nan=False),file=stream,flush=True)
            count+=1
    assert count==476


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    replay(*map(Path,sys.argv[1:]))
