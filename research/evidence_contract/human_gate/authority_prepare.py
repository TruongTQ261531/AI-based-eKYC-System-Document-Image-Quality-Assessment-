"""Organizer-only preparation and verification. Contains no key-loading commands."""
import argparse
from pathlib import Path

from . import authority_offline as offline, closure
from .prepare import private_run
from ..adjudication import workflow
from ..oracle_reliability import reference_registry
from ..reviewer_tools.strict import digest, need, sha_bytes, sha_value, timestamp
from ..task55.data import sha


def roster_draft(enrollments, fingerprints, mode):
    need(set(fingerprints) == set(offline.SLOTS), 'Independently confirm fingerprints for all five slots')
    authorities = {}
    fingerprints_used = set()
    for envelope in enrollments:
        public = offline.verified_registration(envelope)
        slot = public['slot']
        need(public['mode'] == mode and public['fingerprint_sha256'] == fingerprints[slot],
             'Registration differs from the confirmed fingerprint or mode')
        actor = public['authority_id']
        need(actor not in authorities and public['fingerprint_sha256'] not in fingerprints_used,
             'Repeated authority or key across role slots')
        authorities[actor] = {'mode': mode, 'role': public['authority_role'],
                              'public_key_hex': public['public_key_hex']}
        fingerprints_used.add(public['fingerprint_sha256'])
    need(len(authorities) == len(offline.SLOTS), 'One registration per role slot required')
    return dict(schema='authority-roster-draft/1', mode=mode, status='PREPARED_NOT_ACTIVATED',
                proposed_authorities=authorities, registration_fingerprints=fingerprints)


def assigned_registration(enrollment, role):
    public = offline.verified_registration(enrollment)
    trust = reference_registry.production_trust()
    entry = trust['authorities'].get(public['authority_id'], {})
    need(public['mode'] == entry.get('mode') == 'PRODUCTION' and public['authority_role'] == entry.get('role') == role
         and public['public_key_hex'] == entry.get('public_key_hex'), 'Key not designated in active production trust')
    return public


def access_material(packet, signed_closure, adjudicator, rights_hash, *, case_numbers, candidates):
    need(packet['closure_sha256'] == digest(signed_closure), 'Closure and packet differ')
    need(packet['mode'] == adjudicator['mode'] and adjudicator['authority_role'] == 'adjudicator',
         'Adjudicator role or mode mismatch')
    need(adjudicator['authority_id'] not in packet['reviewer_ids'], 'Adjudicator must be distinct from reviewers')
    sha_value(rights_hash)
    need(case_numbers and len(set(case_numbers)) == len(case_numbers)
         and all(1 <= n <= len(packet['items']) for n in case_numbers), 'Invalid case selection')
    need(set(candidates) <= set(case_numbers), 'Candidate outside authorized selection')
    for candidate_id in candidates.values():
        sha_value(candidate_id)
    items = [{'case': packet['items'][n-1], 'candidate_id': candidates.get(n)} for n in sorted(case_numbers)]
    handoff = dict(schema=offline.HANDOFF, closure=signed_closure, items=items)
    draft = dict(schema=offline.ACCESS, mode=packet['mode'], authority_role='round_owner',
                 authority_id=signed_closure['payload']['authority_id'], timestamp=None, round_id=packet['round_id'],
                 packet_id=packet['packet_id'], closure_sha256=packet['closure_sha256'],
                 adjudicator_id=adjudicator['authority_id'], adjudicator_fingerprint=adjudicator['fingerprint_sha256'],
                 items_sha256=digest(items), rights_record_sha256=rights_hash)
    return handoff, draft


def recorded_decision(packet, handoff, access, envelope, owner, adjudicator, rights_hash, basis_hashes,
                      *, synthetic_keys=None):
    grant, items = offline.authorized_items(handoff, access, owner, adjudicator)
    need(grant['packet_id'] == packet['packet_id'] and grant['closure_sha256'] == packet['closure_sha256']
         and grant['rights_record_sha256'] == rights_hash, 'Packet or rights record differs from authorized grant')
    full_cases = {case['identity']: case for case in packet['items']}
    need(all(full_cases.get(row['case']['identity']) == row['case'] for row in items),
         'Granted cases differ from the verified packet')
    signed = offline.verify_envelope(envelope, adjudicator, schema=offline.DECISION)
    need(timestamp(signed['timestamp']) >= timestamp(grant['timestamp']), 'Decision predates access')
    item = next((row for row in items if row['case']['identity'] == signed['identity']), None)
    need(item is not None, 'Decision case outside grant')
    expected = offline.decision_draft(grant, item, signed['disposition'], basis_hashes)
    need(dict(signed, timestamp=None) == expected, 'Decision does not bind candidate and supplied basis')
    return workflow.record_decision(packet, envelope, synthetic_keys=synthetic_keys)


def output_dir(run):
    dest = private_run(run)
    need(dest.parent.resolve() == dest.parent, 'Private output root may not be a redirect')
    dest.mkdir(parents=True, exist_ok=False)
    return dest


def pairs(specs, *, parse_key=str):
    values = {}
    for spec in specs:
        key, separator, value = spec.partition('=')
        need(separator and key and value, 'Expected KEY=VALUE')
        key = parse_key(key)
        need(key not in values, 'Duplicate option key')
        values[key] = value
    return values


def rights_digest(path):
    raw = path.read_bytes()
    need(bool(raw.strip()), 'Supply the checked rights record for this assignment')
    return sha_bytes(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare-closure')
    p.add_argument('--run', required=True)
    p = sub.add_parser('roster')
    p.add_argument('--registration', action='append', required=True, type=Path)
    p.add_argument('--fingerprint', action='append', required=True, metavar='SLOT=SHA256')
    p.add_argument('--mode', required=True, choices=('PRODUCTION', 'SYNTHETIC'))
    p.add_argument('--run', required=True)
    for name in ('check-closure', 'prepare-access', 'verify-adjudication'):
        p = sub.add_parser(name)
        p.add_argument('--closure', required=True, type=Path)
        if name == 'check-closure':
            continue
        p.add_argument('--rights-record', required=True, type=Path)
        p.add_argument('--adjudicator-registration', required=True, type=Path)
        p.add_argument('--run', required=True)
        if name == 'prepare-access':
            p.add_argument('--case', action='append', required=True, type=int)
            p.add_argument('--candidate', action='append', default=[], metavar='CASE_NUMBER=SHA256')
        else:
            for arg in ('handoff', 'access', 'decision', 'owner-registration', 'rationale'):
                p.add_argument('--'+arg, required=True, type=Path)
            p.add_argument('--basis', action='append', default=[], type=Path)
    a = parser.parse_args()
    if a.command == 'prepare-closure':
        draft, views = closure.frozen()
        dest = output_dir(a.run) / 'round1_closure_draft.json'
        offline.write_json(dest, draft)
        offline.show({'draft': dest.name, 'sha256': sha(dest), 'views': len(views),
                      'round_id': draft['round_id'], 'status': 'SIGNATURE_PENDING'})
        return
    if a.command == 'roster':
        enrollments = [offline.read_json(p) for p in a.registration]
        proposal = roster_draft(enrollments, pairs(a.fingerprint), a.mode)
        dest = output_dir(a.run) / 'roster_draft.json'
        offline.write_json(dest, proposal)
        offline.show({'draft': dest.name, 'sha256': sha(dest), 'authority_slots': len(proposal['proposed_authorities']),
                      'status': proposal['status']})
        return
    signed_closure = offline.read_json(a.closure)
    packet = closure.signed_packet(signed_closure)
    if a.command == 'check-closure':
        offline.show({'verified_closure': True, 'round_id': packet['round_id'], 'packet_id': packet['packet_id'],
                      'cases': [{'number': n, 'state': item['state']} for n, item in enumerate(packet['items'], 1)]})
        return
    rights_hash = rights_digest(a.rights_record)
    adjudicator = assigned_registration(offline.read_json(a.adjudicator_registration), 'adjudicator')
    if a.command == 'prepare-access':
        handoff, draft = access_material(packet, signed_closure, adjudicator, rights_hash, case_numbers=a.case,
                                         candidates=pairs(a.candidate, parse_key=int))
        dest = output_dir(a.run)
        offline.write_json(dest/'adjudication_handoff.json', handoff)
        offline.write_json(dest/'access_draft.json', draft)
        offline.show({'cases': len(handoff['items']), 'access_draft_sha256': sha(dest/'access_draft.json'),
                      'status': 'OWNER_ACCESS_SIGNATURE_PENDING'})
        return
    owner = assigned_registration(offline.read_json(a.owner_registration), 'round_owner')
    rationale = a.rationale.read_bytes()
    offline.text(rationale.decode('utf-8-sig'), nonempty=True)
    basis = [sha_bytes(rationale)] + [sha(p) for p in a.basis]
    envelope = offline.read_json(a.decision)
    record = recorded_decision(packet, offline.read_json(a.handoff), offline.read_json(a.access), envelope,
                               owner, adjudicator, rights_hash, basis)
    dest = output_dir(a.run) / 'verified_adjudication.json'
    offline.write_json(dest, {'record': record, 'signed_decision': envelope})
    offline.show({'verified_decision': True, 'registry_approval': False, 'output': dest.name})


if __name__ == '__main__':
    import sys
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
