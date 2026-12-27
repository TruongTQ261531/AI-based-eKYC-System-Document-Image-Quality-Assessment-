# Independent review A — empirical software engineering

**Recommendation**  +1 Weak Accept on the simulated −3 to +3 scale. The public EASE 2027 RENE call specifies criteria without an internal scoring scale.
**Confidence**  High for the maintenance design and score-level findings, moderate for the capture replay. I reviewed the first v8 draft supplied for this round, before any corrections responding to this report.

## Summary

This is an empirical robustness study of a plausible release-testing heuristic. Can perturbing the input help identify regressions introduced by a replacement OCR component? The most useful evidence concerns failures that a test comparing admission decisions would overlook, the reduction in the apparent threshold-transfer penalty after enforcing field presence, and a reversal in ranking quality on studio crops. The mobile comparisons estimate how many regressions a reviewer could recover at a given budget. Their precision limits the conclusions about additional probing.

## Strengths

- The same-reader threshold comparison holds v6 outputs fixed. The separate cross-reader replay exposes a different failure mode. The paired counts make both comparisons useful for regression-test design.
- The observable disagreement queue preserves double failures. Excluding the 250 double failures from the prospective v5 to v6 queue would make the task unrealistically easy. I recomputed the 20% yields from the de-identified scores using the supplied tie handling. Incumbent confidence, incumbent T4 and joint T4 yield 10, 8 and 9 hits in 65 reviews. For v4 to v5 the corresponding expected hits are 12, 24.33 and 28 in 81 reviews.
- S11 extends the guard screen to reversed and omitted comparisons. Seven disagreements in the additional 40 decisions materially qualify the initial agreement. S13 charges the entire queue for ranking. S14 checks whether a cheap filter explains the signal.

## Major weaknesses and specific corrections

1. **The hidden capture failures and the crop responses require an explicit linkage check.** The abstract and RQ4 invite readers to infer that the wrong identifier itself remained stable on all six captures. In `novelty_expansion/analyze_confirmatory.py`, `evaluate_m20_end_to_end_and_se10` identifies failures using locked capture outputs but takes headroom and token confidence from separate crop reads. In `run_m20_confirmatory.py` the Shared crop uses a padded v6 box for both recognizers. I matched each hidden row of `S8_forensic_6_plus_1.csv` uniquely to a Shared field in `reviewer_artifact_v8/data/deidentified_field_scores_v2.jsonl.gz` by the two T4 scores and two native confidences rounded to four decimals. The crop correctness and prediction-equivalence flags show four correct-to-wrong transitions (rows 1, 2, 3 and 5), one agreement with both wrong (4), and one agreement with both correct (6). None of the six crop comparisons decreased in headroom, including one exact tie. Thus four of the six reproduce the direction of the regression on re-reading. Even those four do not prove string identity across pipelines. Report these counts in S8, document the matching procedure and distinguish the crop proxy in the abstract, results and conclusion. This also explains how six hidden capture regressions can coexist with only five total v5 to v6 Shared crop regressions.
2. **The observed impact under the realistic gate needs context.** The six examples show a blind spot in the test oracle. The net change in erroneous admissions is much less certain. The common-plus-presence comparison in `g13/extension/se_testing/SE08R_RESULTS.md` gives 9 new, 7 resolved, 5 persistent and a net change of +2/720 (+0.28 pp, descriptive interval −0.97 to +1.53). Include that balance beside the six failures in the main text. State whether the number of accepted captures with changed values is available. Without that denominator, the inspection burden of the proposed audit on accepted captures is unknown. The separate mobile crop queues cannot estimate it.
3. **A3 measures the gain of one specified ordering over one baseline.** The candidate output and confidence already exist when the queue is built. Comparing joint T4 to incumbent T4 leaves open whether a rule combining incumbent headroom with readily available confidence could achieve similar yield. Define the interpretation narrowly. A simple optional sensitivity check would replace candidate headroom in the product by candidate confidence, holding incumbent headroom fixed. Label any added comparison retrospective.

## Minor weaknesses

- In the transfer table footnote, restrict guard agreement to the 40 original decisions. The later 40 include seven disagreements.
- S1 panel B points the common quality/schema row to S8. S8 profiles selected errors after the additional presence requirement. Separate the policies and give the corresponding common-only counts or remove that pointer.
- The workflow figure draws a comparison to the reference upstream of the gate. Show the reference as an audit annotation outside the decision path so readers can see that validation requires no oracle.
- The S13 intervals cover several orderings within an exploratory analysis. The yield figure shows a subset. Make the link to S7a explicit for both upgrade directions, as the S13 typeset interval table covers only v5 to v6.

## RENE assessment and comparison with v7

| Dimension | Assessment of v8 | Change from v7 |
|---|---|---|
| Novelty | Moderate. Negative flips and perturbation consistency have precedents. The useful extension is their interaction with validation, component boundaries and finite inspection budgets. | Incremental. The main field, admission and studio findings already appear in v7. |
| Soundness and rigorousness | Good paired design and defensible controls. The scope of the six-case proxy claim needs correction. | Better controls and extraction sensitivity. Same underlying cohorts and dependence. |
| Significance and usefulness | Good. A team can test accepted value changes and count marginal discoveries at its actual budget. The value of deploying dual probing remains open. | The yield figure and S13 make the decision easier to evaluate. |
| Verifiability and transparency | Good for disagreement ranking, limited for locked calibration, gate reconstruction and full extraction. I inspected the companion coverage matrix, queue implementation and released scores. | Better score-level traceability. The capture-level inputs remain unavailable. |
| Presentation | The four rendered figures separate admission changes, ranking, paired differences and practical yield well. The manuscript handles many distinct endpoints. | Clearer operational emphasis. The abstract loses v7's useful 30-to-one threshold comparison. |
| Interpretation of negative findings | Suitable for RENE. The v6 studio reversal (−22.73 pp on Shared and −11.17 pp on All) and observed admission failures provide substantive evidence. Wide incremental-yield intervals cannot establish equivalence. | S14 further tests the inexpensive-filter explanation. The limits of the mobile comparison remain. |

## Threats to validity

**Construct.** A correct reference is assumed available on inspection. Case sensitivity may matter differently in a real identifier contract. Fresh crop readings measure a different stage from the application output.
**Internal.** Studio eligibility depends on runtime detections. Geometry favors v6 when boxes match. The analysis cannot isolate recognition from changes in field selection.
**External.** The six hidden events span four IDs and five events are Spanish. Mobile samples share templates and clips, and the studio populations overlap. No independent deployment replication follows from the additional directed pairs.
**Conclusion.** Ten regression-supporting templates in the prospective v5 to v6 comparison make one hit worth 8.33 points of recall. The 304-template planning scenario depends on those pilot rates. The small near-boundary sample cannot establish reliable guard behavior.

## Questions for the authors

1. Can the original capture and crop records verify the four matching regression directions and identify whether the actual emitted strings also match?
2. How many captures accepted by both versions changed at least one normalized field under each validation policy? If unavailable, can that limit on audit cost be made explicit?
3. Would a team using these checks know the applicable document type independently of the reader, and how would it handle an unknown type?

My recommendation rests on the documented admission failures and ranking reversal. The unresolved mobile gain is a secondary finding. The correction to the capture-versus-crop interpretation is important for publication.
