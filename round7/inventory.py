"""Rebuild paired review counts from released field scores, without OCR."""
import csv
import io
import json
import sys

from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'round2'))
import audit as a
sys.path.insert(0,str(ROOT/'revision13'))
from stats13 import D45

FIXED=('H2','H4','Joint2','Joint4')
ORDER=('OldConf',*FIXED,'GRC5','Gate50','S19c')


def hit(scores,y,k):
    # Uniform random order within the cutoff tie.
    if not np.isfinite(scores).all() or not 0<k<=len(y):
        raise ValueError('missing score or impossible budget')
    edge=sorted(scores,reverse=True)[k-1]
    above=scores>edge
    tied=scores==edge
    return float(y[above].sum()+y[tied].mean()*(k-above.sum()))


def spreadsheet(name):
    with (a.OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def matrix():
    records=a.read(a.V/'test.json')
    source={"45":[r for r in a.read(D45/"scores.json") if r["disagree"]]}
    source['5M']=[r['primary'] for r in a.read(a.BASE/'doc_scores.json') if r['primary']['disagree']]
    source['5S']=a.read(a.V/'small_depth.json')
    frozen={(r['pair'],r['method']):r for r in a.read(a.D/'queues.json') if r['mask']=='full'}
    methods={(r['queue'],r['method']):float(r['hits']) for r in spreadsheet('methods')}
    for name,_,rows in a.queues():
        arr=np.array(rows,float)
        y=arr[:,1]*(1-arr[:,2])
        n=len(y)
        k=round(n/5)
        x=arr[:,3]
        scores={'OldConf':x,'H4':arr[:,5],'Joint4':arr[:,5]*(1-arr[:,6])}
        family,pair,*rest=name.split('_')
        if family=='reuse':
            scores.update(H2=arr[:,10],Joint2=arr[:,9])
        if family=='doc' and pair in source:
            j=['45','5S','5M'].index(pair)
            u,v=[(0,1),(1,2),(1,3)][j]
            eligible=[r for r in records if r['pairs'][j][0]]
            assert len(eligible)==len(source[pair])==n
            if pair=='5S':
                assert [r['i'] for r in eligible]==[r['i'] for r in source[pair]]
                h,b=np.array([r['t2'] for r in source[pair]]).T
            else:
                for r,s in zip(eligible,source[pair]):
                    assert all(abs(r['r'][m]['conf']-s[t]['conf'])<2e-6 for m,t in [(u,'old'),(v,'new')])
                h,b=np.array([[r['old']['t2'],r['new']['t2']] for r in source[pair]]).T
            for i,r in enumerate(eligible):
                assert [int(r['r'][m]['ok']) for m in [u,v]]==arr[i,1:3].tolist()
                assert abs(r['r'][u]['t4']-arr[i,5])<1e-7
            geo=np.array([r['r'][u]['geo']*(1-r['r'][v]['geo']) for r in eligible])
            scores.update(H2=h,Joint2=h*(1-b),GRC5=geo)
        hits={m:hit(t,y,k) for m,t in scores.items()}
        order=np.argsort(-x,kind='stable')
        for m,keep in [('Gate50',order[:(n+1)//2]),('S19c',np.where(x>=x[order[2*k-1]])[0])]:
            hits[m]=hit(scores['Joint4'][keep],y[keep],k)
        for m,hits_m in hits.items():
            key={'Joint2':'JointT2','Joint4':'JointT4','H2':'OldH_T2','H4':'OldH_T4'}.get(m,m)
            if (name,key) in methods:
                assert abs(hits_m-methods[name,key])<1e-7,(name,m)
            if family=='doc' and pair in source and m in ['Joint2','Joint4','GRC5']:
                key={'Joint2':'joint_t2','Joint4':'joint_t4','GRC5':'joint_geo'}[m]
                assert abs(hits_m-frozen[pair,key]['hits'])<1e-7
        yield dict(queue=name,Q=n,R=int(y.sum()),k=k,**{m:round(hits[m],9) if m in hits else '' for m in ORDER})


def summary(rows):
    core=[x for x in rows if not x['queue'].startswith('fact_')]
    fixed=[x for x in core if x['H2']!='']
    def counts(subset,methods):
        pairs=[(r[m],r['OldConf']) for r in subset for m in methods if r[m]!='']
        return dict(n=len(pairs),loss=sum(h<c for h,c in pairs),tie=sum(h==c for h,c in pairs),gain=sum(h>c for h,c in pairs))
    return dict(joint4=counts(core,['Joint4']),joint_hits=sum(r['Joint4'] for r in core),
                old_hits=sum(r['OldConf'] for r in core),fixed=counts(fixed,FIXED),
                fixed_plus_geo=counts(fixed,(*FIXED,'GRC5')),all_depths=counts(core,FIXED),
                by_method={m:counts(core,[m]) for m in ORDER[1:]},
                factorial_joint4=counts(rows[7:],['Joint4']))


def outputs():
    rows=list(matrix())
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return {'matrix.csv':buf.getvalue(),'contrast.json':json.dumps(summary(rows),indent=2)+'\n'}


if __name__=='__main__':
    for name,data in outputs().items():
        (HERE/name).write_text(data)
        print(data)
