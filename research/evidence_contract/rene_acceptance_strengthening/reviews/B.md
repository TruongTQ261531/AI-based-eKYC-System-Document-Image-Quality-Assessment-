# Independent review B — Machine learning and computer vision

**Recommendation +1 Weak Accept. Confidence 4/5.** The score is simulated because the public EASE 2027 RENE criteria specify standards without a verified internal numeric scale. I reviewed v8, including the correction to RQ4 during this review. I did not rerun OCR.

## Summary

Holding v6 fixed isolates threshold reuse. Comparing accepted outputs exposes changed identifiers. Ranking disagreements tests which regressions a finite inspection budget will find. The strongest negative result is the substantial reduction in standalone v6 discrimination on a selected studio cohort. The value of additional candidate probes in mobile review remains unresolved.

## Strengths

- Required-field presence reduces the observed extra errors under threshold transfer from 30 to one while preserving 34 extra correct admissions.
- The queue retains disagreements where both readers fail. From the historical score export I independently reproduced the two mobile within-family examples. At 81 reviews, incumbent confidence, incumbent T4 and joint T4 retrieve 12, 24.33 and 28 of 35 regressions. At 65 reviews the corresponding numbers are 10, 8 and 9 of 12. Averaging boundary ties matters.
- S14 isolates a control requiring zero extra queries. The mask reconstruction in controls/cheap_baselines.py checks consistency across readers and invariance of gated confidence to unresolved assignments. It cannot validate the original image measurements.

## Major weaknesses and corrections

1. The six application regressions and the crop probe have different inputs and outputs. I ran analysis/s8_proxy.py against the historical scores and S8 CSV. Four rounded score components uniquely match each case within 1,492 Shared rows. Only cases 1, 2, 3 and 5 repeat a correct-to-incorrect transition. Case 4 becomes a wrong agreement and case 6 a correct agreement. The revised abstract and RQ4 address this important distinction. Preserve it throughout. Excluding case-only discrepancies leaves four application errors, but only three of these repeat as crop regressions. The export cannot establish identical wrong strings or detector-level causes.
2. Shared conditions on successful box matching and uses v6 geometry. Place the error count next to the main effect. I recomputed v6 AUROC with half credit for ties. Confidence and T4 yield 0.8614 and 0.6341 on Shared, with 18 errors across 14 IDs. Dropping each error-bearing ID in turn gives differences from −25.60 to −16.39 percentage points. The 152 additional crops contain 22 errors and yield 0.9713 and 0.9598. Report this descriptive sensitivity or the archived photo and scan strata. Mixing easy and hard crops changes the pairs entering AUROC. The nested population cannot independently validate the reversal.
3. Standalone T4 on mobile v6 has a positive but uncertain point difference. The hybrid is a separate score and its Shared loss has adjusted p = 0.1264. State a same-score comparison in the abstract. Differences in labels, geometry, script mix and devices preclude attributing the reversal to image quality alone.

## Minor weaknesses

- Define grayscale percentile contrast from codh_core.local_visual_features as (P95 − P5) / max(1, P95 + P5). Using conventional extrema could change classification. Replace the implication of strong character priors with the observed null-canvas agreements.
- In S3 specify the grid severities of one-third and two-thirds or quarters through one. Grid-Ex uses exact agreement. Fixed TTA uses mean normalized edit similarity. This distinction affects tie sizes.
- Tesseract invokes a fresh process per image and averages nonnegative word confidences divided by 100. Flag that cost in S9. Timeouts become empty outputs. Their frequency is unavailable from field scores.

## RENE criteria

**Novelty.** Moderate. Negative flips, selective prediction and perturbation testing have substantial precedents. The contribution lies in separating the candidate's incremental inspection yield from the incumbent's contribution and documenting where full-capture failures disappear during crop replay.

**Soundness.** The studio loss is empirically supported. Mobile v6 confidence and T4 independently reproduce at 0.9411 and 0.9591. Consistent with RENE guidance, the negative contribution should rest on demonstrated failures and the ranking loss. Sparse paired mobile comparisons cannot establish negligible incremental value.

**Significance.** Teams integrating readers can inspect changed values in still-accepted documents and compare ranking policies at their actual budget. Operational harm and total review time remain unmeasured.

**Verifiability and transparency.** Good for score-level reanalysis, partial for end-to-end claims. I checked the controls and queue scripts, the aggregate, and the historical crop, analysis and reader runners under novelty_expansion. The export lacks capture-to-role linkage, pixel statistics, raw probe strings and development distributions. Recomputing hybrid scores from scratch or measuring detector recall requires further inputs. Keep regenerated metrics distinct from copied aggregates.

**Presentation.** All four rendered figures were legible. The workflow and yield panels and S13–S14 improve on v7 by connecting acceptance to inspection budgets. Figure 1 places reference correctness upstream of the gate visually. Label it as a retrospective annotation so the gate cannot appear to use truth.

## Threats to validity

Template and video reuse restrict transportability. Batch-dependent padding and reader adapters can affect comparisons. Same-family changes also vary in model size and character sets. Lexical confusions cannot identify physical failure mechanisms. Timing samples cannot establish deployment throughput.

## Questions for the authors

1. Could a future controlled replay preserve role assignment and token boxes, then vary only the recognition model on each reader's geometry?
2. Are timeout counts or batch-invariance checks available for legacy runs?
3. Can S8 show crop transitions per row so the two different four-case subsets are distinguishable?

The bounded negative finding and practical validation lesson justify a weak positive recommendation. Sparse events, conditioned crop selection and incomplete capture-level replay limit broader maintenance claims.
