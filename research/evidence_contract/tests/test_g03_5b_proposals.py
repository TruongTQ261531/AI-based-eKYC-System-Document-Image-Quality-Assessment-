"""Synthetic controls for the C2-37 D10 and reviewer signature boundaries."""
from copy import deepcopy
from datetime import date

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from research.evidence_contract.human_gate import authority_offline as off
from research.evidence_contract.human_gate import integration37_proposals as c2
from research.evidence_contract.human_gate.review import QUESTIONS
from research.evidence_contract.reviewer_tools.strict import canonical, digest, sha_bytes
from research.evidence_contract.tests.test_g03_5a_integration import issued


@pytest.fixture
def panel(monkeypatch):
    monkeypatch.setattr(off, 'now', lambda: '2026-11-30T05:00:00+00:00')
    private, signer, trust = {}, {}, {}
    for slot, role in off.SLOTS.items():
        private[slot] = Ed25519PrivateKey.generate()
        pub = off.verified_registration(off.registration(slot, 'SYNTHETIC', private[slot]))
        signer[slot] = pub
        trust[pub['authority_id']] = dict(mode='SYNTHETIC', role=role, public_key_hex=pub['public_key_hex'])

    cases = [dict(issued()[0], candidate_id=digest(['SYNTH_CASE', i])) for i in range(37)]
    batch = [
        dict(schema='c2-source-review/1', role='reviewer', assessor='R02', candidate_id=item['candidate_id'],
             item_sha256=digest(item), exposure='UNCERTAIN', semantic_judgment='UNKNOWN',
             precision_judgment='UNKNOWN', observations=dict.fromkeys(QUESTIONS, 'UNKNOWN'),
             rationale='Synthetic fixture.', basis_sha256=item['allowed_evidence_sha256'])
        for item in cases
    ]
    queue = canonical(cases)
    scope = dict(queue_sha256=sha_bytes(queue), package_sha256={r:digest(['manifest', r]) for r in c2.ASSESSORS})
    scope.update({key:digest(key) for key in c2.POLICY_RECEIPTS})
    record = dict(schema=c2.D10_RECORD, **{k:scope[k] for k in c2.POLICY_RECEIPTS}, panel=c2.PANEL, queue_sha256=scope['queue_sha256'],
                  effective_date_local='2026-11-30', retention_months=12, withdrawal_handler='PROJECT_OWNER',
                  raw_access_roles=['PROJECT_OWNER','AUTHORIZED_ADJUDICATOR'], reviewer_access='OWN_FORM_ONLY',
                  private_return_directory='fixture', protection_evidence={k:digest(k) for k in c2.PROTECTION},
                  delivery={r:dict(zip_sha256=digest(['ZIP',r]), manifest_sha256=scope['package_sha256'][r],
                                   delivery_evidence_sha256=digest(['delivery',r])) for r in c2.ASSESSORS})
    d10 = off.seal(c2.d10_draft(canonical(record), scope, 'SYNTHETIC'), private['OWNER-CLOSURE'], signer['OWNER-CLOSURE'])
    return dict(queue=queue, batch=batch, scope=scope, record=record, d10=d10, private=private, signer=signer, trust=trust)


def draft(p):
    return c2.draft_proposal(canonical(p['batch']), p['queue'], p['scope'], p['record'], p['d10'], 'R02', 'SYNTHETIC')


def verify_d10(p, today=date(2026,11,30)):
    return c2.verified_d10(canonical(p['record']),p['d10'],p['scope'],p['trust'],'SYNTHETIC',today)


def test_verified_proposal_has_no_approval_or_journal_side_effect(panel):
    assert verify_d10(panel)==panel['record']
    expected=draft(panel)
    envelope=off.seal(expected,panel['private']['R02'],panel['signer']['R02'])
    assert off.verify_envelope(envelope,panel['signer']['R02'],schema=off.C2_PROPOSAL)
    result=c2.verify_proposal(envelope,expected,panel['trust'],panel['d10'])
    assert result['cases']==37 and not result['registry_event_created'] and not result['approved_reference']


@pytest.mark.parametrize('change', ['signature','assessor','key','manifest','item','evidence','return',
                                    'queue','d10','zip','duplicate','timestamp'])
def test_reject_wrong_signed_proposal(panel, change):
    expected=draft(panel)
    envelope=off.seal(expected,panel['private']['R02'],panel['signer']['R02'])
    payload=deepcopy(envelope['payload'])
    actor='R03' if change=='key' else 'R02'
    for field, name in [('manifest_sha256','manifest'),('source_return_sha256','return'),('queue_sha256','queue'),
                        ('delivered_zip_sha256','zip'),('d10_envelope_sha256','d10')]:
        if change==name:
            payload[field]=digest('wrong')
    if change=='assessor': payload['assessor']='R03'
    if change=='item': payload['cases'][0]['item_sha256']=digest('wrong')
    if change=='evidence': payload['cases'][0]['evidence_sha256']=[digest('wrong')]
    if change=='duplicate': payload['cases'][1]=payload['cases'][0]
    if change=='timestamp': payload['timestamp']='2026-11-29T05:00:00+00:00'
    envelope=off.make_envelope(payload,panel['private'][actor])
    if change=='signature': envelope['signature_hex']='00'*64
    with pytest.raises(ValueError):
        c2.verify_proposal(envelope,expected,panel['trust'],panel['d10'])


@pytest.mark.parametrize('change',['missing','duplicate','wrong_case','wrong_assessor','evidence_one_side'])
def test_reject_invalid_source_returns(panel, change):
    batch=panel['batch']
    if change=='missing': batch.pop()
    if change=='duplicate': batch[-1]=batch[0]
    if change=='wrong_case': batch[0]['candidate_id']=digest('unknown')
    if change=='wrong_assessor': batch[0]['assessor']='R03'
    if change=='evidence_one_side': batch[0]['basis_sha256']=batch[0]['basis_sha256'][:1]
    with pytest.raises(ValueError):
        draft(panel)


@pytest.mark.parametrize('change',['missing_proof','effective_date','tampered_record','expired','scope','wrong_owner'])
def test_d10_fails_closed(panel,change):
    if change=='missing_proof': panel['record']['protection_evidence']['acl']=None
    if change=='effective_date': panel['record']['effective_date_local']=None
    if change=='tampered_record': panel['record']['delivery']['R02']['zip_sha256']=digest('wrong')
    if change=='scope': panel['scope']['queue_sha256']=digest('wrong')
    if change=='wrong_owner':
        payload=panel['d10']['payload']
        panel['d10']=off.make_envelope(payload,panel['private']['OWNER-REFERENCE'])
    today=date(2027,11,30) if change=='expired' else date(2026,11,30)
    with pytest.raises(ValueError):
        verify_d10(panel,today)


@pytest.mark.parametrize('change',['none','changed_asset','unexpected_member','wrong_workspace'])
def test_zip_matches_scoped_manifests(tmp_path, monkeypatch, change):
    from zipfile import ZipFile

    monkeypatch.setattr(c2,'LOCAL',tmp_path)
    members={f'assets/{n}.png':f'fake asset {n}'.encode() for n in range(155)}
    members['index.html']=b'synthetic version'
    manifest={k:sha_bytes(v) for k,v in members.items()}
    (tmp_path/'R02_manifest.json').write_bytes(canonical(manifest))
    previous=tmp_path/'owner_d10_20261128'
    previous.mkdir()
    (previous/'artifact_reconciliation.json').write_bytes(canonical({'r02_index_sha256':manifest['index.html']}))
    scope={'package_sha256':{'R02':digest(manifest)}}
    path=tmp_path/'review.zip'
    if change=='changed_asset':
        members['assets/0.png']=b'wrong'
    if change=='unexpected_member':
        members['reviewer_notes.txt']=b'outside the authorized archive'
    prefix='R03' if change=='wrong_workspace' else 'R02'
    with ZipFile(path,'x') as archive:
        for name,raw in members.items():
            archive.writestr(prefix+'/'+name,raw)
    if change=='none':
        assert c2.check_archive(path,'R02',scope)==sha_bytes(path.read_bytes())
    else:
        with pytest.raises(ValueError):
            c2.check_archive(path,'R02',scope)


def test_active_roster_requires_five_distinct_designated_keys(monkeypatch):
    monkeypatch.setattr(c2.registry,'production_trust',lambda:{'authorities':{}})
    with pytest.raises(ValueError,match='Five designated'):
        c2.checked_roster()


def exception_panel(panel):
    scope = panel['scope']
    scope['return_sha256'] = {'R02':sha_bytes(canonical(panel['batch'])), 'R03':digest('synthetic R03 return')}
    amendment = c2.amendment_record(scope)
    raw = canonical(amendment)
    envelope = off.seal(c2.amendment_draft(raw,scope,'SYNTHETIC'),panel['private']['OWNER-CLOSURE'],
                        panel['signer']['OWNER-CLOSURE'])
    panel['record'].update(schema=c2.D10_RECORD_V2,delivery=deepcopy(amendment['delivery']),
                           delivery_amendment_sha256=digest(envelope))
    panel['d10'] = off.seal(c2.d10_draft(canonical(panel['record']),scope,'SYNTHETIC'),
                           panel['private']['OWNER-CLOSURE'],panel['signer']['OWNER-CLOSURE'])
    return raw,envelope


def verify_exception(panel,raw,envelope):
    return c2.verified_d10(canonical(panel['record']),panel['d10'],panel['scope'],panel['trust'],
                           'SYNTHETIC',date(2026,11,30),amendment_raw=raw,amendment=envelope)


def test_v2_retains_unknown_delivery_in_signed_proposal(panel):
    raw,envelope=exception_panel(panel)
    assert verify_exception(panel,raw,envelope)==panel['record']
    proposal=draft(panel)
    assert proposal['schema']==off.C2_PROPOSAL_V2 and proposal['delivered_zip_sha256'] is None
    assert proposal['delivery_status']==off.C2_UNVERIFIED_DELIVERY
    assert proposal['delivery_amendment_sha256']==digest(envelope)
    signed=off.seal(proposal,panel['private']['R02'],panel['signer']['R02'])
    result=c2.verify_proposal(signed,proposal,panel['trust'],panel['d10'])
    assert result['delivery_status']==off.C2_UNVERIFIED_DELIVERY


@pytest.mark.parametrize('change',['no_amendment','bad_signature','different_scope','swapped_manifest',
                                   'fake_zip','fake_ui','wrong_signed_amendment','changed_return'])
def test_v2_rejects_missing_or_changed_bindings(panel,change):
    raw,envelope=exception_panel(panel)
    if change=='no_amendment': envelope=None
    if change=='bad_signature': envelope['signature_hex']='00'*64
    if change=='different_scope':
        wider=c2.amendment_record(panel['scope'])
        wider['applies_to_new_delivery']=True
        raw=canonical(wider)
        payload=dict(envelope['payload'],amendment_record_sha256=sha_bytes(raw))
        envelope=off.make_envelope(payload,panel['private']['OWNER-CLOSURE'])
    if change=='swapped_manifest':
        panel['record']['delivery']['R03']['manifest_sha256']=panel['record']['delivery']['R02']['manifest_sha256']
    if change=='fake_zip': panel['record']['delivery']['R02']['zip_sha256']=digest('made up zip')
    if change=='fake_ui': panel['record']['delivery']['R02']['delivered_ui_sha256']=digest('made up UI')
    if change=='wrong_signed_amendment':
        payload=dict(envelope['payload'],timestamp='2026-11-30T04:00:00+00:00')
        envelope=off.make_envelope(payload,panel['private']['OWNER-CLOSURE'])
    if change=='changed_return':
        panel['batch'][0]['rationale']='Synthetic mutation'
        with pytest.raises(ValueError,match='Return differs'):
            draft(panel)
    else:
        with pytest.raises(ValueError):
            verify_exception(panel,raw,envelope)


def test_v1_requires_a_real_zip_hash_and_v2_signer_rejects_fake_hash(panel):
    panel['record']['delivery']['R02']['zip_sha256']=None
    with pytest.raises(ValueError):
        c2.d10_draft(canonical(panel['record']),panel['scope'],'SYNTHETIC')
    exception_panel(panel)
    proposal=draft(panel)
    proposal['delivered_zip_sha256']=panel['scope']['package_sha256']['R02']
    with pytest.raises(ValueError,match='unknown ZIP hash'):
        off.seal(proposal,panel['private']['R02'],panel['signer']['R02'])
