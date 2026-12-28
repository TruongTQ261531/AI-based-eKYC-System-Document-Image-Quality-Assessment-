"""Retrospective cluster resampling for planning only. Rerank both rules in every draw."""
import csv
import gzip
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from research.evidence_contract.rene_followup.analysis import recall

DRAWS = 10000
SEED = 20261228

def pilot(path):
    fields = {}
    with gzip.open(path, 'rt') as f:
        for r in map(json.loads, f):
            if r['suite'] == 'M519-PROSP' and r['reader'] in ('rapid_v5','pp_v6'):
                pair = fields.setdefault(r['field_id'], {})
                assert r['reader'] not in pair
                pair[r['reader']] = r
    templates = sorted({p['rapid_v5']['cluster_id'] for p in fields.values()})
    queue, totals = [], np.zeros(len(templates), int)
    for p in fields.values():
        a,b = p['rapid_v5'],p['pp_v6']
        assert a['cluster_id'] == b['cluster_id']
        i = templates.index(a['cluster_id'])
        totals[i] += 1
        event = int(a['is_correct'] and not b['is_correct'])
        if a['pred_equiv_group'] != b['pred_equiv_group']:
            queue.append((i,event,a['h_opt_t4'],b['h_opt_t4']))
        else:
            assert not event
    idx,y,a,b = np.asarray(queue).T
    assert len(templates) == 33 and totals.sum() == 750 and y.sum() == 12
    return totals,idx.astype(int),y.astype(int),a,b

def scenario(p, rng, n, name, tilt, retention, repeat):
    sizes,index,y,a,b = p
    events = np.bincount(index,weights=y,minlength=len(sizes))
    other = np.bincount(index,weights=1-y,minlength=len(sizes))
    assert sum(events>0)==10
    prob = np.where(events>0,tilt,1.)
    prob /= prob.sum()
    available = rng.binomial(n,retention,size=DRAWS)
    draws = rng.multinomial(available,prob)
    weights = repeat*draws[:,index]
    delta = 100*(recall(a*(1-b),y,weights)-recall(a,y,weights))
    eligible = ((draws@(events>0)>=10) & (draws@(other>0)>=10) & np.isfinite(delta))
    defined = delta[np.isfinite(delta)]
    noise = delta-defined.mean()
    lo,hi = np.percentile(noise[np.isfinite(noise)], [2.5,97.5])
    # Detection in the positive direction is conservative for the two-sided test.
    def power(gain):
        return np.mean(eligible & (gain+noise>hi))
    mde = next((g/10 for g in range(1001) if power(g/10)>=.8),None)
    retained = retention*n
    k = repeat*retained
    return dict(scenario=name,planned_templates=n,retention=retention,event_odds_multiplier=tilt,
                within_template_copies=repeat,expected_retained_templates=retained,
                expected_fields=k*(prob@sizes),expected_queue=k*(prob@(other+events)),
                expected_regressions=k*(prob@events),expected_positive_templates=retained*(prob@(events>0)),
                prevalence=(prob@events)/(prob@sizes),disagreement_rate=(prob@(other+events))/(prob@sizes),
                defined_draws=len(defined),supported_fraction=eligible.mean(),sd_pp=defined.std(ddof=1),
                planning_width95_pp=hi-lo,power_5pp=power(5),power_10pp=power(10),power_15pp=power(15),
                mde80_pp=mde)

if __name__=='__main__':
    p=pilot(ROOT/'reviewer_artifact_v9/data/deidentified_field_scores_v2.jsonl.gz')
    sizes,index,y,*_=p
    e=np.bincount(index,weights=y,minlength=len(sizes))
    print('templates,fields,queue,events,template event-rate variance,field range',
          len(sizes),sum(sizes),len(y),sum(y),(e/sizes).var(ddof=1),min(sizes),max(sizes))
    rng=np.random.default_rng(SEED)
    rows=[scenario(p,rng,n,*args)
          for n in (20,33,100,152,304,474,682)
          for args in [('conservative',.5,.8,1),('pilot',1.,1.,1),('optimistic',1.5,1.,1),
                       ('correlated_copies',1.,1.,2)]]
    with (HERE/'sample_size_plan.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})
