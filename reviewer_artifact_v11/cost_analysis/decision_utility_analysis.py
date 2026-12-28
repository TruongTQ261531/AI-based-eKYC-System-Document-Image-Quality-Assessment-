"""Utility, break-even and Pareto sensitivity on fixed review queues."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'headroom'))
import paired_headroom_analysis as hr

EPS = 1e-7
# Units are fractions of benefit of one detected event plus penalty avoided.
SCENARIOS = {'free':(0,0),'human':(.1,.00001),'queries':(.001,.01),'balanced':(.02,.001)}


def calls_per_field(strategy,cache):
    level = {'old_h_opt':4,'j_codh_t2_fast':2,'j_codh_t4':4}.get(strategy,0)
    if not level:
        return 0
    incumbent = 0 if cache else (3*level+1)
    return incumbent + (0 if strategy=='old_h_opt' else 3*level+1)


def dominates(a,b):
    return (a['reviews']<=b['reviews'] and a['calls']<=b['calls'] and
            a['hits']>=b['hits']-EPS and (a['reviews']<b['reviews'] or
            a['calls']<b['calls'] or a['hits']>b['hits']+EPS))


def utility(a,h,q):
    return a['hits']-h*a['reviews']-q*a['calls']


def query_range(a,options,h):
    """Intersection of constraints U(a)>=U(x) for a fixed review cost, q>=0."""
    lower,upper = 0.,float('inf')
    for x in options:
        dq = a['calls']-x['calls']
        gain = utility(a,h,0)-utility(x,h,0)
        if dq>0:
            upper = min(upper,gain/dq)
        elif dq<0:
            lower = max(lower,gain/dq)
        elif gain < -EPS:
            return 'never'
    if upper<lower-1e-12:
        return 'never'
    return f'[{lower:.9g},{max(upper,0.):.9g}]'


def read(root,cache):
    tasks = defaultdict(list)
    with (root/'reference/cost_effectiveness.csv').open() as f:
        for r in csv.DictReader(f):
            n = int(r['disagreements'])
            p = int(r['regressions'])
            label = r['strategy']
            if (int(r['extra_calls_max_per_field']) != calls_per_field(label,False)
                    or int(r['extra_calls_max_queue']) != n*calls_per_field(label,False)):
                raise ValueError('ceiling mismatch')
            if abs(float(r['expected_hits'])+float(r['missed'])-p)>EPS:
                raise ValueError('yield mismatch')
            task = r['suite'],r['src'],r['tgt']
            tasks[task].append(dict(budget_pct=int(r['budget_pct']),strategy=label,
                reviews=int(r['reviews']),disagreements=n,regressions=p,
                hits=float(r['expected_hits']),calls=n*calls_per_field(label,cache)))
    return tasks


def analyze(options):
    if len(options)!=24:
        raise ValueError('incomplete budgets')
    n,p = options[0]['disagreements'],options[0]['regressions']
    endpoints = [dict(budget_pct=b,strategy=s,reviews=k,hits=v,calls=0)
                 for b,s,k,v in [(0,'none',0,0),(100,'all',n,p)]]
    choices = options+endpoints
    for a in options:
        rivals = [x for x in options if x['budget_pct']==a['budget_pct']]
        ref = next(x for x in rivals if x['strategy']=='old_conf')
        diff = a['hits']-ref['hits']
        fixed = [x for x in rivals if dominates(x,a)]
        overall = [x for x in choices if dominates(x,a)]
        row = dict(**a,missed=p-a['hits'],hit_gain_vs_old_conf=diff,
                   calls_per_additional_hit=a['calls']/diff if diff>EPS else None,
                   break_even_q_vs_old_conf=diff/a['calls'] if diff>EPS and a['calls'] else None,
                   dominated_fixed=bool(fixed),dominated_across_budgets=bool(overall),
                   fixed_dominators='|'.join(x['strategy'] for x in fixed),
                   q_range_fixed=query_range(a,rivals,0),
                   q_range_all_h002=query_range(a,choices,.02))
        for name,(h,q) in SCENARIOS.items():
            value = utility(a,h,q)
            best = max(utility(x,h,q) for x in choices)
            row[name+'_value'] = value
            row[name+'_regret'] = best-value
            row[name+'_best'] = '|'.join(f"{x['strategy']}@{x['budget_pct']}" for x in choices
                                       if utility(x,h,q)>=best-EPS)
        yield row


def selected_upper(old, new, k):
    """Visit largest upper bounds first. Never stop at a tie with the kth score."""
    import numpy as np
    import heapq
    if not (np.all((old>=0)&(old<=1)) and np.all((new>=0)&(new<=1))):
        raise ValueError('Headroom outside [0,1]')
    best=[]
    score=np.full(len(old),-1.)
    for i in np.argsort(-old,kind='stable'):
        if len(best)==k and old[i]<best[0]:
            break
        score[i]=old[i]*(1-new[i])
        heapq.heappush(best,score[i])
        if len(best)>k:
            heapq.heappop(best)
    return score, int((score>=0).sum())


def selective(root):
    """Exploratory sensitivity. Keep all directions, cache states and review budgets."""
    import numpy as np
    panels=dict(hr.load(root))
    for cache in (False,True):
        for (s,a,b),options in read(root,cache).items():
            records=panels[s.replace('ALL1644','ALL')]
            pair=[(x[a],x[b]) for x in records if x[a]['pred_equiv_group']!=x[b]['pred_equiv_group']]
            y=np.array([x['is_correct'] and not z['is_correct'] for x,z in pair])
            conf=np.array([x['native_conf'] for x,z in pair])
            n=len(pair)
            for pct in (10,20,30):
                rivals=[x.copy() for x in options if x['budget_pct']==pct]
                k=rivals[0]['reviews']
                assert k==max(1,round(n*pct/100))
                def hits(score):
                    return float(hr.rank_hits(score,y,np.ones((1,n)),np.array([k]))[0])
                def append(label,score,calls):
                    rivals.append(dict(strategy=label,hits=hits(score),calls=int(calls),reviews=k))
                for depth,full in [(2,'j_codh_t2_fast'),(4,'j_codh_t4')]:
                    key='h_opt_t'+str(depth)
                    old,new=np.asarray([(x[key],z[key]) for x,z in pair]).T
                    c=1+3*depth
                    base=0 if cache else n*c
                    if depth==2:
                        append('old_t2',old,base)
                    joint=old*(1-new)
                    score,queries=selected_upper(old,new,k)
                    assert abs(hits(score)-next(x['hits'] for x in rivals if x['strategy']==full))<EPS
                    append(f'lazy_t{depth}',score,base+queries*c)
                    for rule,rank in [('old',old),('conf',conf)]:
                        keep=rank>=np.sort(rank)[-min(n,k*2)]
                        calls=(base if rule=='old' else (0 if cache else keep.sum()*c))+keep.sum()*c
                        append(f'{rule}_short_t{depth}',np.where(keep,joint,-1.),calls)
                for x in rivals:
                    yield dict(suite=s,src=a,tgt=b,budget_pct=pct,incumbent_cached=cache,reviews=k,
                               strategy=x['strategy'],hits=x['hits'],max_calls=x['calls'],
                               price_range=query_range(x,rivals,0),
                               full_range=query_range(x,rivals[:9],0) if x in rivals[:9] else '',
                               dominated=any(dominates(o,x) for o in rivals))


def depth_matched(root):
    """Same-depth comparison on paired full-roster cluster replicates."""
    import numpy as np
    for panel,records in hr.load(root):
        for a,b in hr.PAIRS[:3]:
            m,ids,old,_,scores,_=hr.queue(records,a,b)
            so=np.array([x[a]['h_opt_t2'] for x in records
                         if x[a]['pred_equiv_group']!=x[b]['pred_equiv_group']])
            y=old.astype(bool)
            support=min(len(np.unique(ids[z])) for z in (y,~y))
            weights=np.vstack([np.ones(m,dtype=int),hr.resample(m)])[:,ids]
            events=weights[:,y].sum(1)
            for pct in (10,20,30):
                k=np.maximum(1,np.rint(weights.sum(1)*pct/100)).astype(int)
                base,dual=[hr.rank_hits(s,y,weights,k) for s in (so,scores['j_codh_t2_fast'])]
                delta=np.divide(dual-base,events,out=np.full(len(events),np.nan),where=events>0)
                yield dict(panel=panel,src=a,tgt=b,pct=pct,reviews=k[0],events=events[0],
                           old_hits=base[0],joint_hits=dual[0],recall_difference=delta[0],
                           **hr.interval(delta[1:],support))


def run(root,out):
    rows = []
    for cache in (False,True):
        for (s,a,b),options in read(root,cache).items():
            for row in analyze(options):
                rows.append(dict(suite=s,src=a,tgt=b,incumbent_cached=cache,**row))
    hr.save(out/'cost_effectiveness_sensitivity.csv',rows)
    hr.save(out/'selective_probing.csv',list(selective(root)))
    hr.save(out/'depth_matched.csv',list(depth_matched(root)))


if __name__=='__main__':
    args = hr.options()
    run(args.root,args.out)
