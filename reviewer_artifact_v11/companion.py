"""Emit the numerical parts of S15-S19 and manuscript macros from the analysis tables."""
import csv
import json
from pathlib import Path


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def num(x):
    return f'{100*float(x):.1f}' if x!='' else '--'


def emit(root, out):
    out.mkdir(parents=True,exist_ok=True)
    def table(n, rows):
        (out/f's{n}.tex').write_text(''.join(' & '.join(map(str,r))+r' \\'+'\n' for r in rows))
    def limits(r,k):
        return f"[{num(r[k+'_lo'])}, {num(r[k+'_hi'])}]" if r[k+'_lo'] else '--'
    h=[r for r in read(root/'headroom/paired_headroom_results.csv') if r['family']=='same']
    assert len(h)==12
    table(15,([r['panel'],r['src'][-2:]+r'$\to$'+r['tgt'][-2:],r['disagreements'],r['positive_clusters'],
        r['decrease'],r['tp']+'/'+r['regressions'],num(r['recall']),limits(r,'recall'),num(r['precision']),num(r['inspect']),r['fn']] for r in h))
    s=[r for r in read(root/'linkage/linkage_sensitivity.csv') if r['group']=='hidden' and r['scores'].count('+') in [1,3]]
    table(16,([r['digits'],'All four' if r['scores'].count('+')==3 else 'Confidence only', r['matched_once'],r['ambiguous'],
        f"{int(r['injective_maps']):,}",r['reg_min']+'--'+r['reg_max'],r['drop_min']+'--'+r['drop_max']] for r in s))
    t=[r for r in read(root/'threshold/threshold_sufficient_statistics.csv') if r['policy']=='none']
    table(17,([r['document_type'].replace('_',r'\_'),r['n_j'],r['n_D0'],r['n_Dhalf'],r['n_D1'],
               r['sum_D'],r['sum_D_squared'],f"{float(r['sample_variance_D']):.6f}"] for r in t))
    j=[r for r in read(root/'statistical_robustness/statistical_sensitivity.csv') if r['contrast'].startswith('T4 minus')]
    assert len(j)==20
    def ci(r,k):
        return '[%.2f, %.2f]'%(float(r[k+'_lo_pp']),float(r[k+'_hi_pp']))
    table(18,([r['panel'],dict(rapid_v4='v4',rapid_v5='v5',pp_v6='v6',tesseract_v5='Tess.',easyocr_en_g2='Easy')[r['target']],
        r['clusters'],r['positive_clusters'],f"{float(r['point_pp']):.2f}",ci(r,'original'),f"{float(r['original_holm']):.4f}",
        ci(r,'alternative'),f"{float(r['sensitivity_holm']):.4f}",'same' if r['holm_decision_agreement']=='True' else 'changed'] for r in j))
    cost=read(root/'cost_analysis/cost_effectiveness_sensitivity.csv')
    names={'old_conf':'Old confidence','old_h_opt':'Old T4','j_codh_t2_fast':'Joint T2','j_codh_t4':'Joint T4'}
    table(19,([r['src'][-2:]+r'$\to$'+r['tgt'][-2:],r['reviews'],r['incumbent_cached'],names[r['strategy']],
               f"{float(r['hits']):.2f}",r['calls'],r['dominated_fixed'],r['q_range_fixed'].replace('inf',r'$\infty$')]
        for r in cost if r['suite']=='M519-PROSP' and r['budget_pct']=='20' and (r['src'],r['tgt']) in [('rapid_v4','rapid_v5'),('rapid_v5','pp_v6')] and r['strategy'] in names))
    def adjacent(r):
        return (r['src'],r['tgt']) in [('rapid_v4','rapid_v5'),('rapid_v5','pp_v6')]
    depth=read(root/'cost_analysis/depth_matched.csv')
    table('19b',([r['src'][-2:]+r'$\to$'+r['tgt'][-2:],r['pct'],r['reviews'],r['events'],r['old_hits'],
                   r['joint_hits'],num(r['recall_difference']),'['+num(r['lo'])+', '+num(r['hi'])+']']
                  for r in depth if r['panel']=='M519-PROSP' and adjacent(r)))
    extra=read(root/'cost_analysis/selective_probing.csv')
    names.update(old_t2='Old T2',lazy_t2='Early stop T2',lazy_t4='Early stop T4',
                 old_short_t2='Old T2 shortlist',conf_short_t2='Confidence shortlist T2',
                 old_short_t4='Old T4 shortlist',conf_short_t4='Confidence shortlist T4')
    def price(x):
        return x.replace('inf',r'$\infty$') or '--'
    table('19c',([r['src'][-2:]+r'$\to$'+r['tgt'][-2:],names[r['strategy']],f"{float(r['hits']):.2f}",
                   r['max_calls'],price(r['full_range']),price(r['price_range'])]
                  for r in extra if r['suite']=='M519-PROSP' and adjacent(r) and r['budget_pct']=='20'
                  and r['incumbent_cached']=='False' and r['strategy'] in names))
    g=read(root/'sensitivity/guard_boundary_sensitivity.csv')
    label={'rapid_v4':'v4','tesseract_v5':'Tess.','easyocr_en_g2':'Easy'}
    table('near',([r['population'],label[r['old']]+r'$\to$'+label[r['new']],f"{float(r['loss_pp']):.2f}",'[%.2f, %.2f]'%(float(r['loss_pp_lo']),float(r['loss_pp_hi'])),*[f"{float(r[k+'_delta']):.3f}" for k in ('conf','t2','h')]] for r in read(root/'sensitivity/guard_boundary_results.csv') if r['near']=='True'))
    table('11c',([r['band'].replace('_',' '),r['signal'],r['n'],r['TP'],r['FP'],r['TN'],r['FN'],r['stopped']] for r in g))
    threshold=read(root/'threshold/threshold_ci_reproduction.csv')[0]
    v=[x for x in h if x['panel']=='M519-PROSP' and x['src']=='rapid_v5'][0]
    bound=json.loads((root/'threshold/threshold_assumptions.json').read_text())['bounds']
    values={'WarningCount':v['decrease'],'WarningQueue':v['disagreements'],'WarningPrecision':num(v['precision']),
            'LockedLower':f"{100*float(threshold['lo']):.2f}",'LockedUpper':f"{100*float(threshold['hi']):.2f}",
            'SharpLower':f"{100*bound['discrete']['lower']:.2f}"}
    (out/'vNine.tex').write_text(''.join(r'\newcommand{\N'+k+'}{'+str(v)+'}\n' for k,v in values.items()))


if __name__=='__main__':
    import sys
    emit(*map(Path,sys.argv[1:]))
