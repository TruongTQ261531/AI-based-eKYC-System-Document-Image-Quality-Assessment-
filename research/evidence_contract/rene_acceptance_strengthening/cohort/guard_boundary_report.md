# Guard screen

Prospective intervention **BLOCKED_INPUT** for the same enrollment and provenance requirements. The linked [results](../analysis/guard_boundary_results.csv) and [confusion table](../analysis/guard_confusion_matrix.csv) cover historical reader replacements only. The plot also shows only historical cases. Run analysis/sensitivity.py then cohort/plot.py.

Confidence stopped 33/80 and missed 5 of 38 degrading decisions. T4 stopped 38/80, missed 2 of 38, and made 2 false stops among 42 non-degrading decisions. These are dependent decisions. Stopped directions are not a measure of field coverage loss. The latter requires a candidate threshold and a no-stop counterfactual for each direction. Original cutoff coverage is reported in Table 3. Two of three near-band observations reuse the nested studio populations. All three point losses exceed five, yet every descriptive interval includes five. Specificity in this band is undefined. No same-family near-band conclusion follows.

For each panel, sample whole original clusters with replacement (5,000 multinomial replicates, seed 20261226), sharing weights across all directions and scores. Recompute unweighted field means within each replicate. Report paired percentile bounds, no joint coverage claim. Grouping uses observed point losses and does not alter the original guard. Rows refer to data reused from S11.
