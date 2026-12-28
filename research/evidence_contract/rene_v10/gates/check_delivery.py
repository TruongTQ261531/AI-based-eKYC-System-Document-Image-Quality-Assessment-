"""Check gate prerequisites without promoting a missing resource to a pass."""
from pathlib import Path
import csv
import json
import hashlib

if not __debug__:
    raise RuntimeError('Enable assertions')
here=Path(__file__).resolve().parent
n=here.parent
root=n.parents[2]

def load(f):
    with f.open() as stream:
        rows=list(csv.DictReader(stream))
    assert all(None not in x and None not in x.values() for x in rows)
    return rows

gate={r['gate']:r for r in load(here/'status.csv')}
assert set(gate)=={f'G{i}' for i in range(1,14)}
for k,st in [('G2','PROXY_ONLY'),('G4','BLOCKED_INPUT'),('G10','BLOCKED_INPUT')]:
    assert gate[k]['EVIDENCE_STATUS']==st and gate[k]['CLAIM_STATUS']=='NARROWED'
assert all((n/r['evidence']).is_file() for r in gate.values())
trace=load(n/'reports/v9_to_v10.csv')
assert {r['v9_item'] for r in trace}=={f'P{i}.{j}' for i,count in enumerate([4,6,5]) for j in range(1,count+1)}
assert all((n/r['evidence_path']).is_file() for r in trace)
ledger=load(n/'reports/claim_audit_v10.csv')
assert len(ledger)==len(set(r['claim_id'] for r in ledger))==197
assert all((root/r['evidence_source']).is_file() for r in ledger)
remote=json.loads((n/'artifact/download_receipt.json').read_text())
assert remote['download_sha256']==remote['clean_room_sha256']==hashlib.sha256(
    (n/'artifact/reviewer_artifact_v10.zip').read_bytes()).hexdigest()
assert not remote['anonymous_author_channel'] and not remote['credentials_sent']
assert (n/'artifact/replay.txt').read_text().endswith('success\n')
print('13 gate decisions, 15 v9 task mappings, 197 ledger entries and public download digest verified. Blind delivery still open.')
