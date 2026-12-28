"""Paired post-hoc warnings on the archived observable disagreement queues."""
import argparse
import csv
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
SEED, DRAWS = 20261215, 5000
A, B, C, E, T = READERS = ('rapid_v4', 'rapid_v5', 'pp_v6', 'easyocr_en_g2', 'tesseract_v5')
PAIRS = ((A,B), (B,C), (A,C), (B,E), (C,E), (E,C), (B,T), (C,T), (T,C), (E,T))
PANELS = ('M519-TEST','M519-PROSP','M20-SHARED','M20-ALL')
CALLS = dict(random=0, old_conf=0, new_risk=0, j_conf=0, diff_conf=0,
             old_h_opt=13, j_codh_t2_fast=14, j_codh_t4=26, signed_change=26, abs_change=26)


def options():
    p = argparse.ArgumentParser()
    p.add_argument('--root', type=Path, required=True, help='offline reviewer bundle root')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--build', action='store_true', help='compile optional figure with pdflatex')
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    return args


def save(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: format(v,'.10g') if isinstance(v,float) else v for k,v in row.items()})


def load(root):
    path = root/'data/deidentified_field_scores_v2.jsonl.gz'
    if hashlib.sha256(path.read_bytes()).hexdigest() != 'e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc':
        raise ValueError('unexpected score export')
    by_panel = {s:{} for s in PANELS}
    with gzip.open(path, 'rt', encoding='utf8') as f:
        for line in f:
            x = json.loads(line)
            group = by_panel[x['suite']].setdefault(x['field_id'], {})
            if x['reader'] in group:
                raise ValueError('duplicate reader')
            group[x['reader']] = x
    for fid, group in by_panel['M20-ALL'].items():
        if group[A]['in_m20_shared']:
            by_panel['M20-SHARED'][fid] = group
    for s, d in by_panel.items():
        for g in d.values():
            if set(g) != set(READERS) or len({(r['cluster_id'], r['in_m20_shared']) for r in g.values()}) != 1:
                raise ValueError('inconsistent pairing')
        yield s, list(d.values())


def ratio(n,d):
    return float(n/d) if d else None


def divide(n,d):
    return np.divide(n,d,out=np.full(np.shape(n), np.nan),where=d>0)


def resample(m, draws=DRAWS):
    rng = np.random.default_rng(SEED)
    indices = rng.integers(m, size=(draws,m))
    return np.array([np.bincount(row, minlength=m) for row in indices], dtype=np.int32)


def interval(sample, support, point=None):
    good = sample[np.isfinite(sample)]
    eligible = support >= 10 and len(good) >= .99*DRAWS and np.ptp(good)>1e-12
    lo,hi = None,None
    if eligible:
        lo,hi = np.percentile(good,[2.5,97.5])
        if point is not None:
            lo,hi = 2*point-hi,2*point-lo
    return dict(valid=len(good),invalid=len(sample)-len(good),lo=lo,hi=hi)


def rank_hits(score, y, weights, budget):
    """Tie-averaged hits. A replicate may have no disagreements or no flags."""
    order = np.argsort(-score, kind='stable')
    starts = np.r_[0, np.flatnonzero(np.diff(score[order]))+1]
    w = weights[:,order]
    size = np.add.reduceat(w, starts, axis=1)
    events = np.add.reduceat(w*y[order], starts, axis=1)
    end = size.cumsum(1)
    row = np.arange(len(end))
    ix = (end >= budget[:,None]).argmax(1)
    unused = end[row,ix] - budget
    return events.cumsum(1)[row,ix]-unused*events[row,ix]/np.maximum(1,size[row,ix])


def comparison(x,z):
    """Mann–Whitney estimate of P(x > z) + .5 P(x = z)."""
    if not len(x) or not len(z):
        return None
    n = len(x)
    return float((rankdata(np.r_[x,z])[:n].sum()-n*(n+1)/2)/(n*len(z)))


def queue(records,src,tgt):
    def col(r,k):
        return np.array([x[r][k] for x in records])
    mask = col(src,'pred_equiv_group') != col(tgt,'pred_equiv_group')
    clusters, ids = np.unique(col(src,'cluster_id'), return_inverse=True)
    def pair(k):
        return col(src,k)[mask],col(tgt,k)[mask]
    old, new = pair('is_correct')
    if np.any(old & new) or np.any((col(src,'is_correct') != col(tgt,'is_correct')) & ~mask):
        raise ValueError('equivalence and correctness mismatch')
    a,b = pair('native_conf')
    ho,hn = pair('h_opt_t4')
    so,sn = pair('h_opt_t2')
    po,pn = pair('h_0q_pixel_gate')
    delta = ho-hn
    ranks = dict(random=np.zeros(len(old)),old_conf=a,new_risk=1-b,j_conf=a*(1-b),
                 diff_conf=a-b,old_h_opt=ho,j_codh_t2_fast=so*(1-sn),j_codh_t4=ho*(1-hn),
                 signed_change=delta,abs_change=abs(delta))
    flags = dict(strict=delta>0,inclusive=delta>=0,t2=so>sn,pixel=po>pn,native=a>b)
    for eps in (0,1e-12,.01,.05,.10):
        flags[f'drop_gt_{eps}'] = delta>eps
        flags[f'abs_gt_{eps}'] = abs(delta)>eps
    return len(clusters),ids[mask],old,new,ranks,flags


def metrics(y,f):
    tp,fp,tn,fn = map(int, (sum(f & y),sum(f & ~y),sum(~f & ~y),sum(~f & y)))
    return dict(tp=tp,fp=fp,tn=tn,fn=fn,recall=ratio(tp,tp+fn),precision=ratio(tp,tp+fp),
                specificity=ratio(tn,tn+fp),fpr=ratio(fp,fp+tn),fnr=ratio(fn,fn+tp),
                inspect=ratio(tp+fp,len(y)),lift=ratio(tp*len(y),(tp+fp)*(tp+fn)),
                reviews_per_hit=ratio(tp+fp,tp),missed=fn)


def warning_draws(weights,ids,y,flag):
    def counts(mask):
        return weights @ np.bincount(ids[mask],minlength=weights.shape[1])
    tp,npos,k,n = map(counts,(flag & y,y,flag,np.ones_like(flag)))
    return dict(recall=divide(tp,npos),precision=divide(tp,k),inspect=divide(k,n))


def evaluate(records, name, src, tgt, weights, tables, samples):
    m,ids,old,new,scores,flags = queue(records,src,tgt)
    same = (src,tgt) in PAIRS[:3]
    base = dict(panel=name,src=src,tgt=tgt,family='same' if same else 'cross')
    y = old.astype(bool)
    repairs = new.astype(bool)
    g,h = [len(np.unique(ids[z])) for z in (y,~y)]
    support = min(g,h)
    delta,flag = scores['signed_change'], flags['strict']
    n,p,k = len(y),int(y.sum()),int(flag.sum())
    metric = metrics(y,flag)
    tables['confusion'].append(dict(**base,**metric))
    result = dict(**base,fields=len(records),disagreements=n,regressions=p,repairs=sum(new),
                  error_changes=sum(~y & ~repairs),clusters=m,queue_clusters=len(set(ids)),
                  positive_clusters=g,other_clusters=h,positive_kish=ratio(p*p,sum(np.bincount(ids[y])**2)),
                  decrease=k,ties=sum(delta==0),increase=sum(delta<0),query_ceiling=26*n,
                  auc_regression_vs_repair=comparison(delta[y],delta[repairs]),**metric)
    for label,mask in [('CE',y),('EC',repairs),('EE',~y & ~repairs)]:
        d = delta[mask]
        q = np.percentile(d,[0,25,50,75,100]) if len(d) else [None]*5
        tables['outcomes'].append(dict(**base,outcome=label,n=len(d),decrease=sum(d>0),
            unchanged=sum(d==0),increase=sum(d<0),p_drop=ratio(sum(d>0),len(d)),
            minimum=q[0],q1=q[1],median=q[2],q3=q[3],maximum=q[4]))
    for label,f in flags.items():
        tables['sensitivity'].append(dict(**base,rule=label,**metrics(y,f)))
    if same:
        draws = warning_draws(weights,ids,y,flag)
        samples[(src,tgt)] = (metric['recall'],draws['recall'],support)
        boot = {k:interval(v,support) for k,v in draws.items()}
        tables['bootstrap'].append(dict(**base,positive_clusters=g,other_clusters=h,**boot))
        for key,v in boot.items():
            result.update({key+'_'+field:value for field,value in v.items()})
        for label,score in scores.items():
            hits = rank_hits(score,y,np.ones((1,n),int),np.array([k]))[0]
            diffs = []
            if support>=10:
                for w in np.array_split(weights,25):
                    counts = w[:,ids]
                    b = counts @ flag
                    diffs.extend(divide(rank_hits(score,y,counts,b)-counts@(flag&y),counts@y))
            tables['matched'].append(dict(**base,strategy=label,reviews=k,expected_hits=hits,
                recall=ratio(hits,p),precision=ratio(hits,k),query_ceiling=n*CALLS[label],
                recall_minus_warning=ratio(hits-metric['tp'],p),**interval(np.array(diffs),support)))
    tables['results'].append(result)


def run(root,out,build=False):
    tables = {key:[] for key in ('results','confusion','sensitivity','outcomes','bootstrap','matched','directions')}
    for name,records in load(root):
        m = len(set(r[A]['cluster_id'] for r in records))
        weights = resample(m)
        samples = {}
        for src,tgt in PAIRS:
            evaluate(records,name,src,tgt,weights,tables,samples)
        for i,j in combinations(samples,2):
            a,x,s = samples[i]
            b,y,t = samples[j]
            tables['directions'].append(dict(panel=name,left='-'.join(i),right='-'.join(j),
                recall_difference=a-b, **interval(x-y,min(s,t))))
    for key,rows in tables.items():
        if key=='bootstrap':
            obj = dict(seed=SEED,draws=DRAWS,level=.95,category='POST_HOC_REANALYSIS',records=rows)
            (out/'paired_headroom_bootstrap.json').write_text(json.dumps(obj,allow_nan=False,indent=2)+'\n')
        else:
            save(out/('matched_budget_results.csv' if key=='matched' else f'paired_headroom_{key}.csv'),rows)
    figure([r for r in tables['results'] if r['family']=='same'],out,build)


def figure(rows,out,build):
    tex = [r'\documentclass[border=3pt]{standalone}\usepackage{tikz}\begin{document}',
           r'\begin{tikzpicture}[x=1cm,y=.5cm,font=\sffamily\small]',
           r'\definecolor{dark}{HTML}{185A71}\definecolor{warm}{HTML}{9F4325}']
    for x,title in [(0,'Panel'),(2.7,'Upgrade'),(5.65,'Recall'),(9.85,'Precision'),(14.05,'Inspected')]:
        tex.append(r'\node[font=\bfseries\small,anchor=west] at ('+str(x)+',1.3){'+title+'};')
    for i,r in enumerate(rows):
        y = -i
        if i//3%2==0:
            tex.append(fr'\fill[black!5] (0,{y-.5}) rectangle (17.95,{y+.5});')
        label = f"{r['src'][-1]} $\\to$ {r['tgt'][-1]}"
        tex.append(fr'\node at (3.4,{y}){{{label}}};')
        if i%3==1:
            tex.append(fr"\node[anchor=west] at (0,{y}){{{r['panel']}}};")
        for x,key in [(5,'recall'),(9.2,'precision'),(13.4,'inspect')]:
            v = r[key]
            color = 'warm' if key=='precision' else 'dark'
            tex.append(fr'\draw[black!20] ({x},{y}) -- ({x+2.6},{y});')
            if v is None:
                continue
            if r[key+'_lo'] is not None:
                a,b = [x+2.6*r[key+'_'+k] for k in ('lo','hi')]
                tex.append(fr'\draw[{color},line width=1.2pt] ({a},{y}) -- ({b},{y});')
            tex.append(fr'\fill[{color}] ({x+2.6*v},{y}) circle (2pt);')
            tex.append(fr'\node[anchor=west] at ({x+2.68},{y}){{{100*v:.1f}\%}};')
    tex += [r'\node[anchor=west,font=\footnotesize] at (0,-12.25){Each axis spans 0 to 100\%. Lines show pointwise 95\% cluster intervals where supported. Dots show observed fractions.};',
            r'\end{tikzpicture}\end{document}']
    file = out/'paired_headroom_figure.tex'
    file.write_text('\n'.join(tex)+'\n')
    if build:
        subprocess.run(['pdflatex','-interaction=batchmode','-halt-on-error',file.name],cwd=out,check=True)


if __name__=='__main__':
    a = options()
    run(a.root,a.out,a.build)
