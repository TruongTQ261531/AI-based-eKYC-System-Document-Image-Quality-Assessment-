# G12-R4 follow-up: independent Docling archive, paired KYC OCR analysis (2026-12-07)

Baseline d2056f485fa9d28585621595ce82a4737eb7cd6d. New external source, not a repeat of DocXPand/IDSpace. Status EXTERNAL_ARCHIVE_REANALYSIS_COMPLETE / MECHANISM_PILOT_CANDIDATE / CONFIRMATORY_R4_STILL_BLOCKED. No new model calls, training, image downloads, private records or authorization. G11/RQ1-RQ3, P5B, G09, D1-D3, C2-37 and release gates unchanged.

## 1. Source and access

- https://github.com/darshilbabel/docling-degraded-scan-bench/tree/9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee (v0.1.1 initial public results; methodology review ongoing per README).
- https://huggingface.co/datasets/Gritworks/docling-degraded-scan-bench : card describes CC BY 4.0 data, Apache-2.0 evaluation code, 260 images (222 matched synthetic and 38 pack-native), 37 source pages across 30 clean documents, 766 scored fields per synthetic condition, embedded Parquet images, separately downloadable ground_truth.zip and predictions.zip. Total advertised 376 MB; saved predictions approximately 9 MB. Raw archived prediction/image bytes have not been fetched or independently validated here.
- https://gritworks.ai/resources/free-datasets/kyc and https://gritworks.ai/resources/document-types/document-verification : upstream sample pack contains five document pairs for ONE fictional identity, with field truth and boxes, CC BY 4.0 as stated, third-party names/logos excluded. Use only declared synthetic specimens; no need for personal records or new human labels.
- The Docling score is normalized printed-text substring matching near an annotated padded box (EM-region) or anywhere on the page (EM-anywhere). This uses GT boxes for scoring and is not a native key-value extraction decision. Review notes openly question padding, substring scoring, MRZ scoring and raw OCR cells vs assembled output. Published corrected printed-form truth was used in author re-scoring. No claim of independent human validation or natural capture.

## 2. Executed paired archive reanalysis

Source page_scores.jsonl Git blob 76a3170754a72a88554e27b80729eaa16170bdff and data/pairs.jsonl Git blob 0f4dee33e52f527d081ab48392c1447fedec7caa, both at pinned external commit above. Fetched page-score lines 101-200, 301-400, 401-450 via connector. Fixed scope two engines ocrmac/RapidOCR, three identity-document pages passport/passport_card/driving_license (exclude proof of address, SSN card, EasyOCR partial coverage and native conditions), six synthetic conditions clean/blur/skew/photocopy/low_light/fax. Critical field set per document: respective passport_number/card_number/license_number, date_of_birth, expiry_date. This is post-hoc exploratory; public results already inspected. Exactly one record per engine/document/condition, exact manifest page+condition match and identical document, no duplicate field key, same field-key set and printed GT value across clean and each degradation; 36 selected page-engine rows, 324 field occurrences (27 fields per engine-condition, 9 critical). All selected field visibility flags visible. Three document types belong to a single fictional identity. Do not report independent field sample sizes or population CIs.

| Engine | Condition | Region / 27 | Anywhere / 27 | Region losses vs clean | Loss with value still anywhere | Critical region / 9 |
|---|---|---:|---:|---:|---:|---:|
| ocrmac | clean | 23 | 24 | 0 | 0 | 9 |
| ocrmac | blur | 22 | 23 | 1 | 0 | 9 |
| ocrmac | skew | 24 | 25 | 0 | 0 | 9 |
| ocrmac | photocopy | 25 | 25 | 0 | 0 | 9 |
| ocrmac | low_light | 22 | 23 | 1 | 0 | 9 |
| ocrmac | fax | 12 | 13 | 11 | 0 | 5 |
| rapidocr | clean | 21 | 23 | 0 | 0 | 8 |
| rapidocr | blur | 24 | 25 | 1 | 1 | 9 |
| rapidocr | skew | 21 | 23 | 1 | 0 | 9 |
| rapidocr | photocopy | 22 | 23 | 1 | 0 | 8 |
| rapidocr | low_light | 23 | 25 | 2 | 1 | 9 |
| rapidocr | fax | 12 | 13 | 10 | 1 | 5 |

Across five degradation conditions, ocrmac has 105/135 region, 109/135 anywhere, 13 region losses and 3 gains relative to repeated clean outputs. RapidOCR has 102/135 region, 109/135 anywhere, 15 losses and 12 gains. There are 28 region-loss occurrences, 3 with clean-region and clean-anywhere true and degraded-region false but degraded-anywhere true (all RapidOCR); seven critical region-loss occurrences (4 ocrmac, 3 RapidOCR) and zero with that witness. All critical region/anywhere counts match on these rows. No region-true/anywhere-false rows. The region comparison favors ocrmac by 3/135 on degraded occurrences but anywhere scores tie; this is a score-definition sensitivity, not a rank reversal or an accuracy comparison of production systems. Repeated conditions and both readers share pages. Value appearing elsewhere does not prove same-source recognition or coordinate error. Region losses may reflect recognition, scoring, layout, and repeated values. No support for critical-field coordinate loss on this witness definition; cannot refute R3's different intervention or infer absence in general.

Reproduction recipe: fetch pinned JSONL, filter exact pack us_kyc, engine/doc/condition above, join clean fields by key, assert GT equality, uniqueness and manifest match; sum bool em_region, em_anywhere, clean.em_region && !em_region (loss), clean.em_region && clean.em_anywhere && !em_region && em_anywhere (loss with anywhere witness), !clean.em_region && em_region (gain). Filter critical keys as declared. Executed in JavaScript on connector-fetched records; no raw strings, images or identifiers copied to project. Independent raw prediction recount still pending.

## 3. Next executable local stage (new evidence route only)

Codex: read this checkpoint instead of repeating screening. Pin actual HF revision and hashes, verify rights and source lineage against V3/V4 and declared one-identity cluster. First obtain only small GT/prediction assets (bounded metadata/transfer plan; not DocXPand archive); inspect whether raw token/line boxes, text order, frame tags, raster sizes, affine parameters and matched source truth exist. Reconcile the published EM counts; DocLang assembled predictions may not preserve raw OCR cell scoring, do not manufacture parity. If archive lacks the necessary raw representation, use matched selected synthetic image rows via Parquet/official source pack and a pinned independent OCR implementation if feasible. Pin exact GT/precision/visibility and frame map before any new outputs. Preserve original truth corrections, distinguish full-date VIZ from YYMMDD MRZ; a complete MRZ line annotation is not itself proof of native eligibility or independent fault truth for G11. No need to use raw user identity images.

Only if the joins succeed: execute a SMALL mechanism pilot (three identity-document pages, fixed conditions, two frame presentations of exactly the same ordered tokens/confidences, correct affine inverse, ordinary frame-consistency baseline and native parser). Compare source vs transformed frame under correct mapping; explicitly injected mismatch separate from natural native regression. Keep GT boxes exclusively for scoring in native arms. If no compatible independent KIE implementation, report OCR/localization-only or external-image replication with project parser; do not call it cross-pipeline KIE confirmation. Do not claim external generalization from one identity. The 3/28 post-hoc witnesses are exploratory, not a fresh held-out test. Any new experiment on this source is mechanism feasibility, not confirmation of population efficacy. Stop if rights, join, cost, native endpoint or incremental scientific value fail. No training, new survey, signature, ZIP approval, or manuscript rewrite.

ChatGPT: adjudicate new pilot outputs against G11's endpoint and R3's actual reciprocal mechanism, and assess whether the evidence supports an empirical case rather than a novel method. Keep G11 as primary research direction unless owner approves separate pivot. No automatic advancement to submission-ready. Source access failure on DocXPand is not evidence of absent effects; fixed-test study remains separately gated, no 9 fits. The new source changes the availability gate for a bounded external synthetic pilot only, not the full independent-confirmatory gate. If the pilot fails to add evidence, close the route rather than cycle through generic discovery.

NOVELTY_NOT_ESTABLISHED / RESEARCH_SUBMISSION_HOLD remain. This file is separate from Codex-owned master/status files.
