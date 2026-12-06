// Independent recount and integrity regression. No Python generator/evaluator imports.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const out = process.argv[2];
const read = (name) => JSON.parse(readFileSync(join(out, name), 'utf8'));
const sha = (raw) => createHash('sha256').update(raw).digest('hex');
const json = (value) => {
  if (Array.isArray(value)) return '[' + value.map(json).join(',') + ']';
  if (value !== null && typeof value === 'object') {
    return '{' + Object.keys(value).sort().map((key) => JSON.stringify(key)+':'+json(value[key])).join(',') + '}';
  }
  return JSON.stringify(value);
};
const receipt = read('receipt.json');
for (const [key, expected] of Object.entries(receipt.raw_sha256)) {
  assert.equal(sha(readFileSync(join(out,key))), expected, key);
}
const inputs = read('observations.json');
const truth = read('truth.json');
const predictions = read('predictions.json');
const aggregate = read('aggregate.json');
const expected = receipt.split === 'final' ? 192 : 24;
assert.equal(trace('rows'), expected*40);
function trace(key) { return aggregate[key]; }
assert.equal(inputs.length, truth.length);
assert.equal(inputs.length, predictions.length);
assert.equal(new Set(inputs.map(x=>x.case)).size, inputs.length);
assert.equal(new Set(truth.map(x=>x.profile)).size, expected);
if (process.argv[3]) {
  const dev = new Set(JSON.parse(readFileSync(join(process.argv[3],'truth.json'),'utf8')).map(w=>w.input_sha256));
  assert.ok(truth.every(w=>!dev.has(w.input_sha256)), 'Development and test input overlap');
}

const binaries = new Set(['FAULT','NO_FAULT']);
const keys = Object.keys(aggregate.methods);
const twins = new Map();
const sums = Object.fromEntries(keys.map(k=>[k, {tp:0,fp:0,unsupported:0,admitted:0,unknown:0,invalid:0,
                                                  eligible_admitted:0,binary_wrong:0}]));
const differences = Object.fromEntries(Object.keys(aggregate.paired_primary).map(k=>[k,new Map()]));
let missingOutput=0, positives=0, negatives=0, eligible=0, ineligible=0;
for (let i=0; i<inputs.length; ++i) {
  const {case:id,observable:obs} = inputs[i];
  const w = truth[i];
  const pred = predictions[i];
  assert.equal(w.case,id);
  assert.equal(pred.case,id);
  assert.equal(w.input_sha256,sha(json(obs)));
  assert.equal(pred.input_sha256,w.input_sha256);
  assert.equal(w.eligible,new Set(['document_clean','date_clean']).has(w.scenario));
  if (w.scenario==='document_clean' || w.scenario==='document_hidden_substitution') {
    const twinKey=w.profile+'/'+w.mode;
    if (twins.has(twinKey)) {
      const old=twins.get(twinKey);
      assert.equal(w.input_sha256,old.input_sha256);
      assert.notEqual(w.latent_target,old.latent_target);
      assert.deepEqual(pred.states,old.states);
      if (w.mode==='match_visible' || w.mode==='alternate') assert.notEqual(w.fault,old.fault);
      twins.delete(twinKey);
    } else {
      twins.set(twinKey,{...w, states:pred.states});
    }
  }
  if (obs.emitted===null) {
    assert.equal(pred.states,null);
    assert.equal(w.fault,null);
    missingOutput++;
    continue;
  }
  assert.equal(w.fault,obs.emitted!==w.latent_target);
  assert.deepEqual(Object.keys(pred.states).sort(),keys.slice().sort());
  positives += Number(w.fault);
  negatives += Number(!w.fault);
  eligible += Number(w.eligible);
  ineligible += Number(!w.eligible);
  for (const k of keys) {
    const [state, reason] = pred.states[k];
    assert.ok(['FAULT','NO_FAULT','UNKNOWN','INVALID_TEST'].includes(state));
    assert.ok(reason.length>0);
    const a = sums[k];
    const binary=binaries.has(state), alarm=state==='FAULT';
    a.tp += Number(alarm && w.fault);
    a.fp += Number(alarm && !w.fault);
    a.admitted += Number(binary);
    a.unsupported += Number(binary && !w.eligible);
    a.eligible_admitted += Number(binary && w.eligible);
    a.binary_wrong += Number(binary && alarm!==w.fault);
    a.unknown += Number(state==='UNKNOWN');
    a.invalid += Number(state==='INVALID_TEST');
    if (!w.eligible && differences[k]) {
      const contrast=Number(binaries.has(pred.states.d4_checked[0]))-Number(binary);
      differences[k].set(w.profile,(differences[k].get(w.profile)||0)+contrast);
    }
  }
}
assert.equal(twins.size,0);
assert.deepEqual([ineligible,eligible,missingOutput],[expected*24,expected*6,expected*10]);
assert.equal(aggregate.rows,expected*40);
// Verify test result membership before trusting a rate or bound.
for (const k of keys) {
  const c = aggregate.methods[k].counts;
  for (const [metric,count] of Object.entries(sums[k])) assert.equal(c[metric],count,k+'/'+metric);
  assert.equal(c.faults,positives);
  assert.equal(c.nonfaults,negatives);
  assert.equal(c.eligible,eligible);
  assert.equal(c.ineligible,ineligible);
  assert.equal(c.missing_output,missingOutput);
  assert.equal(c.admitted+c.unknown+c.invalid, positives+negatives);
  const rates=aggregate.methods[k].rates;
  assert.equal(rates.unsupported_rate,c.unsupported/ineligible);
  assert.equal(rates.far,c.fp/negatives);
  assert.equal(rates.sensitivity,c.tp/positives);
}
for (const [name,delta] of Object.entries(differences)) {
  const sum=Array.from(delta.values()).reduce((a,b)=>a+b,0);
  const r=Math.sqrt(2*Math.log(120)/expected), est=sum/ineligible;
  const item=aggregate.paired_primary[name];
  assert.equal(item.cluster_n,expected);
  assert.ok(Math.abs(item.delta-est)<1e-12);
  assert.ok(Math.abs(item.interval[0]-Math.max(-1,est-r))<1e-12);
  assert.ok(Math.abs(item.interval[1]-Math.min(1,est+r))<1e-12);
}
console.log(JSON.stringify({status:'PASS',rows:inputs.length,profiles:expected,matched:positives+negatives,
                            missing_outputs:missingOutput,checked_twin_pairs:expected*4,methods:keys.length},null,2));
