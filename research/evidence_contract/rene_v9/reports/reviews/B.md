# Reviewer B — ML testing and OCR

## 1. Summary

The paper evaluates optical perturbation stability as a signal for testing OCR replacements. RQ1 separates changing a threshold on fixed predictions from changing the reader. RQ2 studies correctness ranking and transfer, RQ3 studies regression retrieval, and RQ4 examines failure cases, refinements and costs. The most persuasive negative finding is specific. On Shared, v6 headroom discriminates correct from incorrect readings substantially worse than native confidence. A second useful observation is that a stable admission decision can hide an incorrect identifier. How much probing the candidate adds at a fixed inspection budget remains open.

## 2. Strengths

- The disagreement queue retains changes between incorrect outputs. These account for 250 of 327 mobile v5→v6 disagreements. Excluding them would give an engineer an unrealistic oracle.
- Paired comparisons, expected yield within ties, incumbent-only controls, explicit abstention counts and the separation of AP from early retrieval are strong design choices. The authors report positive results that challenge a simple negative narrative.
- Tables S15–S18 make the workload, linkage ambiguity, threshold reconstruction and dependence on the inference method unusually visible. The manuscript explicitly declines to infer equivalence.

## 3. Major weaknesses

**A feasible omitted baseline changes the economic recommendation.** I independently grouped the released `data/deidentified_field_scores_v2.jsonl.gz` by field within M519-PROSP, filtered unequal prediction groups and scored incumbent-correct/candidate-incorrect outcomes. I reproduced the 20% incumbent-confidence and joint T4 hits of 12 and 28 for v4→v5 and 10 and 9 for v5→v6. But `scripts/queue.py` includes incumbent-only T4 and omits incumbent-only T2, even though the T2 scores are in every row. This matters to S13 and S19.

For v4→v5, ordering by descending incumbent T2 puts 23 regressions in the first 80 fields, then one regression in a two-way tie for the last slot, giving 23.5 expected hits. The uncached ceiling is 406 × 7 = 2,842 calls. At a price of 0.0028 in S19 units, expected hits less call cost are 15.54 for incumbent T2, 12.08 for joint T2 and 12 for confidence. Under the published ceiling model, incumbent T2 beats both from just above 4.5/2,842 to just below 11.5/2,842. The stated pairwise break-even is correct, but the implied choice among strategies changes. On v5→v6 incumbent T2 gets nine hits at 65 reviews, matching joint T4 and beating incumbent T4 by one. Add this control throughout, including paired joint T2 versus incumbent T2 uncertainty and the cached case. This is a retrospective sensitivity check.

**The three optical endpoints only partially answer the same maintenance question.** AUROC uses every crop, the strict-drop warning uses disagreements, and the joint product can rank a case highly even when headroom rises. The application endpoint also includes extraction and gates. A 22.73-point deficit for studio v6 cannot establish poor regression retrieval. In S15 the directly relevant Shared queue contains 17 disagreements and five regressions on four IDs. The strict warning catches one. This is useful direct evidence without any score linkage. Lead with it. S8 and S16 can illustrate possible overlap, but two of six putative matches have no crop regression. The conclusion of the discussion calls four errors “reproduced” despite zero independently verified links (`linkage/LINKAGE_REPORT.md`). The application-level yield of the proposed ranking among unchanged admissions is unknown.

**OCR comparability and causal interpretation are limited.** Mobile crops use annotated boxes and normalized exact matching. Studio crops use runtime detections, favor the v6 box on overlap, and apply date parsing and identifier-specific whitespace rules. Stability itself uses normalized text before these semantic operations. A format change can alter measured fragility without altering the scored field. The 67 date-format cases among 78 stable v4 errors make this concern material. Mobile v5 and v6 score 48% and 55.1% on PROSP versus 98.7% and 98.8% on Shared (`sensitivity/field_selection_sensitivity.csv`). A different error mix is plausible. Report role-stratified or common-scoring results if recoverable. Otherwise treat these as distinct benchmark observations. Grid-Ex also changes both the sampling schedule and the similarity statistic relative to interpolated T4, so their comparison cannot isolate adaptivity.

**Independent support for the central budget comparison is thin.** Only four of twelve forward same-family comparisons support intervals. The other supported directions include severe downgrades that deployment guards would stop. The two mobile samples share templates and 43% of clips, the studio panels are nested, and the external validation report records zero new observations. The evidence supports case-specific counterexamples. It provides little basis for forecasting whether the second reader will pay off on the next upgrade.

## 4. Minor weaknesses

- Describe the exact model identifiers, decoder settings, score aggregation and character dictionaries needed to interpret v5 Latin Mobile versus v6 Medium. An upgrade changes multiple components here.
- State whether realistic deployments know the document type independently of OCR. The presence gate depends on it.
- Explain the choice of 20% as a decision point and the calibration of −0.02 for both guards on differently scaled scores. S11 includes no near-boundary non-degradations.

## 5. Soundness

The locked RQ1 estimate has a clear denominator, paired design and practical margin. The frequency reconstruction in S17 checks the conditional calculation. The decline from 30 extra errors to one after gates is descriptive and depends on the cached replay. For RQ2, the historical uncentered bootstrap sign tails are approximate. The Shared v6 Holm result moves from .0040 to about .070 in S18, though both pointwise intervals are negative. The positive mobile v6 point estimate also has a jackknife interval spanning zero. There is no demonstrated mobile-to-studio interaction. The narrow Holm families leave selection across metrics, panels and contrasts exploratory.

For RQ3, ten event-bearing templates and twelve v5→v6 events yield an A3 interval of −15.8 to +28.6 points. The 304-template estimate in S10 and `scripts/power.py` extrapolates pilot variance with inverse-square-root scaling. It does not validate present power or guarantee coverage for a discrete ranking statistic. One additional event changes recall by 8.3 points here. The paper correctly treats the result as unresolved.

## 6. Significance and RENE fit

The official EASE 2027 RENE call welcomes informative reversals and warns against negative conclusions driven by low power. SE for AI release testing fits. The studio loss and six gate-bypassed changes are useful boundary cases. The strongest practical lesson is to check changed accepted values against independent references. The equal-hit utility treats a case-only change like a digit error and assumes perfect review. No human review costs were measured. A general economic recommendation would be premature.

## 7. Novelty

The gap relative to negative flips, augmentation consensus and disagreement sampling is credible for black-box OCR under an explicit inspection budget. Holding the queue fixed while varying access to the candidate is the most original part. A stable wrong prediction is already plausible. The paper should make clear why optical fragility should predict a decoder replacement error in particular, and which existing expectation the observed reversal limits.

## 8. Verifiability

I inspected the main source and PDF, supplement including S3–S5 and S10–S19, artifact README, `src/codh_core.py`, queue and power code, released scores, paired headroom CSV, and the v9 linkage, inference, cost and external validation reports. My independent checks covered selected queue results, not fresh OCR or the full build. The artifact supports meaningful score-level scrutiny. It cannot refit thresholds, reconstruct all development CDFs, verify field normalization against text, or independently pair application records to crops. Aggregate consistency checks provide weaker evidence for those claims. Document which unavailable inputs were lost and which are withheld, and archive the v9 package anonymously with the submission. The cited Figshare link concerns an older analysis.

## 9. Presentation and compliance

The four RQs are readable, but RQ2 combines several estimands and RQ4 spans unrelated ablations and timing. Distinguish field correctness, queue retrieval and admission failures prominently in the abstract. I found the requested anonymous ACM review class, conference information and AI disclosure. The local PDF has 11 pages with references on page 11, consistent with the 10-page main-text limit plus reference allowance. I did not verify anonymity of remote links or submission-system attachments. The supplement should remain separate from the main PDF.

## 10. Questions for the authors

1. How do S13 and S19 change with incumbent T2 and a same-depth incremental comparison?
2. Can the application logs supply the denominator of accepted captures with changed values, even if crop correspondence remains unavailable?
3. How much of the observed stability loss disappears if transformations are scored after the same role-specific normalization used for correctness?
4. Can you exploit the bound that the joint score never exceeds incumbent headroom? Probe candidates in descending incumbent order until the next bound is strictly below the current kth joint score, retaining ties. On the exported PROSP scores I count only 214 of 406 candidates requiring T2 evaluation for v4→v5 at 81 reviews, and 125 of 327 requiring T4 for v5→v6 at 65. These are score-based counts, not runtime measurements.

## 11. Recommendation

**−1, Weak Reject** on the simulated −3 Strong Reject to +3 Strong Accept scale with 0 Borderline. The omitted comparator materially changes a decision-facing result, and the strongest reversal is one step removed from the stated regression-testing problem.

## 12. Confidence

**4/5.** High for the queue and cost calculations, lower for OCR provenance and historical preprocessing.

## 13. What would change my recommendation

Recompute the trade-off with incumbent T2, report the paired same-depth gains and separate full-queue ceilings from attainable fixed-budget costs. Center the negative contribution on the directly observed crop warning failures and standalone ranking loss, keeping proxy-linked examples explicitly illustrative. A narrower paper with those corrections could merit acceptance without a new cohort. Claims about incremental yield across future upgrades would require independent, adequately supported comparisons.
