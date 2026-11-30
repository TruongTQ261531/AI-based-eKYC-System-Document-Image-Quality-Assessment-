"""Offline CLI. Runs with Python 3.11+ and cryptography; strict.py ships beside it."""
import argparse
from datetime import datetime, timezone
import getpass
import json
import os
from pathlib import Path
import re
import sys
import warnings

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

if __package__:
    from ..reviewer_tools.strict import canonical, digest, exact, loads, need, sha_bytes, sha_value, text, timestamp
else:
    from strict import canonical, digest, exact, loads, need, sha_bytes, sha_value, text, timestamp


SLOTS = {
    'OWNER-CLOSURE': 'round_owner',
    'OWNER-REFERENCE': 'reference_approver',
    'R02': 'reviewer',
    'R03': 'reviewer',
    'ADJUDICATOR': 'adjudicator',
}
ROLES = {
    'REVIEW_PROPOSED': 'reviewer',
    'ADJUDICATED_ACCEPT': 'adjudicator',
    'ADJUDICATED_REJECT': 'adjudicator',
    'ADJUDICATED_UNRESOLVED': 'adjudicator',
    'OWNER_APPROVED': 'reference_approver',
    'REVOKED': 'reference_approver',
    'SUPERSEDED': 'reference_approver',
}
REGISTRATION = 'authority-key-registration/1'
CLOSURE = 'review-round-closure/1'
ACCESS = 'round-adjudication-access/1'
DECISION = 'adjudication-decision/1'
EVENT = 'reference-decision/1'
HANDOFF = 'round-adjudication-handoff/1'
C2_D10 = 'c2-37-d10-attestation/1'
C2_PROPOSAL = 'c2-37-review-proposal/1'
C2_PROPOSAL_V2 = 'c2-37-review-proposal/2'
C2_DELIVERY_AMENDMENT = 'c2-37-delivery-amendment/1'
C2_UNVERIFIED_DELIVERY = 'OWNER_REPORTED_ZIP_AND_UI_UNVERIFIED'
C2_PANEL = 'c2_37_20261123'
C2_PROPOSAL_HASHES = {'queue_sha256', 'manifest_sha256', 'delivered_zip_sha256',
                      'd10_envelope_sha256', 'source_return_sha256'}
C2_CASE_HASHES = {'candidate_id', 'item_sha256', 'observation_sha256'}
REG_FIELDS = {'schema', 'mode', 'authority_id', 'authority_role', 'timestamp', 'slot',
              'public_key_hex', 'fingerprint_sha256'}
COMMON = {'schema', 'mode', 'authority_id', 'authority_role', 'timestamp'}
CLOSURE_FIELDS = {'round_id', 'view_sha256', 'cutoff_basis'}
ACCESS_FIELDS = {'round_id', 'packet_id', 'closure_sha256', 'adjudicator_id',
                 'adjudicator_fingerprint', 'items_sha256', 'rights_record_sha256'}
DECISION_FIELDS = {'packet_id', 'identity', 'disposition', 'candidate_id', 'basis_sha256'}
EVENT_FIELDS = {'registry_version', 'candidate_id', 'bindings', 'action', 'basis_sha256',
                'sequence', 'previous_event_sha256', 'supersedes_id'}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def actor_id(slot, mode):
    need(isinstance(slot, str) and slot in SLOTS and mode in ('PRODUCTION', 'SYNTHETIC'), 'Unknown slot or mode')
    return slot if mode == 'PRODUCTION' else 'SYNTHETIC-' + slot


def hex_bytes(value, size):
    need(isinstance(value, str) and re.fullmatch('[a-f0-9]{%d}' % (2*size), value) is not None,
         'Invalid key or signature encoding')
    return bytes.fromhex(value)


def make_envelope(payload, key):
    return {'payload': payload, 'signature_hex': key.sign(canonical(payload)).hex()}


def registration(slot, mode, key):
    raw_key = key.public_key().public_bytes_raw()
    actor = actor_id(slot, mode)
    return make_envelope(dict(schema=REGISTRATION, mode=mode, slot=slot, authority_id=actor,
                              authority_role=SLOTS[slot], timestamp=now(), public_key_hex=raw_key.hex(),
                              fingerprint_sha256=sha_bytes(raw_key)), key)


def verify_signature(envelope, public_key_hex):
    exact(envelope, {'payload', 'signature_hex'})
    try:
        Ed25519PublicKey.from_public_bytes(hex_bytes(public_key_hex, 32)).verify(
            hex_bytes(envelope['signature_hex'], 64), canonical(envelope['payload']))
    except InvalidSignature as exc:
        raise ValueError('Invalid signature') from exc


def verified_registration(envelope, fingerprint=None):
    exact(envelope, {'payload', 'signature_hex'})
    p = envelope['payload']
    exact(p, REG_FIELDS)
    need(p['schema'] == REGISTRATION and p['authority_id'] == actor_id(p['slot'], p['mode'])
         and p['authority_role'] == SLOTS[p['slot']], 'Wrong registration slot, role or mode')
    timestamp(p['timestamp'])
    calculated = sha_bytes(hex_bytes(p['public_key_hex'], 32))
    need(p['fingerprint_sha256'] == calculated, 'Public key fingerprint mismatch')
    if fingerprint is not None:
        sha_value(fingerprint)
        need(calculated == fingerprint, 'Independently confirmed fingerprint mismatch')
    verify_signature(envelope, p['public_key_hex'])
    return p


def sha_list(values, *, at_least=1):
    need(isinstance(values, list) and len(values) >= at_least, 'Evidence or view hashes required')
    for item in values:
        sha_value(item)
    need(len(set(values)) == len(values), 'Duplicate hashes')


def validate_payload(payload, signer, *, unsigned=False):
    need(isinstance(payload, dict), 'Expected a payload object')
    schema = payload.get('schema')
    if schema in (CLOSURE, ACCESS, C2_D10, C2_DELIVERY_AMENDMENT):
        role = 'round_owner'
    elif schema == DECISION:
        role = 'adjudicator'
    elif schema in (C2_PROPOSAL, C2_PROPOSAL_V2):
        role = 'reviewer'
    else:
        action = payload.get('action')
        need(schema == EVENT and isinstance(action, str) and action in ROLES, 'Unsupported schema or action')
        role = ROLES[action]
    fields = {CLOSURE: CLOSURE_FIELDS, ACCESS: ACCESS_FIELDS, DECISION: DECISION_FIELDS, EVENT: EVENT_FIELDS,
              C2_D10: {'panel', 'rights_record_sha256'},
              C2_DELIVERY_AMENDMENT: {'panel', 'amendment_record_sha256'},
              C2_PROPOSAL: {'panel', 'assessor', 'cases'} | C2_PROPOSAL_HASHES,
              C2_PROPOSAL_V2: {'panel', 'assessor', 'cases', 'delivery_status', 'delivery_amendment_sha256'}
                              | C2_PROPOSAL_HASHES}
    exact(payload, COMMON | fields[schema])
    need(payload['mode'] == signer['mode'] and payload['authority_role'] == signer['authority_role'] == role,
         'Signing mode or role mismatch')
    if unsigned:
        need(payload['authority_id'] in (None, signer['authority_id']) and payload['timestamp'] is None,
             'Draft must be unsigned and use the assigned authority')
    else:
        need(payload['authority_id'] == signer['authority_id'], 'Wrong signing authority')
        timestamp(payload['timestamp'])
    if schema == CLOSURE:
        text(payload['round_id'], nonempty=True)
        text(payload['cutoff_basis'], nonempty=True)
        sha_list(payload['view_sha256'], at_least=2)
        need(payload['view_sha256'] == sorted(payload['view_sha256']), 'View order differs from canonical closure')
    elif schema == ACCESS:
        text(payload['round_id'], nonempty=True)
        need(payload['adjudicator_id'] == actor_id('ADJUDICATOR', signer['mode']), 'Unexpected adjudicator slot')
        for name in ('packet_id', 'closure_sha256', 'adjudicator_fingerprint', 'items_sha256', 'rights_record_sha256'):
            sha_value(payload[name])
    elif schema == DECISION:
        sha_value(payload['packet_id'])
        sha_value(payload['identity'])
        sha_list(payload['basis_sha256'])
        need(payload['disposition'] in ('ACCEPT', 'REJECT', 'UNRESOLVED'), 'Invalid disposition')
        if payload['disposition'] == 'ACCEPT':
            sha_value(payload['candidate_id'])
        else:
            need(payload['candidate_id'] is None, 'Only ACCEPT cites a candidate')
    elif schema == C2_D10:
        need(payload['panel'] == C2_PANEL, 'Unexpected D10 panel')
        sha_value(payload['rights_record_sha256'])
    elif schema == C2_DELIVERY_AMENDMENT:
        need(payload['panel'] == C2_PANEL, 'Unexpected amendment panel')
        sha_value(payload['amendment_record_sha256'])
    elif schema in (C2_PROPOSAL, C2_PROPOSAL_V2):
        validate_c2_proposal(payload, signer)
    else:
        validate_event(payload)


def validate_c2_proposal(payload, signer):
    need(payload['panel'] == C2_PANEL, 'Unexpected proposal panel')
    need(payload['assessor'] in ('R02', 'R03') and
         actor_id(payload['assessor'], signer['mode']) == signer['authority_id'], 'Wrong assessor')
    hashes = C2_PROPOSAL_HASHES
    if payload['schema'] == C2_PROPOSAL_V2:
        need(payload['delivery_status'] == C2_UNVERIFIED_DELIVERY and payload['delivered_zip_sha256'] is None,
             'Unverified delivery must retain an unknown ZIP hash')
        sha_value(payload['delivery_amendment_sha256'])
        hashes = hashes - {'delivered_zip_sha256'}
    for key in hashes:
        sha_value(payload[key])
    cases = payload['cases']
    need(isinstance(cases, list) and len(cases) == 37, 'Expected 37 C2 proposals')
    for row in cases:
        exact(row, C2_CASE_HASHES | {'evidence_sha256'})
        for key in C2_CASE_HASHES:
            sha_value(row[key])
        sha_list(row['evidence_sha256'])
    sha_list([row['candidate_id'] for row in cases])


def validate_event(p):
    need(p['registry_version'] == 'reference-registry/1' and type(p['sequence']) is int and p['sequence'] > 0,
         'Invalid registry version or sequence')
    for name in ('candidate_id', 'previous_event_sha256'):
        sha_value(p[name])
    sha_list(p['basis_sha256'])
    if p['action'] == 'SUPERSEDED':
        sha_value(p['supersedes_id'])
    else:
        need(p['supersedes_id'] is None, 'Unexpected replacement candidate')
    b = p['bindings']
    exact(b, {'reference_id', 'physical_instance_sha256', 'source_artifact_sha256', 'source_version',
              'field', 'kind', 'precision', 'value_sha256', 'rights_record_sha256'})
    for name in ('reference_id', 'physical_instance_sha256', 'source_artifact_sha256', 'value_sha256'):
        sha_value(b[name])
    for name in ('source_version', 'field', 'precision'):
        text(b[name], nonempty=True)
    need(b['kind'] in ('text', 'identifier', 'date_full', 'date_yymmdd'), 'Unknown reference value kind')
    if b['rights_record_sha256'] is not None or p['action'] == 'OWNER_APPROVED':
        sha_value(b['rights_record_sha256'])


def signer_for_key(key, signer):
    need(key.public_key().public_bytes_raw().hex() == signer['public_key_hex'], 'Private key does not match registration')


def seal(payload, key, signer):
    validate_payload(payload, signer, unsigned=True)
    signer_for_key(key, signer)
    return make_envelope(dict(payload, authority_id=signer['authority_id'], timestamp=now()), key)


def verify_envelope(envelope, signer, *, schema=None):
    verify_signature(envelope, signer['public_key_hex'])
    payload = envelope['payload']
    validate_payload(payload, signer)
    need(schema is None or schema == payload['schema'], 'Unexpected signed document')
    return payload


def bound_items(handoff, grant, owner):
    exact(handoff, {'schema', 'closure', 'items'})
    need(handoff['schema'] == HANDOFF, 'Wrong adjudication handoff')
    closed = verify_envelope(handoff['closure'], owner, schema=CLOSURE)
    need(grant['round_id'] == closed['round_id'] and grant['closure_sha256'] == digest(handoff['closure'])
         and timestamp(grant['timestamp'] or now()) >= timestamp(closed['timestamp']),
         'Access is not bound to this closure')
    items = handoff['items']
    need(isinstance(items, list) and items and digest(items) == grant['items_sha256'], 'Authorized items changed')
    identities = []
    for item in items:
        exact(item, {'case', 'candidate_id'})
        exact(item['case'], {'identity', 'state', 'observations'})
        identity = item['case']['identity']
        sha_value(identity)
        identities.append(identity)
        if item['candidate_id'] is not None:
            sha_value(item['candidate_id'])
    need(len(set(identities)) == len(items), 'Duplicate authorized case')
    return items


def authorized_items(handoff, access, owner, adjudicator):
    grant = verify_envelope(access, owner, schema=ACCESS)
    need(adjudicator['mode'] == owner['mode'] and adjudicator['authority_role'] == 'adjudicator'
         and grant['adjudicator_id'] == adjudicator['authority_id']
         and grant['adjudicator_fingerprint'] == adjudicator['fingerprint_sha256'], 'Access belongs to another key')
    items = bound_items(handoff, grant, owner)
    return grant, items


def decision_draft(grant, item, disposition, basis):
    candidate = item['candidate_id'] if disposition == 'ACCEPT' else None
    need(disposition != 'ACCEPT' or candidate is not None, 'ACCEPT requires a candidate bound in the access grant')
    return dict(schema=DECISION, mode=grant['mode'], authority_role='adjudicator',
                authority_id=grant['adjudicator_id'], timestamp=None, packet_id=grant['packet_id'],
                identity=item['case']['identity'], disposition=disposition,
                candidate_id=candidate, basis_sha256=sorted(set(basis)))


def read_json(path):
    return loads(Path(path).read_bytes())


def write_new(path, raw):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(path, flags, 0o600), 'wb') as stream:
        stream.write(raw)


def write_json(path, payload):
    write_new(path, canonical(payload))


def password(prompt):
    with warnings.catch_warnings():
        warnings.simplefilter('error', getpass.GetPassWarning)
        return getpass.getpass(prompt).encode('utf-8')


def load_key(path, secret):
    key = serialization.load_pem_private_key(Path(path).read_bytes(), secret)
    need(isinstance(key, Ed25519PrivateKey), 'Expected an encrypted Ed25519 private key')
    return key


def confirm(verb):
    need(input(f'Type {verb} to continue: ').strip() == verb, 'Cancelled')


def key_command(a):
    secret = password('Passphrase: ')
    if a.command == 'keygen':
        need(len(secret) >= 12 and secret == password('Repeat passphrase: '), 'Use a matching passphrase of 12 bytes or more')
        need(not a.key.exists() and not a.out.exists() and a.key.resolve() != a.out.resolve(), 'Choose fresh output paths')
        key = Ed25519PrivateKey.generate()
        write_new(a.key, key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                           serialization.BestAvailableEncryption(secret)))
    else:
        key = load_key(a.key, secret)
    enrollment = registration(a.slot, a.mode, key)
    write_json(a.out, enrollment)
    show(verified_registration(enrollment))


def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('keygen', 'export-public'):
        p = commands.add_parser(name)
        p.add_argument('--slot', required=True, choices=SLOTS)
        p.add_argument('--mode', required=True, choices=('PRODUCTION', 'SYNTHETIC'))
        p.add_argument('--key', required=True, type=Path)
        p.add_argument('--out', required=True, type=Path)
    p = commands.add_parser('verify-registration')
    p.add_argument('--registration', required=True, type=Path)
    p.add_argument('--fingerprint')
    for name in ('sign', 'verify'):
        p = commands.add_parser(name)
        p.add_argument('--registration', required=True, type=Path)
        if name == 'sign':
            p.add_argument('--draft', required=True, type=Path)
            p.add_argument('--expect-sha256', required=True)
            p.add_argument('--key', required=True, type=Path)
            p.add_argument('--out', required=True, type=Path)
            p.add_argument('--handoff', type=Path, help='Required when signing adjudication access')
            p.add_argument('--rights-record', type=Path, help='Required for access or C2 D10 attestation')
            p.add_argument('--amendment-record', type=Path, help='Required when signing C2-37 delivery amendment')
            p.add_argument('--review-return', type=Path, help='Required when signing C2-37 reviewer proposals')
        else:
            p.add_argument('--fingerprint', required=True)
            p.add_argument('--envelope', required=True, type=Path)
    for name in ('open-cases', 'adjudicate'):
        p = commands.add_parser(name)
        p.add_argument('--handoff', required=True, type=Path)
        p.add_argument('--access', required=True, type=Path)
        p.add_argument('--owner-registration', required=True, type=Path)
        p.add_argument('--owner-fingerprint', required=True)
        p.add_argument('--registration', required=True, type=Path)
        if name == 'adjudicate':
            p.add_argument('--case', required=True, type=int)
            p.add_argument('--disposition', required=True, choices=('ACCEPT', 'REJECT', 'UNRESOLVED'))
            p.add_argument('--rationale', required=True, type=Path)
            p.add_argument('--basis', action='append', default=[], type=Path)
            p.add_argument('--key', required=True, type=Path)
            p.add_argument('--out', required=True, type=Path)
    a = parser.parse_args()
    if a.command in ('keygen', 'export-public'):
        key_command(a)
        return
    signer = verified_registration(read_json(a.registration), getattr(a, 'fingerprint', None))
    if a.command == 'verify-registration':
        show(signer)
    elif a.command == 'verify':
        payload = verify_envelope(read_json(a.envelope), signer)
        show({'signature_verified': True, 'schema': payload['schema'], 'authority_id': signer['authority_id']})
    elif a.command == 'sign':
        sha_value(a.expect_sha256)
        raw = a.draft.read_bytes()
        need(sha_bytes(raw) == a.expect_sha256, 'Draft SHA-256 differs from independently provided digest')
        draft = loads(raw)
        validate_payload(draft, signer, unsigned=True)
        need(draft['schema'] != DECISION, 'Use adjudicate with a current signed access grant')
        if draft['schema'] == ACCESS:
            need(a.handoff is not None and a.rights_record is not None, 'Access requires the handoff and checked rights record')
            need(sha_bytes(a.rights_record.read_bytes()) == draft['rights_record_sha256'], 'Rights record changed')
            items = bound_items(read_json(a.handoff), draft, signer)
            show({'authorized_cases': [{'identity': item['case']['identity'], 'state': item['case']['state'],
                                       'candidate_id': item['candidate_id']} for item in items]})
        elif draft['schema'] == C2_D10:
            need(a.handoff is None and a.rights_record is not None, 'C2 D10 requires the final rights record')
            need(sha_bytes(a.rights_record.read_bytes()) == draft['rights_record_sha256'], 'Rights record changed')
        else:
            need(a.handoff is None and a.rights_record is None, 'Unexpected handoff or rights record')
        if draft['schema'] == C2_DELIVERY_AMENDMENT:
            need(a.amendment_record is not None and sha_bytes(a.amendment_record.read_bytes()) ==
                 draft['amendment_record_sha256'], 'Amendment record bytes differ')
        else:
            need(a.amendment_record is None, 'Unexpected amendment record')
        if draft['schema'] in (C2_PROPOSAL, C2_PROPOSAL_V2):
            need(a.review_return is not None and
                 sha_bytes(a.review_return.read_bytes()) == draft['source_return_sha256'], 'Review return bytes differ')
        else:
            need(a.review_return is None, 'Unexpected review return')
        show(draft)
        confirm('SIGN')
        write_json(a.out, seal(draft, load_key(a.key, password('Passphrase: ')), signer))
    else:
        owner = verified_registration(read_json(a.owner_registration), a.owner_fingerprint)
        grant, items = authorized_items(read_json(a.handoff), read_json(a.access), owner, signer)
        if a.command == 'open-cases':
            show({'round_id': grant['round_id'], 'authorized_cases': [
                dict(number=n, **item) for n, item in enumerate(items, 1)]})
            return
        need(1 <= a.case <= len(items), 'Case outside the authorized list')
        need(timestamp(now()) >= timestamp(grant['timestamp']), 'Local signing time predates access')
        rationale = a.rationale.read_bytes()
        text(rationale.decode('utf-8-sig'), nonempty=True)
        basis = [sha_bytes(rationale)] + [sha_bytes(path.read_bytes()) for path in a.basis]
        draft = decision_draft(grant, items[a.case-1], a.disposition, basis)
        validate_payload(draft, signer, unsigned=True)
        show(draft)
        confirm('SIGN')
        write_json(a.out, seal(draft, load_key(a.key, password('Passphrase: ')), signer))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, EOFError, getpass.GetPassWarning) as exc:
        sys.exit(str(exc))
