"""Compare the two real analyzers on the same synthetic rows, without rounding."""
import hashlib
import json
from pathlib import Path
import subprocess

from . import c2_37_fixture_v2 as v2
from .test_c2_37_fixture_v2 import change, fixture

SEED = 20261124
PANELS = 128
TRANSITIONS = (('FAULT', 'FAULT'), ('NO_FAULT', 'NO_FAULT'), ('UNKNOWN', 'UNKNOWN'),
               ('INVALID_TEST', 'INVALID_TEST'), ('FAULT', 'UNKNOWN'), ('NO_FAULT', 'UNKNOWN'))
BASE_RATES = dict(coverage='decision_coverage_all', sensitivity='sensitivity_all_labeled_faults',
                  far='FAR_all_labeled_nonfaults', selective_risk='selective_risk')


def panels():
    seed = SEED

    def draw():
        nonlocal seed
        seed = (seed * 1664525 + 1013904223) & 0xffffffff
        return seed / 2**32

    cases = v2.locked_cases()
    for _ in range(PANELS):
        data = fixture()
        outputs = {o['image']: o['record_sha256'] for o in data['outputs']}
        data['truth'] = []
        missing = 0
        for case, decision in zip(cases, data['decisions'], strict=True):
            asserted, checked = TRANSITIONS[int(draw() * len(TRANSITIONS))]
            change(decision, asserted=asserted, checked=checked)
            truth = draw() < .5
            if missing < 8 and draw() < .22:
                missing += 1
                continue
            case_id, field, after = case['case_id'], case['field'], outputs[case['after']]
            data['truth'].append(v2.seal(dict(
                case_id=case_id, field=field, after_record=after, basis='SYNTH_INDEPENDENT',
                value=truth, evidence=v2.digest(['SYNTH_TRUTH', case_id, field, after]))))
        yield data


def javascript_input(data):
    """Translate synthetic evidence records to the v1 schema by case and image."""
    reader = data['reader']
    spec = {f'{key}_sha256': reader[key] for key in ('checkpoint', 'config', 'runtime')}
    spec.update(name=reader['name'], profile=reader['profile'])
    cases = {c['case_id']: c for c in data['membership']}
    statuses = {s['case_id']: s for s in data['statuses']}
    outputs = {o['image']: o['record_sha256'] for o in data['outputs']}
    known = {t['case_id']: t for t in data['truth']}
    js_cases, decisions = [], []
    for case_id, case in cases.items():
        status = statuses[case_id]
        field_kind = 'IDENTIFIER' if case['field'] == 'SYNTH_IDENTIFIER' else 'DATE_FULL'
        js_cases.append(dict(case_id=case_id, physical_id=case['physical_id'], template=case['template'],
                             field_kind=field_kind, before_sha256=case['before'], after_sha256=case['after'],
                             rights=status['rights'] == 'PERMITTED', two_proposals=status['proposals'] == 2,
                             adjudicated=status['adjudicated'], reference_sha256=status['reference'],
                             conditions=status['conditions']))
    for row in data['decisions']:
        case_id = row['case_id']
        case = cases[case_id]
        binding = dict(before_output_sha256=outputs[case['before']], after_output_sha256=outputs[case['after']],
                       reference_sha256=statuses[case_id]['reference'])
        truth = known.get(case_id)
        decisions.append(dict(case_id=case_id, tier=1, endpoint='pointwise',
                              **{arm: dict(binding, state=row[arm]) for arm in v2.ARMS},
                              truth=dict(value=truth['value'] if truth else None,
                                         basis='SYNTHETIC_INDEPENDENT_FIXTURE' if truth else None,
                                         evidence_sha256=truth['evidence'] if truth else None,
                                         after_output_sha256=binding['after_output_sha256'])))
    return dict(schema='C2-37-fixture/1', scope='SYNTHETIC_ONLY', reader=spec, cases=js_cases,
                outputs=[dict(image_sha256=image, reader=spec, output_sha256=h) for image, h in outputs.items()],
                decisions=decisions)


def js_replay(inputs):
    local = Path(__file__).with_name('c2_37_fixture.cjs').resolve()
    script = """
const fs = require('node:fs');
const {analyzeFixture} = require(process.argv[1]);
const panels = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(panels.map(panel => analyzeFixture(panel).metrics)));
"""
    raw = subprocess.check_output(['node', '-e', script, str(local)], input=json.dumps(inputs),
                                  text=True, encoding='utf-8')
    return json.loads(raw)


def project_python(m):
    """Name equivalent endpoints using the existing JS result vocabulary."""
    def rate(r):
        return dict(k=r['numerator'], n=r['denominator'], value=r['value'])

    arms = {}
    for arm in v2.ARMS:
        z = m['arms'][arm]
        b = z['base']
        arms[arm] = {name: rate(b[key]) for name, key in BASE_RATES.items()}
        arms[arm].update(abstention=rate(z['abstention']),
                         states={s: b['status_counts'].get(s, 0) for s in v2.STATES},
                         missed_faults_by_state=z['missed_faults'],
                         sensitivity_missing_truth_bounds=z['sensitivity_bounds'],
                         far_missing_truth_bounds=z['far_bounds'])
    return dict(n=m['candidates'], truth_faults=m['known_faults'], truth_nonfaults=m['known_nonfaults'],
                truth_known=m['known_faults'] + m['known_nonfaults'], truth_missing=m['missing_truth'],
                truth_availability=rate(m['truth_availability']), states=list(m['states']),
                asserted_to_checked=m['matrix'], arms=arms, far_difference=rate(m['far_difference']),
                far_difference_missing_truth_bounds=m['far_difference_bounds'],
                withdrawn_alarms=m['withdrawals']['all'], withdrawn_false_alarms=m['withdrawals']['false_alarms'],
                withdrawn_true_detections=m['withdrawals']['true_detections'],
                withdrawn_unknown_truth=m['withdrawals']['unknown_truth'])


def leaves(value, path=''):
    if isinstance(value, dict):
        for key, item in sorted(value.items()):
            yield from leaves(item, f'{path}.{key}' if path else key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from leaves(item, f'{path}[{index}]')
    else:
        yield path, value


def compare(expected, observed):
    """Keep the path of every differing leaf, including null and boolean distinctions."""
    left, right = dict(leaves(expected)), dict(leaves(observed))
    differences = []
    for path in sorted(left.keys() | right.keys()):
        a, b = left.get(path), right.get(path)
        same_type = type(a) == type(b) or type(a) in (int, float) and type(b) in (int, float)
        if path not in left or path not in right or not same_type or a != b:
            differences.append(dict(path=path, python=a, javascript=b,
                                    missing_in=[name for name, side in [('python', left), ('javascript', right)]
                                                if path not in side]))
    return len(left), differences


def metric_paths():
    return {
        *(f'arms.{a}.{k}.value' for a in v2.ARMS for k in (*BASE_RATES, 'abstention')),
        *(f'arms.{a}.{k}_missing_truth_bounds.{end}' for a in v2.ARMS
          for k in ('sensitivity', 'far') for end in ('minimum', 'maximum')),
        'far_difference.value', 'far_difference_missing_truth_bounds.minimum',
        'far_difference_missing_truth_bounds.maximum',
    }


def replay(input_panels):
    inputs = [javascript_input(panel) for panel in input_panels]
    results = js_replay(inputs)
    if len(results) != len(input_panels):
        raise ValueError('Different number of panels')
    path_set = metric_paths()
    checked = 0
    differences = []
    for index, (panel, js) in enumerate(zip(input_panels, results, strict=True), 1):
        result = v2.analyze(panel)
        py = project_python(result['enrolled_frame']['metrics'])
        if not path_set <= dict(leaves(py)).keys():
            raise ValueError('Metric projection is incomplete')
        scanned, mismatch = compare(py, js)
        checked += scanned
        differences.extend(dict(panel=index, **item) for item in mismatch)
    serialized = json.dumps(input_panels, sort_keys=True, separators=(',', ':')).encode()
    return dict(scope='SYNTHETIC_ONLY', panels=len(input_panels), metric_values=len(input_panels) * len(path_set),
                all_scalar_values=checked, seed=SEED, inputs_sha256=hashlib.sha256(serialized).hexdigest(),
                comparison='exact numeric equality, exact booleans/null and path', discrepancies=differences)


if __name__ == '__main__':
    result = replay(list(panels()))
    print(json.dumps(result, indent=2))
    if result['discrepancies'] or result['metric_values'] != 2688:
        raise SystemExit(1)
