"""Post-hoc expanded S33. Nested audit of original scores before any refit."""
import csv
import io
from baselines import HERE, np, sys, read, save, TEMP, threshold, risk, calibration, PAIRS, NAMES, metrics

GRID = np.arange(2,41)/4
OLD = np.searchsorted(GRID,TEMP)
NAMES3 = ('v5','Small','Medium')


def emit(name, header, rows):
    s = io.StringIO()
    w = csv.writer(s,lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    path = HERE/name
    if '--write' in sys.argv:
        path.write_text(s.getvalue(),encoding='utf8')
    if path.read_text(encoding='utf8') != s.getvalue():
        raise ValueError(name)


def load(split, rows):
    data = read(HERE/('s33_'+split+'.json'))
    assert len(data)==len(rows)==1800
    arrays = []
    for k in range(3):
        parts = np.zeros((1800,len(GRID),2))
        for i,(idx,readers) in enumerate(data):
            assert idx==i==rows[i]['i'] and len(readers)==3
            old = rows[i]['r'][k+1]
            r=readers[k]
            assert (r is None)==old['empty']
            if r is None: continue
            n,values=r
            assert n>0 and np.shape(values)==(len(GRID),2)
            parts[i]=np.asarray(values)/n
        a,b = parts.transpose(2,0,1)
        recovered = a[:,OLD,None]+b[:,None,OLD]
        frozen = np.asarray([r['r'][k+1]['ts'] for r in rows])
        np.testing.assert_allclose(recovered.reshape(1800,-1),frozen,rtol=0,atol=1e-12)
        arrays.append((a,b))
    return arrays


def fit(parts, labels):
    a,b = parts
    scores = np.clip(a[:,:,None]+b[:,None,:],1e-7,1-1e-7)
    loss = -np.where(labels[:,None,None],np.log(scores),np.log1p(-scores)).mean(0)
    g = int(loss.diagonal().argmin())
    early,late = np.unravel_index(loss.argmin(),loss.shape)
    return [(g,g),(early,late)],loss


def select(parts, pair):
    return parts[0][:,pair[0]]+parts[1][:,pair[1]]


def run():
    train, test = (read(HERE/(s+'.json')) for s in ('valid','test'))
    valid=load('valid',train)
    truth=lambda rows,k:np.asarray([r['r'][k+1]['ok'] for r in rows],bool)
    models={}
    surface=[]
    for k,name in enumerate(NAMES3):
        pairs,loss=fit(valid[k],truth(train,k))
        models[name]=dict(temps=[[GRID[i],GRID[j]] for i,j in pairs],
                          nll=[loss[t] for t in pairs])
        for (i,j),v in np.ndenumerate(loss):
            surface.append([name,GRID[i],GRID[j],f'{v:.10f}'])
    emit('S33_loss.csv',['reader','early','late','validation_log_loss'],surface)
    held=load('test',test)
    group=np.asarray([r['g'] for r in test])
    policies={}
    output=[]
    for k,name in enumerate(NAMES3[1:],1):
        y=truth(test,k)
        masks={}
        calibration(train,test,k,decisions=masks)
        policies[name]={}
        for idx,key in enumerate(['wide_global','wide_two']):
            def scores(data,j):
                ts=models[NAMES3[j]]['temps'][idx]
                return select(data[j],np.searchsorted(GRID,ts))
            cut=threshold(scores(valid,0),truth(train,0))
            v=scores(held,k)
            masks[key]=v>=cut
            policies[name][key]=dict(cut=cut,**risk(masks[key],y,group))
        output.extend([name,r['i'],r['g'],int(y[i]),*[int(m[i]) for m in masks.values()]]
                      for i,r in enumerate(test))
    emit('S33_decisions.csv',['candidate','field','layout','correct',*masks],output)
    save('s33_extended',dict(fits=models,policies=policies))
    geometry=[]
    comp=read(HERE/'comparisons.json')
    for j,(a,b) in enumerate(PAIRS):
        q=[r for r in test if r['pairs'][j][0]]
        hits=[]
        values=[]
        for r in q:
            x,y=r['r'][a],r['r'][b]
            score=x['geo']*(1-y['geo'])
            hit=int(x['ok'] and not y['ok'])
            geometry.append([NAMES[j],r['i'],r['g'],hit,x['geo'],y['geo'],score,x['dg'],y['dg']])
            hits.append(hit)
            values.append(score)
        for key,val in metrics(hits,values).items():
            np.testing.assert_allclose(val,comp[NAMES[j]]['test']['rules']['joint_geo'][key],atol=1e-7)
    emit('S34_geometry.csv',['pair','field','layout','regression','old_fraction','new_fraction','joint','old_seconds','new_seconds'],geometry)
    forced=read(HERE/'forced.json')
    output=[]
    for corpus in ['doc','midv']:
        for width,blocks in [(320,read(HERE/(corpus+'pad.json'))),(480,[forced[corpus]])]:
            for block,readers in enumerate(blocks):
                for engine,contrasts in zip(('v5','Medium'),readers,strict=True):
                    for contrast,records in zip(('AB','AC','CB'),contrasts,strict=True):
                        for slot,(changed,diff) in enumerate(records):
                            output.append([corpus,width,block,slot,engine,contrast,int(changed),diff])
    emit('S31_width.csv',['corpus','width_BC','block','slot','reader','contrast','changed_string','abs_delta_t4'],output)


if __name__=='__main__':
    run()
