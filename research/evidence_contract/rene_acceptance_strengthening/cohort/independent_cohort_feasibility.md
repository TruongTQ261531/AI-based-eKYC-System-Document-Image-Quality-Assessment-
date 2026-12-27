# Independent validation feasibility

**BLOCKED_INPUT**. The repository and workspace expose the four historical panels, scores and a timing-only return. Neither a new approved enrollment nor a complete exposure ledger is present. Previously used frames, perturbations of those frames, and the timing subset are ineligible. MIDV-500/2019 and MIDV-2020 are historical sources. A different benchmark name, device or capture mode cannot rule out an overlapping document or template. No fresh benchmark with auditable rights, digit-bearing fields, compatible script, card and field polygons, paired reference labels and documented physical identity separation was identified here. A new authorized collection of mock documents with provider labels or blinded independent adjudication would be suitable after enrollment checks.

## Minimum private handoff

Use the schema and executable checks in [the existing follow-up](../../rene_followup/README.md). Use a fresh directory outside Git. The private paths below are relative to that directory.

* enrollment01/study.json identifies the authorized scope. Supply enrollment01/provenance.md with rights, provider, original design, scripts, devices, dates, sources, near-duplicate and alias checks and operator attestations.
* enrollment01/history.source.jsonl needs the canonical template, document, clip, frame and image path of every earlier exposure. Alternatively supply the validated history.jsonl with encoded and decoded hashes. An absent history cannot prove separation.
* enrollment01/frames.source.jsonl uses those identifiers, the image path, card polygon and an array of fields with key, quadrilateral, reference text, origin and independent flag. Require authorized local images. Record eligibility before reading predictions. No labels or images travel to the cloud.
* assets/ needs latin_PP-OCRv5_rec_mobile.onnx, v6_rec.onnx and v6_rec.yml matching the G13 lock. The existing operator validated a historical installation. This does not establish a new cohort. A downloaded substitute can change the experiment.
* Use the existing hashed prepare, audit, lock, run and validation workflow only for a new eligible cohort. Return redacted aggregate results and the execution receipt. No new timing on the historical cohort is requested.

The practical conclusion is conditional on the historical OCR versions and extraction paths. More historical frames cannot resolve this external-validity question.
