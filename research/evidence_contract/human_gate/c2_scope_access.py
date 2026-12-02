"""Authorize a local, metadata-only C2-37 review with an owner-signed grant."""

import argparse
from datetime import datetime, timedelta
import getpass
from pathlib import Path
import sys

from . import authority_offline as off, integration37_proposals as c2, review
from ..oracle_reliability import reference_registry as registry
from ..reviewer_tools.strict import digest, exact, loads, need, sha_bytes, sha_value, timestamp
from ..task55.data import EC

SCHEMA = 'c2-37-adjudication-read-access/1'
USE = 'ORGANIZER_LOCAL_INTERNAL_CONFLICT_REVIEW_METADATA_ONLY'
DAYS = 14
FOLLOW = EC/'local/human_gate/owner_followup_20261130'
OWNER_PUBLIC = EC/'local/human_gate/authority_prep_20261129/offline_toolkit/OWNER-CLOSURE.public.json'
FIELDS = (*review.QUESTIONS, 'semantic_judgment', 'precision_judgment')


def case_review(number, forms):
    judgments = {
        slot: {field: form['observations'][field] if field in review.QUESTIONS else form[field]
               for field in FIELDS}
        for slot, form in forms.items()
    }
    left, right = (judgments[slot] for slot in c2.ASSESSORS)
    different = [field for field in FIELDS if left[field] != right[field]]
    unknown = [field for field in FIELDS if 'UNKNOWN' in (left[field], right[field])]
    if not (different or unknown):
        return None
    return dict(queue_number=number, disagreement_fields=different, unknown_fields=unknown, review={
        slot: dict(judgments=judgments[slot], exposure=form['exposure'], evidence_sha256=sorted(form['basis_sha256']))
        for slot, form in forms.items()
    })


def verify_access(envelope, expected, keys, approved_at, now):
    signed = registry.verify_signed(envelope, keys, mode='PRODUCTION', schema=SCHEMA, role='round_owner')
    need(dict(signed, timestamp=None) == expected, 'Signed grant differs from the approved C2 scope or active key')
    signed_at = timestamp(signed['timestamp'])
    need(approved_at <= signed_at <= now < signed_at + timedelta(days=DAYS),
         'Outside the C2 grant validity window')
    return signed


def prepare(workspace, scope_raw, keys, now):
    approved = loads(scope_raw)
    exact(approved, {'schema', 'panel', 'approved_at', 'use', 'validity_days', 'cases', 'triage_sha256', 'adjudicator_fingerprint'})
    fingerprint = sha_bytes(bytes.fromhex(keys['ADJUDICATOR']['public_key_hex']))
    approved_at = timestamp(approved['approved_at'])
    need(approved['schema'] == 'c2-37-owner-scope/1' and approved['panel'] == c2.PANEL and
         approved['use'] == USE and type(approved['validity_days']) is int and approved['validity_days'] == DAYS and
         approved['adjudicator_fingerprint'] == fingerprint and approved_at <= now,
         'Owner approval does not match this C2 review and active adjudicator')
    triage_raw = (workspace/'c2_adjudication_triage_verified.json').read_bytes()
    need(sha_bytes(triage_raw) == sha_value(approved['triage_sha256']), 'C2 triage has changed since owner approval')
    triage = loads(triage_raw)
    need(approved['cases'] == [row['queue_number'] for row in triage['proposed_scope']] and
         len(set(approved['cases'])) == 31 and all(type(n) is int and 1 <= n <= 37 for n in approved['cases']),
         'Owner scope differs from the approved 31 cases')

    sealed_scope = c2.locked_scope()
    d10 = off.read_json(FOLLOW/'delivery_d10_signed.json')
    record = c2.verified_d10((FOLLOW/'d10_final_record.json').read_bytes(), d10, sealed_scope, keys, 'PRODUCTION',
                            now.astimezone(c2.BANGKOK).date(),
                            amendment_raw=(FOLLOW/'delivery_amendment_record.json').read_bytes(),
                            amendment=off.read_json(FOLLOW/'delivery_amendment_signed.json'))
    need(workspace.resolve(strict=True).parent == c2.storage_root(record).parent, 'Use the restricted C2 workspace')
    queue_raw = (c2.LOCAL/'queue.json').read_bytes()
    forms_by_slot, batches = {}, {}
    for slot in c2.ASSESSORS:
        raw = c2.restricted_return(queue_raw, slot, record)
        batch = off.read_json(workspace/'incoming_signed'/f'{slot}.proposal.signed.json')
        expected = c2.draft_proposal(raw, queue_raw, sealed_scope, record, d10, slot, 'PRODUCTION')
        verified = c2.verify_proposal(batch, expected, keys, d10)
        need(verified == triage['verified_batches'][slot], 'Verified reviewer batch differs from owner scope')
        batches[slot] = verified['envelope_sha256']
        forms_by_slot[slot] = {row['candidate_id']: row for row in loads(raw)}

    queue = loads(queue_raw, max_bytes=10_000_000)
    cases = [case_review(n, {slot: forms_by_slot[slot][item['candidate_id']] for slot in c2.ASSESSORS})
             for n, item in enumerate(queue, 1)]
    cases = [row for row in cases if row is not None]
    need([row['queue_number'] for row in cases] == approved['cases'], 'Review cases differ from authorized queue')
    packet = dict(schema='c2-37-minimal-review-packet/1', panel=c2.PANEL, use=USE, cases=cases)
    expected = c2.fresh_payload(SCHEMA, 'PRODUCTION', 'OWNER-CLOSURE', use=USE,
                                adjudicator_id='ADJUDICATOR', adjudicator_fingerprint=fingerprint,
                                approved_scope_sha256=sha_bytes(scope_raw), packet_sha256=digest(packet),
                                batches=batches, d10_sha256=digest(d10), validity_days=DAYS)
    return expected, packet, approved_at


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'sign', 'open'))
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--key', type=Path)
    args = parser.parse_args()
    work = args.workspace
    now = datetime.now(c2.BANGKOK)
    keys = c2.checked_roster()
    expected, packet, approved_at = prepare(work, (work/'c2_owner_scope_approved_20261202.json').read_bytes(), keys, now)
    draft = work/'c2_access_draft.json'
    grant = work/'c2_access_signed.json'
    if args.action == 'prepare':
        if draft.exists():
            need(off.read_json(draft) == expected, 'Existing C2 draft differs from current scope')
        else:
            off.write_json(draft, expected)
        off.show(dict(status='OWNER_SIGNATURE_REQUIRED', cases=len(packet['cases']), draft_sha256=sha_bytes(draft.read_bytes())))
    elif args.action == 'sign':
        need(args.key is not None and not grant.exists() and off.read_json(draft) == expected, 'Check the C2 draft and output')
        owner = off.verified_registration(off.read_json(OWNER_PUBLIC))
        need(owner['public_key_hex'] == keys['OWNER-CLOSURE']['public_key_hex'], 'Owner registration differs from active trust')
        off.show(dict(authorized_cases=[r['queue_number'] for r in packet['cases']], grant=expected))
        off.confirm('SIGN')
        key = off.load_key(args.key, off.password('Passphrase: '))
        off.signer_for_key(key, owner)
        envelope = off.make_envelope(dict(expected, timestamp=off.now()), key)
        verify_access(envelope, expected, keys, approved_at, datetime.now(c2.BANGKOK))
        off.write_json(grant, envelope)
        off.show(dict(status='C2_GRANT_VERIFIED', cases=len(packet['cases'])))
    else:
        verify_access(off.read_json(grant), expected, keys, approved_at, now)
        off.show(packet)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, EOFError, getpass.GetPassWarning) as exc:
        sys.exit(str(exc))
