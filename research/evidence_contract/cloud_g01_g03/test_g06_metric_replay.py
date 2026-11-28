"""Synthetic regressions for independent comparison and empty denominators."""
from copy import deepcopy

from . import c2_37_fixture_v2 as v2
from .g06_metric_replay import compare, project_python, replay
from .test_c2_37_fixture_v2 import change, drop, fixture


def test_comparator_catches_changes_even_when_rounded_values_match():
    a = {'r': {'k': 1, 'n': 3, 'value': 1 / 3}, 'maybe': [None, False]}
    b = deepcopy(a)
    b['r'].update(k=2, n=6, value=a['r']['value'] + 1e-12)
    b['maybe'] = [0, 0, None]
    _, mismatches = compare(a, b)
    assert {x['path'] for x in mismatches} == {
        'r.k', 'r.n', 'r.value', 'maybe[0]', 'maybe[1]', 'maybe[2]'
    }
    assert next(x for x in mismatches if x['path'] == 'maybe[2]')['missing_in'] == ['python']


def test_all_missing_truth_keeps_complete_frame_and_zero_rate_denominators():
    data = fixture()
    data['truth'] = []
    report = v2.analyze(data)
    assert report['enrolled_frame']['status'] == 'COMPLETE_SYNTHETIC_FRAME'
    metrics = project_python(report['enrolled_frame']['metrics'])
    assert metrics['truth_availability'] == dict(k=0, n=37, value=0)
    assert metrics['far_difference'] == dict(k=0, n=0, value=None)
    for arm in metrics['arms'].values():
        assert arm['coverage']['n'] == 37
        for rate in ('sensitivity', 'far', 'selective_risk'):
            assert arm[rate] == dict(k=0, n=0, value=None)
        assert arm['sensitivity_missing_truth_bounds']['can_be_undefined'] is True
        assert arm['far_missing_truth_bounds']['can_be_undefined'] is True
    result = replay([data])
    assert result['metric_values'] == 21 and not result['discrepancies']


def test_complete_qualified_frame_can_coexist_with_incomplete_enrolled_frame():
    data = fixture()
    case = data['membership'][0]
    after = case['after']
    affected = {c['case_id'] for c in data['membership'] if c['after'] == after}
    data['outputs'] = [o for o in data['outputs'] if o['image'] != after]
    drop(data, affected)
    for status in data['statuses']:
        if status['case_id'] in affected:
            status['conditions']['primary_removed_after'] = 'FAIL'
            change(status)
    report = v2.analyze(data)
    enrolled = report['enrolled_frame']
    qualified = report['qualified_frame_proposal']
    assert enrolled['expected'] == {'candidates': 37, 'physical_ids': 18}
    assert report['flow']['missing_output']['candidates'] == len(affected)
    assert enrolled['status'] == 'INCOMPLETE_FRAME' and enrolled['metrics'] is None
    assert qualified['status'] == 'COMPLETE_SYNTHETIC_FRAME'
    assert qualified['metrics']['candidates'] == 37 - len(affected)
    assert qualified['fraction_of_enrolled']['denominator'] == 37
