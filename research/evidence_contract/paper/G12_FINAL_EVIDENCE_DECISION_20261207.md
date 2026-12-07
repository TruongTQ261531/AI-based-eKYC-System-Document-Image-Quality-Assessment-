# G12 final evidence decision and bounded G11 author-review handoff (2026-12-07)

Pinned baseline 735dd323054b047f8718c0aa2f2ea933503329a0. This is a post-pilot aggregate audit, not another experiment, track decision by the owner, or independent peer review. No production code change, training, OCR call, new data collection, rights authorization or release. G12 Docling branch stays CLOSED. G11 remains the author-review candidate, not submission-ready.

## 1. Executed denominator audit: Docling

Inputs: g12_r4/docling_mechanism_receipt.json (Git blob 4b4fd99e9373edf40dab9368dfcf40329b3058df), g12_r4/docling_archive_receipt.json (28a3a66a9771cc6c1576457a987d334bacdb52b0), locked protocol and results at baseline.

Summed the two reader blocks of by_reader.*.parsers, using number_status.clean, date_status.clean and corresponding native_clean_to_skew, rotate_clean_tokens, normalize_skew_tokens paired counts.

| Parser | Clean number correct / 6 | Clean date correct / 12 | Native date losses | Same-clean-token rotation date losses | Inverse normalization gains | Reciprocal date regressions |
|---|---:|---:|---:|---:|---:|---:|
| layout_kie | 0 | 2 | 1 | 0 | 0 | 0 |
| row_semantic | 0 | 2 | 2 | 2 | 0 | 0 |

Number correct-to-wrong risk-set denominator is ZERO for both parsers, so a conditional regression rate is undefined, NOT zero. Clean date loss conditional on initially correct is 1/2 and 2/2 respectively, on repeated reader occurrences of one physical document/role. These are not independent samples. Rotation reproduces loss in row_semantic, not the layout parser's native loss. Inverse normalization gains are zero and no reciprocal witness survives. This supports one scoped mechanism, not validation of the R3 reciprocal effect or evidence that the mechanism never occurs. A zero numerator in a zero-support primary endpoint is not a negative efficacy result.

Source audit: ekyc/document_fields.py (blob 3291e78a440662f5a34f13ecd22235f79ebffd01) accepts an alphanumeric identifier containing at least one digit when the role is supplied, after whitespace removal. It recognizes a limited set of printed labels; dates are normalized only with specified numeric day-first formats and ISO. research/layout_kie.py (bb1093781f9533868d5bb7834f1cfc48c4e5fd4a) calls the same observed_information/semantic helpers and uses geometric association. research/recovery_runtime.py (aaa8059cbd5fe7b5bf1313e0869078113e19a276) has an additional printed Vietnamese generic-ID-label fallback. These are shared parser contracts. It would be incorrect to attribute the floor solely to rejecting alphanumeric IDs; exact raw-cell causes are not established by the aggregate. Do not patch aliases/date rules on exposed Docling pages and retest as confirmation. Portability engineering could be scoped separately if required by the product.

## 2. Representation sensitivity: finite-count bounds

Archive targeted_recount has four reader-condition strata of 27 scored fields each. Raw-anywhere counts [24,25,23,23] sum 95; assembled document_text counts [16,17,15,15] sum 63; DocLang body reproduces all 95 raw-anywhere successes flag-for-flag. Thus the choice of exported text representation changes the observed aggregate substring score by 32/108 = 29.63 percentage points, without invoking a new reader. For nine critical fields per stratum, corresponding counts [9,9,8,9] versus [6,6,5,6] sum 35/36 vs 23/36, a net 12/36 = 33.33 pp difference. These are fixed archived scoring differences, not KIE accuracy, quality improvements or a novel model.

The receipt does not publish the raw-vs-document_text joint table. Given stratum size n, counts a,b, the sharp possible count of A-success/B-failure from marginals is [max(0,a-b), min(a,n-b)]. Summing the four strata gives [32,45] all-field losses and [12,13] critical losses; corresponding possible gains [0,13] and [0,1]. Do not report exact transitions without the joined flags. This elementary bound is an interpretation aid, not novelty. No extra raw-artifact replay is needed to make the decision.

Frame guard: rejected 6/6 deliberately mismatched joins and accepted 18/18 valid joins; all 18 critical region flags unchanged in the tested skew mismatch. Therefore passing the score cannot certify the coordinate contract. Ordinary frame binding is the adequate established negative control. No new method demonstrated.

## 3. Scientific disposition

- G11: bounded diagnostic study of reference admissibility; independent native MRZ parity and tradeoffs remain central. Retain RQ1–RQ3 and all locked results.
- R1: verified finite-model accounting; no general algorithm/theorem novelty established.
- R2: tested external release repairs preserve ranking signs; no reversal claim.
- R3: scoped coordinate mechanism; cross-layer prioritization refuted on the selected design.
- R4 DocXPand: externally verified split overlap and composition shift; model impact unmeasured, image feasibility blocked.
- R4.5 Docling: executed archive-based mechanism pilot with a primary endpoint floor; no reciprocal confirmation, no independent native KIE, no population inference. Close as recorded by Codex.

Do not start R5 or another generic source sweep. Reopen a research branch only for a concrete newly available evidence asset which addresses its already documented gate, or a separately authorized research pivot. No claim of demonstrated novelty or general equivalence. G11's remaining natural same-role/same-precision paired evidence and independent fault truth blocker is not resolved by Docling; the endpoint is different. Research submission remains HOLD. The negative-results alternative is an author decision subject to the actual 2027 CFP, not an automatic change.

## 4. Concrete next Codex task: one versioned author-review build and non-release reproducibility inventory

The G11 source and old receipt Git blobs are unchanged from paper/EASE_2027_CONTRIBUTION_AND_SUBMISSION_GATE_20261207.md: main.tex 89a356851e9a6c45cfd5f8e41e0ef58eed321261, references.bib 29112384b829ec55fee574ade44dcc219c415eb6, manuscript 302fc4795e2045f7ac17ef9e5738c0f451ca4a26, old build receipt 715e03a178fbc58de8c8e8c12442d7f3ca1203e2. Therefore the documented stale source/PDF receipt issue remains.

Build the current unchanged G11 author-review candidate once in a new ignored local directory, with existing pinned ACM toolchain. Verify source hashes, page limit, citation resolution, rendered layout, PDF metadata, anonymity and links, log warnings. Preserve old source and PDF receipts; record a versioned receipt tied to the new source revision. If build fails, report the exact failure and only repair demonstrated typesetting defects (no scientific rewrite). Do not call the candidate a final submission or approval. No repeated scientific tests.

Separately inventory the G11 synthetic-only reproducibility inputs and README commands (Python 3.11.4, Node 26.13.1, pinned MRZ and ExtractBench, generated logical records), necessary tracked dependencies, external notices, and exclusion of private evidence, keys, authorities and identifying metadata. Record what could be staged locally and what remains permission-gated. No external package publication, G09 ZIP approval, modification of existing release bundle, raw data upload or full benchmark rerun. Do not claim clean-room verification from inventory alone. This is limited preparation, not a way around the owner's deferred release decision.

ChatGPT: this adjudication and denominator/representation audit are complete. Next evaluate only actual new evidence, or review the versioned author-review PDF receipt and author-selected track; do not create more reports merely to make progress appear larger. Maintain NOVELTY_NOT_ESTABLISHED / RESEARCH_SUBMISSION_HOLD; P5B, G09, human gates and frozen evidence unchanged.
