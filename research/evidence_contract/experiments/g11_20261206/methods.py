"""Executable comparators for the registered one-field metadata task."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from research.evidence_contract.oracle_reliability import controls, mrz_ablation_v1
from .cases import digest

PROFILES = {
    'document': ('id_number', 'identifier', 'documentNumber'),
    'short_dob': ('dob', 'date_yymmdd', 'birthDate'),
    'full_dob': ('dob', 'date_full', None),
    'personal': ('id_number', 'identifier', None),
}


def input_pair(observation):
    key, kind, _ = PROFILES[observation['role']]
    sample = controls.base('G11')
    sample['context'].update(
        contract='C2', key=key, before_pixel_sha256=digest(['logical-before', observation]),
        after_pixel_sha256=digest(['logical-after', observation]),
        mutation_sha256=digest(['logical-mask', observation]),
    )
    payload = sample['reference_payload']
    payload.update(
        field_key=key, value_kind=kind, mutation_sha256=sample['context']['mutation_sha256'],
        provenance='G11 generated logical record; hashes identify logical frames, not pixels',
    )
    for side in ('before', 'after'):
        frame = payload[side]
        frame['pixel_sha256'] = sample['context'][side + '_pixel_sha256']
        frame['sources'][0].update(semantic_key=key, value=observation['declared'])
        frame['sources'].append(dict(
            source_id='backup', semantic_key=key, kind='mrz', state='SUPPORTED',
            value=observation['declared'],
            conditions=dict(semantic_link=observation['bound'], integrity=True, context_present=True),
            mrz=dict(zip(('line1','line2'), observation['lines'])) if observation['lines'] else None,
        ))
    payload['after']['sources'][0]['state'] = 'REMOVED'
    sample['before_raw'] = json.dumps({key: observation['declared']})
    sample['after_raw'] = json.dumps({key: observation['emitted']})
    return controls.inputs(sample)


def upstream_comparator(local, pin):
    source = local / 'ExtractBench' / pin['file']
    import hashlib
    if hashlib.sha256(source.read_bytes()).hexdigest() != pin['sha256']:
        raise ValueError('Pinned official comparator hash mismatch')
    spec = importlib.util.spec_from_file_location('g11_pinned_attribution', source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.compare


def parse_all(observations, local, config):
    import json
    package = local / 'node_modules/mrz'
    lock = json.loads((local / 'package-lock.json').read_text(encoding='utf-8'))
    pinned = lock['packages']['node_modules/mrz']
    assert pinned['version'] == config['mrz']['version'] and pinned['integrity'] == config['mrz']['integrity']
    records = {digest(obs['lines']): obs['lines'] for obs in observations if obs['lines'] is not None}
    return json.loads(subprocess.check_output(
        ['node', str(Path(__file__).with_name('parse.mjs')), str(package / 'lib/index.js')],
        input=json.dumps(records), encoding='utf-8', timeout=90,
    ))


def point(admitted, obs, reason):
    state = 'UNKNOWN'
    if admitted:
        state = 'NO_FAULT' if obs['emitted'] == obs['declared'] else 'FAULT'
    return [state, reason]


def attributed(obs, compare):
    if not obs['bound'] or obs['text_slice'] is None:
        return point(False, obs, 'unbound_or_missing_attribution')
    expected_type = 'date' if obs['role'] == 'full_dob' else 'string'
    outcome = compare(obs['declared'], expected_type, obs['text_slice'], extraction_source='native')
    admitted = outcome.verified and outcome.equivalence_used not in {'annotation_truncated', 'ocr_noise_prefix'}
    return point(admitted, obs, outcome.equivalence_used)


def segment_support(obs):
    text = obs['segments'].get(obs['citation'], '')
    return obs['bound'] and bool(obs['declared']) and obs['declared'] in text


def evaluate(obs, parsed, compare):
    if obs['emitted'] is None:
        return None
    frozen = mrz_ablation_v1.compare_pair(*input_pair(obs), minimum_grade=1)
    result = {}
    for arm, name in [('checked_v2', 'd4_checked'), ('mrz_metadata_asserted', 'd4_asserted')]:
        p = frozen['arms'][arm]['pointwise']
        result[name] = [p['state'], p['reason']]
    parsed_one = parsed.get(digest(obs['lines']), {})
    parsed_valid = bool(parsed_one.get('valid')) and parsed_one.get('format') == 'TD3'
    _, _, parse_field = PROFILES[obs['role']]
    parsed_value = parsed_one.get('fields', {}).get(parse_field) if parse_field else None
    native = obs['bound'] and parsed_valid and parsed_value == obs['declared']
    grounded = segment_support(obs)
    result.update(
        mrz_native=point(native, obs, 'typed_mrz_agreement'),
        extractbench_attributed=attributed(obs, compare),
        lmdx_segment=point(grounded, obs, 'single_segment_membership'),
        declared_schema=point(obs['bound'] and bool(obs['declared']), obs, 'bound_declared_scalar'),
        checksum_only=point(obs['bound'] and parsed_valid, obs, 'independent_td3_valid'),
        mrz_native_span=point(native and grounded, obs, 'typed_mrz_and_segment'),
    )
    return result
