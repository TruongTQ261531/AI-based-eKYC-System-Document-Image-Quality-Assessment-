# Reviewer C — Statistics and reproducibility

## 1. Summary

The paper asks whether optical stability exposes errors after replacing an OCR component. RQ1 distinguishes a threshold change on fixed predictions from a reader replacement. RQ2 evaluates ranking and transfer, RQ3 prioritizes disagreements for review, and RQ4 investigates missed errors and costs. The most compelling results are the failures that survive unchanged admission decisions and the observed studio ranking reversal. Evidence for an incremental benefit from probing the candidate remains inconclusive.

## 2. Strengths

- The research gap is concrete. Given a fixed queue and number of human checks, how much does a second set of probes buy? Keeping double failures in the queue, averaging ties, pairing rankings and charging for the entire queue are appropriate.
- S17 recovers the locked interval from genuine sufficient statistics. The 30 affected IDs each contribute one half. Counts of 14, 7, 1 and 8 across the four affected types yield 4.167 pp with SE 0.651 pp. The primary lower endpoint of 2.885 pp exceeds the specified 2 pp margin.
- The manuscript discloses overlap, missing inputs, score-based linkage and the dependence of adjusted conclusions on the inference method. The artifact makes numerous secondary analyses open to independent challenge.

## 3. Major weaknesses

**A missing, feasible baseline changes the cost decision.** S19's eight orderings include old T4 and joint T2 but omit old T2. This matters directly to RQ3. I independently grouped `data/deidentified_field_scores_v2.jsonl.gz` by field on M519-PROSP, filtered unequal prediction groups, ranked descending incumbent `h_opt_t2`, and counted incumbent-correct disagreements with fractional boundary ties. On v4→v5 the first 80 contain 23 regressions and the two tied for slot 81 contain one. Old T2 therefore yields **23.5 hits at 2,842 calls** under the paper's ceiling model. At a no-cache price of 0.002 per call, net utility is 17.816 versus 16.632 for joint T2, 13.78 for old T4 and 12 for old confidence. Including this one strategy changes the optimal switch points to 4.5/2,842 and 11.5/2,842. The quoted 16/5,684 remains correct for the pairwise comparison with confidence. On v5→v6 old T2 finds nine at 65 reviews, compared with eight for joint T2 and nine for joint T4. Add paired T2 incremental comparisons, uncertainty and revised price ranges. This requires no additional OCR.

**Inference does not resolve the central incremental question.** Only four of twelve same-family comparisons support intervals. PROSP v5→v6 has 12 regressions on ten templates. The A3 interval of −15.8 to +28.6 pp admits substantial harm and benefit. S10's 304-template scenario is a useful design illustration, highly dependent on the pilot mix. The evidence-contract planning CSV gives a minimum detectable effect near 30 pp at 33 templates under that model. The ten-cluster screen cannot confer power. A count of intervals excluding zero across related budgets and panels cannot establish absence. The paper largely acknowledges this. For RENE, center the demonstrated failures and treat incremental yield as exploratory throughout.

**Historical significance is fragile.** The two-sided tail of an uncentered bootstrap distribution can summarize uncertainty, but its finite-draw correction does not validate null calibration. Holm within reader families leaves selection across metrics and named contrasts exposed. S18 changes three of twenty adjusted decisions. For Shared v6 only 14 IDs support errors, and the adjusted value moves from .004 to .070. All includes Shared. A jackknife using all cluster degrees of freedom also deserves caution with so few event clusters. The synthetic 22/500 test in the clean log checks one design. It does not address sparse, heterogeneous errors or selection. Reserve formal primary inference for the locked endpoint, report other effects with their uncertainty and qualify claims of significant grid or hybrid gains. The absent development distributions and hybrid outputs prevent analogous checks of a prominent positive result.

**The bridge from application failure to crop failure remains uncertain.** S16's confidence-only matches at three and four decimals are reassuring. They cannot verify correspondence, crop ownership or processing stage. At two decimals that analysis allows zero to four drops. The discussion's “four reproduced crop errors” overstates this evidence. The aggregate admission replay and isolated crop outcomes should stand separately unless a private keyed cross-check is possible.

## 4. Minor weaknesses

- Explain the operational basis of the 2 pp margin and the 20% review budget. S19 assumes equal call prices although S12 reports very different reader times.
- Explicitly identify the primary interval as conditional on frozen cutoffs and the sampled type mix. It excludes uncertainty from fitting on 100 captures. Distinguish rerunning arithmetic from independently observing the same effect.
- The isolated study uses a stricter case rule than some applications may require. Give the case-insensitive sensitivity alongside the first report of six failures.

## 5. Soundness

The paired threshold estimand, typed strata, and distinction between erroneous admissions per capture and risk among admissions are sound. Internal validity is limited by preferential use of v6 boxes, source overlap, and inaccessible calibration records. Construct validity depends on normalization, externally supplied roles and exact transcription. External validity extends mainly to these mock documents, devices and readers. The timing evidence excludes parts of the pipeline. Conclusion validity is strongest for the conditional threshold result and descriptive counterexamples. Neither a causal explanation of the studio reversal nor reliable detection near the guard boundary follows.

## 6. Significance

Checking accepted values as well as decisions is useful release guidance. The reduction from 30 excess errors to one after validation changes the practical relevance of recalibration, especially alongside 34 correct admissions lost. No measured inspection prices, downstream losses or human review times support a universal recommendation. The guard's near-boundary sample contains only three losses, all above the cutoff.

## 7. Novelty and RENE fit

Negative flips and uncertainty ranking are established. The novel contribution is connecting black-box replacement, unchanged application decisions and review yield at a real query cost. The RENE call welcomes robustness limits and consequential reversals. The observed failures fit that remit. Limited power for incremental yield alone would be inadequate. This is an extension and sensitivity study with historical data, without independent replication.

## 8. Verifiability and transparency

I examined `manuscript_v9/main.tex`, the supplement including S7, S10 and S15–S19, the artifact README, coverage matrix, score export, reference costs, `headroom/paired_headroom_analysis.py`, `statistical_robustness/alternative_inference.py`, `cost_analysis/decision_utility_analysis.py`, and threshold inputs. I also checked the v9 evidence-contract threshold, linkage, statistical robustness and external validation reports and planning scenarios. The latter report records zero new observations.

The supplied clean ZIP run in `/workspace/isolated.log` ends successfully, with zero maximum difference over 2,640 numeric cells, checks of 34 tables, summaries and TeX inputs, and figure builds. This is strong computational verification of supported outputs. Aggregate checks for admissions, historical tests and timing have narrower scope. The package cannot audit original calibration ties, refit the hybrid, replay captures or repeat inference. Explain why each key item is unavailable and preserve the v9 package at an anonymous durable location. The cited historical archive alone cannot provide these analyses.

## 9. Presentation and compliance

The four RQs are intelligible, though the many secondary analyses dilute the main result. Surface the matched-depth control and separate evidence by endpoint. Against `/workspace/cfp`, the anonymous ACM review class, conference metadata, AI disclosure and reported 11-page build with references beginning on page 10 appear consistent. The supplementary PDF should remain separate. The build receipt indicates review status. I did not verify the external archive's anonymity or submission-system availability.

## 10. Questions for the authors

1. How do T2-versus-old-T2 paired differences and optimal price intervals change across both mobile queues and budgets?
2. Can you provide pseudonymous hybrid scores, development ECDFs or an independently checked aggregate keyed linkage result?
3. Which result would justify changing release practice if all exploratory adjusted significance labels were removed?

## 11. Recommendation

**−1, Weak Reject** on the simulated −3 Strong Reject to +3 Strong Accept scale with 0 Borderline. The omitted baseline materially changes a practical decision. The strongest verifiable evidence supports a narrower contribution than the combined inference and utility narrative.

## 12. Confidence

**4/5.** I independently checked the omitted baseline against released scores and examined the inference and utility code. I could not inspect private source captures or repeat historical OCR.

## 13. What would change my recommendation

Add the incumbent-only T2 comparison and revise S19. Anchor the RENE contribution in observed reversals and unchanged admissions, keep the score linkage explicitly provisional, and present reader significance as method-sensitive exploratory evidence. A reproducible hybrid comparison or a private keyed linkage audit would further strengthen the case. A new cohort is needed for a strong general claim about incremental yield, but a well-supported narrower failure study could merit acceptance without it.
