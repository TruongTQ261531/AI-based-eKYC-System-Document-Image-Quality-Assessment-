"""Secondary screen. Input is the anonymous package, including the v9 linkage analysis."""
import argparse, csv, gzip, json, subprocess
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def classify(loss, delta):
    if loss > 5:
        return 'TP' if delta < -.02 else 'FN'
    return 'FP' if delta < -.02 else 'TN'


def select(loss):
    return 'non_degrading' if loss <= 0 else 'mild' if loss < 4 else 'boundary' if loss <= 7 else 'severe'


def run(root, out, linkage):
    out.mkdir(parents=True,exist_ok=True)
    ref = root/'reference'
    fields = defaultdict(lambda:defaultdict(dict))
    with gzip.open(root/'data/deidentified_field_scores_v2.jsonl.gz','rt') as f:
        for r in map(json.loads,f):
            for pop in [r['suite']] + (['M20-SHARED'] if r['in_m20_shared'] else []):
                fields[pop][r['field_id']][r['reader']] = r
    summaries = []
    for pop, panel in sorted(fields.items()):
        group, idx = np.unique([x['pp_v6']['cluster_id'] for x in panel.values()],return_inverse=True)
        n = len(group)
        b = np.random.default_rng(20261226).multinomial(n,[1/n]*n,size=5000)
        denom = b@np.bincount(idx)
        for h in read(ref/'guard_boundary_results.csv'):
            if h['population'] != pop:
                continue
            a,c = h['old'],h['new']
            def delta(key):
                return np.array([x[c][key]-x[a][key] for x in panel.values()])
            loss = -100*delta('is_correct').mean()
            assert abs(loss-float(h['loss_pp']))<1e-7
            t2 = delta('h_opt_t2')
            q = np.percentile((b@np.bincount(idx,weights=t2))/denom,[2.5,97.5])
            for k,key in [('conf','native_conf'),('h','h_opt_t4')]:
                assert classify(loss,delta(key).mean())==h[k+'_decision']
            summaries.append(dict(**h,stratum=select(loss),t2_delta=round(t2.mean(),10),
                t2_lo=round(q[0],8),t2_hi=round(q[1],8),t2_decision=classify(loss,t2.mean()),
                max_extra_t2_calls=14*len(panel),clusters=n))
    save(out/'guard_boundary_results.csv',summaries)
    counts = []
    for band in ['all','non_degrading','mild','boundary','severe']:
        rows = [h for h in summaries if band in ['all',h['stratum']]]
        for key,signal,calls in [('conf','confidence',0),('t2','T2',14),('h','T4',26)]:
            cell=Counter(x[key+'_decision'] for x in rows)
            counts.append(dict(band=band,signal=signal,n=len(rows),**{k:cell[k] for k in ('TP','FP','TN','FN')},
                stopped=cell['TP']+cell['FP'],fields_withheld_if_stopped=sum(int(x['fields']) for x in rows if x[key+'_decision'].endswith('P')),
                ceiling_without_reuse=calls*sum(int(x['fields']) for x in rows)))
    save(out/'guard_boundary_sensitivity.csv',counts)
    save(out/'semantic_sensitivity.csv',read(ref/'semantic_sensitivity.csv'))
    save(out/'field_selection_sensitivity.csv',read(ref/'extraction_sensitivity.csv'))
    tax=read(ref/'taxonomy_sensitivity.csv')
    for r in tax:
        a,b,n=map(int,[r['historical_group'],r['visually_confusable'],r['errors']])
        r.update(reclassified_count=a-b,remaining_after_exclusion=n-b,retained_group_after_exclusion=a-b)
    save(out/'taxonomy_sensitivity.csv',tax)
    save(out/'application_crop_disagreement.csv',read(linkage/'linkage_comparison.csv'))
    tex=[r'\documentclass[tikz,border=5pt]{standalone}',r'\begin{document}\begin{tikzpicture}[x=.15cm,y=.25cm,font=\small]',
         r'\fill[gray!15] (4,-2) rectangle (7,85);']
    ends=[float(x['loss_pp_'+s]) for x in summaries for s in ['lo','hi']]
    low,high=int(min(ends)//10)*10,int(max(ends)//10+1)*10
    for x in range(low,high+1,10):
        tex.append(rf'\draw[gray!35] ({x},81) -- ({x},0) node[below,black] {{{x}}};')
    tex.append(r'\draw[dashed] (5,0)--(5,81);')
    for i,h in enumerate(sorted(summaries,key=lambda h:float(h['loss_pp'])),1):
        color='red!80!black' if h['near']=='True' else 'blue!45!black'
        tex.append(rf"\draw[{color}] ({h['loss_pp_lo']},{i})--({h['loss_pp_hi']},{i});\fill[{color}] ({h['loss_pp']},{i}) circle (1.1pt);")
    tex.extend([rf'\node at ({(low+high)/2},84) {{80 historical directions ordered by accuracy loss. Shading marks 4--7 pp.}};',
                rf'\node at ({(low+high)/2},-5) {{Loss (pp) with pointwise cluster bootstrap 95\% intervals. Dashed line at 5 pp.}};',
                r'\end{tikzpicture}\end{document}'])
    (out/'guard_boundary_plot.tex').write_text('\n'.join(tex)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('root','out','linkage'):
        p.add_argument('--'+name,type=Path,required=True)
    run(**vars(p.parse_args()))
