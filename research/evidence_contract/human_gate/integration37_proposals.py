"""G03.5B intake of signed C2-37 review proposals. No journal writes or scoring."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
from pathlib import Path
from zipfile import ZipFile

from . import authority_offline as offline, authority_prepare, integration37, review
from .prepare import private_run
from ..oracle_reliability import reference_registry as registry
from ..reviewer_tools.strict import digest, exact, loads, need, sha_bytes, sha_value, text, timestamp
from ..task55.data import EC, ROOT, read, save_new, sha

ASSESSORS = ('R02', 'R03')
PANEL = offline.C2_PANEL
PUBLIC = EC/'human_gate/receipts'/PANEL
LOCAL = EC/'local/human_gate'/PANEL
RECEIPTS = {'R02':'r02_return_20261130.json', 'R03':'r03_return_20261128.json'}
D10_RECORD = 'c2-37-d10-final-record/1'
PROTECTION = ('acl', 'backup', 'browser_drafts', 'withdrawal')
POLICY_RECEIPTS = {
    'owner_scope_receipt_sha256': 'd10_owner_scope_20261130.json',
    'retention_policy_receipt_sha256': 'd10_operational_reconciliation_20261130.json',
}
BANGKOK = timezone(timedelta(hours=7))


def checked_roster():
    keys = registry.production_trust()['authorities']
    need(set(keys) == set(offline.SLOTS), 'Five designated production slots required')
    for actor, role in offline.SLOTS.items():
        entry = keys[actor]
        need(entry.get('role') == role and entry.get('mode') == 'PRODUCTION', 'Production slot mismatch')
        offline.hex_bytes(entry.get('public_key_hex'), 32)
    need(len({e['public_key_hex'] for e in keys.values()}) == len(offline.SLOTS), 'Distinct designated keys required')
    return keys


def fresh_payload(schema, mode, slot, **fields):
    return dict(schema=schema, mode=mode, authority_id=offline.actor_id(slot, mode),
                authority_role=offline.SLOTS[slot], timestamp=None, panel=PANEL, **fields)


def d10_record(raw, scope):
    record = loads(raw)
    exact(record, {'schema','panel','queue_sha256','effective_date_local','retention_months','raw_access_roles',
                   'reviewer_access','withdrawal_handler','private_return_directory','protection_evidence','delivery'} | POLICY_RECEIPTS.keys())
    need(record['schema'] == D10_RECORD and record['panel'] == PANEL and
         record['queue_sha256'] == scope['queue_sha256'], 'D10 record does not bind locked panel')
    need(all(record[key] == sha_value(scope[key]) for key in POLICY_RECEIPTS), 'D10 owner policy receipt changed')
    need(type(record['retention_months']) is int and record['retention_months'] == 12 and
         record['raw_access_roles'] == ['PROJECT_OWNER','AUTHORIZED_ADJUDICATOR'] and
         record['reviewer_access'] == 'OWN_FORM_ONLY' and record['withdrawal_handler'] == 'PROJECT_OWNER',
         'D10 policy differs from owner decision')
    value = record['effective_date_local']
    text(value, nonempty=True)
    effective = date.fromisoformat(value)
    need(effective.isoformat() == value, 'Use ISO local effective date')
    text(record['private_return_directory'], nonempty=True)
    exact(record['protection_evidence'], PROTECTION)
    for h in record['protection_evidence'].values():
        sha_value(h)
    exact(record['delivery'], ASSESSORS)
    for assessor in ASSESSORS:
        delivered = record['delivery'][assessor]
        exact(delivered, {'zip_sha256','manifest_sha256','delivery_evidence_sha256'})
        for h in delivered.values():
            sha_value(h)
        need(delivered['manifest_sha256'] == scope['package_sha256'][assessor], 'Wrong assessor manifest in D10')
    return record, effective


def d10_draft(raw, scope, mode):
    d10_record(raw, scope)
    return fresh_payload(offline.C2_D10, mode, 'OWNER-CLOSURE', rights_record_sha256=sha_bytes(raw))


def verified_d10(raw, envelope, scope, keys, mode, today):
    payload = registry.verify_signed(envelope, keys, schema=offline.C2_D10, mode=mode, role='round_owner')
    expected = d10_draft(raw, scope, mode)
    need(dict(payload, timestamp=None) == expected, 'D10 attestation does not bind record and owner')
    record, effective = d10_record(raw, scope)
    signed_date = timestamp(payload['timestamp']).astimezone(BANGKOK).date()
    need(signed_date <= effective, 'D10 effective date predates signing')
    try:
        expires = effective.replace(year=effective.year+1)
    except ValueError:  # Feb 29 resolves to the last day of February one year later.
        expires = effective.replace(year=effective.year+1, day=28)
    need(effective <= today < expires, 'D10 retention window is not active')
    return record


def check_archive(path, assessor, scope):
    """Check the supplied delivery archive against the sealed and audited local versions."""
    manifest_path = LOCAL/f'{assessor}_manifest.json'
    manifest = read(manifest_path)
    need(digest(manifest) == scope['package_sha256'][assessor], 'Sealed manifest mismatch')
    reconciliation = read(LOCAL/'owner_d10_20261128/artifact_reconciliation.json')
    html_key = 'r02_index_sha256' if assessor == 'R02' else 'r03_current_index_sha256'
    valid_index = {manifest['index.html'], reconciliation[html_key]}
    expected_assets = {k:v for k,v in manifest.items() if k.startswith('assets/')}
    need(len(expected_assets) == 155 and set(manifest) == set(expected_assets) | {'index.html'},
         'Unexpected workspace scope')
    raw_hash = sha(path)
    with ZipFile(path) as archive:
        entries = {}
        for info in archive.infolist():
            member = info.filename.removeprefix(assessor+'/')
            if info.is_dir():
                need(info.filename in {assessor+'/', assessor+'/assets/', 'assets/'}, 'Unexpected directory in ZIP')
                continue
            need(member not in entries and ((info.external_attr >> 16) & 0o170000) != 0o120000,
                 'Duplicate or linked archive member')
            entries[member] = info
        core = set(expected_assets) | {'index.html'}
        extras = set(entries) - core
        need(core <= set(entries) and len(extras) <= 1, 'Missing or unexpected ZIP members')
        for name in extras:
            need(Path(name).parent == Path('.') and name.startswith('index') and name.endswith('.html'),
                 'Unexpected ZIP backup')
        for name, info in entries.items():
            need(info.file_size <= 64 * 1024 * 1024, 'Unexpected archive member size')
            allowed = (valid_index if name == 'index.html' else
                       {manifest['index.html']} if name in extras else {expected_assets[name]})
            with archive.open(info) as stream:
                actual = hashlib.file_digest(stream, 'sha256').hexdigest()
            need(actual in allowed, 'Archive member bytes differ')
    need(sha(path) == raw_hash, 'Archive changed during check')
    return raw_hash


def locked_scope():
    compatibility = integration37.sealed_json(integration37.COMPATIBILITY, integration37.G04_PIN)
    scope = integration37.sealed_json(PUBLIC/'aggregate.json', compatibility['scope_aggregate_sha256'])
    return dict(scope, **{k:sha(PUBLIC/name) for k,name in POLICY_RECEIPTS.items()})


def draft_proposal(raw, queue_raw, scope, record, attestation, assessor, mode):
    need(assessor in ASSESSORS, 'Unknown assessor')
    need(sha_bytes(queue_raw) == scope['queue_sha256'], 'Sealed queue mismatch')
    queue = loads(queue_raw, max_bytes=10_000_000)
    forms = loads(raw)
    need(isinstance(forms, list) and all(isinstance(row, dict) for row in forms), 'Expected a batch of forms')
    ids = [sha_value(row.get('candidate_id')) for row in forms]
    by_id = dict(zip(ids, forms, strict=True))
    roster = {row['candidate_id'] for row in queue}
    need(len(forms) == len(by_id) == len(queue) == len(roster) == 37 and set(by_id) == roster,
         'Missing, duplicate or extra proposal candidate')
    cases = []
    for item in queue:
        form = by_id[item['candidate_id']]
        checked = review.validate(form, item, assessor)
        cases.append(dict(candidate_id=item['candidate_id'], item_sha256=checked['item_sha256'],
                          observation_sha256=checked['observation_sha256'],
                          evidence_sha256=sorted(form['basis_sha256'])))
    return fresh_payload(offline.C2_PROPOSAL, mode, assessor, assessor=assessor, cases=cases,
                         queue_sha256=scope['queue_sha256'], manifest_sha256=scope['package_sha256'][assessor],
                         delivered_zip_sha256=record['delivery'][assessor]['zip_sha256'],
                         d10_envelope_sha256=digest(attestation), source_return_sha256=sha_bytes(raw))


def verify_proposal(envelope, expected, keys, attestation):
    payload = registry.verify_signed(envelope, keys, schema=offline.C2_PROPOSAL,
                                     mode=expected['mode'], role='reviewer')
    need(dict(payload, timestamp=None) == expected, 'Signed proposal differs from issued draft or assessor')
    need(timestamp(payload['timestamp']) >= timestamp(attestation['payload']['timestamp']),
         'Proposal predates D10 attestation')
    return dict(status='VERIFIED_SIGNED_REVIEW_PROPOSAL_BATCH', assessor=payload['assessor'],
                cases=len(payload['cases']), envelope_sha256=digest(envelope),
                d10_envelope_sha256=payload['d10_envelope_sha256'], registry_event_created=False,
                approved_reference=False)


def storage_root(record):
    root = Path(record['private_return_directory'])
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir() and
         not str(root).startswith('\\\\') and not root.is_relative_to(ROOT),
         'Use the confirmed private return directory outside the repository')
    return root


def sealed_return_path(assessor, record):
    path = storage_root(record)/f'c2_37_{assessor}_all_37_reviews.json'
    need(path.resolve(strict=True) == path, 'Return may not be a redirect')
    sealed = read(PUBLIC/RECEIPTS[assessor])['source_sha256']
    need(sha(path) == sealed, 'Stored return differs from intake receipt')
    return path, sealed


def restricted_return(queue_raw, assessor, record):
    path, sealed = sealed_return_path(assessor, record)
    queue = loads(queue_raw, max_bytes=10_000_000)
    integration37.verify_manifest(LOCAL, assessor, record['delivery'][assessor]['manifest_sha256'], queue)
    raw = path.read_bytes()
    need(sha_bytes(raw) == sealed, 'Return bytes changed during intake')
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('d10-draft','draft','verify'))
    parser.add_argument('--record', required=True, type=Path)
    parser.add_argument('--run', required=True)
    parser.add_argument('--d10', type=Path)
    parser.add_argument('--assessor', choices=ASSESSORS)
    parser.add_argument('--envelope', type=Path)
    for assessor in ASSESSORS:
        parser.add_argument('--zip-'+assessor.lower(), type=Path)
        parser.add_argument('--delivery-'+assessor.lower(), type=Path)
    for proof in PROTECTION:
        parser.add_argument('--proof-'+proof.replace('_','-'), type=Path)
    args = parser.parse_args()
    scope = locked_scope()
    raw = args.record.read_bytes()
    if args.action == 'd10-draft':
        payload = d10_draft(raw, scope, 'PRODUCTION')
        record, _ = d10_record(raw, scope)
        for assessor in ASSESSORS:
            sealed_return_path(assessor, record)
            uploaded = getattr(args,'zip_'+assessor.lower())
            evidence = getattr(args,'delivery_'+assessor.lower())
            need(uploaded is not None and evidence is not None, 'Supply ZIP and delivery evidence for both assessors')
            expected = record['delivery'][assessor]
            need(check_archive(uploaded, assessor, scope) == expected['zip_sha256'] and
                 evidence.stat().st_size > 0 and sha(evidence) == expected['delivery_evidence_sha256'],
                 'Delivery evidence or ZIP differs from record')
        for proof in PROTECTION:
            witness = getattr(args,'proof_'+proof)
            need(witness is not None and witness.stat().st_size > 0 and
                 sha(witness) == record['protection_evidence'][proof],
                 'Protection evidence missing or differs from record')
        filename = 'd10_signing_payload.json'
        directory = authority_prepare.output_dir(args.run)
    else:
        need(args.d10 is not None and args.assessor is not None, 'D10 envelope and assessor required')
        need((args.action == 'verify') == (args.envelope is not None), 'Verify requires a signed reviewer envelope')
        run_name = private_run(args.run).name
        keys = checked_roster()
        attestation = offline.read_json(args.d10)
        record = verified_d10(raw, attestation, scope, keys, 'PRODUCTION', datetime.now(BANGKOK).date())
        queue = LOCAL/'queue.json'
        queue_raw = queue.read_bytes()
        need(sha_bytes(queue_raw) == scope['queue_sha256'], 'Sealed queue changed')
        forms = restricted_return(queue_raw, args.assessor, record)
        expected = draft_proposal(forms, queue_raw, scope, record, attestation, args.assessor, 'PRODUCTION')
        if args.action == 'draft':
            filename, payload = 'review_proposal_draft.json', expected
        else:
            envelope = offline.read_json(args.envelope)
            verified = verify_proposal(envelope, expected, keys, attestation)
            need(timestamp(envelope['payload']['timestamp']).astimezone(BANGKOK).date() >=
                 date.fromisoformat(record['effective_date_local']), 'Proposal predates D10 effective date')
            filename, payload = 'proposal_intake.json', dict(receipt=verified, signed_envelope=envelope)
        # A draft and receipt carry case IDs. Keep them under the same approved Windows ACL.
        directory = storage_root(record)/run_name
        directory.mkdir(exist_ok=False)
    destination = directory/filename
    save_new(destination, payload)
    offline.show({'file':filename, 'sha256':sha(destination), 'run':args.run})


if __name__ == '__main__':
    main()
