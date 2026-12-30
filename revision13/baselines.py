"""Reference implementation for S32–S35. Only validation labels reach model fitting."""
from stats13 import *
PAIRS=[(0,1),(1,2),(1,3)]
NAMES=['45','5S','5M']
TEMP=[.5,.75,1.,1.25,1.5,2.,3.]


def fusion_features(row,j):
    i,k=PAIRS[j]
    a,b=row['r'][i],row['r'][k]
    return [a['conf'],b['conf'],a['conf']-b['conf'],
            a['entropy'],b['entropy'],a['margin'],b['margin'],a['minimum'],b['minimum'],*row['pairs'][j][1:]]


def arrays(rows,j):
    i,k=PAIRS[j]
    q=[r for r in rows if r['pairs'][j][0]]
    x=np.array([fusion_features(r,j) for r in q])
    y=np.array([int(r['r'][i]['ok'] and not r['r'][k]['ok']) for r in q])
    return q,x,y


def fit(x,y,C=1.):
    assert 0<sum(y)<len(y)
    mean=x.mean(0)
    sd=x.std(0)
    sd[sd<1e-10]=1
    z=np.column_stack([np.ones(len(y)),(x-mean)/sd])
    def obj(b):
        l=z@b
        return (np.logaddexp(0,l)-y*l).sum()+b[1:]@b[1:]/(2*C),z.T@(expit(l)-y)+np.r_[0,b[1:]/C]
    opt=minimize(obj,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options=dict(ftol=1e-12))
    assert opt.success
    return mean,sd,opt.x


def frozen(train,j):
    q,x,y=arrays(train,j)
    f=fit(x,y)
    group=np.array([r['g'] for r in q])
    cv=np.array([fit(x[group!=g],y[group!=g])[2][1:] for g in np.unique(group)])
    return f,dict(n=len(y),events=sum(y),coeff=f[2].tolist(),mean=f[0].tolist(),scale=f[1].tolist(),
                  sd=cv.std(0,ddof=1).tolist(),sign_consistency=(np.sign(cv)==np.sign(f[2][1:])).mean(0).tolist())


def rules(rows,j,model=None):
    q,x,y=arrays(rows,j)
    i,k=PAIRS[j]
    scores={}
    for key in ('conf','entropy','minimum','margin','gini','t4','geo'):
        a=np.array([r['r'][i][key] for r in q])
        b=np.array([r['r'][k][key] for r in q])
        if key in ('entropy','gini'):
            a,b=1-a,1-b
        scores[key]=a
        scores['joint_'+key]=a*(1-b)
    if model is not None:
        mu,sd,b=model
        scores['fusion']=(x-mu)/sd@b[1:]+b[0]
    return q,y,scores


def costs(q,j):
    a,b=PAIRS[j]
    return {key:sum(r['r'][k][key] for r in q for k in (a,b)) for key in ('dg','dt2','dt4','base')}


def summary(rows,j,model):
    i,k=PAIRS[j]
    q,y,s=rules(rows,j,model)
    stats=census([dict(ok=[r['r'][i]['ok'],r['r'][k]['ok']],disagree=r['pairs'][j][0]) for r in rows])
    assert stats['q']==len(q) and stats['events']==y.sum()
    return dict(**stats,rules={key:metrics(y,x) for key,x in s.items()},seconds=costs(q,j))


def nll(train,k):
    x=np.clip(np.array([r['r'][k]['ts'] for r in train]),1e-7,1-1e-7)
    y=np.array([r['r'][k]['ok'] for r in train])[:,None]
    loss=-np.mean(np.where(y,np.log(x),np.log1p(-x)),0).reshape(7,7)
    return int(loss.diagonal().argmin()*8),int(loss.argmin())


def threshold(x,y):
    desc=np.argsort(-x)
    e=np.cumsum(~y[desc])
    n=np.arange(1,len(x)+1)
    mask=np.r_[np.diff(x[desc])!=0,True]&(n>=12)&(e<=.05*n)
    return float(x[desc][mask][-1]) if mask.any() else 2.


GRID=np.linspace(.50,1.,51)


def bound(x,y,mult):
    # Simultaneous one-sided test over fixed selectors via Bonferroni.
    for cut in GRID:
        chosen=x>=cut
        n=chosen.sum()
        err=(chosen&~y).sum()
        if n>=12 and err<n and beta.ppf(1-.05/(len(GRID)*mult),err+1,n-err)<=.05:
            return cut
    return 2.


def risk(mask,y,g):
    total=int(sum(mask))
    errors=int(sum(mask&~y))
    p=errors/total if total else None
    groups=np.unique(g)
    # Linearized ratio variance, cluster sandwich vs IID Bernoulli variance.
    if p and p<1 and len(groups)>1:
        z=[np.sum(mask[g==j]*(~y[g==j]-p)) for j in groups]
        deff=(np.dot(z,z)*len(z)/(len(z)-1))/(total*p*(1-p))
    else: deff=None
    return dict(n=total,coverage=total/len(y),errors=errors,risk=p,deff=deff)


def conformal(cal,y,x):
    # Upper-tail nonconformity among incorrect validation readings.
    errors=np.sort(cal[~y])
    return (1+len(errors)-np.searchsorted(errors,x,side='left'))/(1+len(errors))<=.05


def calibration(train,test,j,decisions=None):
    a,b=PAIRS[j]
    groups=lambda rows:np.array([r['g'] for r in rows])
    u,g=groups(train),groups(test)
    labels=lambda rows,k:np.array([r['r'][k]['ok'] for r in rows],bool)
    src=labels(train,a)
    target=labels(train,b)
    y=labels(test,b)
    temperatures={k:nll(train,k) for k in (a,b)}
    def arr(rows,k,m):
        return np.array([r['r'][k]['conf'] if m==-1 else r['r'][k]['ts'][temperatures[k][m]] for r in rows])
    source=arr(test,a,-1)
    cand=arr(test,b,-1)
    cut=threshold(arr(train,a,-1),src)
    anchors=np.array([not r['pairs'][j][0] and not r['r'][a]['empty'] for r in test])
    if anchors.sum()<5: anchors[:]=True
    frac=np.mean(source[anchors]<cut)
    moved=np.quantile(cand[anchors],frac) if frac<1 else 2.
    shift=np.mean([r['r'][b]['t4']-r['r'][a]['t4'] for r in test])
    masks={'raw':cand>=cut,'align':cand>=moved,'guard':(cand>=moved)&(shift>=-.02)}
    limits={'raw':cut,'align':moved}
    for m,key in [(0,'temp'),(1,'step')]:
        lim=threshold(arr(train,a,m),src)
        limits[key]=lim
        masks[key]=arr(test,b,m)>=lim
    traincand=arr(train,b,-1)
    limits['pooled']=bound(traincand,target,1)
    masks['pooled']=cand>=limits['pooled']
    levels=[bound(traincand[u==z],target[u==z],len(set(u))) for z in sorted(set(u))]
    by_group=dict(zip(sorted(set(u)),levels,strict=True))
    assert set(g)<=set(u)
    masks['mondrian']=cand>=np.array([by_group[z] for z in g])
    limits['mondrian']=levels
    masks['split_error']=conformal(traincand,target,cand)
    conditional=np.zeros(len(cand),bool)
    for z in sorted(set(u)):
        conditional[g==z]=conformal(traincand[u==z],target[u==z],cand[g==z])
    masks['split_layout_error']=conditional
    if decisions is not None: decisions.update(masks)
    return dict(temps={str(k):[[TEMP[idx//7],TEMP[idx%7]] for idx in pair] for k,pair in temperatures.items()},
                cutoffs=limits,mean_shift=shift,policies={key:risk(m,y,g) for key,m in masks.items()})


def aggregate(train,test):
    out={}
    for j,key in enumerate(NAMES):
        model,info=frozen(train,j)
        out[key]=dict(test=summary(test,j,model),fit=info)
        if j:
            out[key]['calibration']=calibration(train,test,j)
    return out


if __name__=='__main__':
    valid,test=[read(HERE/(s+'.json')) for s in ('valid','test')]
    old=read(BASE/'results/doc_scores.json')
    v4=read(D45/'scores.json')
    assert len(valid)==len(test)==1800
    for split in (valid,test):
        assert all(x['i']==i and x['g']==i//200 for i,x in enumerate(split))
    for i,x in enumerate(test):
        for k,p in [(0,v4[i]),(2,old[i]['primary'])]:
            a,b=PAIRS[k]
            assert [x['r'][a]['ok'],x['r'][b]['ok']]==p['ok']
            assert x['pairs'][k][0]==p['disagree']
            if p['disagree']:
                for r,ch in [(a,'old'),(b,'new')]:
                    assert abs(x['r'][r]['t4']-p[ch]['t4'])<1e-10
    save('comparisons',aggregate(valid,test))
