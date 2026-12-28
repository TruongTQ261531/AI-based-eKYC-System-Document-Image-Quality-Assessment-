# When does a decrease warn of regression?

**POST_HOC_REANALYSIS**. We paired all exported fields using their masked field key within population. Only prediction-equivalence disagreements enter a review queue. The binary warning fires when candidate T4 headroom is strictly below incumbent T4 headroom. Its utility depends on workload as well as recall. Correctness defines outcomes after selection. Every changed error remains reviewable. Neither admission decisions nor capture-to-crop linkage enter this analysis.

## All twelve forward upgrades

The numerator of each recall is the number of correct-to-error transitions flagged. The workload denominator includes repairs and changes between errors. Brackets give pointwise 95% whole-cluster percentile limits, in percent.

| Panel | Upgrade | Recall count | Recall % | Precision % | Inspected | Positive clusters |
|---|---|---|---|---|---|---|
| TEST | 4→5 | 18/21 | 85.7 [66.7, 100] | 9.5 [5.0, 14.5] | 189/414 | 14 |
| TEST | 5→6 | 5/9 | 55.6 | 6.4 | 78/320 | 9 |
| TEST | 4→6 | 4/9 | 44.4 | 4.6 | 87/390 | 9 |
| PROSP | 4→5 | 30/35 | 85.7 [73.8, 95.5] | 14.9 [7.9, 23.7] | 201/406 | 16 |
| PROSP | 5→6 | 6/12 | 50.0 [16.7, 84.6] | 7.3 [1.8, 15.0] | 82/327 | 10 |
| PROSP | 4→6 | 5/9 | 55.6 | 5.1 | 99/374 | 7 |
| Shared | 4→5 | 7/7 | 100 | 35.0 | 20/132 | 7 |
| Shared | 5→6 | 1/5 | 20.0 | 50.0 | 2/17 | 4 |
| Shared | 4→6 | 1/3 | 33.3 | 10.0 | 10/129 | 2 |
| All | 4→5 | 10/10 | 100 | 29.4 [15.2, 45.7] | 34/165 | 10 |
| All | 5→6 | 2/7 | 28.6 | 40.0 | 5/45 | 6 |
| All | 4→6 | 1/3 | 33.3 | 7.7 | 13/166 | 2 |

All eight supplied adjacent-upgrade numerators and denominators agree after computation. The four 4→6 queues reveal missed regressions in every panel. Eight queues lack ten positive clusters. In All 4→5, every positive triggered a warning, so empirical recall replicates have no spread. We suppress that interval. [Draw counts and intervals](paired_headroom_bootstrap.json) include failed denominators even for unsupported comparisons. Among 5,000 paired PROSP replicates on the adjacent upgrades, the 4→5 minus 5→6 recall difference was +35.7 pp [−0.64, +71.43]. The data suggest migration dependence but leave its magnitude and even direction uncertain. [Joint contrasts](paired_headroom_directions.csv) use all source clusters in each panel. Nested studio panels and overlapping mobile templates cannot supply independent replications.

## Why warnings consume reviews

In PROSP 4→5 the flag selected 30/35 regressions, 22/101 repairs and 149/270 changed errors. Median old minus new T4 by outcome was +0.246, −0.081 and +0.013. For 5→6 it selected 6/12 regressions, 8/65 repairs and 68/250 changed errors, with medians +0.029, −0.271 and −0.056. Signed changes ranked regressions above repairs with tie-adjusted empirical probability 0.918 and 0.845. These two-class summaries omit a large group of changed errors and cannot stand in for queue performance. The [outcome table](paired_headroom_outcomes.csv) gives all counts, median, quartile limits and range.

At 201 reviews on PROSP 4→5, joint T4 retrieved 35 events, old confidence 32 and the binary rule 30. At 82 reviews on PROSP 5→6, these yielded 9, 11 and 6 events. Old confidence minus warning recall was +41.7 pp [−11.1, +81.8] on the latter queue. Reusing an observed workload for retrospective comparison does not identify the operational budget before running the warning. See [matched workloads](matched_budget_results.csv). Here lo and hi are pointwise percentile limits for ranker minus warning recall, in proportions. Unsupported ranking intervals are omitted and their draw counts are zero.

## Sensitivity and scope

The [fixed grid](paired_headroom_sensitivity.csv) retains unfavorable results. Counting ties adds five non-regressions in PROSP 5→6. Requiring a drop over 1e−12 removes one non-regression. Requiring over 0.10 leaves 4 true and 28 false alarms. Any nonzero absolute change flags 322/327, recovering all twelve while nearly exhausting the queue. T2 flags 5/12 at 65 reviews. Replacing the null-gated measure by the released pixel alternate preserved true-positive counts on the twelve directions and removed one false alarm each on TEST 4→5 and 5→6.

Cross-family directions differ sharply. On PROSP, v5 to EasyOCR captured all 233 regressions while inspecting 81.7% of disagreements. EasyOCR to v6 captured zero of one. These shifts in prior error rates and workload preclude generalizing from severe cross-family degradations to ordinary upgrades. [All forty directions](paired_headroom_results.csv) include even the one-event queue as descriptive evidence. Estimated workloads and ceilings assume one paired probe per disagreement and no cache.

Run `python -B paired_headroom_analysis.py --root BUNDLE --out OUTPUT` with the reviewer root containing `data/`. Add `--build` with LaTeX and TikZ available to produce the [plot](paired_headroom_figure.pdf). All comparisons follow the [protocol](paired_headroom_protocol.md).
