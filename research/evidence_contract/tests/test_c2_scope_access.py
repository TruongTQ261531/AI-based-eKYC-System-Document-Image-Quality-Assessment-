"""Synthetic checks for the metadata-only C2 grant."""

from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from research.evidence_contract.human_gate import authority_offline as off, c2_scope_access as access
from research.evidence_contract.human_gate import integration37_proposals as c2


def test_case_projection_excludes_raw_evidence_and_skips_agreement():
    form = dict(observations=dict.fromkeys(access.review.QUESTIONS, 'PASS'), semantic_judgment='SAME_FIELD',
                precision_judgment='COMPATIBLE', exposure='UNCERTAIN', basis_sha256=['a' * 64],
                rationale='fixture text to exclude', raw_image='fixture image path to exclude')
    assert access.case_review(1, {'R02': form, 'R03': form}) is None
    form['observations']['extra_raw_observation'] = 'fixture to exclude'
    other = dict(form, precision_judgment='UNKNOWN')
    packet = access.case_review(2, {'R02': form, 'R03': other})
    assert packet['queue_number'] == 2
    assert packet['disagreement_fields'] == packet['unknown_fields'] == ['precision_judgment']
    assert set(packet['review']['R02']) == {'judgments', 'exposure', 'evidence_sha256'}
    assert set(packet['review']['R02']['judgments']) == set(access.FIELDS)


@pytest.mark.parametrize('condition', ('valid', 'expired', 'predates_approval', 'wrong_key', 'changed_scope'))
def test_grant_checks_time_key_and_exact_bound_scope(condition):
    owner = Ed25519PrivateKey.generate()
    keys = {'OWNER-CLOSURE': dict(mode='PRODUCTION', role='round_owner',
                                  public_key_hex=owner.public_key().public_bytes_raw().hex())}
    approved = datetime(2026, 12, 2, 6, tzinfo=timezone.utc)
    stamp = approved + timedelta(minutes=1)
    now = stamp + timedelta(minutes=1)
    expected = c2.fresh_payload(access.SCHEMA, 'PRODUCTION', 'OWNER-CLOSURE',
                                packet_sha256='b' * 64, adjudicator_fingerprint='a' * 64)
    payload = dict(expected, timestamp=stamp.isoformat())
    signing_key = owner
    if condition == 'expired':
        now = stamp + timedelta(days=14)
    elif condition == 'predates_approval':
        payload['timestamp'] = (approved - timedelta(seconds=1)).isoformat()
    elif condition == 'wrong_key':
        signing_key = Ed25519PrivateKey.generate()
    elif condition == 'changed_scope':
        payload['adjudicator_fingerprint'] = 'c' * 64
    envelope = off.make_envelope(payload, signing_key)
    if condition == 'valid':
        assert access.verify_access(envelope, expected, keys, approved, now) == payload
    else:
        with pytest.raises(ValueError):
            access.verify_access(envelope, expected, keys, approved, now)
