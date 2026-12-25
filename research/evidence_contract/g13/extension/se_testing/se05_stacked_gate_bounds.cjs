// SE.05 post-confirmation aggregate bounds. No raw data or inference.
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="bb589702517f3d85483c9385de0220383e1de0d8",path="research/evidence_contract/g13/confirmatory_aggregate.json",pin="ae48ff25b78b60a4bd34d5129e28a102faa7c6f8";
const raw=execFileSync('git',['show',ref+':'+path],{maxBuffer:64*1024*1024});
if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!==pin)throw Error('pin mismatch');
function audit(j){
 const ck=(x,m)=>{if(!x)throw Error(m)};
 const q=j.rq2_primary,g=j.rq3.fixed_gates.combined,c=j.rq3.confidence.target_only_transfer_vs_requalification;
 const overlap=(a,b,n)=>{ck(a>=0&&b>=0&&a<=n&&b<=n,"margin");return [Math.max(0,a+b-n),Math.min(a,b)]};
 const add=(arr)=>arr.reduce((s,v)=>[s[0]+v[0],s[1]+v[1]],[0,0]);
 const row=(k,x)=>{const y=g.strata[k],z=c.strata[k],m=x.only_source_transfer,err=x.erroneous_captures,n=x.captures,comp=z.accepted_error_composition,w=(comp["before/wrong_value_capture"]||0)-(comp["after/wrong_value_capture"]||0),h=y.movements.stable_accept_correct_to_error,hy=y.after.harmful_prevalence.n,cy=y.after.coverage.n-hy,wy=y.accepted_error_composition["after/wrong_value_capture"]||0;ck(m.erroneous>=w&&w>=0&&m.correct+m.erroneous===m.captures&&x.only_target_requalified.captures===0,"composition");
 return {stratum:k,n,err,marginal_error:m.erroneous,marginal_correct:m.correct,marginal_wrong_value:w,common_error:hy,common_correct:cy,stacked_error:overlap(m.erroneous,hy,err),stacked_correct:overlap(m.correct,cy,n-err),hidden:h,hidden_wrong_value:overlap(h,wy,hy),wrong_value_stacked_upper:Math.min(w,wy)}};
 const types=Object.entries(q.sensitivity).filter(([k])=>k.startsWith("type/")).map(([k,x])=>row(k,x));
 const mods=Object.entries(q.sensitivity).filter(([k])=>k.startsWith("modality/")).map(([k,x])=>row(k,x));
 const intersect=(a,b)=>[Math.max(a[0],b[0]),Math.min(a[1],b[1])];
 const sum=(arr,key)=>arr.reduce((s,v)=>s+v[key],0);
 for(const rows of [types,mods])ck(sum(rows,"n")===720&&sum(rows,"err")===220&&sum(rows,"marginal_error")===30&&sum(rows,"marginal_correct")===34&&sum(rows,"marginal_wrong_value")===3&&sum(rows,"common_error")===100&&sum(rows,"common_correct")===497&&sum(rows,"hidden")===7,"reconcile");
 const by=(rows)=>({stacked_error:add(rows.map(x=>x.stacked_error)),stacked_correct:add(rows.map(x=>x.stacked_correct)),hidden_wrong_value:add(rows.map(x=>x.hidden_wrong_value)),stacked_presence_error_upper:sum(rows,"wrong_value_stacked_upper")});
 const t=by(types),m=by(mods);
 const bound={stacked_error:intersect(t.stacked_error,m.stacked_error),stacked_correct:intersect(t.stacked_correct,m.stacked_correct),hidden_wrong_value:intersect(t.hidden_wrong_value,m.hidden_wrong_value),stacked_presence_error_upper:Math.min(t.stacked_presence_error_upper,m.stacked_presence_error_upper)};
 ck(Object.values(bound).every(x=>!Array.isArray(x)||x[0]<=x[1]),"interval");
 ck(JSON.stringify(bound.stacked_error)==="[11,22]"&&JSON.stringify(bound.stacked_correct)==="[33,34]"&&bound.stacked_presence_error_upper===3,"expected");
 return {scope:"post-confirmation aggregate sensitivity; no raw join or new inference",types,modalities:mods,type_bounds:t,modality_bounds:m,intersection_bounds:bound,stacked_error_pp:bound.stacked_error.map(x=>100*x/720),stacked_correct_pp:bound.stacked_correct.map(x=>100*x/720),illustrative_break_even_outer_bounds:[33/22,34/11]};
}
console.log(JSON.stringify(audit(JSON.parse(raw.toString('utf8'))),null,2));
