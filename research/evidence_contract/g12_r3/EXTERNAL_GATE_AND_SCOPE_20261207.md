# G12-R3 follow-up · Scope audit and external evidence gate (2026-12-07)

Status: EXPLORATORY_SCOPE_REFINED / EXTERNAL_CONFIRMATION_BLOCKED / METHOD_NOVELTY_NOT_ESTABLISHED. Baseline commit 846b39b3269e241d5d85e079ba179262af8e6c47; aggregate.json blob bc1478f523107c68b4fcbce50c7bdfe1041a8c19. This is a new aggregate-level calculation and targeted source screening, not an independent replay, new reader execution, new labels or fresh confirmatory run.

## 1. Denominator audit and scope of the mechanism

| Panel / reader | Eligible field occurrences | Raw-to-completion losses | OCR exact in both among losses | Restored by frame swap | Reciprocally reproduced | Both restored and reproduced | Completion KIE before → after frame swap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Portrait / Latin v5 | 150 | 20 | 4 | 3 | 10 | 3 | 102 → 105 |
| Test / Latin v5 | 750 | 27 | 23 | 17 | 12 | 11 | 572 → 590 |
| Test / v4 | 750 | 50 | 41 | 8 | 6 | 5 | 427 → 436 |
| Two-column / Latin v5 | 170 | 17 | 17 | 17 | 17 | 17 | 153 → 170 |
| Pooled occurrences | 1820 | 114 | 85 | 45 | 45 | 36 | 1254 → 1301 |

The reciprocal witness is 36/114 (31.58%) loss occurrences, not 36 unique fields or an independent estimate of natural prevalence. The two main reader arms share images; all panels were exposed. OCR exactness in both arms is 85/114; the marginal counts cannot establish the intersection with all reciprocal witnesses. The coordinate swap increases net KIE by 47/1820 occurrence-level points (2.58 percentage points); net increase does not imply every previously correct field remains correct. It is not a universal fix: 69/114 losses are not restored and 78/114 lack the two-direction witness. The narrowest supported claim is sensitivity of the tested parser to frame changes on these authored panels, with a strong two-column witness and heterogeneous behavior elsewhere.

## 2. Null-aware comparison of prioritization

Five of 20 switches have no critical-document losses, so their critical-document recall is undefined rather than evidence of equivalent positive-case detection. The other 15 switches contain 91 critical-document occurrences (not distinct documents). Aggregate detection:

| Document budget | Ordinary paired | Cross-layer | Candidate win/tie/loss on 15 positive switches |
| --- | ---: | ---: | --- |
| 10% | 47/91 | 46/91 | 0/14/1 |
| 20% | 61/91 | 61/91 | 0/15/0 |
| 40% | 85/91 | 85/91 | 0/15/0 |

These are descriptive micro totals across dependent switches, not a hypothesis test, equivalence proof or independent validation. The advancement decision remains REFUTED for prioritization in this design. No budget or primary endpoint has been changed.

Reproduction of new calculations: parse pinned aggregate.json; flatten panels.*.mechanisms entries whose keys start with coordinate|, sum eligible, lost, lost_with_ocr_correct_both, restored, reproduced, both, completion_correct and completion_to_raw_frame_correct. Flatten panels.*.switches; retain critical_documents > 0; for each budget 0.1, 0.2, 0.4, sum critical_documents and budgets[budget].methods.{ordinary_paired,cross_layer}.critical_documents_found and compare counts per switch. Executed via JavaScript on fetched GitHub JSON. No claim of independent clean-machine recount.

## 3. Targeted additional prior art and source screening

- KoDocXAI (Park et al., 2 Nov 2026), https://doi.org/10.3390/app162110836, §4.5/Table 7 and §§3.4.2, Data Availability: coordinate jitter and coordinate swaps are already tested in KIE. This is a direct threat to broad coordinate-intervention novelty. Source images, OCR strings and coordinates are not redistributed in the public annotation layer; original reconstruction is restricted to eligible Korean residents under source terms. Not a usable paired eKYC frame here. Do not seek unauthorized access.
- BoundingDocs (2025), https://doi.org/10.1007/s10032-025-00563-5, §§4.4–4.5: released OCR and spatial answer annotations, evaluation with bounding-box information. Potential external parser-only development material if rights and schema compatibility are verified; no verified native paired raw/completion eKYC predictions or source homography. A different endpoint cannot confirm the eKYC effect.
- PureDocBench, https://github.com/zhihengli-casia/puredocbench and https://arxiv.org/abs/2605.07492: source-traceable clean/degraded/real parsing benchmark, dataset CC BY 4.0 as stated by repository; 4,425 supplied predictions mentioned for one rescore. Candidate for external document parsing robustness, but published task/coordinates are document layout and parsing, not verified eligible identity-field truth plus same-token reciprocal coordinate-frame outputs. No paired join performed.
- On-premise MRZ pipeline, https://zenodo.org/records/20764183 (v1; newer version https://zenodo.org/records/24274426): domain relevant rectification and OCR pipeline; v1 publication restricted, no usable paired field-level prediction package established in this screening. Do not substitute MRZ transcription for spatial KIE.
- MIDV-2020, https://doi.org/10.18287/2412-6179-CO-1006: domain-aligned mock IDs with rich annotations; existing project rights and source-specific exclusions remain binding. No newly verified paired native OCR output package. Existing V3/V4 overlap and exposure preclude assuming a fresh split from image hashes alone.

Screening scope: public article HTML, repository README and Zenodo record metadata; not a full audit of every release file or systematic literature saturation. No source admitted as an independent confirmatory panel, no new downloads of private source material, no rights conclusion beyond stated public terms. Broad novelty of spatial perturbation and OCR–KIE mismatch cannot be claimed. A narrow empirical contribution would require evidence that frame-contract failures recur across an independently implemented eKYC pipeline or rights-cleared disjoint data, beyond already-known perturbation and ordinary pairwise tests.

## 4. Next executable gate (conditional; no repeated discovery sweep)

Only when a concrete candidate with appropriate permissions is located: verify physical document ID disjointness, source-field eligibility and precision truth independent of the scored parser, paired reader/raster hashes, ordered token equality for coordinate-only contrasts, invertible frame map and documented coordinate semantics. Reject if any essential join is absent. Lock protocol before inspecting scores. Compare the ordinary 2x2 test, simple frame-normalization/explicit frame-contract baseline, and any proposed new method using identical labels and budget. Record adverse as well as beneficial changes; do not promote exploratory occurrence-level totals to natural prevalence. If no compatible corpus exists, stop the method-claim route; keep the G11 paper and G12 negative results intact rather than inventing a new acronym or repeatedly testing the exposed archive.

No reopening D1–D3/C2-37, signatures, AI usage audit, P5B, G09 release, or manuscript changes. RESEARCH_SUBMISSION_HOLD and NO_GO_SUPERIORITY remain. No reviewer or owner approval implied.
