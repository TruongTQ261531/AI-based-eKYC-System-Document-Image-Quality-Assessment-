"""Analyze the frozen run. No evaluator imports."""
from collections import Counter, defaultdict
import math
from statistics import mean

BINARY = frozenset({'FAULT','NO_FAULT'})


def ratio(top, bottom):
    return top / bottom if bottom else None


def counts(pairs):
    out = Counter({key: 0 for key in (
        'rows', 'missing_output', 'eligible', 'eligible_admitted', 'ineligible',
        'unsupported', 'admitted', 'faults', 'nonfaults', 'tp', 'fp',
        'binary_wrong', 'unknown', 'invalid',
    )})
    for world, result in pairs:
        out['rows'] += 1
        if result is None:
            out['missing_output'] += 1
            continue
        binary = result in BINARY
        fault, eligible = world['fault'], world['eligible']
        out['eligible'] += eligible
        out['eligible_admitted'] += eligible and binary
        out['ineligible'] += not eligible
        out['unsupported'] += not eligible and binary
        out['admitted'] += binary
        out['faults'] += fault
        out['nonfaults'] += not fault
        out['tp'] += fault and result == 'FAULT'
        out['fp'] += not fault and result == 'FAULT'
        out['binary_wrong'] += binary and (result == 'FAULT') != fault
        out['unknown'] += result == 'UNKNOWN'
        out['invalid'] += result == 'INVALID_TEST'
    return dict(out)


def rates(c):
    return {
        'unsupported_rate': ratio(c['unsupported'], c['ineligible']),
        'eligible_coverage': ratio(c['eligible_admitted'], c['eligible']),
        'coverage': ratio(c['admitted'], c['rows'] - c['missing_output']),
        'selective_risk': ratio(c['binary_wrong'], c['admitted']),
        'far': ratio(c['fp'], c['nonfaults']),
        'sensitivity': ratio(c['tp'], c['faults']),
        'eligible_rejected': c['eligible'] - c['eligible_admitted'],
    }


def hidden_bounds(pairs, modes):
    labeled = []
    a = b = 0
    for world, state in pairs:
        if state is None:
            continue
        index = int(world['profile'].rsplit('-',1)[1])
        if (index + modes.index(world['mode'])) % 3 == 0:
            a += state == 'FAULT'
            b += state != 'FAULT'
        else:
            labeled.append((world,state))
    c = counts(labeled)
    return {
        'missing_truth': a+b, 'missing_with_alarm': a,
        'far': [ratio(c['fp'],c['nonfaults']+b),ratio(c['fp']+a,c['nonfaults']+a)],
        'sensitivity': [ratio(c['tp'],c['faults']+b),ratio(c['tp']+a,c['faults']+a)],
    }


def summarize(worlds, predictions, config):
    if len(worlds) != len(predictions) or any(w['case'] != p['case'] for w,p in zip(worlds,predictions)):
        raise ValueError('Prediction and truth membership/order mismatch')
    by_profile = defaultdict(list)
    for i, world in enumerate(worlds):
        by_profile[world['profile']].append(i)
    result = dict(rows=len(worlds), profiles=len(by_profile), methods={}, paired_primary={}, parity={})
    for name in config['methods']:
        pairs = [(w, p['states'][name][0] if p['states'] else None) for w,p in zip(worlds,predictions)]
        metrics = counts(pairs)
        result['methods'][name] = dict(
            counts=metrics, rates=rates(metrics), missing_truth_sensitivity=hidden_bounds(pairs,config['reader_modes']),
            scenarios={s:counts([row for row in pairs if row[0]['scenario']==s]) for s in config['scenarios']},
            layouts={str(j):counts([row for row in pairs if row[0]['layout']==j]) for j in range(3)},
        )
        result['parity'][name] = sum(bool(p['states']) and p['states'][name][0]!=p['states']['d4_checked'][0]
                                    for p in predictions)
    radius = math.sqrt(2*math.log(2*len(config['planned_primary'])/config['alpha'])/len(by_profile))
    for name in config['planned_primary']:
        differences = []
        for group in by_profile.values():
            delta = []
            for i in group:
                world, pred = worlds[i], predictions[i]['states']
                if world['eligible'] or pred is None:
                    continue
                delta.append(int(pred['d4_checked'][0] in BINARY)-int(pred[name][0] in BINARY))
            differences.append(mean(delta))
        estimate = mean(differences)
        result['paired_primary'][name] = dict(
            cluster_n=len(differences), delta=estimate, radius=radius,
            interval=[max(-1.,estimate-radius),min(1.,estimate+radius)],
            distribution={str(k):v for k,v in sorted(Counter(differences).items())},
        )
    return result
