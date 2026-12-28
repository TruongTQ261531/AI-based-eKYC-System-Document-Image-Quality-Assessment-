"""Post-review sensitivity. Keep all historical guard stops and change only loss labels."""
import csv
from collections import Counter
from pathlib import Path
import sys

REF = Path(__file__).resolve().parents[1]/'reference'

def rows(name):
    with (REF/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

labels = {(r['population'],r['reader'],r['scenario']):r for r in rows('semantic_sensitivity')}
guards = rows('guard_boundary_results')
assert len(labels)==120 and len(guards)==80
with Path(sys.argv[1]).open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('scenario panel old new fields old_errors new_errors loss_pp conf t4'.split())
    for scenario in sorted({k[-1] for k in labels}):
        counts=Counter()
        for g in guards:
            panel=g['population']
            a,b=[labels[panel,g[k],scenario] for k in ('old','new')]
            assert a['n']==b['n']==g['fields']
            x,y=[int(r['remaining_errors']) for r in (a,b)]
            loss=100*(y-x)/int(a['n'])
            out=[]
            for key in ('conf_decision','h_decision'):
                stop=g[key] in ('TP','FP')
                label=('T' if (loss>5)==stop else 'F')+('P' if stop else 'N')
                if scenario=='historical_endpoint':
                    assert abs(loss-float(g['loss_pp']))<1e-6 and label==g[key]
                out.append(label)
                counts[key,label]+=1
            w.writerow([scenario,panel,g['old'],g['new'],a['n'],x,y,round(loss,8),*out])
        print(scenario, [counts[k,'FN'] for k in ('conf_decision','h_decision')], [counts[k,'FP'] for k in ('conf_decision','h_decision')])
