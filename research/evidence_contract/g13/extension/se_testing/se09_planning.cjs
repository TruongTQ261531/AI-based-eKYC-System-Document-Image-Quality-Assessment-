// SE.09 planning calculation; no access to images, models or private roster.
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="8c51860fcd46e2b56c8d67dec44305cf2ab55847";
function read(path,pin){const b=execFileSync('git',['show',ref+':'+path],{maxBuffer:64*1024*1024});if(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==pin)throw Error('source mismatch');return JSON.parse(b.toString('utf8'));}
function plan(lock,aggregate){
 const types=Object.entries(lock.enrollment.eligible_by_type).map(([type,n])=>({type,old_frame:n,used_locked:lock.enrollment.ids_by_type[type],remaining_ceiling:n-lock.enrollment.ids_by_type[type],included:type!=="rus_internalpassport",planned:type==="rus_internalpassport"?0:36}));const included=types.filter(x=>x.included),n=included.reduce((s,x)=>s+x.planned,0),remaining=types.reduce((s,x)=>s+x.remaining_ceiling,0),cap=included.reduce((s,x)=>s+x.remaining_ceiling,0);
 if(n!==324||remaining!==418||included.some(x=>x.remaining_ceiling<x.planned))throw Error("plan mismatch");
 const sensitivity=[.0025,.005,.01,.02,4/360].map(p=>({assumed_id_event_rate:p,expected:n*p,probability_at_least_one:1-(1-p)**n,probability_at_least_two:1-(1-p)**n-n*p*(1-p)**(n-1)}));
 const d=aggregate.rq1.document,old=d.correct_to_correct+d.correct_to_error,after=d.correct_to_correct+d.error_to_correct;if(old!==202||after!==222)throw Error("ID counts");
 return {scope:"arithmetic planning only, no fresh roster or inference; historical frame minus locked selection is an optimistic ceiling, not availability",types,remaining_ceiling:remaining,included_ceiling:cap,planned_ids:n,planned_captures:n*2,planned_dev_ids:45,planned_dev_captures:90,planned_reader_calls:2*(2*n+90),planned_shared_detection_calls:2*n+90,probability_sensitivity:sensitivity,zero_event_upper_one_sided_95_iid:1-.05**(1/n),rate_for_95pct_detection:1-.05**(1/n),old_id_correct:old,new_id_correct:after,both_correct_both_readers:d.correct_to_correct,asset_zip_bytes:199830468+14284936+77251756};
}
console.log(JSON.stringify(plan(read("research/evidence_contract/g13/confirmatory_lock.json","430329252e394d357d15468a61f53857cc909eed"),read("research/evidence_contract/g13/confirmatory_aggregate.json","ae48ff25b78b60a4bd34d5129e28a102faa7c6f8")),null,2));
