"use strict";
// Aggregate-only verifier; no network, packages, private data or model inference.
const fs=require("node:fs"),path=require("node:path");
function verify(p){
 const ck=(x,m)=>{if(!x)throw Error(m)},eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),sum=x=>x.reduce((a,b)=>a+b,0);
 ck(p.schema===2&&p.captures===720&&p.physical_ids===360&&eq(p.states,["accept_correct","accept_error","reject_correct","reject_error"]),"design");
 const names=["none","common","presence","common_presence","common_presence_seven"],cs=["gate_only","same_target_cutoff_transfer_vs_requalified","reader_swap_fixed_source_cutoff","reader_swap_reader_specific_cutoff"];
 ck(eq(p.masks.map(m=>m.name),names),"mask names");
 function metrics(v){
  ck(Array.isArray(v)&&v.length===16&&v.every(n=>Number.isSafeInteger(n)&&n>=0)&&sum(v)===720,"matrix");
  const rows=[0,1,2,3].map(i=>sum(v.slice(i*4,i*4+4))),cols=[0,1,2,3].map(i=>sum([v[i],v[i+4],v[i+8],v[i+12]]));
  const before=[rows[0]+rows[1],rows[1]],after=[cols[0]+cols[1],cols[1]];
  return {before,after,correct_before:rows[0]+rows[2],correct_after:cols[0]+cols[2],new_errors:cols[1]-v[5],resolved_errors:rows[1]-v[5],persistent_errors:v[5],hidden:v[1],flips:sum(v.filter((_,i)=>(Math.floor(i/4)<2)!==(i%4<2)))};
 }
 let feasible=0,infeasible=0;
 const policies=p.masks.map(m=>{
  ck(eq(m.fixed.map(x=>x.name),cs),"fixed names");
  const f=m.fixed.map(x=>{const z=metrics(x.joint);ck(z.correct_after===500&&z.correct_before===(x.name===cs[1]?500:460),"correctness margins");return {name:x.name,...z};});
  const gate=f[0],same=f[1],fixed=f[2],specific=f[3];
  ck(eq(fixed.after,same.before)&&eq(specific.after,same.after)&&eq(fixed.before,specific.before),"cross-policy margins");
  ck(m.fixed[1].joint.every((n,i)=>n===0||Math.floor(i/4)%2===i%4%2)&&m.fixed[1].joint.slice(8,10).every(n=>n===0)&&m.fixed[1].joint.slice(12,14).every(n=>n===0),"same-target nesting");
  ck(sum(Object.values(m.hidden_type))===gate.hidden&&sum(Object.values(m.hidden_modality))===gate.hidden&&Number.isInteger(m.hidden_ids)&&m.hidden_ids>=Math.ceil(gate.hidden/2)&&m.hidden_ids<=gate.hidden,"hidden partitions");
  ck(eq(m.matched.map(x=>x.budget),[50,70,80,90]),"budget labels");
  const matched=m.matched.map(x=>{
    ck(eq(x.capacity,[gate.before[0],gate.after[0]])&&x.required===720*x.budget/100,"capacity");
    const ok=Math.min(...x.capacity)>=x.required;
    ck(ok===(x.joint!==null),"feasibility");
    if(!ok){infeasible++;return {budget:x.budget,feasible:false};}
    feasible++;const z=metrics(x.joint);ck(z.before[0]===x.required&&z.after[0]===x.required&&z.correct_before===460&&z.correct_after===500,"budget margins");
    return {budget:x.budget,feasible:true,errors:[z.before[1],z.after[1]],risk_delta_pp:100*(z.after[1]-z.before[1])/x.required};
  });
  const extra_errors=same.before[1]-same.after[1],extra_correct=same.before[0]-same.before[1]-same.after[0]+same.after[1];
  return {name:m.name,extra_errors,extra_correct,excess_pp:100*extra_errors/720,hidden:gate.hidden,hidden_ids:m.hidden_ids,hidden_type:m.hidden_type,hidden_modality:m.hidden_modality,fixed:f,matched};
 });
 ck(eq(policies.map(x=>x.extra_errors),[30,16,1,1,3])&&policies.every(x=>x.extra_correct===34),"threshold contrast");
 ck(eq(policies.map(x=>x.hidden),[8,7,6,6,6])&&policies[3].hidden_ids===4&&policies[3].hidden_type.esp_id===5&&policies[3].hidden_type.fin_id===1,"hidden results");
 ck(feasible===9&&infeasible===11&&eq(policies[3].matched[0].errors,[9,10]),"budget results");
 const o=p.overlap;ck(o.strong_hidden_target_requalified===6&&o.strong_hidden_marginal_overlap===0&&eq(o.strong_hidden_field_roles,{id_number:6})&&eq(o.strong_marginal_field_roles,{id_number:1}),"archived overlap counts");
 return {scope:"posthoc aggregate arithmetic only; no record-level overlap, bootstrap, ranking or inference replay",policies,feasible,infeasible,archived_overlap:o};
}
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),"utf8"));
const result=verify(read("se08r_input.json"));
if(JSON.stringify(result)!==JSON.stringify(read("se08r_expected.json")))throw Error("expected result mismatch");
console.log(JSON.stringify(result,null,2));
