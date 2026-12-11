#!/usr/bin/env python3
"""Safe G13 development audit. No inference, no raw data or prospective outcomes.
Default: replay a literal extract of the pinned three gate functions and numeric
aggregate receipt. --repo: extract the exact functions and development aggregate
counts from the pinned Git revision, with git show (not the working tree).
The counterfactual is conditional on a trusted, independently configured contract;
reference eligibility is NOT a runtime document classifier.
"""
import argparse
import ast
from collections import Counter
from datetime import datetime
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import unicodedata

REV = '4cbb7bcba29f59f080d165fe9f32f4d19e45343d'
BASE = 'research/evidence_contract/g13/'
# Exact selected function bodies as retrieved from pinned source; fixture mode.
DATE_FORMATS = {
    'ISO': (r'[0-9]{4}-[0-9]{2}-[0-9]{2}', '%Y-%m-%d'),
    'DMY/slash': (r'[0-9]{2}/[0-9]{2}/[0-9]{4}', '%d/%m/%Y'),
    'MDY/slash': (r'[0-9]{2}/[0-9]{2}/[0-9]{4}', '%m/%d/%Y'),
}
ROLES = ('id_number', 'dob', 'expiry_date')

def normalize(value, spec):
    if spec['kind'] not in ('text', 'identifier', 'date'):
        raise ValueError('Unsupported field kind')
    if not isinstance(value, str):
        return None
    value = unicodedata.normalize('NFC', value.strip(' \t\r\n'))
    if spec['kind'] == 'date':
        pattern, fmt = DATE_FORMATS[spec.get('format', 'ISO')]
        if not re.fullmatch(pattern, value):
            return None
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            return None
    return value or None

def schema(predictions, fields):
    for key, spec in fields.items():
        pred = predictions[key]
        if pred['status'] != 'value' or normalize(pred['value'], spec) is None:
            return False
        if key == 'id_number' and not re.fullmatch(r'[A-Za-z0-9-]+', pred['value']):
            return False
    return True

def operational_gates(fields, quality):
    required = {'id_number': {'kind': 'identifier'}}
    required.update({r: {'kind': 'date'} for r in ROLES[1:]
                     if fields[r]['status'] not in ('missing', 'abstained')})
    accepted = schema(fields, required)
    return dict(quality=bool(quality), schema=accepted, combined=accepted and bool(quality))

# Strata: n captures, eligible field observations, accepted, harmful,
# nonvalue-only harmful and wrong-value harmful, per source/target.
FIXTURE = {
 'alb_id': [10,30,[2,0,0,0],[7,1,1,0]],
 'aze_passport': [10,30,[10,0,0,0],[10,0,0,0]],
 'esp_id': [10,30,[9,0,0,0],[9,0,0,0]],
 'est_id': [10,30,[9,9,9,0],[10,9,9,0]],
 'fin_id': [10,30,[9,2,1,1],[9,1,0,1]],
 'grc_passport': [10,10,[10,0,0,0],[10,0,0,0]],
 'lva_passport': [10,28,[10,0,0,0],[10,0,0,0]],
 'rus_internalpassport': [10,20,[0,0,0,0],[0,0,0,0]],
 'srb_passport': [10,30,[10,1,1,0],[10,1,1,0]],
 'svk_id': [10,30,[10,1,1,0],[10,1,1,0]],
}
FIXTURE_BUDGET = {'primary': {50:5,70:10,80:13,90:18}, 'sensitivity': {50:4,70:10,80:15,90:20}}
FIXTURE_TOKENS = {'pilot20': [108,98,85], 'dev30':[160,139,124]}

def git_file(repo, path):
    return subprocess.check_output(['git','-C',str(repo),'show',REV+':'+BASE+path]).decode('utf-8-sig')

def load_pinned_functions(repo):
    env = {'re':re,'unicodedata':unicodedata,'datetime':datetime}
    for path, names in [('score.py',{'DATE_FORMATS','normalize'}),('pilot.py',{'schema'}),('qualification.py',{'ROLES','operational_gates'})]:
        tree=ast.parse(git_file(repo,path)); chosen=[]
        for node in tree.body:
            if isinstance(node,ast.FunctionDef) and node.name in names:
                chosen.append(node)
            elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in node.targets):
                chosen.append(node)
        assert len(chosen)==len(names), (path,names)
        exec(compile(ast.Module(body=chosen,type_ignores=[]),path,'exec'),env)
    return env['operational_gates'],env['schema']

def load_counts(repo):
    j=json.loads(git_file(repo,'gate_transfer_aggregate.json')); groups={}
    for k,v in j['rq2']['combined']['strata'].items():
        if not k.startswith('type/'): continue
        comp=v['accepted_error_composition']; arms=[]
        for arm in ('before','after'):
            arms.append([v[arm]['coverage']['n'],v[arm]['harmful_prevalence']['n'],comp.get(arm+'/nonvalue_only_capture',0),comp.get(arm+'/wrong_value_capture',0)])
        groups[k[5:]]=[v['common_eligible'],sum(j['rq1']['strata'][k]['field'].values()),*arms]
    budgets={}
    for seed,v in j['confidence']['cross_fitted'].items():
        name='sensitivity' if seed.endswith('sensitivity') else 'primary'
        budgets[name]={int(k.split('/')[1]):p['after']['harmful_prevalence']['n'] for k,p in v['policies'].items() if k.startswith('matched_budget/')}
    a=json.loads(git_file(repo,'cached_recovery_aggregate.json'))
    b=json.loads(git_file(repo,'dev_recovery_aggregate.json'))['arms']['predicted_combined_domain']
    tokens={'pilot20':[a['modes']['combined_domain']['overall_critical_field_accuracy']['d'],a['exact_standalone_ocr_tokens_total'],a['modes']['combined_domain']['overall_critical_field_accuracy']['n']],
            'dev30':[b['overall_critical_field_accuracy']['d'],sum(b['exact_label_free_standalone_tokens'].values()),b['overall_critical_field_accuracy']['n']]}
    return groups,budgets,tokens

def synthetic(gate, validator):
    roles=ROLES
    required={r:{'kind':'identifier' if r=='id_number' else 'date'} for r in roles}
    states=('valid','invalid','missing','abstained','malformed')
    def pred(role,s):
        if s=='valid': return {'status':'value','value':'MOCK123' if role=='id_number' else '2001-01-01'}
        if s=='invalid': return {'status':'value','value':'??' if role=='id_number' else '2001-02-30'}
        return {'status':s}
    def original(v,q):return gate(v,q)['combined']
    def overlay(v,q):return original(v,q) and validator(v,required)
    checked=Counter()
    for quality in (False,True):
        for vec in product(states,repeat=3):
            v={r:pred(r,s) for r,s in zip(roles,vec)}
            old,new=original(v,quality),overlay(v,quality)
            checked['states']+=1;checked['old_accept']+=old;checked['overlay_accept']+=new;checked['removed_admissions']+=old and not new
            assert not new or old
            assert new == (quality and all(s=='valid' for s in vec))
            for role in roles[1:]:
                if vec[roles.index(role)] not in ('malformed','invalid'):continue
                for dest in ('missing','abstained'):
                    w={**v,role:pred(role,dest)}
                    checked['invalid_to_nonvalue_mutations']+=1
                    checked['old_reject_to_accept']+=not old and original(w,quality)
                    checked['overlay_reject_to_accept']+=not new and overlay(w,quality)
    v={r:pred(r,'valid') for r in roles}
    for r in roles[1:]:
        for s in ('missing','abstained'):
            w={**v,r:pred(r,s)};checked['valid_to_nonvalue_from_complete']+=1
            checked['old_retains_accept']+=original(w,True)
            checked['overlay_retains_accept']+=overlay(w,True)
    assert checked==Counter(states=250,old_accept=9,overlay_accept=1,removed_admissions=8,invalid_to_nonvalue_mutations=400,old_reject_to_accept=24,overlay_reject_to_accept=0,valid_to_nonvalue_from_complete=4,old_retains_accept=4,overlay_retains_accept=0),checked
    return dict(checked)

def counts(groups,budgets,tokens):
    # Select all full three-field type strata by eligibility, not errors.
    full=[k for k,v in groups.items() if v[1]==3*v[0]]
    n=sum(v[0] for v in groups.values()); out={}
    for name,index in [('source',2),('target',3)]:
        a=sum(v[index][0] for v in groups.values());h=sum(v[index][1] for v in groups.values())
        # In the fetched development aggregate every wrong-value admitted capture
        # is in fin_id; its missing count for source is one, exactly explained by
        # the single nonvalue-only capture, so no additional known wrong capture
        # is removed. All omitted-only accepted errors have required dates missing.
        removed=sum(groups[k][index][2] for k in full)
        out[name]={'before':{'accepted':a,'harmful':h,'correct':a-h},'after_conditional':{'accepted':a-removed,'harmful':h-removed,'correct':a-h},'removed':removed,'coverage':(a-removed)/n,'accepted_risk':(h-removed)/(a-removed)}
    # For target, dev all-fields correct = 72, one wrong field and zero malformed.
    # Any complete eligible capture with an error requires at least one wrong field.
    ceiling=73
    budget={s:[{'accept':k,'harm':h,'oracle_floor':max(0,k-72),'remaining_headroom':h-max(0,k-72),'minimum_incomplete_admissions':max(0,k-ceiling)} for k,h in sorted(v.items())] for s,v in budgets.items()}
    token={k:{'eligible':n,'exact_token':t,'correct':c,'errors':n-c,'failed_with_exact_token_lower_bound':max(0,t-c)} for k,(n,t,c) in tokens.items()}
    return {'full_three_field_types':full,'captures':n,'conditional_overlay':out,'target_complete_eligible_capture_upper_bound':ceiling,'budgets':budget,'source_literal_opportunity':token,'total_literal_supported_error_lower_bound':sum(v['failed_with_exact_token_lower_bound'] for v in token.values()),'source_total_errors':sum(v['errors'] for v in token.values())}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path);args=p.parse_args()
    if args.repo:
        gate,validator=load_pinned_functions(args.repo);g,b,t=load_counts(args.repo);mode='pinned git source and development aggregate'
        assert g==FIXTURE and b==FIXTURE_BUDGET and t==FIXTURE_TOKENS, 'Pinned aggregate does not match the reviewed fixture'
    else:gate,validator=operational_gates,schema;g,b,t=FIXTURE,FIXTURE_BUDGET,FIXTURE_TOKENS;mode='source-faithful embedded functions and transcribed aggregate fixture'
    print(json.dumps({'snapshot':REV,'mode':mode,'synthetic':synthetic(gate,validator),'aggregate_calculations':counts(g,b,t),'fresh_holdout_access':False,'reader_calls':0},indent=2))

if __name__=='__main__': main()
