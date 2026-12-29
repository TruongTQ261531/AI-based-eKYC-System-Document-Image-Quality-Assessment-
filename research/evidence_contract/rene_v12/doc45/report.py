"""Analyze the optional v4 to v5 experiment, independently checking the v5 measurements."""
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ART = next(p/'reviewer_artifact_v12' for p in HERE.parents if (p/'reviewer_artifact_v12/analyze.py').is_file())
sys.path.insert(0,str(ART))
from analyze import review,changes


def check(data,refs):
    assert len(data)==len(refs)==1800
    for row,ref in zip(data,refs,strict=True):
        assert set(row)=={'old','new','ok','fold','empty','disagree','fold_disagree'}
        assert all(type(x) is bool for x in [*row['ok'],*row['fold'],*row['empty'],row['disagree'],row['fold_disagree']])
        for channel in (row['old'],row['new']):
            assert set(channel)==({'conf','entropy','margin','minimum','gini'} |
                   ({'t2','t4','lower','null_stop','probes'} if row['disagree'] else set()))
            for x in channel.values():
                assert all(type(v) in (float,int,bool) and np.isfinite(v) for v in (x if isinstance(x,list) else [x]))
        assert row['ok'][1]==ref['primary']['ok'][0]
        assert all(row['new'][k]==ref['primary']['old'][k] for k in ('conf','entropy','minimum','margin','gini'))


def panel(rows):
    stats = changes(rows)['ok']
    result = review(rows)
    # Independent rank expansion on each boundary tie.
    q = [x for x in rows if x['disagree']]
    k = max(1,round(.2*len(q)))
    assert k==result['reviews']
    y = np.array([x['ok'][0] and not x['ok'][1] for x in q])
    assert y.sum()==result['regressions']==stats['regressions']
    a,b,c,h = np.array([(r['old']['t4'],r['new']['t4'],r['old']['conf'],r['old']['entropy']) for r in q]).T
    for score,method,j in [(a*(1-b),'t4',2),(a,'t4',0),(c,'conf',0),(1-h,'entropy',0)]:
        value = sum(max(0,min(1,(k-sum(score>s))/sum(score==s))) for s in score[y])
        assert abs(result['hits'][method][j]-value)<.000051
    return dict(stats=stats,queue=result)


def summarize(data,refs):
    check(data,refs)
    cells = sorted({x['template'] for x in refs})
    assert len(cells)==9
    out = dict(all=panel(data))
    for i,cell in enumerate(cells):
        rows = [x for x,r in zip(data,refs) if r['template']!=cell]
        assert len(rows)==1600
        out[f'omit_{i+1}']=panel(rows)
    return out


def table(output):
    s = ''
    for name,value in output.items():
        q = value['queue']
        r = value['stats']
        h = q['hits']
        label = 'All layouts' if name=='all' else 'Omit '+name[-1]
        s += (f"{label} & {r['n']:,} & {r['old']:,} & {r['new']:,} & {q['n']} & {q['reviews']} & {q['regressions']} & "
              f"{h['conf'][0]:.1f} & {h['entropy'][0]:.1f} & {h['t4'][0]:.1f} & {h['t4'][2]:.1f}"+r'\\'+'\n')
    return s


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    ref = json.loads((ART/'results/doc_scores.json').read_bytes())
    data = json.loads((HERE/'scores.json').read_bytes())
    out = summarize(data,ref)
    if '--write' in sys.argv:
        (HERE/'summary.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
        (HERE/'rows.tex').write_text(table(out))
    assert out==json.loads((HERE/'summary.json').read_bytes())
    assert table(out)==(HERE/'rows.tex').read_text()
    print('Verified shared v5 outputs and ten DocXPand panels')
