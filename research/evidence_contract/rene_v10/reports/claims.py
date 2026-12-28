"""Build the scoped ledger for the archived results, v10 additions and inference wording."""
import csv
from pathlib import Path
import re

n=Path(__file__).resolve().parents[1]
root=n.parents[2]
m=root/'manuscript_v10'
o=n.parent/'rene_v9'
data=[]
with (o/'claim_ledger.csv').open() as stream:
    for r in csv.DictReader(stream):
        assert (root/r['source_file']).is_file()
        loc=re.sub(r'\bS([1-9]|1[0-4])(?!\d)',r'H\1',r['section'])
        pop=r['evaluation_population']
        unit=('template' if 'M519' in pop else 'physical ID' if 'M20' in pop else 'panel specific')
        source=r['source_file']
        if 'timing' in source:
            unit='one host, repeated crop timings'
        if 'linkage/' in source:
            unit='application case, no independent key'
        data.append([r['claim_id'],loc,source,r['metric']+' '+r['method']+' '+r['comparator'],pop,
                     unit,r['verification_level'],r['confidence_interval'],r['analysis_category'],
                     'Preserve analysis scope and H numbering',r['effect_size']])

groups=[
('Mix','composition_robustness/leave_one_type_out.csv','M20-CAP','physical ID within type','REPRODUCED','pointwise and separate family Bonferroni','Observed weights and fixed cutoffs only','9/10 clear 2 pp, 7 adjusted'),
('Pairs','composition_robustness/leave_two_types_out.csv','M20-CAP','physical ID within type','REPRODUCED','pointwise and separate family Bonferroni','No new sampling','35/45 clear 2 pp, 21 adjusted'),
('Stress','composition_robustness/reweighting_scenarios.csv','M20-CAP','physical ID','VERIFIED','fixed-weight t','Post-selection weights','2.08 to 6.25 pp at 20 to 60 percent event-type mass'),
('Ranking','composition_robustness/statistical_sensitivity_v10.csv','PROSP and studio','template or physical ID','REPRODUCED','jackknife and historical Holm','Separate families and overlapping studio panels','Three method-sensitive decisions'),
('Link','linkage/linkage_summary.json','six hidden captures','four IDs','PROXY_ONLY','identity unknown','No stage attribution','0/6 verified'),
('Matches','linkage/linkage_sensitivity.csv','Shared','score signature','PROXY_ONLY','range of injective maps','No identity claim','4/6 crop breaks in four-score proxy'),
('Guard','statistical_robustness/guard_scoring.csv','80 directions','dependent panel comparisons','VERIFIED','six retrospective recodings','No lexical equivalence assumed','Four T4-only detections become false stops'),
('Hybrid','statistical_robustness/streaming_hybrid_receipt.json','four panels','template or physical ID','BLOCKED_INPUT','historical summary only','No development ranks','No streaming sensitivity claim'),
('Batch','statistical_robustness/hybrid_batch_sensitivity.csv','four panels','template or physical ID','REPRODUCED','jackknife refitting','Batch only','20 AUROCs'),
('Yield','baseline_analysis/paired_incremental_value.csv','PROSP','template','REPRODUCED','paired cluster percentile','Sparse events, post hoc','7 common, 3 confidence-only and 2 T4-only'),
('Policy','baseline_analysis/staged_probing_results.csv','PROSP','template','VERIFIED','post-hoc paired bootstrap','No untouched data or rebatching','214 and 137 candidate fields with early stopping'),
('Time','baseline_analysis/cost_break_even_v10.csv','PROSP','queue, serial timing model','VERIFIED','scenario','No service timing','322.69 vs 168.45 added seconds'),
('Power','external_validation/sample_size_plan.csv','v5 to v6 pilot','template','VERIFIED','location-shift planning scenarios','No realized external power','0.613 to 0.983 at 304'),
('External','external_validation/dataset_eligibility_matrix.csv','19 groups','no enrolled unit','BLOCKED_INPUT','no external interval','Screen bounded by access','No validation claim'),
('Replay','artifact/clean_room_reproduction_report.md','offline bundle','archive','REPRODUCED','exact file checks','No raw pipeline','Offline scope'),
('Model','provenance/model_audit.md','five readers','reader package','PARTIAL','configuration audit','No causal version effect','v6 digest mismatch'),
('Calibration','composition_robustness/threshold_intervals.csv','M20-CAP','physical ID','REPRODUCED','conditional 95 percent intervals','No DEV refit','4.17 pp'),
('Population','composition_robustness/population_overlap.csv','mobile and studio','template or ID','VERIFIED','descriptive','No independent panel claim','Nested and overlapping'),
('Citations','literature/citation_claim_mapping_v10.csv','cited sources','record','PARTIAL','support by source','Publication checks incomplete','36 cited works'),
('Checks','../../../reviewer_artifact_v10/data/se08r_aggregate.json','M20-CAP','physical ID','REPRODUCED','historical transition counts','No causal stage attribution','Application-level gate changes'),
('Timing','../../../reviewer_artifact_v10/reference/S12_timing.csv','historical crops','single host','REPRODUCED','timing summary','Throughput not measured','100 crops, repeated calls'),
('Ablation','../../../reviewer_artifact_v10/data/confirmatory_novelty_aggregate.json','historical crops','template or ID','PARTIAL','archived adjusted tests','No additional OCR','Historical results'),
('Warnings','../../../reviewer_artifact_v10/headroom/paired_headroom_results.csv','four panels','template or ID','REPRODUCED','pointwise resampling','No fixed workload implied','12 within-family warnings')]
index={r[0]:r for r in groups}
def add(id,loc,name,claim=None):
    label,f,p,u,s,ci,limit,summary=index[name]
    assert (n/f).is_file(),f
    data.append([id,loc,str((n/f).resolve().relative_to(root)),label,p,u,s,ci,limit,'Retain qualification',claim or summary])
for i,(group,loc) in enumerate(zip(groups,['RQ1 S6','RQ1 S6','S6','RQ2 S7 S18','S13','H8 S16','RQ2 H11','RQ2 S8','S8','RQ3 S9 S10','S11','S12','S14','S14','Availability','S2','RQ1 S5','S1','Related work','RQ4 H1','Discussion H12','H9','S15'],strict=True)):
    add(f'V{i+1:02}',loc,group[0])
for paper,mapping in [('main.tex',{'Citations':[115],'Population':[156],'Calibration':[243],'Hybrid':[293],'Ranking':[296],'Ablation':[306,367],'Power':[346,347],'Link':[359,386],'Replay':[396,412,414],'Checks':[399]}),
        ('supplementary/supplementary_results.tex',{})]:
    lines=(m/paper).read_text().splitlines()
    for i,line in enumerate(lines,1):
        if 'concept_significance' in line or not re.search('significan|robust|reliab|independen|replicat|reproduc|confirm|generaliz',line,re.I):
            continue
        if mapping:
            label,=[k for k,v in mapping.items() if i in v]
        else:
            label=next((k for key,k in [('Independent key','Link'),('19 candidate','External'),('warning','Warnings'),('headroom','Matches'),('four regression','Matches'),('S8 CSV','Matches'),('forensic','Matches'),('stratified','Calibration'),('two captures','Calibration'),('per-signal intervals','Guard'),('guard','Guard'),('blur','Ablation'),('templates','Power'),('assumed gain','Power')] if key in line),'Replay')
        add(('M' if mapping else 'S')+str(i),paper+' line '+str(i),label,line.strip())
with (n/'reports/claim_audit_v10.csv').open('w',newline='') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('claim_id manuscript_location evidence_source estimand population independent_unit verification_status uncertainty limitation required_revision claim_or_result'.split())
    w.writerows(data)
print(len(data),'claims and wording checks')
