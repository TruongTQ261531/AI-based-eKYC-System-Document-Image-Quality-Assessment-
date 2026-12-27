# Reviewer C — Statistics and reproducibility

Independent assessment of the v8 snapshot before author corrections. I used the EASE 2027 RENE call's empirical criteria and guidance on appropriate interpretation of negative results. I could not verify an official numerical recommendation scale. The recommendation below uses the simulated scale.

## Summary

A component replacement improved aggregate accuracy but introduced errors that survived validation. The authors also ask whether optical probes can rank errors and help reviewers find regressions within a fixed budget. The strongest negative evidence is a reversal in discrimination on studio v6. The value of adding candidate probes on mobile remains unresolved. The evidence supports investigating changed outputs under unchanged decisions.

## Strengths

- Comparing two thresholds on identical v6 predictions isolates the decision policy. The paper distinguishes the 30/720 excess from conditional error risks of 145/644 and 115/580. The subsequent validation replay changes the excess to 1/720 and preserves 34 additional correct admissions.
- The crop audit improves materially on v7. The earlier six-case description obscured how often the isolated reader reproduced the original error. The v8 distinction between six application failures and four reproduced crop failures changes how I interpret the probe.
- The queue includes double failures, averages ties at the budget boundary, and charges for probing the whole queue. The v5 to v6 example makes the practical difference between higher AP and fewer hits concrete.
- The manuscript distinguishes the adjusted AP analysis from exploratory recall intervals and acknowledges the dependence across panels. The artifact documents missing inputs and the conditions under which the pixel mask is identifiable.

## Major weaknesses and proposed corrections

1. **The primary interval cannot be checked from the supplied counts.** S1 gives 30 excess errors and the cluster interval, but the distribution of paired changes across IDs within types is missing. A per-type histogram of the number of additional erroneous admissions per ID (0, 1, 2), stratum sizes, estimator, degrees of freedom and weighting rule could support an independent check of the primary stratified interval without releasing transcripts. If recovery is infeasible, give the exact estimator and identify the primary interval as inherited in the manuscript. Retain the distinct limitation on replaying thresholds and gate assignments. The single-event replay interval deserves particular caution because the empirical bootstrap has only one contributing ID to resample.
2. **The effective error sample is much smaller than the headline crop count.** On v6 Shared I count 18 errors concentrated in 14 IDs among 1,492 crops. The discrimination reversal is large enough to matter, but precision and sensitivity to a few IDs are important. Report these support counts next to the estimate and consider reporting the range of paired AUROC differences after deleting one error-supporting ID at a time. All-1644 includes Shared and provides a sensitivity check on extraction. It cannot establish independent replication.
3. **The reported adjusted probabilities require careful interpretation.** Counting signs in uncentered bootstrap draws estimates tail areas. The plus-one correction alone gives no finite-sample null calibration for clustered, discrete ranking statistics. Holm correction also depends on individually valid tests. Emphasize estimates and intervals and identify the adjusted values as approximate within-family evidence. The many budgets, metrics, panels and contrasts afford no global family-wise guarantee. The reversal and concrete failures carry more evidentiary weight than the number of contrasts reaching a threshold.

## Minor weaknesses

- S11 still says 30 original evaluations in the main text. The current transfer table includes All-1644, giving 40. State 40 original and 40 additional decisions.
- The yield figure directs readers to S13 for paired uncertainty across two upgrades. Its printed interval table covers only v5 to v6. The S13 CSV contains point summaries. Also point to S7a for the focal v4 to v5 comparisons and the expanded regression_prioritization_comparison.csv for the remaining intervals.
- Document that the historical queue bootstrap samples clusters represented among disagreements. S10 uses all pilot templates. State the rounding rule for half-integer review budgets for implementations outside Python.
- In the companion coverage matrix, distinguish reproducing the main transfer table from recalculating thresholds. The underlying development scores are absent. Give reviewers a separate route to the v8 companion, since the historical link covers a different package.

## Novelty

The new knowledge concerns when a seemingly useful ranking signal fails at the application boundary and what a second set of probes adds at a fixed cost. S8 and S13 make this contribution clearer than v7. The revision reuses the same evaluation observations.

## Soundness

The pairing and clustering choices suit the main estimands. Only four of twelve within-family queues satisfy the support rule. In the prospective v5 to v6 queue one event changes recall by 8.33 points, and a gain of one hit over incumbent probing is compatible with substantial losses or gains under resampling. The text appropriately avoids equivalence claims. The planning calculation is conditional on pilot-like event clustering and a normal approximation. Under RENE, low power would be a weak basis for a negative claim. Here the studio reversal and application counterexamples provide a separate substantive finding.

## Significance

The most useful maintenance recommendation is to inspect changed identifiers among unchanged admissions. The cost comparison also gives a reason to benchmark the incumbent ordering at the actual inspection budget. The data do not identify an optimal deployment policy.

## Verifiability and transparency

I inspected the manuscript and supplement, the claim coverage matrix, field export, queue, control and planning code, S8 proxy, and the available author verification records. Using average ranks directly on the de-identified Shared rows, I obtained AUROCs 0.861375 and 0.634083 for v6 confidence and T4, respectively. I ran the S8 match check and obtained four crop regressions, one wrong agreement and one correct agreement across six unique matches. Running the planning code reproduced 304 templates, approximately 6,910 fields and 110.55 expected regressions. These were targeted checks. I did not independently complete the full 40-queue replay, rerun OCR, reconstruct historical adjusted tests or verify remote deposit access. Re-rendering a table from aggregates carries weaker assurance than recomputing it from paired scores.

## Presentation

The RQ structure and distinction between admissions, fields and crops are effective. The S11 denominator and S13 cross-reference above should be corrected. The abstract could identify the 1,492-crop Shared subset explicitly when quoting the 22.73-point loss.

## Threats to validity

Unique rounded score matches lack an independent capture key. Two full-capture discrepancies are case-only. A finding of zero decreases on four reproduced cases has no general sensitivity interpretation. Mobile templates recur, the studio populations are nested, and many reader pairs reuse the same predictions. Timing summaries reflect repeated measurements on one host. These limitations preclude treating the panels as independent replications or estimating production cost from query ceilings.

## Questions for authors

1. Can the locked per-type ID histograms and the exact variance calculation be recovered?
2. Does deleting any single error-bearing ID change the sign of the Shared v6 standalone contrast?
3. How can reviewers access the exact v8 companion alongside the historical deposit?

## Recommendation

**+1 Weak Accept** on the simulated scale. The large score-backed reversal, explicit application counterexamples and useful testing implications justify a positive recommendation. Missing support for independently verifying the locked interval and the exploratory nature of the sparse queue results limit its strength.

## Confidence

**Moderately high** for the score-backed comparisons and statistical critique. Confidence is lower for capture-level claims and historical inference that depend on unavailable inputs.
