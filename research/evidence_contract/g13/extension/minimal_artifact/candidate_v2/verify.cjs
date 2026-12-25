"use strict";
// Standalone offline aggregate verification. No network, OCR or Git.
const fs=require("node:fs"),path=require("node:path");
function verify(p){
 const ck=(ok,m)=>{if(!ok)throw Error(m)},sum=(a)=>a.reduce((s,x)=>s+x,0),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),near=(a,b)=>Math.abs(a-b)<1e-10;
 const {design:D,rq1:R,rq2:Q}=p;
 ck(p.schema===1&&D.physical_ids===360&&D.captures===720&&D.fields===1944&&D.ids_per_type===36&&D.margin===.02,"design");
 const binary=(x,n)=>{ck(sum(Object.values(x))===n,"binary denominator");return {n,before:x.correct_to_correct+x.correct_to_error,after:x.correct_to_correct+x.error_to_correct,regression:x.correct_to_error,recovery:x.error_to_correct}};
 const rq1={field:binary(R.field,D.fields),capture:binary(R.capture,D.captures),document:binary(R.document,D.physical_ids)};
 ck(eq([rq1.field.before,rq1.field.after,rq1.field.regression,rq1.field.recovery],[1517,1582,13,78]),"RQ1");
 ck(sum(Object.values(R.field_states))===D.fields&&R.field_states.correct_to_missing+R.field_states.correct_to_wrong_value+R.field_states.correct_to_abstained===13,"taxonomy");
 const [sa,se,sc]=Q.source,[ta,te,tc]=Q.target,[ma,me,mc]=Q.only_transfer;
 ck(sa===se+sc&&ta===te+tc&&ma===me+mc&&Q.only_requalified===0&&sa-ta===ma&&se-te===me&&sc-tc===mc,"RQ2 nested");
 const T=p.types;ck(T.length===10&&new Set(T.map(x=>x.type)).size===10&&T.every(x=>x.n===72&&x.marginal_errors>=0&&x.marginal_errors<=36&&x.marginal_wrong>=0&&x.marginal_wrong<=x.marginal_errors),"types");
 ck(sum(T.map(x=>x.marginal_errors))===me&&sum(T.map(x=>x.marginal_correct))===mc&&Q.cluster_distribution["0.5"]===me&&Q.cluster_distribution["0.0"]===D.physical_ids-me&&Object.keys(Q.cluster_distribution).length===2,"one event per ID");
 // Cluster histogram: because all nonzero ID means are 0.5, per-type event counts suffice.
 const n=D.ids_per_type,N=D.physical_ids;
 const variance=sum(T.map(x=>{const k=x.marginal_errors,mean=.5*k/n,s2=(k*(.5-mean)**2+(n-k)*mean**2)/(n-1);return (n/N)**2*s2/n}));
 const sem=Math.sqrt(variance),estimate=me/D.captures,df=N-T.length;
 // Independent reference t(.975,350) evaluated with SciPy; fixed quantile, no SciPy required.
 ck(df===350&&df===Q.df,"df");const half=1.966765002863652*sem,ci=[estimate-half,estimate+half];
 ck(near(sem,Q.archived_se)&&ci.every((x,i)=>near(x,Q.archived_t95[i]))&&ci[0]>D.margin,"primary CI");
 const states=["accept_correct","accept_error","reject_correct","reject_error"],J=p.common_joint;let before=0,after=0,oldH=0,newH=0,added=0,resolved=0,hidden=0,flips=0,total=0;
 for(const s of states)for(const z of states){const v=J[s+"_to_"+z]||0;ck(Number.isInteger(v)&&v>=0,"joint");total+=v;before+=v*Number(s.startsWith("accept"));after+=v*Number(z.startsWith("accept"));oldH+=v*Number(s==="accept_error");newH+=v*Number(z==="accept_error");added+=v*Number(s!=="accept_error"&&z==="accept_error");resolved+=v*Number(s==="accept_error"&&z!=="accept_error");hidden+=v*Number(s==="accept_correct"&&z==="accept_error");flips+=v*Number(s.startsWith("accept")!==z.startsWith("accept"))}
 ck(total===D.captures&&eq([before,after,oldH,newH,added,resolved,hidden,flips],[558,597,102,100,13,15,7,45]),"RQ3 common");
 const matched=p.matched.map(x=>{ck(x.accepted===x.before_accepted&&x.accepted===D.captures*x.budget/100,"budget");return {budget:x.budget,accepted:x.accepted,before:x.before_errors,after:x.after_errors,delta_pp:100*(x.after_errors-x.before_errors)/x.accepted}});
 ck(eq(matched.map(x=>[x.before,x.after]),[[83,59],[141,92],[171,114],[209,148]]),"matched margins");
 const overlap=(a,b,n)=>{ck(a>=0&&a<=n&&b>=0&&b<=n,"overlap");return [Math.max(0,a+b-n),Math.min(a,b)]};
 const bound=(kind)=>{const z=T.map(x=>kind==="error"?overlap(x.marginal_errors,x.common_errors,x.errors):overlap(x.marginal_correct,x.common_correct,x.n-x.errors));return [sum(z.map(v=>v[0])),sum(z.map(v=>v[1]))]};
 ck(sum(T.map(x=>x.errors))===220&&sum(T.map(x=>x.common_errors))===100&&sum(T.map(x=>x.common_correct))===497,"type margins");
 const err=bound("error"),corr=bound("correct"),wrong=Q.wrong[0]-Q.wrong[1],nonvalue=Q.nonvalue[0]-Q.nonvalue[1];
 ck(eq(err,[11,22])&&eq(corr,[33,34])&&wrong===sum(T.map(x=>x.marginal_wrong))&&wrong===3&&nonvalue===27&&wrong+nonvalue===me,"bounds");
 ck(eq(p.dev.map(v=>[v.accepted,v.harmful,v.correct_admissions,v.new_harmful]),[[73,1,72,0],[83,1,82,0],[74,2,72,1]]),"development");
 return {rq1,rq2:{estimate,sem,df,ci,margin:D.margin,extra_errors:me,extra_correct:mc,source_risk:se/sa,target_risk:te/ta},rq3:{before,after,oldH,newH,added,resolved,hidden,flips,matched},posthoc:{stack_error_bounds:err,stack_correct_bounds:corr,presence_error_upper:wrong,nonvalue_only:nonvalue},dev:p.dev,scope:"aggregate recomputation; archived bootstrap intervals not rerun; no inference"};
}

const input=JSON.parse(fs.readFileSync(path.join(__dirname,"aggregate_input.json"),"utf8"));
const result=verify(input);
const expected=JSON.parse(fs.readFileSync(path.join(__dirname,"expected_results.json"),"utf8"));
if(JSON.stringify(result)!==JSON.stringify(expected))throw Error("expected result mismatch");
console.log(JSON.stringify(result,null,2));
