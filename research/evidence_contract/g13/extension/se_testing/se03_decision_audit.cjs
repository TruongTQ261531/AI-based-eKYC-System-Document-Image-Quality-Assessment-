// SE.03 aggregate-only audit. No raw outcomes, model calls or holdout.
// Run from repository root with Node.js and Git.
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="b962fed7e79605d66e69e1932d7cbbd6f5340b15", path="research/evidence_contract/g13/confirmatory_aggregate.json", pin="ae48ff25b78b60a4bd34d5129e28a102faa7c6f8";
const raw=execFileSync('git',['show',ref+':'+path],{maxBuffer:64*1024*1024});
const sha=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');
if(sha!==pin)throw Error('source blob mismatch');
function audit(j){
 const check=(x,m)=>{if(!x)throw Error(m)};
 const gates={quality:j.rq3.fixed_gates.quality,schema:j.rq3.fixed_gates.schema,combined:j.rq3.fixed_gates.combined,archived_cutoff:j.rq3.confidence.archived_cutoff,source_quantile_transferred:j.rq3.confidence.source_quantile_transferred,reader_specific_quantile:j.rq3.confidence.reader_specific_quantile,target_only_transfer_vs_requalification:j.rq3.confidence.target_only_transfer_vs_requalification};
 const rows=[];
 for(const [name,g] of Object.entries(gates)){
  const n=g.common_eligible,m=g.movements;let total=0,changed=0,stable=0,added=0,resolved=0,persistent=0,beforeAccepted=0,afterAccepted=0,stableAccepted=0;
  for(const [k,v] of Object.entries(g.joint)){
    const [old,next]=k.split('_to_');check(['accept_correct','accept_error','reject_correct','reject_error'].includes(old)&&['accept_correct','accept_error','reject_correct','reject_error'].includes(next)&&Number.isInteger(v)&&v>=0,k);
    total+=v;const ba=old.startsWith('accept'),ta=next.startsWith('accept');if(ba)beforeAccepted+=v;if(ta)afterAccepted+=v;if(ba&&ta)stableAccepted+=v;if(ba!==ta)changed+=v;
    if(old!=='accept_error'&&next==='accept_error'){if(ba===ta)stable+=v;else added+=v;}
    if(old==='accept_error'&&next!=='accept_error')resolved+=v;if(old==='accept_error'&&next==='accept_error')persistent+=v;
  }
  const newH=stable+added;
  check(total===n&&changed===m.admission_changed&&newH===m.newly_harmful&&resolved===m.resolved_harmful&&persistent===m.persistent_harmful&&stable===m.stable_accept_correct_to_error,name);
  check(beforeAccepted===g.before.coverage.n&&afterAccepted===g.after.coverage.n&&persistent+resolved===g.before.harmful_prevalence.n&&persistent+newH===g.after.harmful_prevalence.n,name+' margins');
  let sample=null;
  if(stable){let s=0,p=1,prev=1;while(p>.05&&s<stableAccepted){prev=p;p*=Math.max(0,(stableAccepted-stable-s)/(stableAccepted-s));s++;}check(p<=.05&&prev>.05,name+' sampling minimum');let all=0;if(s>=stable){all=1;for(let i=0;i<stable;i++)all*=(s-i)/(stableAccepted-i);}sample={sample_n:s,probability_at_least_one:1-p,probability_all:all,expected_found:stable*s/stableAccepted};}
  rows.push({policy:name,n,changed,afterAccepted,stableAccepted,newH,stable,added,resolved,persistent,net:newH-resolved,changed_only_recall:newH?added/newH:null,stable_miss_fraction:newH?stable/newH:null,random_expected_at_same_count:changed*newH/n,stable_uniform_sample:sample});
 }
 check(rows[2].stable===7&&rows[2].added===6&&rows[2].changed===45&&rows[2].stable_uniform_sample.sample_n===193,'combined regression');
 check(rows[6].newH===0&&rows[6].resolved===30,'same-target comparison');
 return {scope:"posthoc aggregate-only census; selector uses admission change, oracle assumed for error confirmation; not measured test cost or new inference",rows};
}
console.log(JSON.stringify(audit(JSON.parse(raw.toString('utf8'))),null,2));
