"""G07A adversarial controls on generated RGB PNGs, with an independent sealed index."""
from copy import deepcopy
from io import BytesIO

import numpy as np
from PIL import Image
import pytest

from research.evidence_contract.human_gate.g07a_preflight import CACHE, NEW, SIDES, preflight
from research.evidence_contract.reviewer_tools.strict import digest, sha_bytes
from research.evidence_contract.source_graph import pixel_sha256
from research.evidence_contract.tests.test_g03_5a_integration import issued


def frame(n):
    pixels = np.full((2, 3, 3), n, dtype=np.uint8)
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, format='PNG')
    return dict(file=sha_bytes(encoded.getvalue()), pixel=pixel_sha256(pixels)), encoded.getvalue()


def panel(*, config='A', origin=CACHE, authorization=False, scientific_go=False):
    reader = dict(name='SYNTH', version='1', checkpoint=digest('weights'), config=digest(config),
                  runtime=digest('cpu'), preprocessing=digest('rgb'))
    manifest = dict(schema='g07a-manifest/1', scope='SYNTHETIC_ONLY', reader=reader, index={},
                    cases=[], authorization=authorization, scientific_go=scientific_go)
    frames, outputs = {}, {}
    for i in range(37):
        item, regions = issued()
        cid = digest(['fixture', i])
        item.update(candidate_id=cid, physical_id=f'SYNTH_PANEL/SYNTH_T/{i % 18}')
        for side, n in zip(SIDES, (i % 18, 18 + i % 27)):
            binding, raw = frame(n)
            item['full'][side] = binding
            item['evidence_by_side'][side] = [binding['file']]
            frames[cid, side] = raw
            payload = f'synthetic observation {n}'.encode()
            outputs[cid, side] = dict(input=dict(binding), reader=dict(reader), payload=payload, origin=origin)
            key = digest(dict(input=binding, reader=reader))
            manifest['index'][key] = dict(origin=origin, output_sha256=sha_bytes(payload))
        item['allowed_evidence_sha256'] = [item['full'][s]['file'] for s in SIDES]
        manifest['cases'].append(dict(item=item, regions=regions))
    return manifest, digest(manifest), frames, outputs


def test_complete_and_reused():
    data = panel()
    result = preflight(*data)
    assert result == preflight(*data)
    assert (result['status'], result['enrolled'], result['physical_ids'],
            result['verified_unique_outputs']) == ('PASS_TECHNICAL', 37, 18, 45)
    assert [r['candidate_id'] for r in result['rows']] == [c['item']['candidate_id'] for c in data[0]['cases']]
    assert all(r['verified_pair'] and r['compatibility'] == 'UNSUPPORTED_SOURCE_SLOT' and
               r['eligibility'] == 'UNASSESSED' and r['truth'] == 'NOT_SUPPLIED' for r in result['rows'])
    assert result['execution_blockers'] == ['READ_ONLY', 'AUTHORIZATION_MISSING', 'SCIENTIFIC_GO_MISSING']
    assert result['execution_permitted'] is False


@pytest.mark.parametrize('field', ['checkpoint', 'name', 'version', 'config', 'runtime', 'preprocessing'])
def test_changed_reader(field):
    data = panel()
    next(iter(data[3].values()))['reader'][field] = 'changed'
    r = preflight(*data)
    assert 'READER_' + field.upper() + '_MISMATCH' in r['blockers']
    assert len(r['rows']) == 37 and not r['rows'][0]['verified_pair']


@pytest.mark.parametrize('edit,reason', [
    ('wrong_image', 'INPUT_BYTE_MISMATCH'), ('swap', 'OUTPUT_INPUT_MISMATCH'),
    ('missing', 'OUTPUT_MISSING'), ('payload', 'OUTPUT_INDEX_MISMATCH'),
    ('pixel', 'INPUT_PIXEL_MISMATCH'), ('input_missing', 'INPUT_BYTE_MISMATCH')])
def test_side_mutations(edit, reason):
    m, seal, frames, records = panel()
    before, after = list(records)[:2]
    if edit == 'wrong_image': frames[before] = frames[after]
    if edit == 'swap': records[before], records[after] = records[after], records[before]
    if edit == 'missing': del records[before]
    if edit == 'payload': records[before]['payload'] += b'edit'
    if edit == 'input_missing': del frames[before]
    if edit == 'pixel':
        m['cases'][0]['item']['full']['before']['pixel'] = digest('incorrect')
        seal = digest(m)
    r = preflight(m, seal, frames, records)
    assert r['status'] == 'BLOCKED' and reason in r['blockers']
    assert r['enrolled'] == 37 and r['physical_ids'] == 18


@pytest.mark.parametrize('edit', ['order', 'membership', 'cluster', 'index', 'scope'])
def test_independent_seal(edit):
    m, seal, frames, records = panel()
    if edit == 'order': m['cases'].reverse()
    if edit == 'membership': m['cases'].pop()
    if edit == 'cluster': m['cases'][0]['item']['physical_id'] += 'X'
    if edit == 'index': next(iter(m['index'].values()))['output_sha256'] = digest('forged')
    if edit == 'scope': m['scope'] = 'PRODUCTION'
    assert 'INVALID_PREFLIGHT: MANIFEST_DIGEST_MISMATCH' in preflight(m, seal, frames, records)['blockers']


@pytest.mark.parametrize('field,value,reason', [('field', 'dob', 'field mapping'), ('primary_source', 'region_1', 'Source region'),
                                                ('source_precision', {}, 'precision')])
def test_invalid_semantics(field, value, reason):
    m, _, frames, records = panel()
    m['cases'][0]['item'][field] = value
    r = preflight(m, digest(m), frames, records)
    assert reason in str(r['blockers']) and r['status'] == 'BLOCKED'
    assert (r['enrolled'], r['physical_ids']) == (37, 18)


def test_incompatible_date_remains_enrolled():
    from research.evidence_contract.oracle_reliability.semantic_registry import proposal
    m, _, frames, records = panel()
    case = m['cases'][0]
    case['regions'][0]['region_attributes'] = dict(field_name='birth_date', value='12.08.1974')
    case['item'].update(field='dob', native_key='birth_date', proposed_mapping=proposal('birth_date'),
                        source_precision=dict(body='DAY_MONTH_FOUR_DIGIT_YEAR', mrz='YYMMDD_CENTURY_UNSPECIFIED'))
    row = preflight(m, digest(m), frames, records)['rows'][0]
    assert row['verified_pair'] and row['compatibility'] == 'UNSUPPORTED_PRECISION'


def test_reuse_across_config_requires_separate_index():
    a = panel()
    b, _, frames, records = panel(config='B')
    assert set(a[0]['index']).isdisjoint(b['index'])
    b['index'] = deepcopy(a[0]['index'])
    r = preflight(b, digest(b), frames, records)
    assert r['verified_unique_outputs'] == 0 and 'OUTPUT_INDEX_MISSING' in r['blockers']


@pytest.mark.parametrize('auth,go', [(False, True), (True, False), (False, False), (True, True)])
def test_new_output_and_requested_execution(auth, go):
    data = panel(origin=NEW, authorization=auth, scientific_go=go)
    r = preflight(*data)
    assert ('NEW_OUTPUT_WITHOUT_FIXTURE_GATES' in r['blockers']) == (not (auth and go))
    assert ('AUTHORIZATION_MISSING' in r['execution_blockers']) == (not auth)
    assert ('SCIENTIFIC_GO_MISSING' in r['execution_blockers']) == (not go)
    assert r['execution_permitted'] is False
    attempt = preflight(*data, operation='EXECUTE')
    assert attempt['status'] == 'BLOCKED' and not attempt['execution_permitted']


def test_production_scope_even_if_resealed():
    m, _, frames, outputs = panel()
    m['scope'] = 'PRODUCTION'
    assert preflight(m, digest(m), frames, outputs)['status'] == 'BLOCKED'


def test_wrong_panel_size_even_if_resealed():
    m, _, frames, outputs = panel()
    m['cases'].pop()
    assert 'PANEL_SCOPE_MISMATCH' in str(preflight(m, digest(m), frames, outputs)['blockers'])
