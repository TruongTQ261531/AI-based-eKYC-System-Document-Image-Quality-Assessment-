"""Scoped IFV Round-1 preflight, offline signing and returned-envelope verification."""
import argparse
from datetime import timedelta
import getpass
from pathlib import Path
import sys

if __package__:
    from . import authority_offline as off
else:
    import authority_offline as off

ROUND = 'IFV-Round-1'
CASE_COUNT = 28
DISPOSITIONS = ('REJECT', 'UNRESOLVED')
VALIDITY = timedelta(days=14)


def checked_scope(handoff, access, owner, adjudicator, rights, *, mode='PRODUCTION'):
    off.need(owner['slot'] == 'OWNER-CLOSURE' and adjudicator['slot'] == 'ADJUDICATOR' and
             owner['mode'] == adjudicator['mode'] == mode, 'Wrong IFV registration slot or mode')
    grant, items = off.authorized_items(handoff, access, owner, adjudicator)
    off.need(grant['round_id'] == ROUND, 'Not IFV Round 1')
    off.need(rights.strip() and off.sha_bytes(rights) == grant['rights_record_sha256'],
             'IFV rights record missing or changed')
    off.need(len(items) == CASE_COUNT and all(i['candidate_id'] is None and
             i['case']['state'] in ('DISAGREEMENT', 'UNRESOLVED') for i in items),
             'Handoff outside this IFV tool scope')
    return grant, items


def check_time(grant, event_time):
    start = off.timestamp(grant['timestamp'])
    off.need(start <= event_time < start + VALIDITY, 'Outside the IFV grant validity window')


def basis_for(raw):
    off.text(raw.decode('utf-8-sig'), nonempty=True)
    return [off.sha_bytes(raw)]


def check_return(grant, items, envelope, adjudicator, basis, current_time):
    signed = off.verify_envelope(envelope, adjudicator, schema=off.DECISION)
    signed_at = off.timestamp(signed['timestamp'])
    check_time(grant, signed_at)
    off.need(signed_at <= current_time, 'Decision is dated in the future')
    off.need(signed['disposition'] in DISPOSITIONS, 'IFV disposition not allowed')
    item = next((i for i in items if i['case']['identity'] == signed['identity']), None)
    off.need(item is not None, 'Decision case outside the IFV grant')
    expected = off.decision_draft(grant, item, signed['disposition'], basis)
    off.need(dict(signed, timestamp=None) == expected, 'Decision does not bind packet, case and rationale')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('preflight', 'open-cases', 'adjudicate', 'verify-return'))
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--owner-fingerprint', required=True)
    parser.add_argument('--case', type=int)
    parser.add_argument('--disposition', choices=DISPOSITIONS)
    parser.add_argument('--rationale', type=Path)
    parser.add_argument('--key', type=Path)
    parser.add_argument('--decision', type=Path)
    args = parser.parse_args()
    root = args.workspace
    owner = off.verified_registration(off.read_json(root/'OWNER-CLOSURE.public.json'), args.owner_fingerprint)
    adjudicator = off.verified_registration(off.read_json(root/'ADJUDICATOR.public.json'))
    grant, items = checked_scope(off.read_json(root/'adjudication_handoff.json'),
                                 off.read_json(root/'access_signed.json'), owner, adjudicator,
                                 (root/'IFV_RIGHTS_SCOPE_PROPOSED_VI.md').read_bytes())
    current_time = off.timestamp(off.now())
    if args.action == 'verify-return':
        off.need(args.decision is not None and args.rationale is not None, 'Supply decision and rationale paths')
        check_return(grant, items, off.read_json(args.decision), adjudicator,
                     basis_for(args.rationale.read_bytes()), current_time)
        off.show(dict(verified_return=True, registry_approval=False))
        return
    check_time(grant, current_time)
    if args.action == 'preflight':
        off.show(dict(round_id=ROUND, authorized_cases=len(items), status='VERIFIED',
                      grant_expires_at=(off.timestamp(grant['timestamp']) + VALIDITY).isoformat()))
    elif args.action == 'open-cases':
        off.show(dict(round_id=ROUND, authorized_cases=[dict(number=n, **item)
                                                       for n, item in enumerate(items, 1)]))
    else:
        off.need(args.case is not None and 1 <= args.case <= len(items), 'Case outside the IFV grant')
        off.need(args.disposition is not None and args.rationale is not None and
                 args.key is not None and args.key.is_file(), 'Supply disposition, rationale and existing key')
        out = root/f'decision-ifv-{args.case:02}.json'
        off.need(not out.exists(), 'Decision file already exists')
        draft = off.decision_draft(grant, items[args.case - 1], args.disposition, basis_for(args.rationale.read_bytes()))
        off.validate_payload(draft, adjudicator, unsigned=True)
        off.show(draft)
        off.confirm('SIGN')
        key = off.load_key(args.key, off.password('Passphrase: '))
        envelope = off.seal(draft, key, adjudicator)
        check_time(grant, off.timestamp(envelope['payload']['timestamp']))
        off.write_json(out, envelope)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, EOFError, getpass.GetPassWarning) as exc:
        sys.exit(str(exc))
