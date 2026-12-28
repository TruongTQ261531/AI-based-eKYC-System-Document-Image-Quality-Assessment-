"""Post-hoc leverage and multiplicity checks on paired frozen scores."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import t
from extension import hr, ROOT, read, selection


def family():
    cells = []
    for panel, records in hr.load(ROOT):
        for src,tgt in hr.PAIRS:
            m,ids,y,_,scores,_ = hr.queue(records,src,tgt)
            y = y.astype(bool)
            if min(len(set(ids[y])),len(set(ids[~y])))<10:
                continue
            for pct in (10,20,30):
                def recall(mask):
                    k = max(1,round(mask.sum()*int(pct)/100))
                    return np.array([
                        100*selection(scores[key][mask],k)[0][y[mask]].sum()/y[mask].sum()
                        for key in ['j_codh_t4','old_conf','old_h_opt']])
                z = recall(ids>=0)
                full = z[0]-z[1:]
                loo = np.array([recall(ids!=i) for i in range(m)])
                se = np.std(loo[:,[0]]-loo[:,1:],axis=0)*np.sqrt(m-1)
                for j,label in enumerate(('A1','A3')):
                    d,s = float(full[j]),float(se[j])
                    cells.append(dict(panel=panel,src=src,tgt=tgt,pct=pct,contrast=label,
                         m=m,events=int(y.sum()),event_clusters=len(set(ids[y])),
                         delta=round(d,6),se=round(s,6),p=float(2*t.sf(abs(d/s),m-1)) if s else 1.))
    n = len(cells)
    assert n==138
    prev = 0.
    for i,r in enumerate(sorted(cells,key=lambda r:r['p'])):
        prev = max(prev,min(1.,(n-i)*r['p']))
        r['holm'] = float(format(prev,".8g"))
        r['p'] = float(format(r["p"],".9g"))
        h = float(t.isf(.025/n,r['m']-1))*r['se'] if r['se'] else 200
        r.update(lo=max(-100,round(r['delta']-h,4)),hi=min(100,round(r['delta']+h,4)))
    ref = {(r['panel'],r['src'],r['tgt'],int(r['budget_pct']),r['reference']):float(r['delta_recall_pp'])
           for r in read(ROOT/'expected_outputs/paired_incremental_value.csv') if r['strategy']=='j_codh_t4'}
    for r in cells:
        key = (r['panel'],r['src'],r['tgt'],r['pct'],'old_conf' if r['contrast']=='A1' else 'old_h_opt')
        assert abs(ref[key]-r['delta'])<1e-5
    return cells


data = ROOT/'data/deidentified_field_scores_v2.jsonl.gz'
sha = hashlib.sha256(data.read_bytes()).hexdigest()
records = [g['pp_v6'] for g in dict(hr.load(ROOT))['M20-SHARED']]
tax = read(ROOT/'reference/semantic_sensitivity.csv')
counts = {r['scenario']:int(r['disregarded_errors']) for r in tax
          if r['population']=='M20-SHARED' and r['reader']=='pp_v6'}
assert counts['exclude_case_only']==2 and counts['exclude_date_format']==0
assert len(records)==len({r['field_id'] for r in records})==1492
errors = [i for i,r in enumerate(records) if not r['is_correct']]
ids = sorted({records[i]['cluster_id'] for i in errors})
assert len(errors)==18 and len(ids)==14
scores = ('h_opt_t4','native_conf')

def aucs(drop=(),correct=()):
    # Mann-Whitney discrimination for correct versus incorrect, half credit for ties.
    kept = [i for i,r in enumerate(records) if r['cluster_id'] not in drop]
    pos = [i for i in kept if records[i]['is_correct'] or i in correct]
    neg = [i for i in kept if not records[i]['is_correct'] and i not in correct]
    def auc(key):
        x = sorted(records[i][key] for i in pos)
        from bisect import bisect_left, bisect_right
        numerator = sum(2*len(x)-bisect_left(x,records[i][key])-bisect_right(x,records[i][key]) for i in neg)
        return numerator/(2*len(x)*len(neg))
    return tuple(map(auc,scores))

def delta(**args):
    a,b=aucs(**args)
    return 100*(a-b)

def summarize(xs):
    return dict(count=len(xs),min_pp=min(xs),max_pp=max(xs),nonnegative=sum(x>=0 for x in xs))
base = aucs()
assert [round(a,4) for a in base]==[.6341,.8614]
out={'input_sha256':sha,'n':len(records),'errors':len(errors),'error_ids':len(ids),
     'auroc_t4':base[0],'auroc_confidence':base[1],'delta_pp':delta(),
     'label_counts':counts,'scope':'Post hoc empirical ranges only. No refitting or causal attribution.'}
for k in (1,2,3):
    out[f'drop_{k}_error_ids']=summarize([delta(drop=pair) for pair in itertools.combinations(ids,k)])
out['relabel_any_two_errors']=summarize([delta(correct=pair) for pair in itertools.combinations(errors,2)])
# Cross-check worst and best possible changes using sum of differences of midranks.
def ranks(key):
    from bisect import bisect_left,bisect_right
    x=sorted(r[key] for r in records)
    return [(bisect_left(x,r[key])+bisect_right(x,r[key])+1)/2 for r in records]
h,c=map(ranks,scores)
d=sorted(h[i]-c[i] for i in errors)
def upper(k):
    return -100*sum(d[:len(errors)-k])/((len(errors)-k)*(len(records)-len(errors)+k))
assert abs(upper(2)-out['relabel_any_two_errors']['max_pp'])<1e-9
out['minimum_arbitrary_error_to_correct_changes_to_erase_negative_sign']=next(
    (k for k in range(len(errors)) if upper(k)>=0),None)
report = dict(studio=out,queue=family())
path = ROOT/'reference/audit11.json'
if sys.argv[1:]==['--record']:
    path.write_text(json.dumps(report,indent=2)+'\n')
assert report==json.loads(path.read_bytes())
print(out)
print(len(report['queue']),sum(r['holm']<.05 for r in report['queue']))
print([r for r in report['queue'] if r['src']=='rapid_v5' and r['tgt']=='pp_v6' and r['pct']==20])
