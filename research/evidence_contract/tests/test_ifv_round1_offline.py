"""IFV-28 scope checks with generated keys, cases and rights."""
from collections import Counter
from copy import deepcopy

import pytest

from research.evidence_contract.human_gate import authority_offline as off, ifv_round1_offline as ifv
from research.evidence_contract.tests.test_authority_preparation import actors, sign


@pytest.fixture
def scope(actors):
    rights = b'Synthetic, with a 14-day term'
    owner, adjudicator = (actors[slot][2] for slot in ('OWNER-CLOSURE', 'ADJUDICATOR'))
    closure = sign(dict(schema=off.CLOSURE, mode='SYNTHETIC', authority_role='round_owner',
                        authority_id=None, timestamp=None, round_id=ifv.ROUND,
                        view_sha256=sorted(off.digest(['view', n]) for n in range(3)),
                        cutoff_basis='Synthetic cutoff'), actors['OWNER-CLOSURE'])
    items = [dict(case=dict(identity=off.digest(i), state='DISAGREEMENT' if i < 13 else 'UNRESOLVED',
                            observations=[]), candidate_id=None) for i in range(28)]
    handoff = dict(schema=off.HANDOFF, closure=closure, items=items)
    draft = dict(schema=off.ACCESS, mode='SYNTHETIC', authority_role='round_owner', authority_id=None,
                 timestamp=None, round_id=ifv.ROUND, packet_id=off.digest('packet'),
                 closure_sha256=off.digest(closure), adjudicator_id=adjudicator['authority_id'],
                 adjudicator_fingerprint=adjudicator['fingerprint_sha256'],
                 items_sha256=off.digest(items), rights_record_sha256=off.sha_bytes(rights))
    return handoff, sign(draft, actors['OWNER-CLOSURE']), owner, adjudicator, rights


def test_scope_and_return(scope, actors):
    grant, items = ifv.checked_scope(*scope, mode='SYNTHETIC')
    assert Counter(i['case']['state'] for i in items) == {'DISAGREEMENT': 13, 'UNRESOLVED': 15}
    basis = ifv.basis_for(b'Synthetic rationale')
    adj = actors['ADJUDICATOR']
    draft = off.decision_draft(grant, items[-1], 'UNRESOLVED', basis)
    signed = sign(draft, adj)
    ifv.check_return(grant, items, signed, adj[2], basis, off.timestamp(off.now()))
    with pytest.raises(ValueError, match='rationale'):
        ifv.check_return(grant, items, signed, adj[2], ifv.basis_for(b'edited'), off.timestamp(off.now()))
    outside = sign(dict(draft, identity=off.digest('outside')), adj)
    with pytest.raises(ValueError, match='outside the IFV grant'):
        ifv.check_return(grant, items, outside, adj[2], basis, off.timestamp(off.now()))


def test_rights_owner_and_adjudicator_pins(scope, actors):
    handoff, access, owner, adjudicator, rights = scope
    with pytest.raises(ValueError, match='rights record'):
        ifv.checked_scope(handoff, access, owner, adjudicator, rights+b'edited', mode='SYNTHETIC')
    with pytest.raises(ValueError, match='fingerprint'):
        off.verified_registration(actors['OWNER-CLOSURE'][1], '0'*64)
    with pytest.raises(ValueError, match='slot'):
        ifv.checked_scope(handoff, access, owner, actors['R02'][2], rights, mode='SYNTHETIC')
    with pytest.raises(ValueError, match='mode'):
        ifv.checked_scope(*scope)


@pytest.mark.parametrize(('edit', 'resign', 'message'), [
    ('reorder', False, 'Authorized items changed'),
    ('count', True, 'outside this IFV tool scope'),
    ('duplicate', True, 'Duplicate authorized case'),
    ('agree', True, 'outside this IFV tool scope'),
    ('candidate', True, 'outside this IFV tool scope'),
])
def test_invalid_handoff(scope, actors, edit, resign, message):
    handoff, access, owner, adjudicator, rights = deepcopy(scope)
    items = handoff['items']
    if edit == 'reorder': items.reverse()
    if edit == 'count': items.pop()
    if edit == 'duplicate': items[1] = deepcopy(items[0])
    if edit == 'agree': items[0]['case']['state'] = 'AGREEMENT'
    if edit == 'candidate': items[0]['candidate_id'] = off.digest('SYNTH candidate')
    if resign:
        access = sign(dict(access['payload'], timestamp=None, items_sha256=off.digest(items)),
                      actors['OWNER-CLOSURE'])
    with pytest.raises(ValueError, match=message):
        ifv.checked_scope(handoff, access, owner, adjudicator, rights, mode='SYNTHETIC')


def test_expiry_is_half_open(scope):
    grant, _ = ifv.checked_scope(*scope, mode='SYNTHETIC')
    start = off.timestamp(grant['timestamp'])
    ifv.check_time(grant, start)
    with pytest.raises(ValueError, match='validity'):
        ifv.check_time(grant, start + ifv.VALIDITY)
    with pytest.raises(ValueError, match='validity'):
        ifv.check_time(grant, start - ifv.VALIDITY)
