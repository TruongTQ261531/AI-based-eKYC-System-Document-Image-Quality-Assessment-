"""Exploratory paired review, cost and preprocessing checks on frozen inputs."""
import argparse
import csv
import json
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[1]
for subdir in ('headroom', 'cost_analysis', 'src', 'statistical_robustness'):
    sys.path.insert(0, str(ROOT/subdir))
import paired_headroom_analysis as hr
import decision_utility_analysis as utility
import alternative_inference as ai
from codh_core import unlabeled_ecdf_hybrid

PANELS = {'M519-TEST': ('m519', ''), 'M519-PROSP': ('m519_prosp', ''),
          'M20-ALL': ('m20', '_all_1644'), 'M20-SHARED': ('m20', '_shared')}
MAIN = ('old_conf', 'old_t2', 'old_h_opt', 'j_codh_t2_fast', 'j_codh_t4')
DEPTHS = {2: ('old_t2', 'j_codh_t2_fast'), 4: ('old_h_opt', 'j_codh_t4')}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def close(x, y):
    if abs(x-y) > 1e-7 or not np.isfinite(x+y):
        raise ValueError((x, y))


def selection(scores, k):
    edge = np.partition(scores, -k)[-k]
    above, tied = scores > edge, scores == edge
    share = (k-above.sum()) / tied.sum()
    w = above + tied*share
    close(w.sum(), k)
    return w, tied.sum(), share


def interval(draws, support, label):
    bounds = hr.interval(draws, support)
    return {label+'_'+key: bounds[key] for key in ('lo', 'hi')}


def policies(scores, pairs, k):
    """No labels. Cost units are additional evaluations of one crop by one reader."""
    n = len(pairs)
    for name in ('random', 'old_conf', 'new_risk', 'j_conf', 'diff_conf'):
        yield name, scores[name], 0, 0, 0
    stages = []
    for depth, (old, joint) in DEPTHS.items():
        key = 'h_opt_t'+str(depth)
        x, z = np.array([(a[key], b[key]) for a, b in pairs]).T
        yield old, x, depth, n, 0
        yield joint, scores[joint], depth, n, n
        lazy, visits = utility.selected_upper(x, z, k)
        if not np.array_equal(selection(lazy,k)[0], selection(scores[joint],k)[0]):
            raise ValueError('lazy boundary mismatch')
        stages.append((f'lazy_t{depth}', lazy, depth, n, visits))
        for rule, rank in [('old', x), ('conf', scores['old_conf'])]:
            size = min(2*k, n)
            keep = rank >= np.partition(rank, -size)[-size]
            visits = int(keep.sum())
            stages.append((f'{rule}_short_t{depth}', np.where(keep, scores[joint], -1.),
                           depth, n if rule == 'old' else visits, visits))
    yield from stages


def boot_hits(scores, y, ids, weights, pct, support):
    """Resample entire roster clusters in pairs. Sparse cells have point estimates only."""
    if support < 10:
        return np.empty(0), np.empty(0), {s: np.empty(0) for s in MAIN}
    stages = {f'{rule}_short_t{d}': (rank,joint)
              for d,(old,joint) in DEPTHS.items()
              for rule,rank in [('old',old),('conf','old_conf')]}
    hits = {s: [] for s in (*MAIN,*stages)}
    for batch in np.array_split(weights, 20):
        w = batch[:,ids]
        n = w.sum(1)
        k = np.minimum(n, np.maximum(1, np.rint(n*pct/100))).astype(int)
        for s in MAIN:
            hits[s].append(hr.rank_hits(scores[s], y, w, k))
        # Reselect the 2k shortlist on every draw, keeping all ties at 2k.
        keep = {}
        for label,(rank,joint) in stages.items():
            if rank not in keep:
                order = np.argsort(-scores[rank],kind='stable')
                end = w[:,order].cumsum(1)
                edge = (end>=np.minimum(2*k,n)[:,None]).argmax(1)
                keep[rank] = w*(scores[rank]>=scores[rank][order[edge],None])
            hits[label].append(hr.rank_hits(scores[joint],y,keep[rank],k))
    n = weights @ np.bincount(ids, minlength=weights.shape[1])
    events = weights @ np.bincount(ids[y], minlength=weights.shape[1])
    return events, np.minimum(n, np.maximum(1, np.rint(n*pct/100))), {
        s: np.concatenate(v) for s,v in hits.items()}


def paired(base, prob, y, boot, support):
    events, reviews, hits = boot
    p = y.sum()
    for ref, name in combinations(MAIN, 2):
        a,b = prob[ref], prob[name]
        # Independent uniform tie breaks across methods, paired field outcomes.
        shared = (a*b)[y].sum()
        gain = b[y].sum() - a[y].sum()
        delta = hits[name]-hits[ref]
        recall = 100*hr.divide(delta, events)
        yield dict(**base, strategy=name, reference=ref, intersection=shared,
                   strategy_only=b[y].sum()-shared, reference_only=a[y].sum()-shared,
                   missed_both=((1-a)*(1-b))[y].sum(), union_reviews=(a+b-a*b).sum(),
                   delta_hits=gain, delta_recall_pp=100*gain/p,
                   delta_precision_pp=100*gain/base['reviews'],
                   recall_valid=int(np.isfinite(recall).sum()), draws=len(delta),
                   **interval(recall, support, 'recall_pp'),
                   **interval(100*hr.divide(delta,reviews), support, 'precision_pp'),
                   **interval(delta, support, 'hits'))


def costs(base, choices, timing):
    for cached in (False, True):
        rows = []
        for s, (h,d,i,j) in choices.items():
            calls = 1+3*d
            a = 0 if cached else i
            seconds = None
            keys = [(base['src'],a), (base['tgt'],j)]
            if all((engine,d) in timing or not count for engine,count in keys):
                seconds = sum(count*timing[engine,d] for engine,count in keys if count)/1000
            rows.append(dict(strategy=s, hits=h, reviews=base['reviews'], calls=(a+j)*calls,
                             incumbent_calls=a*calls, candidate_calls=j*calls,
                             cache_bytes_for_two_depths=16*base['disagreements'] if cached else 0,
                             modeled_added_cpu_s=seconds))
        for i,r in enumerate(rows):
            gain = r['hits']-rows[1]['hits']
            yield dict(**{k:v for k,v in base.items() if k!='reviews'}, **r, incumbent_cached=cached,
                       pair_vs_old_conf_q=gain/r['calls'] if r['calls'] and gain>1e-10 else None,
                       full_range=utility.query_range(r,rows[:9],0) if i<9 else '',
                       price_range=utility.query_range(r,rows,0),
                       dominated=any(utility.dominates(x,r) for x in rows),
                       utility_h002_q001=utility.utility(r,.02,.001),
                       utility_h002_per_s001=(None if r['modeled_added_cpu_s'] is None else
                            r['hits']-.02*r['reviews']-.001*r['modeled_added_cpu_s']))


def review(tables, panel, records, timing):
    m = len({x[hr.A]['cluster_id'] for x in records})
    weights = hr.resample(m)
    for src,tgt in hr.PAIRS:
        _,ids,old,_,scores,_ = hr.queue(records,src,tgt)
        y = old.astype(bool)
        pos,neg = [len(set(ids[z])) for z in (y,~y)]
        support = min(pos,neg)
        pairs = [(x[src],x[tgt]) for x in records
                 if x[src]['pred_equiv_group'] != x[tgt]['pred_equiv_group']]
        n,p = len(y),int(y.sum())
        for pct in (10,20,30):
            k = max(1,round(n*pct/100))
            base = dict(panel=panel,src=src,tgt=tgt,disagreements=n,regressions=p,
                        clusters=m,event_clusters=pos,other_clusters=neg,
                        budget_pct=pct,reviews=k)
            options = list(policies(scores,pairs,k))
            scores.update({s:x for s,x,*_ in options})
            boot = boot_hits(scores,y,ids,weights,pct,support)
            prob,choices = {},{}
            for s,x,d,i,j in options:
                w,ties,f = selection(x,k)
                prob[s] = w
                h = w[y].sum()
                choices[s] = (h,d,i,j)
                table = 'baseline_comparison_v10' if len(choices)<=9 else 'staged_probing_results'
                row = dict(**base,strategy=s,hits=h,missed=p-h,precision=h/k,recall=h/p,
                           cutoff_ties=ties,cutoff_share=f,incumbent_scored=i,candidate_scored=j,
                           uncached_calls=(i+j)*(1+3*d),cached_calls=j*(1+3*d))
                if table=='baseline_comparison_v10':
                    draws = boot[2].get(s,np.empty(0))
                    row.update(**interval(hr.divide(draws,boot[0][:len(draws)]),support,'recall'))
                else:
                    joint = DEPTHS[d][1]
                    ref = boot[2][joint]
                    draws = boot[2].get(s,ref)
                    row.update(delta_vs_full_pp=100*(h-choices[joint][0])/p,
                               **interval(100*hr.divide(draws-ref,boot[0]),support,'vs_full_pp'),
                               **interval(hr.divide(draws,boot[0]),support,'recall'))
                tables[table].append(row)
            tables['paired_incremental_value'].extend(paired(base,prob,y,boot,support))
            tables['cost_break_even_v10'].extend(costs(base,choices,timing))


def validate(tables):
    rows = tables['cost_break_even_v10']
    lookup = {(r['panel'],r['src'],r['tgt'],str(r['budget_pct']),str(r['incumbent_cached']),
               r['strategy']):r for r in rows}
    assert len(lookup)==40*3*2*15
    old = read(ROOT/'cost_analysis/selective_probing.csv')
    assert len(old)==39*3*2*15
    for ref in old:
        item = lookup[ref['suite'].replace('ALL1644','ALL'),ref['src'],ref['tgt'],
                      ref['budget_pct'],ref['incumbent_cached'],ref['strategy']]
        close(float(ref['hits']),item['hits'])
        assert int(ref['max_calls'])==item['calls']
    paired_rows = tables['paired_incremental_value']
    assert len(paired_rows)==1200
    assert sum(bool(r['draws']) for r in paired_rows)==23*3*10
    lookup = {(r['panel'],r['src'],r['tgt'],r['budget_pct']):r for r in paired_rows
              if r['strategy']=='j_codh_t2_fast' and r['reference']=='old_t2'}
    for ref in read(ROOT/'cost_analysis/depth_matched.csv'):
        r = lookup[ref['panel'],ref['src'],ref['tgt'],int(ref['pct'])]
        close(r['delta_recall_pp']/100,float(ref['recall_difference']))
        for key in ('lo','hi'):
            value = r['recall_pp_'+key]
            if ref[key]:
                close(value/100,float(ref[key]))
            else:
                assert value is None
    for r in paired_rows:
        close(sum(r[k] for k in ('intersection','strategy_only','reference_only','missed_both')),
              r['regressions'])
        if (r['panel'],r['src'],r['tgt'],r['budget_pct'],r['strategy'],r['reference'])==(
                'M519-PROSP',hr.B,hr.C,20,'j_codh_t4','old_conf'):
            assert (r['intersection'],r['strategy_only'],r['reference_only'])==(7,2,3)


def batch_hybrid(panel, records, hist):
    """Recompute both empirical CDFs at every deletion, including tied ranks."""
    groups,ids = np.unique([x[hr.A]['cluster_id'] for x in records],return_inverse=True)
    m = len(groups)
    rows = []
    for engine in hr.READERS:
        y,h,c = np.array([(x[engine]['is_correct'],x[engine]['h_opt_t4'],
                           x[engine]['native_conf']) for x in records]).T
        def auc(labels, score):
            return hr.comparison(score[labels==1],score[labels==0])
        def diff(mask):
            z = unlabeled_ecdf_hybrid(h[mask], c[mask])
            return auc(y[mask],z)-auc(y[mask],c[mask])
        z = unlabeled_ecdf_hybrid(h,c)
        point = auc(y,z)
        close(point,hist[engine]['metrics']['ABL_hybrid_batch_t4']['auroc'])
        delta = point-auc(y,c)
        deletes = np.array([diff(ids!=i) for i in range(m)])
        se = np.sqrt((m-1)*deletes.var())
        assert se>0
        radius = t.ppf(.975,m-1)*se
        streaming = hist[engine]['contrasts']['hybrid_stream_t4_vs_conf']['auroc']
        rows.append(dict(panel=panel,reader=engine,fields=len(y),clusters=m,
                         batch_auc=point,delta_vs_conf_pp=100*delta,
                         jack_lo_pp=100*(delta-radius),jack_hi_pp=100*(delta+radius),
                         p=2*t.sf(abs(delta)/se,m-1),streaming_historical_delta_pp=100*streaming['diff'],
                         streaming_reanalysis='BLOCKED_INPUT'))
    for r,p in zip(rows,ai.holm([r['p'] for r in rows])):
        r['batch_holm']=p
    return rows


def normalization(panel, records, tax):
    # Counts of correct-to-error changes after monotone reclassification.
    # Previously wrong on both sides can become a new regression.
    for src,tgt in hr.PAIRS:
        a,b = np.array([(r[src]['is_correct'],r[tgt]['is_correct']) for r in records]).T
        ce,ec,ee = int(a@(1-b)),int(b@(1-a)),int((1-a)@(1-b))
        left,right = (tax[s]['all_errors_breakdown'] for s in (src,tgt))
        assert sum(left.values())==ec+ee and sum(right.values())==ce+ee
        case,ws,date='case_only','whitespace_only','date_format_parser_mismatch'
        for label,keys in [('historical',()),('case',(case,)),('spaces',(ws,)),('date',(date,)),
                           ('case_spaces',(case,ws)),('case_spaces_date',(case,ws,date))]:
            x,z = [sum(count.get(k,0) for k in keys) for count in (left,right)]
            lo = max(0,ce+max(0,x-ec)-z)
            hi = min(ce+min(x,ee),ce+ee-z)
            assert 0<=lo<=hi<=len(records)
            yield dict(panel=panel,src=src,tgt=tgt,fields=len(records),scenario=label,
                       incumbent_reclassified=x,candidate_reclassified=z,baseline_ce=ce,
                       baseline_ec=ec,baseline_ee=ee,min_regressions=lo,max_regressions=hi,
                       accuracy_change_pp=100*(ec-ce+z-x)/len(records))


def selection_sensitivity(all_rows):
    groups = [{r[hr.A]['cluster_id'] for r in all_rows if r[hr.A]['in_m20_shared']==s}
              for s in (True,False)]
    for label,ids in [('all_ids',set.union(*groups)),('overlapping_ids',set.intersection(*groups))]:
        for subset in ('shared','additional','all'):
            records=[r for r in all_rows if r[hr.A]['cluster_id'] in ids and
                     (subset=='all' or r[hr.A]['in_m20_shared']==(subset=='shared'))]
            for src,tgt in hr.PAIRS:
                a,b = np.array([(r[src]['is_correct'],r[tgt]['is_correct']) for r in records]).T
                yield dict(coverage=label,subset=subset,src=src,tgt=tgt,
                           active_ids=len({r[hr.A]['cluster_id'] for r in records}),
                           crops=len(records),regressions=a@(1-b),repairs=b@(1-a),
                           accuracy_change_pp=100*(b-a).mean())


def sensitivity(out, data):
    agg = json.loads((ROOT/'data/confirmatory_novelty_aggregate.json').read_bytes())
    h5 = agg['m519']['h5_mechanisms_and_ablations']
    clipped = [dict(reader=reader, tested=r['total_clipped_tested'],
                    correct_to_incorrect=r['orig_correct_clipped_broken'],
                    fraction_tested=r['orig_correct_clipped_broken']/r['total_clipped_tested'],
                    mean_conf_on_broken=r['mean_clip_native_conf'])
               for reader,r in h5['box_clipping_causal'].items()]
    hybrid, norm = [], []
    for panel,records in data.items():
        where,key = PANELS[panel]
        hist = agg[where]['h1_h2_field_prediction'+key]
        hybrid.extend(batch_hybrid(panel,records,hist))
        tax = h5['residual_taxonomy'] if panel=='M519-TEST' else agg[where][
            'h5_residual_taxonomy'+key.replace('_shared','')]
        norm.extend(normalization(panel,records,tax))
    crops = list(selection_sensitivity(data['M20-ALL']))
    assert len(hybrid)==20 and len(norm)==240 and len(crops)==60 and len(clipped)==4
    for name,rows in [('hybrid_batch_sensitivity',hybrid),('normalization_bounds',norm),
                      ('crop_overlap',crops),('clipping_archive',clipped)]:
        hr.save(out/(name+'.csv'),rows)
    print('20 batch AUROCs reproduced, 240 relabeling bounds and 60 extraction cells.')


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    tables = {k:[] for k in ('baseline_comparison_v10','paired_incremental_value',
                             'staged_probing_results','cost_break_even_v10')}
    timing = {(r['reader'],int(r['mode'][1])):float(r['added_mean_ms'])
              for r in read(ROOT/'reference/S12_timing.csv') if r['mode']!='Base'}
    data = dict(hr.load(ROOT))
    sensitivity(out,data)
    for panel,records in data.items():
        review(tables,panel,records,timing)
    validate(tables)
    for name,rows in tables.items():
        hr.save(out/(name+'.csv'),rows)
    print('40 queues, 23 with paired draws, 3510 v9 cost and yield checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(**vars(parser.parse_args()))
