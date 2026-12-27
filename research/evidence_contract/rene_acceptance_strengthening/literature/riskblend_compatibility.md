# RiskBlend and the OCR interface

**Case C for the released inputs.** The goal and event align closely. None of the four published-tool signals can be recovered faithfully. This finding concerns the anonymized five-reader export, without implying anything about private decoder internals.

Evidence includes the [v1 abstract, record 2608.27704](https://github.com/xmkxabc/InsightArxiv/blob/0c3669e3536a93f6f36748934ae78aca0d927354/data/2026-08-31.jsonl), the [laboratory repository](https://github.com/ST-Lab-Srinivasan/ML-Regression-Test-Prioritization/tree/b51482fc98982c2ade2ef9114ebc13f528a52cf5) and its [complete prioritizer](https://github.com/ST-Lab-Srinivasan/ML-Regression-Test-Prioritization/blob/b51482fc98982c2ade2ef9114ebc13f528a52cf5/riskblend/core.py). The package identifies itself as 0.1.0. The README separates the end-user implementation from the paper's evaluation. Equations below describe the inspected code. The paper PDF and appendix remain unverified.

| Signal | Source routine | Required information | Why the export falls short |
|---|---|---|---|
| History | _history_signal | Euclidean distance to nearest validation regression in a shared feature space | No separate feature and labeled historical regression bank |
| Prediction shift | _align_probabilities and _signals | Half the L1 distance between model probabilities aligned over the class union | Scalar confidence and an equivalence code cannot recover a distribution |
| Boundary shift | _confidence_margin | Absolute change in top-two margin | The runner-up score is missing and confidence need not be the top probability |
| Neighborhood | _neighborhood_signal | Changes in neighbor centroid and mean distance between the two training sets | No original version-specific reference sets or common feature representation |
| Fusion | fit_prioritize | Regression labels from a held-out updated training split. Signal weights are normalized squared validation APFD, with uniform fallback | No such training split. Test labels used for fitting would contaminate the audit |

The tool fits both classifiers and refits the new one after weighting. Explicit neural activations, embeddings and raw logits are unnecessary. The uniform fallback applies when validation yields no faults or effective weight, and still needs signal inputs. A missing validation set cannot demonstrate zero validation faults.

Even a perfect scalar maximum of 0.6 could describe (0.6, 0.4, 0) or (0.6, 0.2, 0.2). Their margins are 0.2 and 0.4, and their squared sums are 0.52 and 0.44. The latter are the scores sorted by [DeepGINI](https://github.com/deepgini/deepgini/blob/3a879b257c169b618dae12ef2e7ecdf3c9ff15a8/metrics.py). Assigning the residual mass to one invented alternative changes both rankings. No scalar transform recovers either method.

The [matrix](riskblend_compatibility_matrix.csv) comes from the schema of all 15,720 rows. Within-field prediction codes are comparable only within a field. Cluster identifiers serve inference only. A future faithful evaluation requires both labeled training tables with shared covariates and target labels, a consistent class vocabulary, fit-capable versioned probability estimators and a separate unlabeled query table. Original training resources and model identity would need provenance checks before interpreting a rerun as an OCR comparison.
