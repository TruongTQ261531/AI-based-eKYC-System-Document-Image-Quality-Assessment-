# How sample composition changes the result

**REPRODUCED** for the locked M20-CAP endpoint. **VERIFIED** for the arithmetic of the retrospective contrasts below. These checks reuse historical observations. All intervals are pointwise 95% unless marked simultaneous.

| Finding | Assessment | Scope |
|---|---|---|
| Additional errors per capture | Robust to the four interval methods at the observed mix | All four lower limits exceed 2 pp |
| Lower limit above 2 pp across mixes | Fragile | Fails for 1 of 10 single exclusions and 10 of 45 double exclusions |
| Photo versus scan contrast | Inconclusive | Paired difference +1.11 pp [−1.88, 4.11] |
| Standalone T4 versus confidence | Fragile adjusted decisions | Three of 20 AUROC comparisons change at .05 |
| Incremental T4 gain | Inconclusive on PROSP v5 to v6 | One extra hit, deletion range includes zero |
| Deployment weights and exact clip effects | BLOCKED_INPUT | Neither target frequencies nor a field-to-clip roster can be recovered from the released observations |

## Primary endpoint and composition

Use the frozen transfer and refit cutoffs 0.8693748584397717 and 0.9018063934947688 on identical v6 outputs, with no added masks. The joint cells give 64 additional admissions, 30 erroneous and 34 correct. The endpoint is extra erroneous admissions per capture. The separate six application cases play no role. The 30 events occurred on 30 different physical IDs. This identifies the ID mean difference distribution in each type with h events as h values of 0.5 and 36−h zeros. No specific ID assignments are inferred. Estonia contributed 14, Russia 8, Finland 7 and Greece 1. The other six types contributed zero. See [decomposition](type_contribution_decomposition.csv).

The sole locked calculation gives 30/720 or 4.17 pp [2.89, 5.45]. With k retained types and N IDs use weights n_j/N, variance sum of squared weights times sample variance of ID means divided by n_j, and N−k degrees of freedom. Apply the strict lower-limit criterion of 2 pp without changing cutoffs. The [10 single](leave_one_type_out.csv) and [45 double](leave_two_types_out.csv) exclusions are exhaustive. Every contrast was estimable.

| Excluded | IDs | Events / captures | Effect [95%] pp |
|---|---:|---:|---:|
| Estonia | 324 | 16/648 | 2.47 [1.37, 3.57] |
| Estonia and Finland | 288 | 9/576 | 1.56 [0.63, 2.49] |
| Estonia and Russia | 288 | 8/576 | 1.39 [0.50, 2.28] |
| Finland and Russia | 288 | 15/576 | 2.60 [1.53, 3.67] |

Every exclusion involving Estonia and the Finland–Russia pair fail the pointwise criterion. Only two point effects fall below 2 pp. The lower bound clears 2 pp in 9/10 and 35/45 cases. With separate Bonferroni simultaneous two-sided references for 10 and 45 comparisons (upper t quantile 1−.025/family size) these counts become 7 and 21. The overlapping deletions are diagnostics. These fractions cannot estimate prevalence across deployments.

[Bootstrap](cluster_bootstrap_results.csv) resamples intact physical IDs. Exact empirical percentiles use convolution of Binomial(n_j,h_j/n_j) counts within type, giving [2.92, 5.42] pp. Pooled ID draws use Binomial(360,30/360), giving [2.78, 5.69]. The [pooled delete-ID jackknife](threshold_intervals.csv) uses (N−1) times the mean squared deviation of deletion estimates and a t reference with 359 df, giving [2.73, 5.60]. Pooling allows type frequencies to vary. All calculations condition on frozen cutoffs. They cannot capture calibration error. Sparse strata with zero observed events contribute no empirical variance.

## Fixed-weight stress tests

[Scenarios](reweighting_scenarios.csv) use proportions except columns ending in pp. Observed and equal weights coincide by design. Assigning 20%, 30%, 50%, 60% or 80% total weight equally across the four event-bearing types splits the balance equally among the other six. Under a 5% to 15% per-type constraint, the 20% and 60% scenarios attain the minimum and maximum observed effects. They yield 2.08 [1.44, 2.72] and 6.25 [4.33, 8.17] pp with identical Kish effective ID counts of 308.6. The 80% scenario is more extreme. These limits reuse the stratified variance with fixed weights and 350 df. Outcome-driven choice of scenarios is exploratory and uncertainty excludes weight selection. The study enrolled equal type counts. Neither that design nor the archived qualification and score panels supply a deployment frequency survey. Population weighting requires independent target counts by type.

For each arm divide weighted erroneous admission prevalence by weighted coverage. The pooled observed risks are 145/644 and 115/580. Within-ID arm covariances are unavailable. Conservative fixed-weight limits use a bounded ID score, fraction erroneously admitted minus true risk times fraction admitted. Its weighted expectation is zero and each ID score lies in an interval of length one. Assuming independent IDs, inversion of the two-sided Hoeffding bound gives half-width sqrt(log(40)/(2 ESS)) divided by observed weighted coverage, clipped to feasible risks. ID ESS is the reciprocal of the sum of w_j²/n_j. Type ESS replaces n_j by one. The risk limits are per arm and conditional on treating the chosen weights as fixed.

## Acquisition and influence

[Photo and scan](capture_modality.csv) have one observation each per ID. Extra errors were 17/360 and 13/360, respectively. Different affected IDs imply 17 paired differences of +1, 13 of −1 and 330 zeros. Use the unstratified paired t reference on IDs because the type-by-modality table is missing.

[Field panels](modality_sensitivity.csv) retain separate acquisition and extraction procedures. Annotated mobile fields and detector-selected studio crops are unsuitable for a pooled causal contrast. [Overlap](population_overlap.csv) is based on released keys. TEST and PROSP share 33 template keys and no field keys. The v9 methods report 43% clip overlap. The export cannot verify clip or mobile physical-ID overlap, and distinct keys do not establish pixel independence. Shared is nested in All with 1,492 field keys and 319 physical IDs. The remaining 152 crops represent 85 IDs, including 76 in Shared. Physical-ID overlap with M20-CAP cannot be measured from this export.

[Template](template_sensitivity.csv) and [physical-ID](id_sensitivity.csv) deletions recompute disagreements, strict T4-drop warning recall and joint minus incumbent T4 recall at 20% of disagreements, nearest even with minimum one review and fractional tie credit. Empty recall indicates no regression denominator. Effective event counts are squared event totals divided by summed squared cluster event counts. On PROSP v5 to v6, 12 regressions involve ten templates (effective nine). Removing one template leaves nine or ten event clusters and a gain of 0 to 10 pp. For v4 to v5 the gain ranges from 5.71 to 17.14 pp. These ranges measure influence. They carry no confidence interpretation.

The score schema and gzip rows, aggregate exports and tracked history filenames reveal no field-to-clip key. [Clip bounds](clip_sensitivity.csv) assume every clip belongs to one template. Deleting a clip can remove at most the largest template hit count or the largest template miss count. Remove only those hits for a lower recall bound and only those misses for an upper bound. This relaxation bounds PROSP v5 to v6 warning recall at 40% to 60%. Exact deletions require a historical roster keyed to the released fields. Clips nested in templates and IDs nested in types supply no second crossed clustering dimension. No other crossed source identifier is available.

## Reader uncertainty

[AUROC sensitivity](statistical_sensitivity_v10.csv) reproduces archived paired percentile contrasts and recomputes delete-cluster jackknife t intervals and two-sided Holm adjustments over five readers within each panel. The historical bootstrap uses uncentered empirical sign tails. At .05 the adjusted comparisons change for Shared v6 (.0040 to .0696), All v6 (.0020 to .0775) and PROSP Tesseract (.0432 to .0696). Pointwise intervals can exclude zero even as adjusted decisions change. Only 14 and 33 IDs contain v6 errors in Shared and All. The four hybrid rows retain historical data only. Per-field hybrid scores are absent.

## Replay

From the reviewer root run `python -B scripts/composition.py --out replay`. Inputs are the threshold lock projection, SE08R and novelty aggregates, and deidentified field scores. The script reuses bundled threshold, headroom and alternative-inference functions. From this evidence directory run `python -B test_composition.py` for six checks including independent deletion arrays, paired modality reconstruction, v9 reader agreement and byte-identical CSV replay. No OCR execution is required.
