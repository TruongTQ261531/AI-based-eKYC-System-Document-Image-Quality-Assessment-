// WP-A aggregate-only audit; executed core on pinned GitHub summaries in ChatGPT.
// Node.js >=18, no dependencies. Run: node research/evidence_contract/g13/extension/wp_a_robustness_audit.cjs
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="3279241002c3181485e534753dffef5b4320f913";
const paths=["research/evidence_contract/g13/gate_transfer_aggregate.json","research/evidence_contract/g13/extension/role_assignment/role_assignment_dev_receipt.json","research/evidence_contract/g13/extension/dev_omission_probe_local_receipt.json"];
const expected=["2b469d09b85f0b61d7e0172c1c51c47dad79f60b","bec90f1cf041e83aabdf662a51bb5c54b6c6670a","1c8946916bec67a4340d8aedd5dba39b64e8688e"];
function audit(g,r,o){
 const ck=(x,m)=>{if(!x)throw Error(m)};
 const f=r.groups["frozen/all"],e=r.groups["extrema/all"],s=g.rq1.field_state_after;
 ck(r.physical_ids===50&&r.captures===100&&r.reader_calls===0&&r.fresh_holdout_access===false,"scope");
 ck(s.wrong_value===1&&s.correct===215&&s.missing+s.abstained===52,"field counts");
 ck(f.correct_capture===72&&f.correct_admissions===72&&f.harmful===1&&f.accepted===73,"frozen");
 ck(e.correct_capture===82&&e.correct_admissions===82&&e.harmful===1&&e.accepted===83&&e.new_harmful===0&&e.regressed_capture===0&&e.incorrect_fills===0&&e.recovered_capture===10,"extrema");
 ck(g.rq2.combined.accepted_error_composition["after/wrong_value_capture"]===1&&o.conditional_contract_overlay.target.overlay_harmful===1,"unique error");
 ck(r.groups["frozen/type/fin_id"].harmful===1&&r.groups["extrema/type/fin_id"].harmful===1,"Finnish survivor");
 const rows=[];
 for(const [seed,v] of Object.entries(g.confidence.cross_fitted)){
   const p=v.policies["quantile80/target_requalification"],c=p.accepted_error_composition;
   const both=p.joint.accept_error_to_accept_error,band=p.joint.accept_error_to_reject_error,neither=p.joint.reject_error_to_reject_error,cb=p.joint.accept_correct_to_accept_correct,cm=p.joint.accept_correct_to_reject_correct;
   ck(both+band+neither===28&&c["before/wrong_value_capture"]===1&&(c["after/wrong_value_capture"]??0)===0,"error band");
   ck(Object.keys(p.joint).every(k=>["accept_error_to_accept_error","accept_error_to_reject_error","reject_error_to_reject_error","accept_correct_to_accept_correct","accept_correct_to_reject_correct","reject_correct_to_reject_correct"].includes(k)),"nested");
   const alloc=[];
   for(let x=0;x<=both;x++)for(let y=0;y<=band-1;y++){const z=10-x-y;if(z>=0&&z<=neither)alloc.push({x,y,z,source:cb+cm+x+y+1,target:cb+x,correct_lost:cm+y})}
   ck(alloc.length>0,"feasible repair allocations");
   const range=k=>[Math.min(...alloc.map(a=>a[k])),Math.max(...alloc.map(a=>a[k]))];
   rows.push({seed,original_error_difference:band,original_correct_difference:cm,nonvalue_bands:[both,band-1,neither],frozen_contract:{source_accepted:cb+cm+1,target_accepted:cb,source_harmful:1,target_harmful:0},extrema:{source_accepted:range("source"),target_accepted:range("target"),correct_lost:range("correct_lost"),source_harmful:1,target_harmful:0,feasible_repair_allocations:alloc.length},residual_pp:1,matched_80_raw_errors:v.policies["matched_budget/80"].after.harmful_prevalence.n});
 }
 ck(rows.length===2,"two historical splits");
 return {scope:"published exposed development aggregates only",source_pin:"3279241002c3181485e534753dffef5b4320f913",physical_ids:50,captures:100,rows,matched_budgets:[50,70,80,90].map(n=>({n,baseline_feasible:n<=73,extrema_feasible:n<=83,extrema_error_range:n<=83?[Math.max(0,n-82),Math.min(1,n)]:null,forced_without_gate_min:Math.max(0,n-82)})),decision:"NO_GO_NEW_ALGORITHM_ON_CURRENT_SIGNAL",fresh_holdout_access:false,reader_calls:0};
}
const data=paths.map((p,i)=>{const raw=execFileSync('git',['show',ref+':'+p],{maxBuffer:32*1024*1024}); const sha=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');if(sha!==expected[i])throw Error('blob mismatch '+p);return JSON.parse(raw.toString('utf8').replace(/^\uFEFF/,''));});
console.log(JSON.stringify(audit(...data),null,2));
