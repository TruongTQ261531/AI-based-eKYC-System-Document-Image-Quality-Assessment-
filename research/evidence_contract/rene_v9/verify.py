"""Cross-check the pre-edit snapshot, aggregate projections and v9 paper claims."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Use Python with assertions')
N=Path(__file__).resolve().parent
R=N.parents[2]
V=R/'manuscript_v9'
A=R/'reviewer_artifact_v9'
D=N.parent/'rene_acceptance_strengthening'
p=(V/'main.tex').read_text()
sup=(V/'supplementary/supplementary_results.tex').read_text()
refresh='--refresh' in sys.argv


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(f):
    with f.open(encoding='utf-8') as s:
        return list(csv.DictReader(s))


def check(f,data):
    if refresh:
        f.write_bytes(data)
    assert f.read_bytes()==data,f


hist=(N/'historical_manifest.sha256').read_bytes()
assert sha(hist)=='d0f4c7919d449aa9dcdd8c2a95486769a2243c2198335fbf503adc8487ca6e50'
for line in hist.decode().splitlines():
    h,f=line.split('  ',1)
    if f=='README.md':
        assert h=='53ca451710616e74edb7da9261456f282544781b04dce5dad5fe3f7692a56cf8'
    else:
        assert sha((R/f).read_bytes())==h,f
assert (N/'threshold/locked_inputs.json').read_bytes()==subprocess.check_output(
    [sys.executable,'-B',N/'threshold/extract_inputs.py'])
for f in (R/'manuscript_v8/supplementary/csv').glob('*.csv'):
    assert f.read_bytes()==(V/'supplementary/csv'/f.name).read_bytes()
for f in [N/'external_validation/protocol.sha256']:
    assert sha((f.parent/'external_validation_protocol.md').read_bytes())==f.read_text().split()[0]
claims=[]
for x in rows(D/'claim_ledger.csv'):
    k=x['claim_id']
    src=x['source_file'].replace('manuscript_v8/','manuscript_v9/')
    assert (R/src).is_file(),src
    level='AGGREGATE_ARITHMETIC_ONLY'
    if k in ('C12','C13'):
        level='PROXY_ONLY'
        src=str((N/'linkage/linkage_comparison.csv').relative_to(R))
    if k in ('C15','C16','C17','C18','C19','C20','C21','C22') or int(k[1:])>=24:
        level='SCORE_REANALYZABLE'
    if k=='C06':
        level='SUFFICIENT_STATISTICS_REPRODUCIBLE'
        src=str((N/'threshold/threshold_ci_reproduction.csv').relative_to(R))
    claims.append([k,x['manuscript_location'],src,x['source_key'],x['population'],x['claim_text'],x['comparison'],x['metric'],
                   x['numerator'],x['denominator'],x['claim_text'],x['uncertainty'],x['evidence_category'],level,'PROXY_ONLY' if level=='PROXY_ONLY' else 'PASS'])
def append(section,path,key,pop,method,comp,metric,num,den,point,ci,level='SCORE_REANALYZABLE',cat='POST_HOC_REANALYSIS'):
    claims.append([f'C{len(claims)+1:02}',section,str((N/path).relative_to(R)),key,pop,method,comp,metric,num,den,point,ci,cat,level,'PROXY_ONLY' if level=='PROXY_ONLY' else 'PASS'])


source='headroom/paired_headroom_results.csv'
for x in rows(N/source):
    if x['family']!='same':
        continue
    key=' '.join(x[k] for k in ('panel','src','tgt'))
    assert int(x['tp'])+int(x['fn'])==int(x['regressions'])
    for k,a,b in [('recall','tp','regressions'),('precision','tp','decrease'),('inspect','decrease','disagreements')]:
        assert abs(int(x[a])/int(x[b])-float(x[k]))<1e-9
        ci=[x[k+'_lo'],x[k+'_hi']]
        append('RQ3 S15',source,key,x['panel'],'strict T4 drop',x['src']+' to '+x['tgt'],k,x[a],x[b],x[k],','.join(ci) if ci[0] else 'suppressed')
source='statistical_robustness/statistical_sensitivity.csv'
checks=[x for x in rows(N/source) if x['contrast'].startswith('T4 minus')]
assert sum(x['holm_decision_agreement']=='False' for x in checks)==3
for x in checks:
    append('RQ2 S18',source,x['target']+' '+x['panel'],x['panel'],'cluster jackknife','T4 minus confidence','AUROC pp','','',x['point_pp'],x['alternative_lo_pp']+','+x['alternative_hi_pp'],cat='RETROSPECTIVE_SENSITIVITY')
x=json.loads((N/'threshold/threshold_bootstrap_results.json').read_text())['none']
assert x['valid']==10000 and x['omitted']==0
append('RQ1 S17','threshold/threshold_bootstrap_results.json','none','M20-CAP','stratified bootstrap','transfer minus refit','error excess',30,720,30/720,x['exact_law_percentiles'],'SUFFICIENT_STATISTICS_REPRODUCIBLE')
for x in rows(N/'linkage/linkage_sensitivity.csv'):
    if x['group']=='hidden' and x['scores']=='v5_tok_conf+v6_tok_conf':
        append('RQ4 S16','linkage/linkage_sensitivity.csv',x['digits'],'Shared','token confidences only','injective maps','crop regressions','','6',x['reg_min']+'..'+x['reg_max'],'identification range','PROXY_ONLY','RETROSPECTIVE_SENSITIVITY')
for x in rows(N/'sensitivity/guard_boundary_sensitivity.csv'):
    if x['band']=='all':
        append('RQ2 S11','sensitivity/guard_boundary_sensitivity.csv',x['signal'],'80 directions',x['signal'],'loss >5 pp','misses',x['FN'],int(x['TP'])+int(x['FN']),x['FN'],'descriptive',cat='RETROSPECTIVE_SENSITIVITY')
for x in rows(N/'cost_analysis/cost_effectiveness_sensitivity.csv'):
    if x['suite']=='M519-PROSP' and x['src']=='rapid_v4' and x['tgt']=='rapid_v5' and x['budget_pct']=='20' and x['strategy']=='j_codh_t2_fast' and x['incumbent_cached']=='False':
        append('RQ3 S19','cost_analysis/cost_effectiveness_sensitivity.csv','v4 v5 20% no cache','M519-PROSP','Joint T2','Old confidence','break-even ratio',x['hit_gain_vs_old_conf'],x['calls'],x['break_even_q_vs_old_conf'],'modeled',cat='EXPLORATORY')
for x in rows(N/'cost_analysis/depth_matched.csv'):
    key=' '.join(x[k] for k in ('panel','src','tgt','pct'))
    append('RQ3 S19b','cost_analysis/depth_matched.csv',key,x['panel'],'Joint T2','Old T2','recall difference',
           float(x['joint_hits'])-float(x['old_hits']),x['events'],x['recall_difference'],
           x['lo']+','+x['hi'] if x['lo'] else 'suppressed',cat='EXPLORATORY')
for x in rows(N/'cost_analysis/selective_probing.csv'):
    if x['suite']=='M519-PROSP' and x['budget_pct']=='20' and x['incumbent_cached']=='False' and (x['src'],x['tgt']) in [('rapid_v4','rapid_v5'),('rapid_v5','pp_v6')] and x['strategy'] in ['old_t2','old_short_t2','conf_short_t2','lazy_t2','lazy_t4']:
        append('RQ3 S19c','cost_analysis/selective_probing.csv',x['src']+' '+x['tgt']+' no cache 20%',x['suite'],x['strategy'],'eight original policies','yield per review',x['hits'],x['reviews'],float(x['hits'])/int(x['reviews']),'descriptive',cat='EXPLORATORY')
buf=io.StringIO()
w=csv.writer(buf,lineterminator='\n')
w.writerow('claim_id section source_file source_key evaluation_population method comparator metric numerator denominator effect_size confidence_interval analysis_category verification_level status'.split())
w.writerows(claims)
check(N/'claim_ledger.csv',buf.getvalue().encode())
for term in ['30/35','6/12','11/12','2.92, 5.42','22.73','0.070','0.077','134/137','16/5{,}684','post-hoc','8,502']:
    assert term in p,term
assert all(('s%d.tex'%i) in sup for i in range(15,20))
assert r'\documentclass[sigconf,review,anonymous]{acmart}' in p
assert not any(t in p+sup for t in ('TruongTQ','github.com/Truong','/workspace/','reviewer\\_artifact\\_v8'))
files=[V/'main.tex',V/'references.bib',V/'supplementary/supplementary_results.tex',*sorted((V/'generated').glob('*.tex'))]
check(N/'reports/reviewed_sources.sha256',''.join(sha(f.read_bytes())+'  '+str(f.relative_to(R))+'\n' for f in files).encode())
receipt=json.loads((V/'GATE_RECEIPT.json').read_text())
for name,rel in [('paper','main.pdf'),('supplement','supplementary/supplementary_results.pdf')]:
    assert sha((V/rel).read_bytes())==receipt[name]['sha256']
assert (N/'headroom/paired_headroom_figure.pdf').read_bytes()==(V/'figures/paired_headroom_figure.pdf').read_bytes()
assert len(rows(N/'cost_analysis/selective_probing.csv'))==39*3*2*15
assert len(rows(N/'cost_analysis/depth_matched.csv'))==36
print(len(claims),'claims, historical snapshot, sufficient statistics and reviewed source hashes checked.')
