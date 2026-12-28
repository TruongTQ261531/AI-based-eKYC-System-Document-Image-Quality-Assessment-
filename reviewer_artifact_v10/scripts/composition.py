"""Retrospective composition checks. Run with --out DIRECTORY from any directory."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binom, t

ROOT = Path(__file__).resolve().parents[1]
for directory in ('threshold', 'statistical_robustness'):
    sys.path.insert(0, str(ROOT / directory))
import reproduce_locked_threshold as locked
import alternative_inference as alt
from alternative_inference import hr


def save(out, stem, rows):
    locked.require(rows and all(r.keys() == rows[0].keys() for r in rows), stem)
    hr.save(out / (stem + '.csv'), rows)


def mix_estimate(groups, margin):
    result = locked.estimate(groups)
    n = sum(g['n_j'] for g in groups)
    h = sum(g['n_Dhalf'] for g in groups)
    return dict(status='ESTIMABLE', physical_ids=n, captures=2*n, event_ids=h,
                extra_errors=h, extra_correct=sum(g['extra_correct'] for g in groups),
                df=result['df'], effect_pp=100*result['estimate'],
                se_pp=100*result['stratified_cluster_se'], lo_pp=100*result['lo'],
                hi_pp=100*result['hi'], margin_pp=100*margin,
                lower_above_margin=result['lo'] > margin)


def reweight(out, groups, margin):
    def array(key):
        return np.array([g[key] for g in groups], dtype=float)
    n = array('n_j')
    exposed = array('n_Dhalf') > 0
    scenarios = {'observed': n/n.sum(), 'equal_types': np.ones(len(n))/len(n)}
    for fraction in (.2, .3, .5, .6, .8):
        scenarios[f'event_types_{fraction:.0%}'] = np.where(
            exposed, fraction/exposed.sum(), (1-fraction)/(~exposed).sum())
    rows = []
    for label, w in scenarios.items():
        locked.require(np.isclose(w.sum(), 1) and min(w) > 0, 'weight sum')
        neff = 1 / sum(w*w/n)
        effect = w @ array('mean_D')
        se = np.sqrt((w*w/n) @ array('sample_variance_D'))
        radius = t.ppf(.975, n.sum()-len(n))*se
        row = dict(scenario=label, status='RETROSPECTIVE', id_ess=neff,
                   type_ess=1/(w@w), max_weight=max(w), effect_pp=100*effect, se_pp=100*se,
                   lo_pp=100*(effect-radius), hi_pp=100*(effect+radius),
                   lower_above_margin=effect-radius > margin)
        for arm in ('transfer', 'refit'):
            e = w @ (array(arm+'_error')/(2*n))
            coverage = e + w @ (array(arm+'_correct')/(2*n))
            # Invert Hoeffding for E[accepted_error - risk*accepted] = 0.
            # Each independent ID contributes its two-capture mean, range length one.
            risk = e/coverage
            bound = np.sqrt(np.log(40)/(2*neff))/coverage
            row.update({arm+'_coverage': coverage, arm+'_risk': risk,
                        arm+'_risk_lo': max(0., risk-bound), arm+'_risk_hi': min(1., risk+bound)})
        row.update({'weight_'+g['document_type']: weight for g, weight in zip(groups, w)})
        rows.append(row)
    rows.append(dict.fromkeys(rows[0], None))
    rows[-1].update(scenario='population_informed', status='BLOCKED_INPUT')
    save(out, 'reweighting_scenarios', rows)


def sampling(out, groups, margin):
    """Exact empirical bootstrap laws from identifiable ID frequencies."""
    plan = mix_estimate(groups, margin)
    n, h = plan['physical_ids'], plan['event_ids']
    by_type = [(g['n_j'], g['n_Dhalf']) for g in groups]
    rows = []
    for method, blocks in (('within_type', by_type), ('pooled_ID', [(n, h)])):
        pmf = np.ones(1)
        for size, events in blocks:
            pmf = np.convolve(pmf, binom.pmf(np.arange(size+1), size, events/size))
        rate = np.arange(n+1)*50/n
        mean = pmf @ rate
        locked.require(np.isclose(pmf.sum(), 1) and np.isclose(mean, plan['effect_pp']), method)
        lo, hi = rate[np.searchsorted(pmf.cumsum(), [.025, .975])]
        rows.append(dict(method=method, law='exact_percentile', physical_ids=n,
                         captures=2*n, event_ids=h, effect_pp=mean,
                         se_pp=np.sqrt(pmf @ (rate-mean)**2), lo_pp=lo, hi_pp=hi,
                         lower_above_margin=lo > 100*margin))
    save(out, 'cluster_bootstrap_results', rows)
    # Delete one physical ID at a time, allowing the empirical type mix to vary.
    values = np.repeat([0., 50.], [n-h, h])
    jack = (values.sum()-values)/(n-1)
    se = np.sqrt((n-1)*np.mean((jack-jack.mean())**2))
    r = t.ppf(.975, n-1)*se
    rows.append(dict(rows[0], method='delete_ID', law='jackknife_t', se_pp=se,
                     lo_pp=values.mean()-r, hi_pp=values.mean()+r,
                     lower_above_margin=values.mean()-r > 100*margin))
    rows.insert(0, dict(method='stratified_ID', law='locked_t',
                        **{key: plan[key] for key in list(rows[0])[2:]}))
    save(out, 'threshold_intervals', rows)


def threshold(out):
    lock = json.loads((ROOT/'threshold/locked_inputs.json').read_bytes())
    source = json.loads((ROOT/'data/se08r_aggregate.json').read_bytes())
    locked.require(source['preinference_lock_sha256'] == lock['lock_sha256'], 'lock')
    block = source['policies']['none']['same_target_cutoff_transfer_vs_requalified']
    sizes = lock['enrollment']['ids_by_type']
    margin = lock['primary']['margin']
    groups = locked.frequencies(block, sizes)
    total = locked.transitions(block, 2*sum(sizes.values()))
    locked.require(len(groups) == 10 and set(sizes.values()) == {36} and margin == .02
                   and (total['extra_errors'], total['extra_correct']) == (30, 34), 'design')
    for g in groups:
        arm = locked.transitions(block['strata']['type/'+g['document_type']], 2*g['n_j'])
        g.update(arm, event_share=arm['extra_errors']/total['extra_errors'],
                 contribution_pp=100*arm['extra_errors']/total['captures'])
    for col in ('transfer_correct', 'transfer_error', 'refit_correct', 'refit_error'):
        locked.require(sum(g[col] for g in groups) == total[col], 'strata mismatch')
    save(out, 'type_contribution_decomposition', groups)
    sampling(out, groups, margin)
    reweight(out, groups, margin)
    for k, stem in [(1, 'leave_one_type_out'), (2, 'leave_two_types_out')]:
        rows = []
        for subset in combinations(sorted(sizes), k):
            kept = [g for g in groups if g['document_type'] not in subset]
            rows.append(dict(excluded='|'.join(subset), **mix_estimate(kept, margin)))
        # Additional familywise descriptive reference within each exclusion series.
        for r in rows:
            lower = r['effect_pp']-t.ppf(1-.025/len(rows), r['df'])*r['se_pp']
            r.update(bonferroni_lo_pp=lower, bonferroni_lower_above_margin=lower > 100*margin)
        save(out, stem, rows)

    contrasts = []
    for name in ('photo', 'scan'):
        arm = locked.transitions(block['strata']['modality/'+name], sum(sizes.values()))
        h, n = arm['extra_errors'], arm['captures']
        contrasts.append((name, h, n, h/n))
    # No extra-error ID is positive on both modalities, so the signed paired
    # difference has known counts of +1, -1 and zero without reconstructing IDs.
    a, b = (r[1] for r in contrasts)
    locked.require(a+b == total['extra_errors'], 'modalities')
    contrasts.append(('photo_minus_scan', a+b, n, (a-b)/n))
    rows = []
    for name, h, n, effect in contrasts:
        se = np.sqrt((h/n-effect**2)/(n-1))
        r = t.ppf(.975, n-1)*se
        rows.append(dict(modality=name, physical_ids=n, captures=n if name != 'photo_minus_scan' else 2*n,
                         event_ids=h, effect_pp=100*effect, se_pp=100*se,
                         lo_pp=100*(effect-r), hi_pp=100*(effect+r)))
    save(out, 'capture_modality', rows)


def influence(panel, fields, deletions, bounds, modalities):
    mobile = panel.startswith('M519')
    clusters, index, sizes = np.unique([r[hr.C]['cluster_id'] for r in fields],
                                       return_inverse=True, return_counts=True)
    for old, new in hr.PAIRS[:3]:
        m, ids, events, _, scores, flags = hr.queue(fields, old, new)
        common = dict(panel=panel, unit='template' if mobile else 'physical_ID', old=old, new=new)
        event_counts = np.bincount(ids, weights=events, minlength=m).astype(int)
        for j in range(-1, m):
            kept = ids != j
            left = np.delete(event_counts, j) if j >= 0 else event_counts
            positive = int(events[kept].sum())
            caught = int(events[kept] @ flags['strict'][kept])
            k = max(1, round(.2*kept.sum()))
            def hits(key):
                return float(hr.rank_hits(scores[key][kept], events[kept],
                             np.ones((1, kept.sum()), int), np.array([k]))[0])
            inc, joint = hits('old_h_opt'), hits('j_codh_t4')
            row = dict(**common, fields=len(fields)-(sizes[j] if j >= 0 else 0),
                       clusters=len(left), event_clusters=np.count_nonzero(left),
                       effective_event_clusters=hr.ratio(positive**2, left@left),
                       disagreements=int(kept.sum()), regressions=positive, flagged_regressions=caught,
                       recall=hr.ratio(caught, positive), reviews=k, incumbent_hits=inc, joint_hits=joint,
                       gain_pp=hr.ratio(100*(joint-inc), positive))
            if j < 0:
                modalities.append(row)
            else:
                deletions.append(dict(removed=clusters[j], **row))
        if mobile:
            caught = np.bincount(ids, weights=events*flags['strict'], minlength=m).astype(int)
            missed = event_counts-caught
            # Any one clip can remove at most one template's hits or misses.
            # Permit deleting arbitrary subsets, relaxing the unknown clip partition.
            lo = hr.ratio(caught.sum()-max(caught), events.sum()-max(caught))
            hi = hr.ratio(caught.sum(), events.sum()-max(missed))
            bounds.append(dict(**common, clip_deletion_status='BLOCKED_INPUT', regressions=int(events.sum()),
                               min_remaining=int(events.sum()-max(event_counts)), max_remaining=int(events.sum()),
                               outer_recall_lo=lo, outer_recall_hi=hi))


def scores(out):
    archive = json.loads((ROOT/'data/confirmatory_novelty_aggregate.json').read_bytes())
    panels = dict(hr.load(ROOT))
    stats, deletions, bounds, modalities = [], [], [], []
    for panel, fields in panels.items():
        stats.extend(alt.readers(panel, fields, archive))
        influence(panel, fields, deletions, bounds, modalities)
    all_only = [r for r in panels['M20-ALL'] if not r[hr.C]['in_m20_shared']]
    influence('M20-ALL-minus-SHARED', all_only, deletions, bounds, modalities)
    panels['M20-ALL-minus-SHARED'] = all_only
    overlap = []
    for x, y in combinations(panels, 2):
        def shared(key):
            return len(set.intersection(*[{r[hr.C][key] for r in panels[p]} for p in (x, y)]))
        same = x[:3] == y[:3]
        overlap.append(dict(panel1=x, panel2=y, common_field_keys=shared('field_id'),
                            common_templates=shared('cluster_id') if same and x.startswith('M519') else None,
                            common_physical_ids=shared('cluster_id') if same and x.startswith('M20') else None,
                            common_clip_keys='BLOCKED_INPUT' if same and x.startswith('M519') else 'NA'))
    save(out, 'population_overlap', overlap)
    save(out, 'modality_sensitivity', modalities)
    save(out, 'template_sensitivity', [r for r in deletions if r['unit']=='template'])
    save(out, 'id_sensitivity', [r for r in deletions if r['unit']=='physical_ID'])
    save(out, 'clip_sensitivity', bounds)
    save(out, 'statistical_sensitivity_v10', stats)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    output = parser.parse_args().out
    output.mkdir(parents=True, exist_ok=True)
    threshold(output)
    scores(output)
