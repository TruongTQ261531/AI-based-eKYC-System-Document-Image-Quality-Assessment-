// SE.08-R: aggregate-only deterministic hidden regression bounds.
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="cbe577f86e342fa2e76237621fabcee60c985480",path="research/evidence_contract/g13/confirmatory_aggregate.json",pin="ae48ff25b78b60a4bd34d5129e28a102faa7c6f8";
const raw=execFileSync('git',['show',ref+':'+path],{maxBuffer:64*1024*1024});
if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!==pin)throw Error('pin mismatch');
function audit(j){
 const ck=(x,m)=>{if(!x)throw Error(m)},sum=(a,k)=>a.reduce((s,v)=>s+v[k],0),gate=j.rq3.fixed_gates.combined;
 const row=(name,st,g)=>{const t=st.field_state_joint,m=g.movements,h=m.stable_accept_correct_to_error||0,w=t.correct_to_wrong_value||0,n=(t.correct_to_missing||0)+(t.correct_to_abstained||0)+(t.correct_to_malformed||0);ck(w+n===(m.field_regressions||0)&&h<=(m.capture_regression||0)&&h<=w+n,"reconcile "+name);return {stratum:name,hidden:h,wrong_field_regressions:w,nonvalue_field_regressions:n,lower_complete:Math.max(0,h-n),upper_complete:Math.min(h,w)}};
 const whole=row("all",j.rq1,gate),part=(prefix)=>Object.entries(j.rq1.strata).filter(([k])=>k.startsWith(prefix)).map(([k,v])=>row(k,v,gate.strata[k]));
 const types=part("type/"),modalities=part("modality/");
 const bounds=(rows)=>{for(const k of ["hidden","wrong_field_regressions","nonvalue_field_regressions"])ck(sum(rows,k)===whole[k],"partition "+k);return [sum(rows,"lower_complete"),sum(rows,"upper_complete")]};
 ck(types.length===10&&modalities.length===2&&whole.hidden===7&&whole.wrong_field_regressions===6&&whole.nonvalue_field_regressions===7,"totals");
 const tb=bounds(types),mb=bounds(modalities),joint=[Math.max(whole.lower_complete,tb[0],mb[0]),Math.min(whole.upper_complete,tb[1],mb[1])];
 ck(JSON.stringify(joint)==="[3,6]","bound");
 return {scope:"posthoc deterministic bounds for hidden common-gate correct-to-error captures surviving fixed complete valid-value presence; no exact policy replay or population interval",whole,types,modalities,type_bounds:tb,modality_bounds:mb,intersection_bounds:joint,share_of_hidden_bounds:joint.map(x=>x/whole.hidden),per_720_capture_bounds:joint.map(x=>x/720)};
}
console.log(JSON.stringify(audit(JSON.parse(raw.toString('utf8'))),null,2));
