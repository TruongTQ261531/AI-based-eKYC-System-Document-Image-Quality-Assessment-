#!/usr/bin/env python3
"""Development-only conventional baseline challenge, not a novel method.
No inference/downloads, no prospective cache, numeric aggregate output only.
Self-test uses invented dates and cost matrices; actual replay needs G13 local cache.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
import math
import os
from pathlib import Path
import subprocess
import sys

REV='4cbb7bcba29f59f080d165fe9f32f4d19e45343d'
ROLES=('id_number','dob','expiry_date')
DATES=('dob','expiry_date')
FULL_TYPES=frozenset(('alb_id','aze_passport','esp_id','est_id','fin_id','srb_passport','svk_id'))
PANELS=('pilot20','dev30')
NONVALUE=('missing','abstained')
POLICIES=('frozen','singleton','extrema','anchored_joint')
NULL_COST=6.0

def date_roles(typ):
    # Frozen type-level contract, NOT author per-record eligibility. Conditional analysis only.
    if typ=='grc_passport': return ()
    if typ=='rus_internalpassport': return ('dob',)
    if typ in FULL_TYPES or typ=='lva_passport': return DATES
    raise ValueError('Unrecognized type; no guessed contract')

def chronological(a):
    b,i,e=(a.get(r) for r in ('dob','issue_date','expiry_date'))
    return not ((b and e and b>=e) or (b and i and b>i) or (i and e and i>e))

def joint(costs, fixed, max_dates=30):
    """Conventional min-cost role assignment with null and consensus on tied optima.
    costs maps role -> {ISO value: cost}; each value is used at most once.
    Existing predictions are fixed, never overwritten. No GT, no truth-based tie break.
    """
    roles=tuple(r for r in ('dob','issue_date','expiry_date') if r in costs or r in fixed)
    if len(set(v for c in costs.values() for v in c))>max_dates:
        return {}, 'candidate_cap'
    if len(set(fixed.values()))!=len(fixed) or not chronological(fixed):
        return {}, 'fixed_conflict'
    choices=[(fixed[r],) if r in fixed else (None,*sorted(costs[r])) for r in roles]
    best=math.inf; opts=[]
    for values in product(*choices):
        used=[v for v in values if v is not None]
        a=dict(zip(roles,values))
        if len(set(used))!=len(used) or not chronological(a):continue
        c=sum(0.0 if r in fixed else NULL_COST if v is None else costs[r][v] for r,v in a.items())
        if c<best-1e-9: best=c;opts=[a]
        elif abs(c-best)<=1e-9:opts.append(a)
    if not opts:return {},'infeasible'
    out={}
    for r in roles:
        vs={a[r] for a in opts}
        if r not in fixed and len(vs)==1 and None not in vs:out[r]=next(iter(vs))
    return out, 'unique_optimum' if len(opts)==1 else 'tied_optima'

def geometry(label,value):
    # Same directional eligibility and costs as frozen G13, without new label aliases.
    lx1,ly1,lx2,ly2=label;vx1,vy1,vx2,vy2=value
    lh=max(5.0,ly2-ly1);vh=max(5.0,vy2-vy1)
    dy=abs((vy1+vy2-ly1-ly2)/2)
    right=(-.25*lh<=vx1-lx2<=8*lh and dy<=.75*max(lh,vh))
    overlap=min(lx2,vx2)-max(lx1,vx1)
    down=((vy1+vy2)/2>(ly1+ly2)/2+.25*lh and -.45*min(lh,vh)<=vy1-ly2<=3.5*max(lh,vh)
          and (overlap>=-.5*lh or abs(vx1-lx1)<=1.5*lh) and abs(vx1-lx1)<=2.8*lh)
    return min(max(0.,vx1-lx2)/lh+2*dy/lh if right else math.inf,
               1.2+max(0.,vy1-ly2)/lh+abs(vx1-lx1)/(1.5*lh) if down else math.inf)

def proposals(tokens, output, allowed, adapter):
    # All inputs runtime-visible except conditional type contract. Candidate universe
    # is the original probe's standalone full-year typed dates, no new spans.
    vals=defaultdict(list); anchors=defaultdict(list); inline=defaultdict(set)
    for t in tokens:
        raw=t.get('text','');d=adapter.parse_date_candidate(raw)
        box=adapter.box_rect(t['box'])
        if d is not None:vals[d].append(box)
        label=adapter.parse_label_token(raw)
        if label and label[0] in ('dob','issue_date','expiry_date'):
            r,tail=label; anchors[r].append(box)
            v=adapter.parse_date_candidate(tail)
            if v is not None:inline[r].add(v)
    pool=sorted(vals); omitted=[r for r in allowed if output[r]['status'] in NONVALUE]
    fixed={r:output[r]['value'] for r in allowed if output[r]['status']=='value'}
    fills={'frozen':{},'singleton':{r:pool[0] for r in omitted} if len(pool)==1 else {},'extrema':{},'anchored_joint':{}}
    # Extrema intentionally probes the common two-date shortcut; not a safe guarantee.
    if len(pool)>=2 and set(allowed)==set(DATES):
        pair={'dob':pool[0],'expiry_date':pool[-1]}
        if all(pair[r]==v for r,v in fixed.items()):fills['extrema']={r:pair[r] for r in omitted}
    costs={}
    for r in omitted+(['issue_date'] if anchors['issue_date'] else []):
        costs[r]={}
        for v,boxes in vals.items():
            c=0.0 if v in inline[r] else min((geometry(a,b) for a in anchors[r] for b in boxes),default=math.inf)
            if c<NULL_COST:costs[r][v]=c
    j,why=joint(costs,fixed)
    fills['anchored_joint']={r:v for r,v in j.items() if r in omitted}
    diag={'date_pool_size':len(pool),'omitted_dates':len(omitted),
          'dob_anchor':bool(anchors['dob']),'expiry_anchor':bool(anchors['expiry_date']),
          'issue_anchor':bool(anchors['issue_date']),'joint_status':why,
          'both_date_outputs_nonvalue':all(output[r]['status'] in NONVALUE for r in DATES)}
    return fills,diag,pool

def self_test():
    a,b,c='1990-01-01','2020-01-01','2030-01-01'
    # Known assignment, competing issue role, and null for unsupported fields.
    assert joint({'dob':{a:1,b:4},'expiry_date':{b:4,c:1},'issue_date':{b:1}}, {})[0]=={'dob':a,'issue_date':b,'expiry_date':c}
    assert joint({'dob':{},'expiry_date':{}},{})[0]=={}
    # Equally good DOB candidates: abstain on DOB, retain agreed expiry.
    assert joint({'dob':{a:1,b:1},'expiry_date':{c:1}}, {})[0]=={'expiry_date':c}
    # Never overwrite or reuse a fixed expiry.
    assert joint({'dob':{a:2,c:0}},{'expiry_date':c})[0]=={'dob':a}
    assert joint({'dob':{c:0}},{'expiry_date':b})[0]=={}
    assert joint({'dob':{a:6}},{})[0]=={} # tie with null
    assert joint({}, {'dob':c,'expiry_date':a})[1]=='fixed_conflict'
    assert joint({'dob':{a:1,b:2}},{},max_dates=1)[1]=='candidate_cap'
    assert geometry((0,0,20,10),(25,0,40,10))==0.5
    assert math.isinf(geometry((0,0,20,10),(500,500,510,510)))
    # Equivalence to enumerating a bounded assignment: test all 3^6 cost tables.
    # Independent direct oracle enumerates two roles, null, costs and chronology.
    cases=0
    for cs in product((None,1,4),repeat=6):
        d={r:{v:cs[k*3+i] for i,v in enumerate((a,b,c)) if cs[k*3+i] is not None} for k,r in enumerate(DATES)}
        opts=[]
        for x,y in product((None,*d['dob']),(None,*d['expiry_date'])):
            if x is not None and y is not None and x>=y:continue
            opts.append(((6 if x is None else d['dob'][x])+(6 if y is None else d['expiry_date'][y]),x,y))
        m=min(t[0] for t in opts);best=[t for t in opts if t[0]==m]
        oracle={}
        for idx,r in enumerate(DATES,1):
            vs={t[idx] for t in best}
            if len(vs)==1 and None not in vs:oracle[r]=next(iter(vs))
        assert joint(d,{})[0]==oracle
        cases+=1
    # Two identical date literals can represent DOB/issue or DOB/expiry;
    # chronology alone cannot establish expiry presence.
    worlds=[{'dob':a,'issue_date':b,'expiry_date':None},{'dob':a,'issue_date':None,'expiry_date':b}]
    assert all(chronological(w) for w in worlds) and worlds[0]['expiry_date']!=worlds[1]['expiry_date']
    return {'scope':'synthetic only','self_test':'PASS','assertion_groups':11,'exhaustive_cost_tables':cases,'chronological_indistinguishable_worlds':2}

def run(repo):
    # Read-only guard: allow additive extension commits, but frozen G13 source and
    # imports outside extension must match pin. Untracked local caches remain local.
    subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',REV,'HEAD'],check=True)
    guard=['research/evidence_contract/g13',':(exclude)research/evidence_contract/g13/extension/**','research/recovery_runtime.py','research/layout_kie.py','research/e2e_pipeline.py']
    subprocess.run(['git','-C',str(repo),'diff','--quiet',REV,'--',*guard],check=True)
    os.chdir(repo);sys.path.insert(0,str(repo))
    from research.evidence_contract.g13 import qualification as q, field_adapter as ad
    from research.evidence_contract.g13.pilot import schema
    from research.evidence_contract.g13.score import judge
    from research.evidence_contract.g13.run_dev_pilot import dev_refs
    groups=defaultdict(Counter);diags=defaultdict(Counter);seen=set(); ambiguous_ids=defaultdict(set);potential_ids=set()
    req={r:{'kind':'identifier' if r=='id_number' else 'date'} for r in ROLES}
    for panel in PANELS:
        _,saved,n,mh=q.PANELS[panel];records=q.records(panel)
        if n!={'pilot20':40,'dev30':60}[panel] or len(records)!=n:raise ValueError('roster count')
        root=q.ROOT/'pp-v6-medium'/panel
        if json.loads((root/'run.json').read_bytes())['manifest_sha256']!=mh:raise ValueError('manifest mismatch')
        for i,rec in enumerate(records):
            k=(rec['physical_document_id'],rec['capture_modality'])
            if k in seen:raise ValueError('duplicate capture')
            seen.add(k);typ=rec['document_type'];allowed=date_roles(typ)
            new=json.loads((root/f'{i:03d}.json').read_bytes());old=json.loads((saved/f'{i:03d}_predicted.json').read_bytes())
            if any(x['image_sha256']!=rec['sha256'] for x in (new,old)):raise ValueError('image mismatch')
            toks=new['tokens'];v,s=q.extract_fields(toks,mode='combined_domain')
            original={r:q.mapped_field(r,v.get(r),s.get(r,'missing')) for r in ROLES}
            fills,diag,pool=proposals(toks,original,allowed,ad)
            # Finish all decisions BEFORE accessing scoring references.
            quality=old.get('base_gates',old.get('gates'))['quality']
            outputs={}; admissions={}
            for name,p in fills.items():
                z={**original,**{r:{'status':'value','value':v} for r,v in p.items()}}
                outputs[name]=z; admissions[name]=q.operational_gates(z,quality)['combined'] and (typ not in FULL_TYPES or schema(z,req))
            original_gate=q.operational_gates(original,quality)['combined']
            specs,_=dev_refs(rec);base_ok=all(judge(original[r],sp)[0]=='correct' for r,sp in specs.items())
            keys=('all','type/'+typ,'panel/'+panel,'modality/'+rec['capture_modality'])
            # Only evaluation uses the true value; all policies are already fixed.
            ambig={r for r,sp in specs.items() if r in DATES and original[r]['status'] in NONVALUE and len(pool)>1 and any(judge({'status':'value','value':v},sp)[0]=='correct' for v in pool)}
            errors={r for r,sp in specs.items() if judge(original[r],sp)[0]!='correct'}
            potential=original_gate and not admissions['frozen'] and bool(errors) and errors<=ambig
            if potential:potential_ids.add(k[0])
            for key in keys:
                d=diags[key];d['captures']+=1;d['old_gate_accepted']+=original_gate;d['old_gate_harmful']+=original_gate and not base_ok
                d['ambiguous_supported_dates']+=len(ambig);d['all_errors_ambiguous_supported_overlay_reject']+=potential
                if ambig:ambiguous_ids[key].add(k[0])
                if diag['omitted_dates']:
                    d['date_omission_captures']+=1;d['pool_size/'+str(diag['date_pool_size'])]+=1
                    for a in ('dob_anchor','expiry_anchor','issue_anchor','both_date_outputs_nonvalue'):d[a]+=diag[a]
                    d['joint_status/'+diag['joint_status']]+=1
            for name,z in outputs.items():
                ok=all(judge(z[r],sp)[0]=='correct' for r,sp in specs.items());admit=admissions[name]
                for key in keys:
                    c=groups[name+'/'+key];c['captures']+=1;c['eligible_fields']+=len(specs);c['correct_capture']+=ok;c['accepted']+=admit;c['harmful']+=admit and not ok;c['correct_admissions']+=admit and ok
                    c['recovered_capture']+=ok and not base_ok;c['regressed_capture']+=base_ok and not ok
                    c['new_correct_admission']+=admit and ok and not (admissions['frozen'] and base_ok)
                    c['new_harmful']+=admit and not ok and not (admissions['frozen'] and not base_ok)
                    c['ambiguous_supported_dates']+=len(ambig)
                    c['ambiguous_correct_fills']+=sum(r in fills[name] and judge(z[r],specs[r])[0]=='correct' for r in ambig)
                    c['ambiguous_wrong_fills']+=sum(r in fills[name] and judge(z[r],specs[r])[0]!='correct' for r in ambig)
                    c['ambiguous_unfilled']+=sum(r not in fills[name] for r in ambig)
                    c['potential_capture_recovered']+=potential and ok and admit
                    for r,sp in specs.items():
                        before=judge(original[r],sp)[0];after=judge(z[r],sp)[0];c['correct_fields']+=after=='correct'
                        if r in fills[name]:
                            assert before in NONVALUE
                            c['fills']+=1;c['correct_fills']+=after=='correct';c['incorrect_fills']+=after!='correct'
                    c['unscored_fills']+=sum(r not in specs for r in fills[name])
    if len(seen)!=100 or len({x[0] for x in seen})!=50:raise ValueError('cohort mismatch')
    b=groups['frozen/all'];d=diags['all']
    if (b['eligible_fields'],b['correct_fields'],b['correct_capture'],b['accepted'],b['harmful'],b['correct_admissions'],d['old_gate_accepted'],d['old_gate_harmful'])!=(268,215,72,73,1,72,85,13):raise ValueError('frozen baseline reconciliation failed')
    if d['ambiguous_supported_dates']!=22 or d['all_errors_ambiguous_supported_overlay_reject']!=10:raise ValueError('ambiguous candidate counts differ from previous receipt; investigate, do not tune')
    for key,v in diags.items():v['physical_ids_with_ambiguous_supported_dates']=len(ambiguous_ids[key])
    return {'potential_capture_physical_ids':len(potential_ids),'scope':'pilot20/dev30 only; target predictions; archived quality','source_pin':REV,'physical_ids':50,'captures':100,'reader_calls':0,'fresh_holdout_access':False,'groups':{k:dict(v) for k,v in sorted(groups.items())},'diagnostics':{k:dict(v) for k,v in sorted(diags.items())},'warning':'Conditional type contract, conventional baselines; no novelty or deployment claim. Absence of counterexample is not a safety guarantee.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--self-test',action='store_true');g.add_argument('--repo',type=Path);a=p.parse_args()
    print(json.dumps(self_test() if a.self_test else run(a.repo.resolve()),indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
