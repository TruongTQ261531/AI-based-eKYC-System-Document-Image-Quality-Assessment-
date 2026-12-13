# WP-C.2 · Cached Vintern diagnostic · 2026-12-13

**NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL.** Ordinary PP-OCRv6 role agreement removed every observed wrong-value admission in the seven-type scope. On dev30 this cost 7 of 20 correct B0 admissions and left only 13 of 42 captures accepted. B5 left **0 distinct harmful IDs** against the [WP-C.1](../WP_C1_INDEPENDENT_FEASIBILITY_20261213.md) screening threshold of five. Even crossing five would only motivate a feasibility review. Neither population safety nor statistical power follows from this exercise.

## Historical reconciliation

The [numeric receipt](cross_architecture_dev_receipt.json) keeps the two exposed panels separate. Vintern uses the historical post-inspection requested-role projection, with no output modification. The entire archived [qualification aggregate](../../qualification_vlm_aggregate.json) reproduced, including all three parsing conditions, timing and comparison metrics.

| Full panel | Correct fields | Wrong values | Malformed | B0 correct + harmful | Harmful IDs | Rapid literal on correct / wrong fields |
|---|---:|---:|---:|---:|---:|---:|
| dev30 · 60 captures | 97/160 | 27 | 36 | 21 + 13 = 34 | 12 | 96/97 · 15/27 |
| pilot20 · 40 captures | 64/108 | 17 | 27 | 14 + 9 = 23 | 7 | 62/64 · 8/17 |

Outside the seven-type contract, the 18 dev30 captures contributed one correct and two harmful B0 admissions. The 12 pilot20 captures contributed zero correct and three harmful B0 admissions. B1–B5 comparisons exclude these three types. Eight pilot20 IDs overlapped adapter training, with zero such overlaps documented for dev30. Both panels were previously exposed.

## Fixed complete-field comparison

Type is externally supplied. Each of the seven types requires document number, birth date and expiry. B0 uses the original quality flag and prediction-dependent schema. B1 adds all-three presence. B2 and B3 each add to B1 a standalone token match for every emitted role using RapidOCR Latin v5 or PP-OCRv6 Medium, respectively. B4 adds to B1 equality with each corresponding PP-OCRv6 combined-domain adapter output. B5 intersects B3 and B4. All comparisons use the frozen parser and exact mapped values, with no alias expansion or chronological repair.

| Panel | Gate | Accepted / captures | Coverage | Correct | Harmful | Harmful IDs | Correct lost vs B0 | Harmful removed vs B0 | Accepted risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dev30 · 21 IDs | B0 | 31/42 | 73.8% | 20 | 11 | 10 | 0 | 0 | 35.5% |
| | B1 | 31/42 | 73.8% | 20 | 11 | 10 | 0 | 0 | 35.5% |
| | B2 | 24/42 | 57.1% | 20 | 4 | 3 | 0 | 7 | 16.7% |
| | B3 | 24/42 | 57.1% | 20 | 4 | 3 | 0 | 7 | 16.7% |
| | B4 | 13/42 | 31.0% | 13 | 0 | 0 | 7 | 11 | 0% |
| | B5 | 13/42 | 31.0% | 13 | 0 | 0 | 7 | 11 | 0% |
| pilot20 · 14 IDs | B0 | 20/28 | 71.4% | 14 | 6 | 4 | 0 | 0 | 30.0% |
| | B1 | 20/28 | 71.4% | 14 | 6 | 4 | 0 | 0 | 30.0% |
| | B2 | 17/28 | 60.7% | 13 | 4 | 4 | 1 | 2 | 23.5% |
| | B3 | 16/28 | 57.1% | 12 | 4 | 4 | 2 | 2 | 25.0% |
| | B4 | 8/28 | 28.6% | 8 | 0 | 0 | 6 | 6 | 0% |
| | B5 | 8/28 | 28.6% | 8 | 0 | 0 | 6 | 6 | 0% |

All harmful admissions contained wrong values. **Zero omission-only or other nonvalue-only admissions** occurred under any gate. Before gating, dev30 had 16 wrong-value-containing and 6 nonvalue-only erroneous captures in scope. Pilot20 had 7 and 7 respectively. Nonvalue-only failures here were malformed outputs. Missing and abstained eligible field counts were zero. Completeness therefore changed no B0 decisions.

| Wrong fields | Count | Rapid literal | v6 literal | v6 same role | v6 literal and role |
|---|---:|---:|---:|---:|---:|
| dev30 · seven types | 21 | 13 | 13 | 0 | 0 |
| dev30 · among B1 accepts | 16 | 8 | 8 | 0 | 0 |
| pilot20 · seven types | 11 | 6 | 6 | 0 | 0 |
| pilot20 · among B1 accepts | 10 | 5 | 5 | 0 | 0 |

A standalone match can be present for an incorrect role value. No wrong field had same-role agreement, including on the full panels (0/27 and 0/17). Among correct fields in B1 admits, v6 role agreement held for only 61/77 and 39/50. Agreement requires two emitted values. Disagreement alone cannot identify the faulty component. At equal auxiliary inputs, adding role checks to B3 removed four harmful and seven correct admissions on dev30, four harmful and four correct on pilot20. Adding the literal requirement to B4 changed nothing.

## Strata

Cells give correct / erroneous admissions. Each type has six dev30 and four pilot20 captures. Each modality has 21 and 14 respectively. Joint type × modality counts and distinct harmful IDs are in the receipt. Physical IDs can contribute to both modalities.

| Stratum | dev B0/B1 | dev B2 | dev B3 | dev B4/B5 | pilot B0/B1 | pilot B2 | pilot B3 | pilot B4/B5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| alb_id | 5/0 | 5/0 | 5/0 | 2/0 | 3/1 | 3/1 | 3/1 | 2/0 |
| aze_passport | 2/4 | 2/3 | 2/3 | 2/0 | 2/1 | 2/1 | 2/1 | 2/0 |
| esp_id | 6/0 | 6/0 | 6/0 | 6/0 | 4/0 | 4/0 | 3/0 | 3/0 |
| est_id | 5/1 | 5/0 | 5/0 | 1/0 | 3/0 | 3/0 | 3/0 | 0/0 |
| fin_id | 0/3 | 0/1 | 0/1 | 0/0 | 0/4 | 0/2 | 0/2 | 0/0 |
| srb_passport | 2/2 | 2/0 | 2/0 | 2/0 | 1/0 | 1/0 | 1/0 | 1/0 |
| svk_id | 0/1 | 0/0 | 0/0 | 0/0 | 1/0 | 0/0 | 0/0 | 0/0 |
| Scan | 12/4 | 12/2 | 12/2 | 9/0 | 5/3 | 5/3 | 5/3 | 4/0 |
| Photo | 8/7 | 8/2 | 8/2 | 4/0 | 9/3 | 8/1 | 7/1 | 4/0 |

Dev30 B3 residuals were three Azerbaijani passport captures on two IDs and one Finnish capture on one ID. B5 lost three correct Albanian and four correct Estonian captures relative to B3. Neither panel had any Finnish or Slovak B5 admissions. Zero coverage in these strata precludes estimating accepted risk there.

## Workload and compute

Uniform selection without replacement from A accepts with H harmful and C correct gives expected harmful count bH/A, bounded by max(0,b−C) and min(b,H). Entries show expectation [exact minimum, maximum]. A dash means infeasible. No native confidence ranking, ground-truth selection or gate overrides were used.

| Panel | Gates | 10 | 20 | 30 | 40 |
|---|---|---:|---:|---:|---:|
| dev30 | B0, B1 | 3.55 [0,10] | 7.10 [0,11] | 10.65 [10,11] | — |
| dev30 | B2, B3 | 1.67 [0,4] | 3.33 [0,4] | — | — |
| dev30 | B4, B5 | 0 [0,0] | — | — | — |
| pilot20 | B0, B1 | 3.00 [0,6] | 6 [6,6] | — | — |
| pilot20 | B2 | 2.35 [0,4] | — | — | — |
| pilot20 | B3 | 2.50 [0,4] | — | — | — |
| pilot20 | B4, B5 | — | — | — | — |

Only budget 10 was feasible across all six gates on dev30. None was feasible across all six on pilot20. B5 cannot support a claim of superiority at higher common workloads.

| Archived seconds on seven types | Vintern total / median | Quality total | Rapid total / median | v6 total / median | Rapid / v6 total on B1 subset |
|---|---:|---:|---:|---:|---:|
| dev30 | 586.54 / 13.00 | 9.85 | 131.64 / 2.76 | 370.97 / 7.91 | 104.17 / 284.00 |
| pilot20 | 380.54 / 10.55 | 9.10 | 99.76 / 3.10 | 194.62 / 5.72 | 68.74 / 135.33 |

B0/B1 need no auxiliary OCR. B2 uses RapidOCR. B3/B4/B5 each use a single PP-OCRv6 pass, sharing its tokens. The last column sums archived times if auxiliary work is restricted to B1 survivors. The archived Rapid timer includes geometry and gate work, the v6 timer includes geometry and OCR, and the quality timer is separate. These are historical component costs. Joint service latency, queueing and added adapter time were not measured. [Reproduction and scientific handoff](SCIENTIFIC_HANDOFF.md).
