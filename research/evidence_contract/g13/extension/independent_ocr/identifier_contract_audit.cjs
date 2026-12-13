// Aggregate-only / source contract audit, no images or raw records.
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const ref="28f2f8dfcabfd30fc6bcc81f4c5712f250d434e3";
const paths=["research/evidence_contract/g13/field_adapter.py","research/evidence_contract/g13/qualification.py","research/evidence_contract/g13/pilot.py","research/evidence_contract/g13/score.py","research/evidence_contract/g13/extension/independent_ocr/spacing_aggregate.json","research/evidence_contract/g13/extension/independent_ocr/recovery_aggregate.json"];
const blobs=["24c94b9e0b2753fc71c31c3713847d3523710820","bf1344caedbdf6558e056c06ef2491cc10a172a8","3f413a8f81efc2c6bb5350d77096b3dcc9e0af23","045cff4e8aaff439fd5bde70e735b55fbb1feb72","ec44fde4ee5857de65a80d49bf40a696299ee80b","e9b2ce3f3708bbe8eb11715cd3222d12bab93406"];
function audit(data){
 const [adapter,qual,pilot,score,sp,rec]=data;
 const ck=(v,m)=>{if(!v)throw Error(m)};
 ck(adapter.includes(String.raw`inline_candidates[role].add(re.sub(r"\s+", "", inline))`)&&adapter.includes(String.raw`"id": re.sub(r"\s+", "", txt) if is_id else None`)&&adapter.includes(String.raw`val = re.sub(r"\s+", "", txt)`),"adapter ID whitespace removal");
 ck(qual.includes('required = {"id_number": {"kind": "identifier"}}')&&qual.includes('accepted = schema(fields, required)'),"gate requires number");
 ck(pilot.includes('not re.fullmatch(r"[A-Za-z0-9-]+", pred["value"])'),"schema excludes spaces");
 ck(score.includes(String.raw`unicodedata.normalize("NFC", value.strip(" \t\r\n"))`)&&score.includes('value == truth'),"exact scorer preserves interior spaces");
 ck(sp.cases===10&&sp.reference_has_spaces===10&&sp.crop_spacing===6&&sp.full_frame_spacing===2&&sp.crop_spacing_ids===5&&sp.spacing_match_both===2,"spacing aggregate");
 ck(rec.screening.exact_number_span_ids===2&&rec.captures.trigger===15&&rec.oracle.results.alb_id.template_axes_span===3&&rec.triggered_literal.rus_internalpassport.any.dob_span===6,"recovery aggregate");
 const legacyOK=s=>/^[A-Za-z0-9-]+$/.test(s);
 const canonical=s=>typeof s==="string"&&/^(?:[0-9]{10}|[0-9]{4} [0-9]{6}|[0-9]{2} [0-9]{2} [0-9]{6})$/.test(s)?s.replace(/ /g,""):null;
 let patterns=0,conflicts=0,canonicalAccepted=0;
 // A dummy zero string is used only as a symbolic sequence, not a real identity.
 const digits="0000000000";
 for(let mask=0;mask<512;mask++){
   let v=digits[0];for(let i=1;i<10;i++)v+=((mask>>(i-1))&1?" ":"")+digits[i];
   patterns++;
   if(mask){ck(!legacyOK(v)&&v!==v.replace(/ /g,"")&&legacyOK(v.replace(/ /g,"")),"legacy conflict");conflicts++}
   if(canonical(v)!==null){ck(canonical(v)===digits,"canonical content preserved");canonicalAccepted++}
 }
 ck(patterns===512&&conflicts===511&&canonicalAccepted===3,"pattern counts");
 const invalid=["","000000000","00000000000","0000-000000","00 00\n000000","00  00 000000"," 0000000000","0000000000 ","００００００００００","000O000000",null];
 for(const v of invalid)ck(canonical(v)===null,"malformed accepted");
 ck(canonical("0000000001")!==canonical("0000000000"),"distinct digits must remain distinct");
 return {patterns,conflicts,canonicalAccepted,invalid_rejected:invalid.length,distinct_digit_check:true,source_assertions:"PASS",known_impossible_strict_accepted_numbers:10,full_frame_exact_albanian:2,full_frame_relaxed_russian:2,oracle_exact_albanian:3,oracle_relaxed_russian:6,oracle_relaxed_russian_ids:5,russian_full_frame_dob_support:6,full_frame_union_content_candidates_at_most:4,oracle_union_content_candidates_at_most:9,russian_full_frame_number_dob_overlap_bounds:[0,2],russian_oracle_number_full_frame_dob_overlap_bounds:[2,6],scope:"Source-level audit and synthetic string checks, not OCR or new empirical accuracy"};
}
const data=paths.map((p,i)=>{const raw=execFileSync('git',['show',ref+':'+p],{maxBuffer:32*1024*1024});if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!==blobs[i])throw Error('blob mismatch '+p);const s=raw.toString('utf8');return i<4?s:JSON.parse(s);});
console.log(JSON.stringify(audit(data),null,2));
