# OCR replacement study · v12 review record

[Paper](../../../manuscript_v12/main.pdf) · [Supplement](../../../manuscript_v12/supplementary/supplementary_results.pdf) · [Review ZIP](artifact/reviewer_artifact_v12.zip) · [Replay guide](../../../reviewer_artifact_v12/README.md) · [Design](PROTOCOL.md) · [Execution record](receipts/design.json)

The design was committed at bbfcd2190fcdcb985585e8b899339255b68c88ca before inference. We used the complete eligible roster. This is an author-side lock. All effects below describe the observed fields. The archival results and the new comparison have different denominators and estimands.

## Primary result

On the DocXPand-25k synthetic recognition test fronts, exact document-number accuracy rose from 1,180/1,800 to 1,335/1,800 (+8.61 percentage points). There were 204 repairs and 49 regressions. All nine layout changes were positive. Removing any one layout left +6.0 to +9.625 points. Case and spacing insensitive scoring gave +8.50 points. The analysis retains 64 clipped fields and the low-performing layout. See [counts](../../../reviewer_artifact_v12/results/doc_summary.json) and [exposure audit](../../../reviewer_artifact_v12/results/exposure.json).

## Seven objections

| Question | Evidence added or checked | Residual constraint |
| --- | --- | --- |
| 1. Can reviewers run OCR? | S23–S26 expose image-to-score code, immutable sources and all three historical model/config digests. The [native reader check](../../../reviewer_artifact_v12/results/wrapper.json) agrees on correctness and confidence for 3,600 predictions. The numerical guard interruption at field 601 excluded zero fields. | Original gate development scores, historical application extraction and per-call timing traces remain unavailable. New calibration uses its own DEV fields. No repeat of P4. |
| 2. Was the studio difference caused by capture conditions? | [S23 paired MIDV](../../../reviewer_artifact_v12/results/midv_summary.json) holds ID fixed across scan/photo and two box rules. Both photo window errors disappear with detection. S25 varies cropping on 360 DocXPand fields, retaining 27 detector misses in the denominator. | The historical −22.73 pp contrast has only 18 errors on 14 IDs and adjusted jackknife p = 0.0696. It cannot identify a studio effect. |
| 3. Is the review comparison adequately powered? | The new queue has 49 regressions, reported separately from the 12 historical events. S25 reports every comparator under one fixed review budget. | Nine synthetic layouts do not meet the 304-template planning scenario for a 10 pp effect. Neither equivalence nor absence of an effect follows. |
| 4. Can the six capture errors be attributed? | Preserved the application gate audit separately from 30 cutoff transfer errors. New images are joined by source key and field before reading. [Private recovery tools](../rene_v11/local/README.md) remain available. | Historical independent links remain 0/6. No matching by scores or inferred stage attribution. |
| 5. Is the validation independent? | A separate publisher's benchmark supplies 1,800 distinct numbers. No overlap with its training or validation fronts by key, filename or number. | 1,472/1,568 scenes recur and original model training exposure is unknown. No independent physical ID cohort. M519-PROSP remains a reused panel. |
| 6. Are there competitive baselines? | [S25](../../../reviewer_artifact_v12/tables/dx-ranks.tex) includes CTC entropy, margin, minimum posterior and token Gini. Low incumbent entropy found 31 of 49 regressions, confidence 26 and joint T4 25 with 101 inspections of 503 disagreements. | These secondary comparisons are descriptive. Token Gini is a decoder adaptation. No original RiskBlend result or claim of T4 superiority. |
| 7. What changed and what is an error? | S25 gives a common-alphabet v3/v4 control (216 to 222 correct of 360), label sensitivity and crop controls. Keep the two case-only capture errors and 67/78 date-format cases explicit in prior analyses. | v5 Latin Mobile to v6 Medium changes the package including capacity and alphabet. An exact mismatch need not be a semantic failure. |

## Computation and release

The progressive scheduler used 9,418 versus 13,078 additional calls in trace replay with identical review weights on all 503 cases. A [nine-item live software check](../../../reviewer_artifact_v12/results/live_check.json) used 156 versus 234. Neither comparison measures elapsed time. See S26 for unequal reader costs.

Run the author checks from the [build instructions](../../../manuscript_v12/README.md). The [archive manifest](artifact/manifest.json) pins the review package. Public repository URLs identify authors. An anonymous download and its byte match are unverified. The review build is separate from main, historical editions, Figshare and submission.
