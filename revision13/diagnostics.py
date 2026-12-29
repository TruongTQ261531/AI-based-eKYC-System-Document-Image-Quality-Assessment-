"""Verify the paired interventions and the timed schedules from numeric returns."""
import csv
from stats13 import *
from analyze import engine_prefixes
from schedule import solve


def h12():
    with (HERE/'h12.csv').open() as f:
        unit=np.array([round(float(r['added_mean_ms']),2)/13 for r in csv.DictReader(f) if r['mode']=='T4'])
    assert len(unit)==2
    calls=read(BASE/'results/doc_summary.json')['queue']['calls']
    live=read(BASE/'results/live_all.json')
    assert calls['exact_weights'] and live['same_weights']
    result=dict(ms=unit.tolist(),ratio=unit[1]/unit[0])
    for name,c in [('full',calls['full']),('old',calls['lazy']),('trace',calls['progressive']),('online',live['progressive_extra_calls'])]:
        sec=unit@c/1000
        r=dict(calls=c,seconds=sec)
        if name in ('trace','online'):
            r.update(crossover=(calls['lazy'][0]-c[0])/(c[1]-calls['lazy'][1]),extra_pct=100*(sec/result['old']['seconds']-1))
        result[name]=r
    return result


def timed(records):
    assert len(records)==12
    result={}
    q=[x['primary'] for x in read(BASE/'results/doc_scores.json') if x['primary']['disagree']]
    expected=weights([r['old']['t4']*(1-r['new']['t4']) for r in q],101)
    lanes={tuple(r['order']) for r in records}
    assert len(lanes)==4
    for order in lanes:
        assert [r['policy'] for r in records if tuple(r['order'])==order]==list(order)
    for name in ('full','old','symmetric','cost'):
        rows=sorted([r for r in records if r['policy']==name],key=lambda r:r['order'].index(name))
        assert [r['order'].index(name) for r in rows]==[0,1,2]
        for r in rows:
            assert r['seconds']>0 and min(r['base_seconds'])>0
            ratio=r['base_seconds'][1]/r['base_seconds'][0]
            streams=[[engine_prefixes(x[key]) for key in ('old','new')] for x in q]
            val,calls=solve(streams,101,name,ratio)
            assert r['exact']==len(val)==503 and np.array_equal(val,expected)
            assert r['calls']==calls
        secs=[r['seconds'] for r in rows]
        result[name]=dict(seconds=secs,median=np.median(secs),calls=[r['calls'] for r in rows],
                          ratio=[r['base_seconds'][1]/r['base_seconds'][0] for r in rows])
    return result


def padding(blocks):
    assert len(blocks) in (1,3,9)
    a=np.asarray(blocks)
    assert a.shape==(len(blocks),2,3,32,2)
    assert set(np.unique(a[...,0]))<={0,1} and np.all((0<=a)&(a<=1))
    assert np.all(a.sum(2)+1e-10>=2*a.max(2))
    result={}
    for k,engine in enumerate(('5','M')):
        result[engine]={}
        for j,contrast in enumerate(('batch','width','residual')):
            b=a[:,k,j].reshape(-1,2)
            dif=b[:,1]
            d=dif[dif>1e-7]
            result[engine][contrast]=dict(n=len(b),strings=int(b[:,0].sum()),changed=len(d),
                quantiles=np.quantile(d,[0,.5,.95,1]).tolist() if len(d) else None,
                histogram=np.histogram(d,[1e-7,.01,.05,.1,.25,.5,1.])[0].tolist())
    return result


def depth():
    results={}
    for key,rows in [('45',read(D45/'scores.json')),('5M',[r['primary'] for r in read(BASE/'results/doc_scores.json')])]:
        q=[r for r in rows if r['disagree']]
        y=[r['ok'][0] for r in q]
        results[key]=metrics(y,[r['old']['t2']*(1-r['new']['t2']) for r in q])
    return results


if __name__=='__main__':
    doc=read(HERE/'docpad.json')
    assert [[r[0] for r in block] for block in doc]==read(HERE/'batch.json')
    widths=read(HERE/'widths.json')
    assert all(len(rows)==n and np.all(np.array(rows)==320) for rows,n in ((widths['doc'],9),(widths['midv'],3)))
    force=read(HERE/'forced.json')
    save('diagnostics',dict(wide_doc=padding([force['doc']]),wide_midv=padding([force['midv']]),h12=h12(),scheduler=timed(read(HERE/'schedule.json')),
                            doc=padding(doc),midv=padding(read(HERE/'midvpad.json')),t2=depth()))
