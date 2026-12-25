# SE.08-R · Empirical robustness decision · 14 December 2026

**GO for the bounded empirical finding. NO-GO for another method or selector study on these exposed cases. HOLD broader transfer claims and release.** The most consequential residual is six wrong document numbers on four physical IDs that both readers' admission policies passed under common plus complete presence. All six passed the requalified target cutoff. The sole strong-contract error removed by requalification was a different capture. This separation matters for upgrade testing even though the evidence is concentrated and the net harmful count is imprecise.

[Exact aggregate](se08r_aggregate.json) · [Independent checks and execution receipt](se08r_validation.json) · [Before-replay analysis specification](SE08R_EMPIRICAL_ROBUSTNESS_20261214.md) · [Reproduction](SE08R_REPLAY.md)

## Scope and locked result

The original [confirmatory analysis](../../CONFIRMATORY_RESULTS_20261211.md) reproduced byte-for-byte after LF normalization. On 360 identities, 36 per type, both modalities of each ID were kept together. Reader replacement increased correct fields from 1,517 to 1,582 of 1,944 with 78 recoveries and 13 regressions. Correct captures rose from 460 to 500 of 720 with 48 recoveries and eight regressions. Both captures were correct for 202 then 222 IDs (197 were correct under both readers).

The locked RQ2 contrast is **+30/720 erroneous admissions, +4.17 percentage points (stratified cluster t 95% interval 2.89 to 5.45)**. The bootstrap sensitivity was 2.92 to 5.42 pp. This exceeds the locked +2 pp practical margin. Transfer also admitted 34 additional correct captures. Keep that inference confined to the original confidence-only contrast.

All new combinations, intervals, intersections and concentration checks below are **posthoc**. The cohort was already exposed. Fixed-policy intervals use the original 10,000 paired physical-ID resamples within type. They are descriptive, particularly for one-event contrasts. Marginal transfer effects below use transfer minus requalification. The JSON orders transfer first, so its paired differences for this contrast have the reverse sign. Cross-reader differences are target minus source.

Presence requires a normalized value for each independently specified role. Full presence uses the three-role set for eight types, identifier only for Greek passports and identifier plus DOB for Russian internal passports. The seven-type overlay applies the three-role check only to alb, aze, esp, est, fin, srb and svk, retaining the common gate everywhere. The common gate is the frozen quality and prediction-dependent schema policy. All 720 role sets matched. The independent check reconstructed presence from each reader's predictions and the fixed type map before accessing scoring references. Applicability remains conditional on externally supplied type. A syntactically valid value can be wrong.

## A. Target reader held fixed

Both thresholds act on identical PP-OCRv6 scores. Transfer uses 0.8693748584397717 and requalification uses 0.9018063934947688. Each cell under a cutoff gives accepted captures / erroneous admissions (accepted risk). Coverage is accepts divided by 720. The last column is the excess erroneous-admission prevalence with paired bootstrap interval.

| Additional validation | Transfer | Requalified | Extra errors + correct | Error fraction among extra | Excess pp [95%] |
|---|---:|---:|---:|---:|---:|
| None | 644 / 145 (22.52%) | 580 / 115 (19.83%) | 30 + 34 | 46.88% | 4.17 [2.92, 5.42] |
| Common | 582 / 86 (14.78%) | 532 / 70 (13.16%) | 16 + 34 | 32.00% | 2.22 [1.39, 3.19] |
| Presence | 513 / 14 (2.73%) | 478 / 13 (2.72%) | 1 + 34 | 2.86% | 0.14 [0, 0.42] |
| Common + presence | 510 / 14 (2.75%) | 475 / 13 (2.74%) | 1 + 34 | 2.86% | 0.14 [0, 0.42] |
| Common + seven | 513 / 17 (3.31%) | 476 / 14 (2.94%) | 3 + 34 | 8.11% | 0.42 [0, 0.97] |

All three bounds reconciled. Common retains **16** marginal errors (bound 11–22) and **34** marginal correct admissions (33–34). Presence retains **1** marginal error (0–3). Common plus presence retains **6** hidden regressions (3–6) in the separate cross-reader comparison below.

* Without validation, the 30 errors comprised 27 nonvalue-only, two mixed and one wrong-value-only capture. Common retained 13 nonvalue-only, two mixed and one wrong-value-only. The seven-type overlay removed the 13, leaving two mixed Russian photos and the wrong-value-only Finnish photo. Full presence removed both mixed cases.
* Common removed 14 marginal errors relative to confidence alone, 1.94 pp [0.97, 2.92]. Common plus full presence removed 29, 4.03 pp [2.78, 5.28], or 96.7% of the original count. The paired attenuation is computed on shared resamples. All masks retained the same 34 marginal correct captures on 29 IDs.
* With common plus presence, transfer admitted 496 correct captures and requalification 462. Coverage fell from 70.83% to 65.97%. Requalification removed one error at a cost of 34 correct admissions. Under an illustrative additive loss, the harm per false admission would have to exceed 34 times the loss per correct rejection for requalification to improve this empirical trade-off. Operational costs were not measured. Common alone has an interval spanning the original 2 pp margin. Full presence leaves little support here for a large, general threshold effect.

## B. Reader replacement and workload

### Gate only

The first two columns give accepted / erroneous (coverage, accepted risk). New, resolved and persistent refer to the event accepted AND erroneous. Hidden means accepted by both with correctness changing from correct to erroneous. It is a subset of new. A resolution can result from rejection or correction.

| Mask | RapidOCR Latin v5 | PP-OCRv6 Medium | New / resolved / persistent | Hidden (IDs) | Decision flips |
|---|---:|---:|---:|---:|---:|
| No restriction | 720 / 260 (100%, 36.11%) | 720 / 220 (100%, 30.56%) | 8 / 48 / 212 | 8 (6) | 0 |
| Common | 558 / 102 (77.50%, 18.28%) | 597 / 100 (82.92%, 16.75%) | 13 / 15 / 87 | 7 (5) | 45 |
| Presence | 472 / 12 (65.56%, 2.54%) | 514 / 14 (71.39%, 2.72%) | 9 / 7 / 5 | 6 (4) | 48 |
| Common + presence | 468 / 12 (65.00%, 2.56%) | 511 / 14 (70.97%, 2.74%) | 9 / 7 / 5 | 6 (4) | 47 |
| Common + seven | 471 / 15 (65.42%, 3.18%) | 515 / 18 (71.53%, 3.50%) | 10 / 7 / 8 | 6 (4) | 48 |

Of 13 field regressions, six were wrong values, six missing and one abstention. Eleven field regressions passed both common gates (six wrong and five missing). Seven **captures** were hidden under common, comprising six wrong numbers and one missing expiry. The other field regressions occurred in captures that need not have been entirely correct before. Only the six wrong numbers passed both common-plus-presence gates. All six were wrong-value-only. Four were photos and two were scans.

Under common plus presence, correct admissions rose 456 to 497. Of nine new errors on seven IDs, six were hidden and three were previously rejected erroneous captures newly accepted. Of seven resolutions on six IDs, six were corrected and one was rejected. Five errors on three IDs persisted. Net change was +2/720 or +0.28 pp [−0.97, 1.53]. Accepted risk changed +0.18 pp [−1.59, 1.88]. These imprecise net changes coexist with real paired regressions. Reviewing only the 47 changed admission decisions would miss six of nine new errors. This assumes benchmark correctness is observable in review.

### Cutoffs combined with reader replacement

Each reader cell gives accepts / errors. The source always uses its own cutoff. Fixed uses the source cutoff on target. Specific uses the target cutoff on target. The final columns report new / resolved / persistent erroneous admissions (hidden subset of new). They compare different predictions.

| Mask | Source | Target fixed | Target specific | Fixed transitions | Specific transitions |
|---|---:|---:|---:|---:|---:|
| None | 593 / 177 | 644 / 145 | 580 / 115 | 34 / 66 / 111 (7) | 18 / 80 / 97 (7) |
| Common | 503 / 91 | 582 / 86 | 532 / 70 | 15 / 20 / 71 (6) | 10 / 31 / 60 (6) |
| Presence | 427 / 11 | 513 / 14 | 478 / 13 | 9 / 6 / 5 (5) | 8 / 6 / 5 (5) |
| Common + presence | 423 / 11 | 510 / 14 | 475 / 13 | 9 / 6 / 5 (5) | 8 / 6 / 5 (5) |
| Common + seven | 426 / 14 | 513 / 17 | 476 / 14 | 9 / 6 / 8 (5) | 8 / 8 / 6 (5) |

With the strong stack, changing the reader at fixed cutoff added 84 correct and three erroneous admissions (+0.42 pp error prevalence [−0.69, 1.53]). Reader-specific cutoffs added 50 correct and two erroneous (+0.28 pp [−0.69, 1.39]). The difference of those contrasts is the one same-target marginal error. In both swaps five hidden errors remained, all Spanish captures on three IDs. Six gate-only hidden regressions passed the requalified target cutoff. The source cutoff excluded one from the both-admitted comparison. The target cutoff removed none of the six.

### Matched acceptance budgets

Entries are source → target errors at the same number accepted. Each ranking uses the original salted tie order within its eligible pool. The capacity column gives the two finite-score maxima. A dash means infeasible for at least one reader. No rejected capture was added. New masked comparisons are point estimates.

| Mask | Capacity | 50% · 360 | 70% · 504 | 80% · 576 | 90% · 648 |
|---|---:|---:|---:|---:|---:|
| None | 720 / 720 | 83 → 59 | 141 → 92 | 171 → 114 | 209 → 148 |
| Common | 558 / 597 | 56 → 41 | 92 → 64 | — | — |
| Presence | 472 / 514 | 9 → 10 | — | — | — |
| Common + presence | 468 / 511 | 9 → 10 | — | — | — |
| Common + seven | 471 / 515 | 10 → 10 | — | — | — |

Only 9 of 20 comparisons were feasible. At 50% coverage the target advantage shrank from 24 fewer errors to 15 fewer under common, then reversed by one under full presence (2.50% → 2.78% accepted risk). A single event cannot establish superiority. At 70% the target could meet the strong budget alone but the incumbent could not. The original 57-error advantage at 80% does not transfer to an infeasible masked workload.

## C. Scientific quality and stop decision

| Risk | Assessment | Evidence and remaining limit |
|---|---|---|
| P0.1 Novelty | Still material | The scoped contribution is the measured separation of threshold-sensitive errors and persistent semantic regressions under the same contracts. No first-discovery, method or superiority claim. One related reader pair cannot establish generality. |
| P0.2 Baseline robustness | Exact-count gap resolved, scope limited | Strong comparisons replace the old bounds. They attenuate the primary effect and constrain workload. Presence relies on externally correct applicability and does not validate semantic binding. |
| P1.3 Error concentration | Quantified, still material | Estonian IDs and Russian internal passports contributed 22/30 unmasked and 15/16 common marginal errors. Five of six strong hidden errors were Spanish, with only one outside that type. The remaining marginal error was Finnish. Repeated captures supply only four IDs for six hidden events. |
| P1.5 Reproducibility | Local replay resolved, external verification open | Real Node CLI, original statistical replay and repeat masked replay passed. Independent offline checks matched 20 fixed and nine feasible matched tables. Restricted caches, original input access and separate inference replication remain limits. |
| P1.6 Significance | Reduced, bounded practical contribution accepted | Locked RQ2 is meaningful for confidence alone. Common plus presence attenuates it to one case. Hidden regressions justify checking unchanged admissions in this benchmark. No demonstrated population safety, cost advantage or production utility. |

No new study is opened. An independent, prelocked version-pair test of whether wrong-number regressions also escape requalification elsewhere would address a specific remaining uncertainty. No independent pair is supplied here. Recycling these exposed cases for algorithm selection would not resolve it. Frozen RQ1–RQ3, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain unchanged.
