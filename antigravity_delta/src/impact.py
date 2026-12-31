"""Model, build and input controls. All output rows are anonymous numeric observations."""
from paths import *
from queues import trajectory
from baselines import threshold
from analyze import weights
from scipy.stats import spearmanr,binomtest,norm
import numpy as np
def compare(rows,cut):
    raw,flip,x,y,c,t,d,u=np.asarray(rows,dtype=float).T
    known=np.isfinite(x)&np.isfinite(y)
    assert np.all((x[known]!=y[known])<=flip[known])
    return dict(n=len(rows),reference=int(known.sum()),raw=int(raw.sum()),normalized=int(flip.sum()),
       correct_before=int(x[known].sum()),correct_after=int(y[known].sum()),confidence_max=float(abs(c-d).max()),
       confidence_mean=float(abs(c-d).mean()),t4_max=float(abs(t-u).max()),t4_mean=float(abs(t-u).mean()),
       stable_text=int((raw==0).sum()),stable_shift=int(((raw==0)&(abs(t-u)>1e-7)).sum()),
       cut=float(cut),accepted=int((c>=cut).sum()),accepted_after=int((d>=cut).sum()),flips=int(((c>=cut)!=(d>=cut)).sum()),
       t4_rho=rho(t,u))
def rho(x,y):
    return float(spearmanr(x,y).statistic) if len(x)>1 and np.ptp(x)*np.ptp(y)>0 else None
def order(rows,j):
    i,k=[(0,1),(1,2),(1,3),(2,3)][j]
    m=np.array([r[3] for r in rows])[:,:,j]
    keep=m.min(1)>0
    scores=np.array([[(r[2][i][a])*(1-r[2][k][a]) for a in (5,7)] for r in rows])
    x,y=scores[keep].T
    b=round(len(x)/5)
    return dict(before=int(sum(m[:,0])),after=int(sum(m[:,1])),joined=int(keep.sum()),
        enter=int(sum(m[:,1]>m[:,0])),exit=int(sum(m[:,1]<m[:,0])),rho=rho(x,y),k=b,
        turnover=float(abs(weights(x,b)-weights(y,b)).sum()/(2*b)) if b else None)
def axis(rows,fixed=None):
    old,new=np.array([[r[2][k][2] for k in (2,3)] for r in rows],int).T
    mask=np.array([bool(r[3][0][3]) for r in rows])
    y=old*(1-new)
    assert not y[~mask].sum()
    out=dict(n=len(rows),small=int(old.sum()),medium=int(new.sum()),changes=int(mask.sum()),
        regressions=int(y.sum()),fixes=int(sum(new*(1-old))))
    if sum(y):
        c,t=np.array([[r[2][2][4],r[2][2][5]*(1-r[2][3][5])] for r in rows])[mask].T
        if y.sum()<mask.sum():
            for key,x in [('conf',c),('joint',t)]:
                rec,h=trajectory(y[mask],x)
                if fixed is not None:
                    assert 0<fixed<=len(h)
                    rec.update(fixed_k=fixed,fixed_hits=float(h[fixed-1]))
                out[key]=rec
    return out
def breaker(rows,en):
    pairs=[(r,z) for r,z in zip(rows,en,strict=True) if r[0] and z]
    assert pairs
    obs=np.array([[[v[2],v[4],v[5]] for v in r[2]]+z for r,z in pairs])
    names=['v4','v5','Small','Medium','Easy','Tess']
    out=dict(n=len(pairs),correct=[int(v) for v in obs[:,:,0].sum(0)],swaps=[])
    for a in [1,3]:
        for b in [4,5]:
            d=obs[:,b]-obs[:,a]
            acc,c,t=d.mean(0)
            out['swaps'].append(dict(old=names[a],new=names[b],acc=float(acc),degradation=bool(acc<-.05),
                confidence=float(c),conf_stop=bool(c<-.02),t4=float(t),stop=bool(t<-.02)))
    return out
def numbers():
    width=lines(OUT/'width.jsonl')
    geo=lines(OUT/'warp.jsonl')
    en=lines(OUT/'en.jsonl')
    assert len(width)==len(en)==1896 and len(geo)==1848
    valid=read(V/'valid.json')
    ref=read(V/'test.json')
    for row,r in zip(width[96:],ref,strict=True):
        for k,x in enumerate(r['r']):
            assert row[2][k][2]==x['ok'] and abs(row[2][k][4]-x['conf'])<2e-6
            if 't4' in x:assert abs(row[2][k][5]-x['t4'])<1e-7
        assert row[3][0][:3]==[z[0] for z in r['pairs']]
    out={}
    for name,w,g,e in [('MIDV',width[24:96],geo[:48],en[24:96]),('Doc',width[96:],geo[48:],en[96:])]:
        if name=='Doc':
            cuts=[threshold(np.array([r['r'][k]['conf'] for r in valid]),np.array([r['r'][k]['ok'] for r in valid],bool)) for k in range(4)]
        else:
            cuts=[sorted([r[2][k][4] for r in width[:24]],reverse=True)[18] for k in range(4)]
        out[name]=dict(matched=axis(w),ascii=breaker(w,e),effective_width_changes=sum(r[1] for r in w),
            width=[compare([r[2][k] for r in w],cut) for k,cut in enumerate(cuts)],
            rankings=[order(w,j) for j in range(4)],onnx=compare([r[4] for r in w],cuts[3]),
            pixels=dict(n=len(g),changed=sum(r[0]>0 for r in g),crop_changed=sum(r[3] for r in g),
               peak=max(r[0] for r in g),mean=sum(r[1] for r in g)/sum(r[2] for r in g),l1=sum(r[1] for r in g)),
            opencv=[compare([r[4][j] for r in g],cuts[k]) for j,k in enumerate([0,1,3])])
    doc=read(B/'results/doc_scores.json')
    idx=[(x,z) for x,z in zip(width[96:],doc,strict=True)]
    k=out['Doc']['matched']['conf']['k']
    groups=sorted({z['template'] for _,z in idx})
    checks={'full':axis(width[96:],k),'inside':axis([x for x,z in idx if not z['outside']],k)}
    for name in groups:checks['omit_'+name]=axis([x for x,z in idx if z['template']!=name],k)
    assert len(checks)==11 and checks['inside']['n']==1736
    out['Doc']['sensitivity']=checks
    assert out['MIDV']['pixels']['changed']==48
    return out
def extension():
    p=read(OUT/'purge.json')
    rows=lines(OUT/'extended.jsonl')
    assert len(rows)==p['retained']==1559 and p['recognition_overlap']==433 and p['test']==3446
    assert p['scene_overlap']==p['image_overlap']==0 and len({x[1] for x in rows})==p['distinct_scenes']==366
    out={}
    for field in range(5):
        obs=[(layout,scene,v) for layout,scene,vals in rows for v in vals if field==4 or v[0]==field]
        clean=[(l,g,v) for l,g,v in obs if v[1]==0]
        reg=[(l,g) for l,g,v in clean if v[2] and not v[3]]
        assert all(v[-1] or v[-2]==v[-3] for _,_,v in clean)
        def concentration(seq):
            from collections import Counter
            a=np.array(list(Counter(seq).values()),float)
            return len(a),float(a.sum()**2/(a@a)) if len(a) else 0.
        out[['number','birth','expiry','MRZ','pooled'][field]]=dict(n=len(clean),annotated=len(obs),malformed=sum(v[1]<0 for _,_,v in obs),
           outside=sum(v[1]>0 for _,_,v in obs),old=sum(v[2] for _,_,v in clean),new=sum(v[3] for _,_,v in clean),changes=sum(v[4] for _,_,v in clean),
           regressions=len(reg),scene_events=concentration([g for _,g in reg]),layout_events=concentration([l for l,_ in reg]))
    return out
if __name__=='__main__':
    save(OUT/'extension.json',extension())
    save(OUT/'impact.json',numbers())
