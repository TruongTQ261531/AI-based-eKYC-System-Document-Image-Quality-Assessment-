"use strict";
// G05.6 symbolic protocol v1; Node.js, no dependencies.
function run(){
const records=[];for(const raw of [0,1,2,3,"x"])for(const scale of [1,2])for(const precision of ["exact","bucket"])for(const role of [true,false])for(const binding of [true,false])records.push({raw,scale,precision,role,binding});
const qlist=Array.from({length:17},(_,i)=>i-8),methods=["B0","B1","B2","C"],states=["I","U","T","F"];
const syntax=x=>Number.isInteger(x.raw),eligible=x=>syntax(x)&&x.role&&x.binding;
const point=(a,ep,q)=>ep==="eq"?a===q:a>=q;
function worlds(x){const out=[];if(x.precision==="exact"){out.push(x.raw*x.scale);return out;}for(let i=x.raw*x.scale;i<(x.raw+2)*x.scale;i++)out.push(i);return out;}
function reference(rs,ep,q,correlated=false){
 if(rs.some(x=>!Number.isInteger(x.raw)||x.role!==true||x.binding!==true))return "I";
 let truth=new Set();for(const first of worlds(rs[0])){if(rs.length===1){truth.add(point(first,ep,q));continue;}for(const second of worlds(rs[1])){if(correlated&&second!==first+1)continue;truth.add(point(second-first,ep,q));}}
 if(truth.size===0)throw Error("empty worlds");return truth.size===2?"U":truth.has(true)?"T":"F";
}
function bounds(x){return [x.raw*x.scale,x.precision==="exact"?x.raw*x.scale:(x.raw+2)*x.scale-1];}
function standard(rs,ep,q){
 if(!rs.every(eligible))return "I";let [lo,hi]=bounds(rs[0]);if(rs.length===2){let [l,h]=bounds(rs[1]);[lo,hi]=[l-hi,h-lo];}
 if(ep==="eq")return q<lo||q>hi?"F":lo===hi?"T":"U";
 return lo>=q?"T":hi<q?"F":"U";
}
function candidate(rs,ep,q){
 for(const x of rs)if(!syntax(x))return "I";
 for(const x of rs)if(!x.role||!x.binding)return "I";
 const normalized=rs.map(x=>({min:x.scale*x.raw,span:x.precision==="exact"?0:2*x.scale-1}));
 const coefficients=rs.length===1?[1]:[-1,1];
 let min=0,max=0;
 for(let i=0;i<normalized.length;i++){const a=normalized[i],c=coefficients[i];min+=c*(c<0?a.min+a.span:a.min);max+=c*(c<0?a.min:a.min+a.span);}
 if(ep==="eq"){if(min===q&&max===q)return "T";if(min<=q&&q<=max)return "U";return "F";}
 if(q<=min)return "T";if(q>max)return "F";return "U";
}
function predict(m,rs,ep,q){
 if(m==="B2")return standard(rs,ep,q);if(m==="C")return candidate(rs,ep,q);
 if(rs.some(x=>!syntax(x)))return "I";
 if(m==="B1"){if(!rs.every(eligible))return "I";if(rs.some(x=>x.precision!=="exact"))return "U";}
 const v=rs.length===1?rs[0].raw*rs[0].scale:rs[1].raw*rs[1].scale-rs[0].raw*rs[0].scale;
 return point(v,ep,q)?"T":"F";
}
const result={},examples={};
function fresh(){return {n:0,target:{I:0,U:0,T:0,F:0},methods:Object.fromEntries(methods.map(m=>[m,{matches:0,unsupported_binary:0,missed_determinate:0,opposite_binary:0,confusion:Object.fromEntries(states.map(g=>[g,Object.fromEntries(states.map(p=>[p,0]))]))}])),candidate_vs_B2_disagree:0};}
function evalCase(domain,rs,correlated=false){for(const ep of ["eq","ge"]){const key=domain+"/"+ep, x=result[key]??(result[key]=fresh());for(const q of qlist){const g=reference(rs,ep,q,correlated),pred=Object.fromEntries(methods.map(m=>[m,predict(m,rs,ep,q)]));x.n++;x.target[g]++;x.candidate_vs_B2_disagree+=+(pred.C!==pred.B2);for(const m of methods){const v=pred[m],y=x.methods[m],binary=v==="T"||v==="F",det=g==="T"||g==="F";y.confusion[g][v]++;y.matches+=+(g===v);y.unsupported_binary+=+(binary&&g!==v);y.missed_determinate+=+(!binary&&det);y.opposite_binary+=+(binary&&det&&g!==v);if(g!==v){const k=domain+"/"+ep+"/"+m+"/"+g+"->"+v;if(!examples[k])examples[k]={records:rs,q,target:g,predicted:v};}}}}}
for(const a of records)evalCase("invoice",[a]);for(const a of records)for(const b of records)evalCase("counter",[a,b]);
let stressPairs=0,excluded=0;const buck=records.filter(x=>eligible(x)&&x.precision==="bucket");for(const a of buck)for(const b of buck){if(!worlds(a).some(v=>worlds(b).includes(v+1))){excluded++;continue;}stressPairs++;evalCase("correlated_counter",[a,b],true);}
const counts={records:records.length,invoice_record_sets:records.length,counter_record_sets:records.length**2,stress_pairs:stressPairs,stress_inconsistent_pairs:excluded,queries_per_set:34};
for(const [k,x] of Object.entries(result)){if(Object.values(x.target).reduce((s,v)=>s+v,0)!==x.n)throw Error("target count");for(const m of methods){const a=x.methods[m];if(Object.values(a.confusion).flatMap(v=>Object.values(v)).reduce((s,v)=>s+v,0)!==x.n)throw Error("confusion count");}}
return {counts,result,examples};
}
console.log(JSON.stringify(run(),null,2));
