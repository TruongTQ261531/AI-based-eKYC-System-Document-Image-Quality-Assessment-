"""Replay the 12 serial S35 decisions and rescore T2 from numeric observations."""
from stats13 import BASE,HERE,read,save,weights,np,metrics
from analyze import engine_prefixes
from schedule import solve
from sequential import POLICIES,orders,SEED
from sensitivity import depths


def summarize(values):
    assert len(values)==3 and all(x>0 and np.isfinite(x) for x in values)
    return [np.median(values),min(values),max(values)]


def benchmark(machine,records):
    assert machine['lanes']==machine['intra']==machine['inter']==machine['opencv_threads']==1
    assert machine['affinity']==1 and machine['seed']==SEED and machine['warmup']==8 and machine['pilot']==24
    assert machine['provider']=='CPU'
    plan=[(rnd,slot,p) for rnd,order in enumerate(orders(),1) for slot,p in enumerate(order,1)]
    assert plan==[(r['round'],r['slot'],r['policy']) for r in records]
    cases=[r['primary'] for r in read(BASE/'results/doc_scores.json') if r['primary']['disagree']]
    expected=weights([r['old']['t4']*(1-r['new']['t4']) for r in cases],101)
    for r in records:
        pilots=np.asarray(r['pilot'])
        assert pilots.shape==(2,2) and np.all(np.isfinite(pilots)) and np.all(pilots>0)
        streams=[[engine_prefixes(c[key]) for key in ('old','new')] for c in cases]
        w,calls=solve(streams,101,r['policy'],pilots[1,0]/pilots[0,0])
        assert calls==r['calls'] and r['exact']==len(w)==503
        assert np.array_equal(w,expected) and np.array_equal(w,r['weights'])
    result={}
    for key in POLICIES:
        part=[r for r in records if r['policy']==key]
        result[key]=dict(wall=summarize([r['wall'] for r in part]),
                         cpu=summarize([r['cpu'] for r in part]),
                         calls=[r['calls'] for r in part],
                         ratios=[r['pilot'][1][0]/r['pilot'][0][0] for r in part])
    return result


def depth_report(small):
    test=read(HERE/'test.json')
    answers={}
    comparisons=read(HERE/'comparisons.json')
    for j,name in enumerate(['45','5S','5M']):
        q=[r for r in test if r['pairs'][j][0]]
        y=np.array([r['r'][int(j>0)]['ok'] for r in q])
        if j==1:
            assert len(q)==476 and sum(y)==21
            assert [r['i'] for r in small]==[r['i'] for r in q]
            a,b=np.asarray([r['t2'] for r in small]).T
            for r in small:
                assert len(r['seconds'])==2 and min(r['seconds'])>0
                assert len(r['calls'])==2 and set(r['calls'])<={1,7}
                for t,c in zip(r['t2'],r['calls']):
                    assert 0<=t<=1 and (c!=1 or t==0)
            # Cross-check v5 on the intersection with the archived v5/Medium queue.
            lookup={r['unit']:r['primary']['old']['t2'] for r in read(BASE/'results/doc_scores.json')
                    if r['primary']['disagree']}
            overlap=[abs(r['t2'][0]-lookup[r['i']]) for r in small if r['i'] in lookup]
            assert max(overlap)<1e-10
            check=dict(overlap=len(overlap),seconds=np.sum([r['seconds'] for r in small],axis=0).tolist(),
                       calls=np.sum([r['calls'] for r in small],axis=0).tolist())
        else:
            a,b=depths(j)
        assert len(a)==len(q)
        answers[name]=dict(incumbent=metrics(y,a),joint=metrics(y,a*(1-b)))
        if j!=1:
            for k,val in answers[name]['joint'].items():
                np.testing.assert_allclose(val,read(HERE/'diagnostics.json')['t2'][name][k],atol=1e-7)
        assert abs(sum(r['r'][k]['dt2'] for r in q for k in [(0,1),(1,2),(1,3)][j])
                   -comparisons[name]['test']['seconds']['dt2'])<1e-6
    return dict(scores=answers,repeat=check)


if __name__=='__main__':
    save('serial_summary',benchmark(read(HERE/'serial_host.json'),read(HERE/'serial_runs.json')))
    save('depth_summary',depth_report(read(HERE/'small_depth.json')))
