"""End-to-end offline authority preparation with synthetic keys and cases only."""
from copy import deepcopy
import sys

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from research.evidence_contract.adjudication import synthetic_dry_run as fixture, workflow
from research.evidence_contract.human_gate import authority_offline as offline, authority_prepare as prep
from research.evidence_contract.oracle_reliability import reference_registry as registry
from research.evidence_contract.reviewer_tools.strict import canonical, digest, sha_bytes


@pytest.fixture
def actors():
    participants = {}
    for slot in offline.SLOTS:
        key = Ed25519PrivateKey.generate()
        enrollment = offline.registration(slot, 'SYNTHETIC', key)
        participants[slot] = (key, enrollment, offline.verified_registration(enrollment))
    return participants


def sign(draft, participant):
    key, _, public = participant
    return offline.seal(draft, key, public)


def round_inputs(actors):
    keys = {pub['authority_id']: dict(public_key_hex=pub['public_key_hex'],
                                     role=pub['authority_role'], mode=pub['mode'])
            for _, _, pub in actors.values()}
    items = [dict(identity=digest(['synthetic-case', n]), judgment=dict(
        test_validity='valid', before_reading='correct', after_reading='uncertain', absence_check='not_applicable'))
        for n in range(2)]
    views = [dict(mode='SYNTHETIC', reviewer_id=keys_id, complete=True, items=items,
                  raw_sha256=digest([keys_id, 'raw']), normalized_sha256=digest([keys_id, 'norm']),
                  join_sha256=digest([keys_id, 'join']))
             for keys_id in (actors['R02'][2]['authority_id'], actors['R03'][2]['authority_id'])]
    draft = dict(schema=offline.CLOSURE, mode='SYNTHETIC', authority_id=None, timestamp=None,
                 authority_role='round_owner', view_sha256=sorted(digest(v) for v in views),
                 cutoff_basis='SYNTHETIC cutoff', round_id='SYNTHETIC-ROUND')
    envelope = sign(draft, actors['OWNER-CLOSURE'])
    return keys, views, draft, envelope


def test_registration_and_roster_require_distinct_confirmed_slots(actors):
    enrollments = [entry for _, entry, _ in actors.values()]
    pins = {slot: public['fingerprint_sha256'] for slot, (_, _, public) in actors.items()}
    draft = prep.roster_draft(enrollments, pins, 'SYNTHETIC')
    assert len(draft['proposed_authorities']) == 5
    assert set(x['role'] for x in draft['proposed_authorities'].values()) == set(offline.SLOTS.values())
    assert draft['status'] == 'PREPARED_NOT_ACTIVATED' and 'authorities' not in draft
    with pytest.raises(ValueError, match='fingerprint'):
        prep.roster_draft(enrollments, dict(pins, R02='0'*64), 'SYNTHETIC')
    with pytest.raises(ValueError, match='mode'):
        prep.roster_draft(enrollments, pins, 'PRODUCTION')
    repeated = offline.registration('OWNER-REFERENCE', 'SYNTHETIC', actors['OWNER-CLOSURE'][0])
    enrollments[1] = repeated
    with pytest.raises(ValueError, match='Repeated'):
        prep.roster_draft(enrollments, dict(pins, **{'OWNER-REFERENCE': pins['OWNER-CLOSURE']}), 'SYNTHETIC')


def test_closure_canonical_and_wrong_actor_rejections(actors):
    keys, views, draft, envelope = round_inputs(actors)
    owner = actors['OWNER-CLOSURE'][2]
    assert canonical(envelope['payload']) == registry.canonical(envelope['payload'])
    assert offline.verify_envelope(envelope, owner, schema=offline.CLOSURE)['view_sha256'] == draft['view_sha256']
    assert len(workflow.build_packet(views, envelope, synthetic_keys=keys)['items']) == 2
    with pytest.raises(ValueError, match='role'):
        sign(draft, actors['OWNER-REFERENCE'])
    with pytest.raises(ValueError, match='does not match'):
        offline.seal(draft, actors['OWNER-REFERENCE'][0], owner)
    with pytest.raises(ValueError, match='view'):
        workflow.build_packet(views[:1], envelope, synthetic_keys=keys)
    with pytest.raises(ValueError, match='signature'):
        offline.verify_envelope(dict(envelope, payload=dict(envelope['payload'], cutoff_basis='edited')), owner)


def access_inputs(actors, candidate=None):
    keys, views, _, closed = round_inputs(actors)
    packet = workflow.build_packet(views, closed, synthetic_keys=keys)
    owner = actors['OWNER-CLOSURE'][2]
    adjudicator = actors['ADJUDICATOR'][2]
    rights = digest('synthetic rights')
    handoff, draft = prep.access_material(packet, closed, adjudicator, rights, case_numbers=[2],
                                          candidates={2: candidate} if candidate else {})
    signed_access = sign(draft, actors['OWNER-CLOSURE'])
    return keys, packet, owner, adjudicator, rights, handoff, signed_access


@pytest.mark.parametrize('disposition', ['ACCEPT', 'REJECT', 'UNRESOLVED'])
def test_scoped_adjudication_return_uses_existing_workflow(actors, disposition):
    candidate, _ = fixture.synthetic_candidate()
    keys, packet, owner, adjudicator, rights, handoff, access = access_inputs(actors, candidate['candidate_id'])
    grant, cases = offline.authorized_items(handoff, access, owner, adjudicator)
    assert len(cases) == 1 and cases[0]['case'] == packet['items'][1]
    rationale = digest('synthetic rationale')
    envelope = sign(offline.decision_draft(grant, cases[0], disposition, [rationale]), actors['ADJUDICATOR'])
    recorded = prep.recorded_decision(packet, handoff, access, envelope, owner, adjudicator, rights, [rationale],
                                      synthetic_keys=keys)
    assert recorded['disposition'] == disposition and recorded['registry_approval'] is False
    assert recorded['candidate_id'] == (candidate['candidate_id'] if disposition == 'ACCEPT' else None)


def test_adjudication_fails_without_signed_right_scope(actors):
    keys, packet, owner, adjudicator, rights, handoff, access = access_inputs(actors)
    grant, items = offline.authorized_items(handoff, access, owner, adjudicator)
    with pytest.raises(ValueError):
        offline.authorized_items(handoff, {'payload': grant}, owner, adjudicator)
    with pytest.raises(ValueError, match='another key'):
        offline.authorized_items(handoff, access, owner, actors['R03'][2])
    with pytest.raises(ValueError, match='another key'):
        other = offline.registration('ADJUDICATOR', 'SYNTHETIC', Ed25519PrivateKey.generate())
        offline.authorized_items(handoff, access, owner, offline.verified_registration(other))
    edited = deepcopy(handoff)
    edited['items'][0]['case']['state'] = 'AGREEMENT'
    with pytest.raises(ValueError, match='items changed'):
        offline.authorized_items(edited, access, owner, adjudicator)
    with pytest.raises(ValueError, match='requires a candidate'):
        offline.decision_draft(grant, items[0], 'ACCEPT', [digest('basis')])
    basis = [digest('basis')]
    draft = offline.decision_draft(grant, items[0], 'REJECT', basis)
    env = sign(draft, actors['ADJUDICATOR'])
    with pytest.raises(ValueError, match='rights record'):
        prep.recorded_decision(packet, handoff, access, env, owner, adjudicator, '0'*64, basis, synthetic_keys=keys)
    with pytest.raises(ValueError, match='supplied basis'):
        prep.recorded_decision(packet, handoff, access, env, owner, adjudicator, rights, ['0'*64], synthetic_keys=keys)
    other = sign(dict(draft, identity=packet['items'][0]['identity']), actors['ADJUDICATOR'])
    with pytest.raises(ValueError, match='outside grant'):
        prep.recorded_decision(packet, handoff, access, other, owner, adjudicator, rights, basis, synthetic_keys=keys)


def test_reference_events_interoperate_with_registry_in_synthetic_domain(actors):
    candidate, _ = fixture.synthetic_candidate()
    keys, _, _, _ = round_inputs(actors)
    assert offline.ROLES == registry.ROLES
    events = []
    for action, slot in [('REVIEW_PROPOSED', 'R02'), ('REVIEW_PROPOSED', 'R03'),
                         ('ADJUDICATED_ACCEPT', 'ADJUDICATOR'), ('OWNER_APPROVED', 'OWNER-REFERENCE'),
                         ('REVOKED', 'OWNER-REFERENCE')]:
        if action == 'REVOKED':
            assert len(registry.replay([candidate], events, keys=keys, mode='SYNTHETIC')['approved_reference_ids']) == 1
        draft = dict(schema=offline.EVENT, mode='SYNTHETIC', registry_version=registry.VERSION,
                     candidate_id=candidate['candidate_id'], bindings=registry.bindings(candidate), action=action,
                     authority_id=None, authority_role=registry.ROLES[action], timestamp=None,
                     basis_sha256=[digest('synthetic basis')], sequence=len(events)+1,
                     previous_event_sha256=digest(events[-1]) if events else '0'*64, supersedes_id=None)
        events.append(sign(draft, actors[slot]))
    assert not registry.replay([candidate], events, keys=keys, mode='SYNTHETIC')['approved_reference_ids']
    with pytest.raises(ValueError):
        registry.replay([candidate], events, keys=keys, mode='PRODUCTION')
    assert not registry.approved_ids()


def test_encrypted_key_file_and_no_edit_closure_cli(tmp_path, monkeypatch, actors):
    key_path, pub_path = tmp_path/'key.pem', tmp_path/'public.json'
    monkeypatch.setattr(offline, 'password', lambda prompt: b'synthetic passphrase')
    monkeypatch.setattr(sys, 'argv', ['authority', 'keygen', '--slot', 'OWNER-CLOSURE',
                        '--mode', 'SYNTHETIC', '--key', str(key_path), '--out', str(pub_path)])
    offline.main()
    assert key_path.read_bytes().startswith(b'-----BEGIN ENCRYPTED PRIVATE KEY-----')
    assert b'PRIVATE KEY' not in pub_path.read_bytes()
    with pytest.raises(ValueError):
        offline.load_key(key_path, b'wrong password')
    with pytest.raises(ValueError, match='fresh'):
        offline.main()
    _, _, draft, _ = round_inputs(actors)
    pending, out = tmp_path/'draft.json', tmp_path/'signed.json'
    offline.write_json(pending, draft)
    template = ['authority', 'sign', '--registration', str(pub_path), '--draft', str(pending),
                '--key', str(key_path), '--out', str(out), '--expect-sha256']
    monkeypatch.setattr(sys, 'argv', template + ['0'*64])
    with pytest.raises(ValueError, match='Draft SHA-256'):
        offline.main()
    assert not out.exists()
    monkeypatch.setattr('builtins.input', lambda prompt: 'SIGN')
    monkeypatch.setattr(sys, 'argv', template + [sha_bytes(pending.read_bytes())])
    offline.main()
    public = offline.verified_registration(offline.read_json(pub_path))
    signed = offline.verify_envelope(offline.read_json(out), public)
    assert dict(signed, authority_id=None, timestamp=None) == draft
    assert offline.read_json(pending) == draft


def test_offline_adjudicator_opens_only_granted_cases_and_exports(tmp_path, monkeypatch, capsys, actors):
    keys, packet, owner, adjudicator, rights, handoff, access = access_inputs(actors)
    files = {}
    for name, value in [('handoff', handoff), ('access', access),
                        ('owner', actors['OWNER-CLOSURE'][1]), ('adjudicator', actors['ADJUDICATOR'][1])]:
        files[name] = tmp_path/(name + '.json')
        offline.write_json(files[name], value)
    base = ['--handoff', str(files['handoff']), '--access', str(files['access']),
            '--owner-registration', str(files['owner']), '--owner-fingerprint', owner['fingerprint_sha256'],
            '--registration', str(files['adjudicator'])]
    monkeypatch.setattr(sys, 'argv', ['authority', 'open-cases', *base])
    offline.main()
    stdout = capsys.readouterr().out
    assert packet['items'][1]['identity'] in stdout and packet['items'][0]['identity'] not in stdout
    key_path = tmp_path/'adj.pem'
    secret = b'synthetic passphrase'
    ser = offline.serialization
    key_path.write_bytes(actors['ADJUDICATOR'][0].private_bytes(
        ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.BestAvailableEncryption(secret)))
    rationale = tmp_path/'rationale.txt'
    rationale.write_text('Synthetic basis', encoding='utf-8')
    out = tmp_path/'decision.json'
    monkeypatch.setattr(offline, 'password', lambda prompt: secret)
    monkeypatch.setattr('builtins.input', lambda prompt: 'SIGN')
    args = ['authority', 'adjudicate', *base, '--disposition', 'UNRESOLVED', '--rationale',
            str(rationale), '--key', str(key_path), '--out', str(out), '--case']
    monkeypatch.setattr(sys, 'argv', args + ['2'])
    with pytest.raises(ValueError, match='outside'):
        offline.main()
    assert not out.exists()
    monkeypatch.setattr(sys, 'argv', args + ['1'])
    offline.main()
    signed = offline.read_json(out)
    result = prep.recorded_decision(packet, handoff, access, signed, owner, adjudicator, rights,
                                    [sha_bytes(rationale.read_bytes())], synthetic_keys=keys)
    assert result['disposition'] == 'UNRESOLVED'
