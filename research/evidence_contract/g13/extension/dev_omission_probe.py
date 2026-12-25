#!/usr/bin/env python3
"""Development-only omission diagnosis for the pinned G13 checkout.

Run from any directory with G13's existing virtual environment:
  python dev_omission_probe.py --repo PATH_TO_PINNED_G13_WORKTREE

Reads ONLY the two already-exposed pilot20/dev30 manifests and their existing
RapidOCR/v6 caches. No inference, no network, no files written by this script.
Prints numeric aggregate JSON only. The token candidate sets are ordinary
baselines/diagnostics, NOT a novel extractor and NOT authorized for deployment.
Ground truth is accessed only after candidate generation to score availability.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys

REV = '4cbb7bcba29f59f080d165fe9f32f4d19e45343d'
PANELS = ('pilot20', 'dev30')
ROLES = ('id_number', 'dob', 'expiry_date')
NONVALUES = ('missing', 'abstained')
FULL_TYPES = frozenset(('alb_id','aze_passport','esp_id','est_id','fin_id','srb_passport','svk_id'))


def singleton(s):
    return next(iter(s)) if len(s) == 1 else None


def candidate_sets(tokens, mapped_field, is_clean_doc_number):
    """Candidate generation receives ONLY OCR tokens, not fields/specs/GT."""
    literal={r:set() for r in ROLES}; typed={r:set() for r in ROLES}
    for tok in tokens:
        raw=tok.get('text','')
        for r in ROLES:
            p=mapped_field(r,raw)
            if p['status']!='value':continue
            v=p['value'];literal[r].add(v)
            if r!='id_number' or is_clean_doc_number(raw):typed[r].add(v)
    return literal,typed


def counter_update(c, old_p, new_p, old_literal, new_literal, old_typed, new_typed, spec, judge):
    """Offline scoring only. No candidate selection uses judge/spec."""
    c['eligible_fields']+=1
    o=judge(old_p,spec)[0]; n=judge(new_p,spec)[0]
    c['old_correct']+=o=='correct';c['target_correct']+=n=='correct'
    if n not in NONVALUES:return
    c['target_omissions']+=1
    def correct(v):return judge({'status':'value','value':v},spec)[0]=='correct'
    for key,s in [('old_literal',old_literal),('target_literal',new_literal),('target_typed',new_typed),('shared_typed',old_typed & new_typed)]:
        c[key+'_nonempty']+=bool(s)
        c[key+'_truth_available']+=any(correct(v) for v in s)
        c[key+'_unique']+=len(s)==1
        if len(s)==1:c[key+'_unique_correct']+=correct(singleton(s))
    c['target_omission_old_prediction_correct']+=o=='correct'
    c['target_omission_both_literal_support']+=any(correct(v) for v in old_literal & new_literal)
    c['target_omission_neither_literal_support']+=not any(correct(v) for v in old_literal|new_literal)


def self_test():
    def mapped(r,v):
        return {'status':'value','value':v} if v and (r=='id_number' or v.startswith('20')) else {'status':'malformed'}
    def judge(p,s):
        return (('correct' if p.get('value')==s['truth'] else 'wrong_value') if p['status']=='value' else p['status'],None)
    old=[{'text':'MOCK-1'},{'text':'2000-01-01'},{'text':'2030-01-01'}]
    new=[{'text':'MOCK-1'},{'text':'2000-01-01'},{'text':'2040-01-01'}]
    ol,ot=candidate_sets(old,mapped,lambda x:x.startswith('MOCK'))
    nl,nt=candidate_sets(new,mapped,lambda x:x.startswith('MOCK'))
    c=Counter();counter_update(c,{'status':'missing'},{'status':'missing'},ol['dob'],nl['dob'],ot['dob'],nt['dob'],{'truth':'2000-01-01'},judge)
    assert c['target_omissions']==1 and c['target_typed_unique']==0
    assert c['shared_typed_unique_correct']==1 and c['target_omission_both_literal_support']==1
    assert c['target_omission_old_prediction_correct']==0
    print(json.dumps({'self_test':'PASS','checks':5,'scope':'synthetic fixtures only'}))


def run(repo):
    # Fail closed instead of silently using a changed checkout or exposing new IDs.
    head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    if head!=REV:raise SystemExit('HOLD: run in the pinned G13 worktree at '+REV+'; actual '+head)
    if subprocess.call(['git','-C',str(repo),'diff','--quiet',REV,'--','research/evidence_contract/g13'])!=0:
        raise SystemExit('HOLD: tracked G13 files differ from the reviewed snapshot')
    import os
    os.chdir(repo);sys.path.insert(0,str(repo))
    from research.evidence_contract.g13 import qualification as q
    from research.evidence_contract.g13.field_adapter import is_clean_doc_number
    from research.evidence_contract.g13.pilot import schema
    from research.evidence_contract.g13.score import judge
    from research.evidence_contract.g13.run_dev_pilot import dev_refs
    groups=defaultdict(Counter);gates=defaultdict(Counter);seen=set();capture_count=0
    expected={'pilot20':40,'dev30':60}
    for panel in PANELS:
        _,saved,_,manifest_hash=q.PANELS[panel]
        records=q.records(panel)
        if len(records)!=expected[panel]:raise ValueError('Unexpected development roster length')
        v6root=q.ROOT/'pp-v6-medium'/panel
        if json.loads((v6root/'run.json').read_bytes())['manifest_sha256']!=manifest_hash:
            raise ValueError('Development reader manifest mismatch')
        for i,rec in enumerate(records):
            key=(rec['physical_document_id'],rec['capture_modality'])
            if key in seen:raise ValueError('Duplicate exposed capture')
            seen.add(key);capture_count+=1
            old=json.loads((saved/f'{i:03d}_predicted.json').read_bytes())
            new=json.loads((v6root/f'{i:03d}.json').read_bytes())
            if old['image_sha256']!=rec['sha256'] or new['image_sha256']!=rec['sha256']:
                raise ValueError('Input mismatch')
            outputs=[];candidates=[]
            for raw in (old,new):
                toks=raw['tokens']; vals,sts=q.extract_fields(toks,mode='combined_domain')
                outputs.append({r:q.mapped_field(r,vals.get(r),sts.get(r,'missing')) for r in ROLES})
                candidates.append(candidate_sets(toks,q.mapped_field,is_clean_doc_number))
            # Only now load scoring references. Never feed specs into candidate generation.
            specs,_=dev_refs(rec);typ=rec['document_type'];mod=rec['capture_modality']
            for role,spec in specs.items():
                ol,ot=candidates[0];nl,nt=candidates[1]
                for k in ('all','panel/'+panel,'role/'+role,'type/'+typ,'type_role/'+typ+'/'+role,'modality/'+mod):
                    counter_update(groups[k],outputs[0][role],outputs[1][role],ol[role],nl[role],ot[role],nt[role],spec,judge)
            quality=old.get('base_gates',old.get('gates'))['quality']
            # Conditional baseline: explicit full contract only for the seven
            # fixed three-role types; leave every other type unchanged. This is
            # a retrospective type-conditioned diagnostic, not a type classifier.
            for arm,output in zip(('source','target'),outputs):
                accept=q.operational_gates(output,quality)['combined']
                req={r:{'kind':'identifier' if r=='id_number' else 'date'} for r in ROLES}
                overlay=accept and (typ not in FULL_TYPES or schema(output,req))
                correct=all(judge(output[r],s)[0]=='correct' for r,s in specs.items())
                for k in (arm,arm+'/type/'+typ):
                    c=gates[k];c['captures']+=1;c['old_accepted']+=accept;c['old_harmful']+=accept and not correct;c['old_correct_accepted']+=accept and correct
                    c['overlay_accepted']+=overlay;c['overlay_harmful']+=overlay and not correct;c['overlay_correct_accepted']+=overlay and correct
    if capture_count!=100 or len({k[0] for k in seen})!=50:raise ValueError('Expected only the exposed 50-ID cohort')
    print(json.dumps({'scope':'exposed development only','head':head,'captures':capture_count,'ids':50,'candidate_diagnostics':{k:dict(v) for k,v in sorted(groups.items())},'conditional_contract_overlay':{k:dict(v) for k,v in sorted(gates.items())},'reader_calls':0,'network_calls':0,'fresh_holdout_access':False,'warning':'Candidate support is not evidence of correct role assignment. Shared token intersection requires both OCR outputs and is only a diagnostic. No method superiority claim.'},indent=2,sort_keys=True))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:self_test()
    elif a.repo:run(a.repo.resolve())
    else:p.error('use --repo or --self-test')

if __name__=='__main__':main()
