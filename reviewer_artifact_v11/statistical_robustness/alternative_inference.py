"""Cluster jackknife AUROC and basic interval sensitivity for review recall."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'headroom'))
import paired_headroom_analysis as hr


def holm(p):
    order = np.argsort(p)
    a = np.array(p)[order]*np.arange(len(p),0,-1)
    return np.minimum(1,np.maximum.accumulate(a))[np.argsort(order)]


def jackknife_auc(y,score,ids):
    """Leave out each cluster by subtracting the union of its positive and negative pairs."""
    p,n = score[y],score[~y]
    wins = (p[:,None]>n).astype(float)+.5*(p[:,None]==n)
    m = ids.max()+1
    cp,cn = ids[y],ids[~y]
    pos,neg = (np.bincount(a,minlength=m) for a in (cp,cn))
    within = np.bincount(cp,weights=(wins*(cp[:,None]==cn)).sum(1),minlength=m)
    lost = (np.bincount(cp,weights=wins.sum(1),minlength=m)
            + np.bincount(cn,weights=wins.sum(0),minlength=m)-within)
    return wins.mean(),hr.divide(wins.sum()-lost,(len(p)-pos)*(len(n)-neg))


def jackknife_test(y,s1,s2,ids):
    a,x = jackknife_auc(y,s1,ids)
    b,z = jackknife_auc(y,s2,ids)
    v = x-z
    m = len(v)
    se = np.sqrt((m-1)*np.mean((v-v.mean())**2))
    if not np.isfinite(se) or se <= 0:
        raise ValueError('invalid delete-cluster variance')
    radius = t.ppf(.975,m-1)*se
    return a-b,a-b-radius,a-b+radius,2*t.sf(abs(a-b)/se,m-1)


def pct(x):
    return None if x is None else float(x)*100


def record(panel,target,contrast,budget,clusters,positive,negative,effect,old,new,
           p=None,ph=None,alt=None,adj=None,method='basic',valid=None,invalid=None,
           effective=None,alt_point=None):
    def direction(ci):
        if ci[0] is None:
            return None
        return int(ci[0]>0)-int(ci[1]<0)
    def agreement(a,b):
        return None if a is None or b is None else a==b
    return dict(panel=panel,target=target,contrast=contrast,budget_pct=budget,
        clusters=clusters,positive_clusters=positive,other_clusters=negative,
        positive_kish=effective,point_pp=pct(effect),original_lo_pp=pct(old[0]),
        original_hi_pp=pct(old[1]),original_p=p,original_holm=ph,alternative=method,
        alternative_lo_pp=pct(new[0]),alternative_hi_pp=pct(new[1]),sensitivity_p=alt,
        sensitivity_holm=adj,alternative_valid=valid,alternative_invalid=invalid,
        point_direction_agreement=agreement(np.sign(effect),None if alt_point is None else np.sign(alt_point)),
        ci_direction_agreement=agreement(direction(old),direction(new)),
        holm_decision_agreement=agreement(None if ph is None else ph<.05,None if adj is None else adj<.05))


def readers(panel,fields,agg):
    source,key = {'M519-PROSP':('m519_prosp',''),'M519-TEST':('m519',''),
                  'M20-SHARED':('m20','_shared'),'M20-ALL':('m20','_all_1644')}[panel]
    hist = agg[source]['h1_h2_field_prediction'+key]
    m,ids = cluster_ids(fields)
    rows = []
    for engine in hr.READERS:
        def arr(k):
            return np.array([r[engine][k] for r in fields])
        y = arr('is_correct').astype(bool)
        p,n = len(set(ids[y])), len(set(ids[~y]))
        if min(p,n)<10:
            raise ValueError('ineligible reader')
        neff = float(sum(~y)**2/sum(np.bincount(ids[~y])**2))
        old = hist[engine]['contrasts']['na_t4_vs_native_conf']['auroc']
        est,lo,hi,pval = jackknife_test(y,arr('h_opt_t4'),arr('native_conf'),ids)
        if abs(old['diff']-est)>1e-10:
            raise ValueError('AUROC difference mismatch')
        rows.append(record(panel,engine,'T4 minus confidence AUROC',None,m,n,p,old['diff'],
            [old['ci_lo'],old['ci_hi']],[lo,hi],old['p_two_sided'],old['p_holm'],
            pval,method='paired_cluster_jackknife_t',valid=m,invalid=0,effective=neff,alt_point=est))
    for row,adjusted in zip(rows,holm([x['sensitivity_p'] for x in rows])):
        row['sensitivity_holm'] = adjusted
        row['holm_decision_agreement'] = (row['original_holm']<.05)==(adjusted<.05)
    engine = hr.E
    old = hist[engine]['contrasts']['hybrid_stream_t4_vs_conf']['auroc']
    rows.append(record(panel,engine,'Hybrid minus confidence AUROC',None,m,
        rows[3]['positive_clusters'],rows[3]['other_clusters'],old['diff'],
        [old['ci_lo'],old['ci_hi']],[None,None],old['p_two_sided'],
        old['p_holm'],method='BLOCKED_INPUT'))
    return rows


def cluster_ids(fields):
    c,ids = np.unique([r[hr.A]['cluster_id'] for r in fields],return_inverse=True)
    return len(c),ids


def bounds(draws,support,point,minimum=0):
    a = hr.interval(draws,support,point)
    ci = (None,None) if a['lo'] is None else (max(minimum,a['lo']),min(1.,a['hi']))
    return ci,a['valid'],a['invalid']


def fixed(y,scores,weights,budget):
    k = np.maximum(1,np.rint(weights.sum(1)*budget/100).astype(int))
    k = np.minimum(k,weights.sum(1))
    hits = {s:hr.rank_hits(scores[s],y,weights,k) for s in ('j_codh_t4','old_conf','old_h_opt')}
    return {key:hr.divide(hits['j_codh_t4']-hits[ref],weights@y)
            for key,ref in [('A1','old_conf'),('A3','old_h_opt')]}


def queues(panel,fields,s7a):
    rows = []
    m,_ = cluster_ids(fields)
    weights = hr.resample(m)
    for a,b in hr.PAIRS[:3]:
        _,ids,old,new,scores,flags = hr.queue(fields,a,b)
        y = old.astype(bool)
        g,h = len(set(ids[y])),len(set(ids[~y]))
        support = min(g,h)
        neff = sum(y)**2/sum(np.bincount(ids[y])**2)
        pair = a+'-'+b
        point = hr.metrics(y,flags['strict'])
        for key,samples in hr.warning_draws(weights,ids,y,flags['strict']).items():
            est = point[key]
            base = hr.interval(samples,support)
            ci,v,i = bounds(samples,support,est)
            rows.append(record(panel,pair,'warning '+key,None,m,g,h,est,[base['lo'],base['hi']],
                               ci,valid=v,invalid=i,effective=neff,alt_point=est))
        if (a,b)==(hr.A,hr.C):
            continue
        for budget in (10,20,30):
            pts = fixed(y,scores,np.ones((1,len(y)),int),budget)
            batches = [fixed(y,scores,w[:,ids],budget) for w in np.array_split(weights,25)]
            for label,p in pts.items():
                draws = np.concatenate([r[label] for r in batches])
                alt,v,i = bounds(draws,support,p[0],-1)
                old = s7a.get((panel,a,b,budget,label))
                if (old is None) != (support<10):
                    raise ValueError('S7a support mismatch')
                if old and abs(float(old['est_pp'])-100*p[0])>.000051:
                    raise ValueError('fixed budget point mismatch')
                ci = [float(old[k])/100 if old else None for k in ('ci95_lo_pp','ci95_hi_pp')]
                rows.append(record(panel,pair,label,budget,m,g,h,p[0],ci,alt,
                                   valid=v,invalid=i,effective=neff,alt_point=p[0]))
    return rows


def run(root,out):
    agg = json.loads((root/'data/confirmatory_novelty_aggregate.json').read_bytes())
    with (root/'reference/S7a_bootci_23_supported_10_20_30.csv').open() as f:
        ref = {(r['suite'].replace('ALL1644','ALL'),r['src'],r['tgt'],int(r['budget_pct']),r['contrast']):r
               for r in csv.DictReader(f)}
    rows = []
    for panel,fields in hr.load(root):
        rows.extend(readers(panel,fields,agg))
        rows.extend(queues(panel,fields,ref))
    hr.save(out/'statistical_sensitivity.csv',rows)


if __name__=='__main__':
    args = hr.options()
    run(args.root,args.out)
