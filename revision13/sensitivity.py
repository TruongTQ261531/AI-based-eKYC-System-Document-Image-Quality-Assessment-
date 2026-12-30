"""Model, AP and layout sensitivities using only released field observations."""
import csv
from itertools import combinations
import numpy as np
from stats13 import HERE,BASE,D45,read,save,metrics
from baselines import NAMES,arrays,rules,fit,frozen,calibration,risk,threshold
import temperature as wide

FEATURES={'11':list(range(11)),'10':[i for i in range(11) if i!=2],'4':[0,3,8,9]}
PENALTIES=[0.01,0.1,1.,10.]
DROP=3
SHOWN=['conf','minimum','entropy','margin','gini','joint_conf','joint_entropy',
       'fusion','t4','joint_geo','joint_t2','joint_t4','geo']


def logits(x,params):
    mu,sd,b=params
    return (x-mu)/sd@b[1:]+b[0]


def choose(x,y,g):
    """Minimize per-observation held-out log loss across nine validation folds."""
    losses=[]
    for c in PENALTIES:
        z=np.zeros(len(g))
        for group in np.unique(g):
            train=g!=group
            z[~train]=logits(x[~train],fit(x[train],y[train],c))
        losses.append(float(np.mean(np.logaddexp(0,z)-y*z)))
    return PENALTIES[int(np.argmin(losses))],losses


def ablate(valid,test,j):
    rows,x,y=arrays(valid,j)
    groups=np.array([r['g'] for r in rows])
    assert len(set(groups))==9
    _,xt,yt=arrays(test,j)
    result={}
    for key,idx in FEATURES.items():
        train=x[:,idx]
        best,losses=choose(train,y,groups)
        v=dict(selected=best,cv_losses=losses,epv=sum(y)/len(idx),
               rank=np.linalg.matrix_rank(train-train.mean(0)))
        for name,c in [('fixed',1.),('tuned',best)]:
            coef=fit(train,y,c)
            v[name]=metrics(yt,logits(xt[:,idx],coef))
        result[key]=v
    return result


def old_block_ap(y,x):
    """Previous estimator, retained only to audit changes in S32 and S34."""
    order=np.argsort(-x,kind='stable')
    end=np.r_[np.where(np.diff(x[order]))[0],len(y)-1]
    tp=y[order].cumsum()[end]
    return float(tp/(end+1)@np.diff(np.r_[0,tp])/y.sum())


def depths(j):
    assert j in (0,2)
    source=read(D45/'scores.json') if j==0 else [r['primary'] for r in read(BASE/'results/doc_scores.json')]
    return np.array([[r['old']['t2'],r['new']['t2']] for r in source if r['disagree']]).T


def rank_check(valid,test,j):
    model,_=frozen(valid,j)
    q,y,s=rules(test,j,model)
    # Compare only cells previously present, not the newly measured Small T2 scores.
    if j!=1:
        a,b=depths(j)
        s['joint_t2']=a*(1-b)
    impact={k:[old_block_ap(y,s[k]),metrics(y,s[k])['ap']] for k in SHOWN if k in s}
    flips=[]
    for a,b in combinations(impact,2):
        if a=='geo' and b!='joint_geo' or b=='geo' and a!='joint_geo':continue
        diff=np.array(impact[a])-np.array(impact[b])
        if np.prod(diff)<0:flips.append([a,b])
    keep=np.array([row['g']!=DROP for row in q])
    clean=dict(q=int(keep.sum()),events=int(y[keep].sum()),
               budgets=[round(keep.sum()*i/10) for i in (1,2,3)],
               rules={name:metrics(y[keep],x[keep]) for name,x in s.items()})
    return dict(aps=impact,flips=flips,eight=clean,fits=ablate(valid,test,j))


def admission(valid,test):
    """Freeze all masks for test-only deletion, then exclude from both and refit."""
    with (HERE/'S33_decisions.csv').open() as stream:
        published=list(csv.DictReader(stream))
    retain=lambda panel:np.array([r['g']!=DROP for r in panel])
    tr,te=retain(valid),retain(test)
    data=[[tuple(x[mask] for x in parts) for parts in wide.load(name,panel)]
          for mask,name,panel in [(tr,'valid',valid),(te,'test',test)]]
    v,t=[[r for r in rows if r['g']!=DROP] for rows in (valid,test)]
    assert len(v)==len(t)==1600
    g=np.array([r['g'] for r in t])
    assert len(np.unique(g))==8
    models=[]
    for i,parts in enumerate(data[0]):
        y=np.array([r['r'][i+1]['ok'] for r in v],bool)
        models.append(wide.fit(parts,y)[0])
    result={}
    for j,name in enumerate(('Small','Medium'),1):
        selected=[r for r in published if r['candidate']==name]
        assert len(selected)==len(test)
        assert all((int(r['field']),int(r['layout']))==(i,test[i]['g']) for i,r in enumerate(selected))
        y=np.array([r['r'][j+1]['ok'] for r in t],bool)
        source=np.array([r['r'][1]['ok'] for r in v],bool)
        masks={}
        fit8=calibration(v,t,j,decisions=masks)
        cuts=[]
        for m,rule in enumerate(('wide_global','wide_two')):
            cut=threshold(wide.select(data[0][0],models[0][m]),source)
            cuts.append(cut)
            masks[rule]=wide.select(data[1][j],models[j][m])>=cut
        old={k:np.array([int(r[k]) for r in selected],bool)[te] for k in masks}
        summarize=lambda d:{k:risk(mask,y,g) for k,mask in d.items()}
        result[name]=dict(test_only=summarize(old),both=summarize(masks),
                          refit=fit8,wide_cuts=cuts,wide_temps=wide.GRID[np.array(models)].tolist())
    return result


def main():
    valid,test=[read(HERE/(n+'.json')) for n in ('valid','test')]
    assert read(BASE/'results/doc_scores.json')[200*DROP]['template']=='ID_CARD_TD2_B'
    assert all(i==r['i'] and r['g']==i//200 for rows in [valid,test] for i,r in enumerate(rows))
    rankings={name:rank_check(valid,test,j) for j,name in enumerate(NAMES)}
    save('sensitivity',dict(ranking=rankings,admission=admission(valid,test)))


if __name__=='__main__':
    main()
