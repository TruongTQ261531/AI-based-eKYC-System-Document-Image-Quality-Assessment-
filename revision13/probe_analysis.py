"""Replay new numeric perturbation traces, admission fits and paired document checks."""
from baselines import HERE, BASE, read, save, np, metrics, threshold, sys, json, weights
from probe_scores import audit_reader
from temperature import emit
from scipy.stats import rankdata
from pathlib import Path
sys.path.insert(0,str(BASE/'src'))
from codh_core import streaming_ecdf_hybrid


def auc(ok,score):
    y=np.asarray(ok,bool)
    n=y.sum()
    if n==0 or n==len(y):return None
    return (rankdata(score)[y].sum()-n*(n+1)/2)/(n*(len(y)-n))


def midrank(values,points):
    ref=np.sort(values)
    return (np.searchsorted(ref,points)+np.searchsorted(ref,points,side='right'))/(2*len(ref))


def read_traces(trace,rows,mid):
    values=[]
    flags=[]
    for i,p in enumerate(trace):
        assert set(p)=={'i','readers','elapsed'} and p['i']==i and len(p['readers'])==2
        assert np.isfinite(p['elapsed']) and p['elapsed']>0
        scores=[]
        bad=[]
        for u,r in enumerate(p['readers']):
            if i<72:
                obs=mid[48+2*i]
                assert obs['arm']=='window' and obs['unit']==i//2+12 and obs['split']=='test'
                old=dict(**obs[['old','new'][u]],ok=obs['ok'][u])
                assert r['fold']==obs['fold'][u] and r['checksum'] is None
            else:
                old=rows[i-72]['r'][1+2*u]
            s,violations=audit_reader(r,old)
            scores.append(s)
            bad.append(violations)
        values.append(scores)
        flags.append(bad)
    return values,np.array(flags,bool)


def validation(dev,valid,test,values):
    assert len(dev)==len(valid)==len(test)==len(values)==1800
    fits=[]
    ranks=[]
    for k,j in enumerate((1,3)):
        for i,(record,row) in enumerate(zip(dev,valid)):
            assert set(record)=={'i','readers'} and record['i']==row['i']==i and len(record['readers'])==2
            r=record['readers'][k]
            assert set(r)=={'ok','conf','t2','t4','elapsed','calls'}
            assert np.isfinite(r['elapsed']) and r['elapsed']>0
            assert r['calls']==(1 if row['r'][j]['empty'] else 13)
            assert r['ok']==row['r'][j]['ok'] and abs(r['conf']-row['r'][j]['conf'])<1e-6
            assert all(0<=r[key]<=1 for key in ('conf','t2','t4'))
        refs=lambda key:np.asarray([r['readers'][k][key] for r in dev])
        c,h=refs('conf'),refs('t4')
        x,z=[np.asarray([r[k][key] for r in values]) for key in ('native','T4')]
        fc,fh=midrank(c,x),midrank(h,z)
        hybrid=streaming_ecdf_hybrid(h,c,z,x)
        np.testing.assert_array_equal(hybrid,(fh+fc)/2)
        for i,v in enumerate(hybrid):
            values[i][k]['hybrid']=v
            ranks.append([k,i,c[i],h[i],x[i],z[i],fc[i],fh[i],v])
        y=refs('ok').astype(bool)
        cut=threshold(c,y)
        mask=c>=cut
        ok=np.asarray([r['r'][j]['ok'] for r in test],bool)
        fits.append(dict(cut=cut,dev=[int(mask.sum()),int((mask&~y).sum())],
                         test=[int((x>=cut).sum()),int(((x>=cut)&~ok).sum())],
                         transfer=[int((x>=fits[0]['cut']).sum()),int(((x>=fits[0]['cut'])&~ok).sum())] if k else None,
                         calls=refs('calls').sum()))
    emit('field_ranks.csv',['reader','index','valid_conf','valid_t4','test_conf','test_t4','cdf_conf','cdf_t4','hybrid'],ranks)
    raw=read(HERE/'comparisons.json')['5M']['calibration']['policies']['raw']
    assert fits[1]['transfer']==[raw['n'],raw['errors']]
    return fits


def summarize(values,flags,truth):
    y=np.asarray(truth,bool)
    assert y.shape==(len(values),2) and flags.shape==(len(values),2,3)
    union=np.any(flags,axis=2)
    defs={}
    for key in values[0][0]:
        x=np.array([[s[key] for s in r] for r in values])
        defs[key]=dict(auc=[auc(y[:,k],x[:,k]) for k in range(2)])
    return dict(n=len(y),correct=y.sum(0).tolist(),axes=flags.sum(0).tolist(),any=union.sum(0).tolist(),
                either=union.any(axis=1).sum(),scores=defs)


def queue(values,flags,test,doc):
    changed=np.array([r['pairs'][2][0] for r in test],bool)
    events=np.array([r['r'][1]['ok'] and not r['r'][3]['ok'] for r in test],bool)
    assert changed.sum()==503 and events.sum()==49 and np.all(changed|~events)
    any_bad=flags.any(axis=(1,2))
    repairs=np.array([not r['r'][1]['ok'] and r['r'][3]['ok'] for r in test],bool)
    double=changed&~(events|repairs)
    clipped_layout=np.array([r['g']==3 for r in test])
    assert repairs.sum()==204 and double.sum()==250
    out={}
    for key in doc['scores']:
        a,b=np.array([[s[key] for s in r] for r in values]).T
        # Keep incumbent-only and both-reader rules distinct, including native baselines.
        for prefix,x in [('old_',a),('joint_',a*(1-b))]:
            doc['scores'][key][prefix[:-1]]=metrics(events[changed],x[changed])
            w=weights(x[changed],101)
            counts=[w@v[changed] for v in (events,repairs,double,clipped_layout)]
            assert abs(sum(counts[:3])-101)<1e-8
            doc['scores'][key][prefix[:-1]]['composition']=counts
            kept=changed&~clipped_layout
            assert kept.sum()==309 and events[kept].sum()==48
            doc['scores'][key][prefix[:-1]]['omit']=[weights(x[kept],k)@events[kept] for k in (101,62)]
            if key in ('T4','grid48','prefix','tta_mean','native','entropy'):
                keep=changed&~any_bad
                if keep.any():out[prefix+key]=metrics(events[keep],x[keep])
    doc.update(affected_changes=any_bad[changed].sum(),affected_events=any_bad[events].sum(),without_recoveries=out)
    frozen=read(HERE/'comparisons.json')['5M']['test']['rules']
    for name,key in [('conf','native'),('entropy','entropy'),('t4','T4')]:
        for label,prefix in [('old',''),('joint','joint_')]:
            for metric in ('hits','ap','recall'):
                np.testing.assert_allclose(doc['scores'][key][label][metric],frozen[prefix+name][metric],atol=1e-7,rtol=0)


def passport(rows,probes):
    assert len(rows)==144
    for i,(v,k,raw,fold,usable,valid,agree,match) in enumerate(rows):
        assert i==v*2+k and all(type(x) is int and x in (0,1) for x in rows[i][2:])
        assert usable>=valid>=max(agree,match)
        if agree:assert match==fold
        if match:assert agree==fold
        r=probes[v]['readers'][k]
        assert raw==r['ok'] and fold==r['fold']
    out=[]
    for k in range(2):
        for m in range(2):
            a=np.array(rows[2*m+k::4])[:,2:]
            raw,fold,usable,valid,agree,match=a.T
            out.append(dict(reader=k,mode=m,n=len(a),correct=raw.sum(),fold=fold.sum(),
                            usable=usable.sum(),valid=valid.sum(),agree=agree.sum(),right=match.sum(),
                            wrong_pass=((1-fold)*agree).sum(),lost=(fold*(1-agree)).sum()))
    return out


def oracle(trace):
    out=[]
    for k in range(2):
        sub=[p['readers'][k] for p in trace if p['readers'][k]['checksum'] is not None]
        assert all(r['checksum']>=r['fold'] for r in sub)
        out.append(dict(n=len(sub),raw_errors=sum(1-r['ok'] for r in sub),
                        fold_errors=sum(1-r['fold'] for r in sub),
                        passed_wrong=sum(r['checksum']-r['fold'] for r in sub)))
    assert out[0]['n']==out[1]['n']
    return out


def analyze():
    test,valid,dev,probes,lines=(read(HERE/(s+'.json')) for s in ('test','valid','dev','probes','passport'))
    assert len(probes)==1872
    mid=read(BASE/'results/midv_scores.json')
    values,flags=read_traces(probes,test,mid)
    fits=validation(dev,valid,test,values[72:])
    truth=[[r['ok'] for r in p['readers']] for p in probes]
    doc=summarize(values[72:],flags[72:],truth[72:])
    queue(values[72:],flags[72:],test,doc)
    paired=[summarize(values[m:72:2],flags[m:72:2],truth[m:72:2]) for m in (0,1)]
    paired.append(summarize(values[:72],flags[:72],truth[:72]))
    return dict(doc=doc,paired=paired,passport=passport(lines,probes),oracle=oracle(probes[72:]),fits=fits)


def ingest(path):
    assert read(path/'scene_groups.json')==read(HERE/'scene_groups.json')
    for stem,n in [('dev',1800),('probes',1872)]:
        data=[json.loads(line) for line in (path/(stem+'.jsonl')).read_text().splitlines()]
        assert len(data)==n
        (HERE/(stem+'.json')).write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
    assert read(path/'passport.json')==read(HERE/'passport.json')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if '--ingest' in sys.argv:
        assert '--write' in sys.argv
        ingest(Path(sys.argv[sys.argv.index('--ingest')+1]))
    save('probe_summary',analyze())
