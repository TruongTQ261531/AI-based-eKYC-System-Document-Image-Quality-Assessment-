// SE.04: development aggregate audit and abstract finite-state check only.
// Run from repository root: node research/evidence_contract/g13/extension/se_testing/se04_feasibility_audit.cjs
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="f5a2851094d57010c5d59d88cdd1eca23e259c20", base="research/evidence_contract/g13/", pins={
  "gate_transfer_aggregate.json": "2b469d09b85f0b61d7e0172c1c51c47dad79f60b",
  "extension/role_assignment/role_assignment_dev_receipt.json": "bec90f1cf041e83aabdf662a51bb5c54b6c6670a",
  "extension/cross_architecture/cross_architecture_dev_receipt.json": "ed33c03f6e727d85cd9058869c1f42b930fb8cd8"
};
const input=Object.entries(pins).map(([path,pin])=>{const raw=execFileSync('git',['show',ref+':'+base+path],{maxBuffer:64*1024*1024});const sha=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');if(sha!==pin)throw Error('source blob mismatch: '+path);return JSON.parse(raw.toString('utf8'));});
function audit(g,role,cross){
 const ck=(x,m)=>{if(!x)throw Error(m)};
 const f=g.rq1.field_state_joint,c=g.rq1.capture,d=g.rq1.document,q=g.rq2.combined,m=q.movements;
 ck(f.correct_to_missing===2&&g.rq1.field.correct_to_error===2&&f.wrong_value_to_wrong_value===1&&g.rq1.paired_field_relations.both_wrong_different_values===1&&g.rq1.field_state_before.wrong_value===1&&g.rq1.field_state_after.wrong_value===1,"field states");
 ck(c.correct_to_error===0&&d.correct_to_error===0&&c.error_to_correct===6,"capture and ID");
 ck(m.newly_harmful===2&&m.stable_accept_correct_to_error===0&&m.newly_accepted===6&&m.newly_rejected===0&&q.after.coverage.n===85,"weak gate");
 const F=role.groups["frozen/all"],E=role.groups["extrema/all"],S=role.groups["singleton/all"];
 ck(F.harmful===1&&F.accepted===73&&E.harmful===1&&E.accepted===83&&E.new_harmful===0&&E.regressed_capture===0&&S.new_harmful===1,"strong controls");
 const geom=g.secondary_controlled_interventions.predicted_to_author_quad_diagnostic,parser=g.secondary_controlled_interventions.strict_to_domain_kie;
 ck(geom.component.field_state_joint.correct_to_wrong_value===1&&geom.historical_strict_combined_gate.movements.stable_accept_correct_to_error===1&&parser.component.field.correct_to_error===0,"other interventions");
 const crossRows=Object.entries(cross).map(([panel,v])=>({panel,captures:v.seven_types.captures,accepted:v.seven_types.gates.B5.accepted,harmful:v.seven_types.gates.B5.harmful,harmful_ids:v.seven_types.gates.B5.harmful_ids}));ck(crossRows.every(x=>x.harmful===0),"cross architecture");
 const states=["X","Y","M","A","F"],truths=["X","Y"];
 const vec=states.flatMap(x=>states.map(y=>[x,y]));
 const norm=x=>x==="X"||x==="Y"?x:"INVALID";
 const same=(a,b)=>a.every((x,i)=>norm(x)===norm(b[i]));
 const correct=(a,t)=>a.every((x,i)=>norm(x)===t[i]);
 let cases=0,hidden=0,newH=0,decisionMiss=0,semanticMiss=0,unionMiss=0,unionSelected=0,unionFalse=0,strongHidden=0;
 for(const old of vec)for(const next of vec)for(const t0 of truths)for(const t1 of truths)for(const ao of [false,true])for(const an of [false,true]){
  cases++;const t=[t0,t1],co=correct(old,t),cn=correct(next,t),h=ao&&an&&co&&!cn,n=an&&!cn&&!(ao&&!co),diff=!same(old,next),flip=ao!==an,select=an&&(diff||flip);
  if(h){hidden++;if(!flip)decisionMiss++;if(!diff)semanticMiss++;if(old.every(x=>norm(x)!=="INVALID")&&next.every(x=>norm(x)!=="INVALID"))strongHidden++;}
  if(n){newH++;if(!select)unionMiss++;}
  if(select){unionSelected++;if(!n)unionFalse++;}
 }
 ck(cases===10000&&hidden>0&&semanticMiss===0&&unionMiss===0&&decisionMiss===hidden&&strongHidden>0,"finite model invariant");
 const N=85,K=2,B=6;let none=1;for(let i=0;i<B;i++)none*=(N-K-i)/(N-i);
 return {scope:"exposed development aggregates only; finite abstract model is not OCR or production replay",reader_pair:{captures:100,physical_ids:50,new_wrong_value_fields:0,correct_to_missing_fields:2,capture_correct_to_error:0,id_correct_to_error:0,persistent_wrong_value_fields:1,weak_gate_newly_harmful:2,weak_gate_hidden:0,weak_gate_decision_flips:6,strong_gate_target_errors:1,strong_gate_hidden_upper_bound:0,strong_gate_newly_harmful_bounds:[0,1],strong_gate_semantic_new_wrong_value_upper_bound:0},matched_budget:{universe:"85 target-accepted weak-gate captures",oracle_calls:6,decision_flip_hits:2,random_expected_hits:B*K/N,random_probability_at_least_one:1-none,random_probability_both:B*(B-1)/(N*(N-1)),semantic_diff_hits:null,reason:"no row-level candidate-to-outcome cross-tab; no rank evaluation; zero hidden regressions"},other:{geometry_author_quad:{field_correct_to_wrong_value:1,hidden_weak_gate:1,strong_gate_status:"unknown; privileged geometry"},strict_to_domain:{field_regressions:0},singleton:{newly_harmful:S.new_harmful,regressed_capture:S.regressed_capture},extrema:{newly_harmful:E.new_harmful,regressed_capture:E.regressed_capture},cross_architecture:crossRows},abstract:{cases,hidden,newly_harmful:newH,decision_only_hidden_misses:decisionMiss,semantic_diff_hidden_misses:semanticMiss,union_new_harm_misses:unionMiss,union_selected:unionSelected,union_selected_not_new_harm:unionFalse,strong_complete_hidden:strongHidden}};
}
console.log(JSON.stringify(audit(...input),null,2));
