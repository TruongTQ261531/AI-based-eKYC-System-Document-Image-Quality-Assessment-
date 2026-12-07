# G12-R4 follow-up — Split repair, target-population sensitivity and decision (2026-12-07)

Baseline 0b541dd335bab177a05fba6b9bbbe962879cdfc9. Input docxpand_coverage_receipt.json blob a5459f783922fa1dabbbd4d0b9f99a77ea2b6c83. Executed aggregate calculations on pinned GitHub JSON; no new source-image inspection, training, OCR/KIE inference, independent confirmatory experiment, or rights approval. Existing R4 results and G11 remain unchanged.

## 1. New composition analysis

For the seven template-side strata with all three critical labels and in-frame polygons, let N_s be published test counts and n_s the document-disjoint subset counts. These are geometric/annotation eligibility proxies, not human legibility.

| Stratum | N_s | n_s | Retained % | Weight (N_s/1454)/(n_s/790) |
|---|---:|---:|---:|---:|
| ID_CARD_TD1_A/front | 241 | 49 | 20.33 | 2.6723 |
| ID_CARD_TD2_B/front | 176 | 36 | 20.45 | 2.6563 |
| PP_TD3_A/front | 200 | 200 | 100 | 0.5433 |
| PP_TD3_B/front | 200 | 200 | 100 | 0.5433 |
| PP_TD3_C/front | 200 | 200 | 100 | 0.5433 |
| RP_CARD_TD1/front | 237 | 55 | 23.21 | 2.3413 |
| RP_CARD_TD2/front | 200 | 50 | 25.00 | 2.1733 |
| Total | 1454 | 790 | 54.33 | |

All-test row retention 1214/3446 = 35.23%; all-three retention 790/1454 = 54.33%. Passport share increases from 600/1454 to 600/790. All-15-side-class TV is 0.320119; seven all-three strata TV is 0.346839. Formula: TV = 0.5 * sum_s |N_s/N - n_s/n|. For any common stratum outcome mean m_s in [0,1], |sum_s (p_s-q_s)m_s| <= TV; sharp on the space of arbitrary stratum means. It is a composition-only bound under the common-means assumption, not an observed performance difference, generalization bound or estimate of leakage. For paired arm differences in [-1,1], the corresponding absolute bound is 2*TV; no measured reversal. A hypothetical passport-vs-other contrast with A-B = +0.10 for passports and -0.20 for others would reverse from -0.0762 to +0.0278 purely by composition; this is arithmetic illustration, not a model result.

Standardizing the subset to published template weights requires weights in [0.5433,2.6723]. Kish weight-only ESS = 790^2/sum_s n_s*w_s^2 = 473.27 (not an independent-document sample size or clustered inference). Standardization removes only between-stratum composition differences, not selection within strata or identity/scene dependence. If k of 790 observed images succeed, without assumptions on the omitted 664 the published 1454-image mean lies in [k/1454,(k+664)/1454], width 45.67 percentage points. No scores observed here; do not equate this interval with Codex's conditional fixed-classifier accuracy bound from Table 2.

## 2. Experimental decision: separate estimands

Published test + purge fixed training/validation preserves the 3446 test rows and 1454 all-three rows. It drops 1892/18153 training rows (10.42%) and 2265/3395 validation rows (66.72%); 4157/24994 total (16.63%). Keeping all test rows while removing overlap is a more direct comparator for training overlap than comparing two different test populations. But the purge changes both sample count and training/validation composition. A causal estimate of exposure requires matched-size, stratified non-overlap-related removal control and identical tuning, training budget, seeds, model initialization policy and test rows. Keep test locked and choose controls using metadata only; validation should not expose test UUIDs/scenes in the valid arm. Compare original exposure policy, strict purge, and budget-matched control; distinguish training vs tuning exposure where feasible. Report per-template and paired test differences; group uncertainty by physical ID and account for shared scenes. Original split is legitimate for scene-held-out classification as described by authors; no allegation of invalidity, misconduct or measured leakage inflation.

For a fully frozen reader/parser with no training, tuning or threshold selection on DocXPand, merely changing the evaluation subset does not manipulate training exposure; do not describe the split comparison as a leakage experiment. The external OCR/KIE question requires native image outputs, source truth and frame mapping; those outputs can be generated from a rights-cleared candidate after protocol lock (they need not already exist in a public archive). One frozen reader with two parsers is not independent full-pipeline replication. Prefer a small bounded image-access feasibility gate rather than another unbounded dataset search. Keep the split study separate from G11 RQ1–RQ3; any pivot requires owner decision.

## 3. Additional lightweight source leads (public metadata only)

- arnaudstiegler/synthetic_us_passports_easy and hard (https://huggingface.co/datasets/arnaudstiegler/synthetic_us_passports_easy ; https://huggingface.co/datasets/arnaudstiegler/synthetic_us_passports_hard): cards identify sister datasets, Apache-2.0 on v1 and image/value columns. v2 viewer (https://huggingface.co/datasets/arnaudstiegler/v2_synthetic_us_passports_easy ; https://huggingface.co/datasets/arnaudstiegler/v2_synthetic_us_passports_hard) adds document_id, but easy and hard observed ID ranges differ and v2 license was not verified. No exact pair join, field boxes/visibility, image homography or semantic date validity verified; visible synthetic examples include inconsistent date chronology. Do not admit as native-source precision or acceptance truth, and do not assume v1 terms cover v2. No dataset download performed.
- https://github.com/iotashan-llc/react-native-dl-scan/blob/main/docs/DATA_CARD.md: public search excerpt mentions Apple VisionKit OCR pairs on synthetic IDNet data and mixed source lineage; full page inaccessible during this check. No verified access, terms, paired outputs or independence; do not use as confirmatory evidence.

No new source clears R4.4. Stop repeating generic discovery unless a concrete lead changes the feasibility gate.

## 4. Handoff and scientific status

New contribution: quantified target-population shift induced by strict test filtering, exact conditional composition bound and missing-outcome interval. These are standard statistical tools applied to a verified release; not methodological novelty. If Codex can get a small rights-cleared DocXPand image subset, inspect archive access and source-level eligibility first, pin independent OCR/KIE and transform artifacts, then decide whether to lock a scoped protocol. If not, terminate R4.4 as blocked. Optional split-performance experiment must have a separately justified research question and owner-approved scope before substantial retraining. No changes to G11, RQ1–RQ3, frozen evidence, human gates or releases. NOVELTY_NOT_ESTABLISHED / RESEARCH_SUBMISSION_HOLD remain.
