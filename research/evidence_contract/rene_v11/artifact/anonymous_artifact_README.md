# Anonymous reviewer package v11

Use the extracted directory as the working directory. The analysis uses Python 3.12 with assertions enabled. The commands below use POSIX shell syntax. On Windows activate the environment with its Scripts directory. TeX is optional except for PDF rendering.

```sh
python -m venv ../review-env
. ../review-env/bin/activate
python -m pip install -r requirements.lock
python reproduce_all.py --build
```

Omit --build for a Python-only replay. Use reproduce_all.py --additions-only for the new analyses alone after verification. Outputs are written under results/. All figures are source-based. The four main figure sources are under figures/, the supplemental warning plot is under headroom/ and a diagnostic plot is under sensitivity/. Each subcommand runs in a separate process.

## Additional evidence and limits

- S15 compares the strict T4 drop rule across all twelve forward PP-OCR replacements with every disagreement eligible. The warning fraction fixes the matched review count in each draw. See headroom/paired_headroom_results.csv and matched_budget_results.csv. Precision and inspection intervals live in the first file. Family-specific and alternative checks are descriptive.
- S16 tests signature collisions and all feasible injective assignments. No independent key exists here. The separate marginal box has no matched v5 crop. The linkage test uses synthetic keys. Do not place private inputs in this directory.
- S17 reproduces the primary t interval from per-type aggregate frequencies, the bootstrap distribution and two conditional bounds. The check_only values in threshold/locked_inputs.json are used after estimation. Capture-level replay, development fitting and original ID order remain unavailable.
- S18 contrasts historical sign tails with a cluster jackknife. Adjusted decisions change for three standalone comparisons. The synthetic null check is only a software diagnostic.
- S19 models equal call costs with and without cached probes. The extended H11 guard replay also checks T2. Replaying anonymized outputs makes no new OCR calls. Use artifact_coverage_matrix.csv to distinguish release coverage from computation on the historical private sources.

The checks work offline after installation. The manifest lists the SHA-256 of each payload file except itself. Generated files go to results/. Repeating commands replaces these outputs. The archive includes no model binaries, input images, transcripts or historical raw timings. The offline command does not run inference.

## What can be checked

- **Level 1.** The smoke test runs the unit tests, verify_claims.py, reproduce_tables.py and reproduce_figures.py. It validates input hashes, strict JSON, the field schema, main population and latency counts, admission transitions and guard arithmetic. It regenerates the main replay and transfer numbers and H1c, H2 through H9, H13 and H14 from aggregate inputs. H1 and H12 are supplied counts and timings with arithmetic checks. The four plot value files must match exactly. Add --build for vector PDFs using pdfLaTeX with standalone, TikZ, Libertine and newtxmath. Use --exact on the same TeX installation for a byte comparison. Font and compiler versions can change PDF hashes.
- **Level 2.** reproduce_statistics.py first derives all 40 queues from 15,720 field-reader rows, then reads the archived fixed-budget result. It compares tree keys and integers exactly and floating values to absolute tolerance 1e-12. It reconstructs H7, H10, H11, queue priorities, cost bounds and score-backed controls including H14. New CSV comparisons use absolute and relative tolerance 1e-10. H13 uses the historical seven orderings. The expanded comparison adds candidate uncertainty. A missing cost per gain means no positive gain above 1e-8. Call ceilings do not measure wall time.
- **Level 3.** For the historical study, fresh inference is unavailable here. It requires authorized MIDV-500/2019 and MIDV-2020 sources, original splits, annotations, crop and capture mappings, extraction adapters, model files and runtime, preprocessing, development scores and a locked protocol. The sample export omits private text, pre-null headroom and the M20-CAP paired gate records. Acquiring the datasets alone cannot recreate the historical run. See artifact_coverage_matrix.csv for individual limits.

## H8 cross-check

The smoke test runs scripts/s8_proxy.py. The four rounded scores uniquely match six H8 descriptions to shared studio crop rows. The crop re-read shows four regressions, one unchanged wrong output and one unchanged correct output. None shows lower headroom. The six original cases concern the end-to-end system. Crop correctness is a different endpoint. The score match is a proxy and cannot identify the pipeline stage responsible. The script emits summary counts without any field linkage file.

## Interpretation

The v2 score export is unchanged. Field and cluster codes link readers and nested panels only. Prediction-equivalence labels identify disagreement without revealing text. M519 resamples template clusters and M20 resamples physical documents. The full studio panel contains the shared panel. The 5,000 paired bootstrap draws use seed 20261215 for the historical queue comparison, with ties averaged at 10%, 20% and 30%. The v2 reference retains diagnostics for sparse pairs. H7 suppresses intervals when either class has fewer than ten clusters. Intervals are unadjusted. Planning uses seed 20261226 and resamples all pilot templates. It supports design sensitivity only.

The strict aggregate projections keep null values and document reasons by path in data/*_reasons.json. Frozen CSVs under reference/ preserve legacy formatting. H5b collapse indicators mark undefined risks even when a placeholder reads zero. H6 nan denotes unavailable inference. Regenerated CSVs leave those cells blank. H8 null denotes unavailable incumbent information. Reference rows and original adjusted p values cannot establish independent replication. Consult the coverage matrix before interpreting a successful run.

### Influence and boundary checks

The statistics command also regenerates studio_influence.csv, guard_boundary_results.csv and guard_confusion_matrix.csv. The influence range deletes all crops of one error-bearing physical ID at a time. It is descriptive. The retrospective guard replay uses 5,000 shared multinomial cluster draws per panel, seed 20261226. Blank specificity means no non-degrading comparisons exist in the selected band. Counts for optical calls are ceilings. No independent cohort is included.

### Cost sensitivity added at review

S19a preserves eight full-queue orderings. S19b adds the matched incumbent T2 comparator with a paired template or physical-ID bootstrap at each budget. S19c compares 9 exhaustive policies and 15 policies including early stopping and shortlists. The 2k shortlist and descending upper-bound check were defined after outcomes were available. These scenarios measure potential query reductions under explicit assumptions, without timed service data. The score tables are cost_analysis/depth_matched.csv and cost_analysis/selective_probing.csv.

## Guide to this edition

Use Python 3.12, the pinned libraries and a TeX installation with pdflatex, standalone, TikZ, Libertine and newtx for rendering. Check the extracted payload with sha256sum -c MANIFEST.sha256 before running. The complete command at the top regenerates outputs and stops on discrepancies. The fast smoke_test.py skips resampling. No inference, private paths, training weights, new observations or raw transcriptions are needed. Do not use Python -O.

| Paper location | Reproduction path | Interpretation |
|---|---|---|
| Main Table 1 and S1–S4 | verify_claims.py, scripts/composition.py, scripts/extension.py | Population counts, shared sources and bounds. Historical configuration and extraction are documented inputs |
| Table 2 and S5–S7 | threshold/reproduce_locked_threshold.py and scripts/composition.py | Frequency reconstruction, exclusion and weight scenarios. No recalibration |
| Table 3 | scripts/transfer.py via reproduce_tables.py | Raw and guarded rows. H5 retains aligned policies |
| Table 4 and S12 | verify_claims.py and scripts/extension.py | Recorded times and modeled costs only |
| Figures 1–4 | reproduce_figures.py --build | Workflow, ranking, paired intervals, tie-averaged yield. The last two also use cost_analysis/depth_matched.csv |
| S8–S11 | scripts/extension.py and cost_analysis/decision_utility_analysis.py | Reranking and sensitivity, no prospective test |
| S13–S14 | linkage/verify_independent_linkage.py and scripts/plan_precision.py | Proxy and design scenarios, no empirical external cohort |
| S15–S19 | reproduce_all.py --additions-only --build | Also builds the S15 plot. Family and tie definitions are documented above |
| H1–H14 | reproduce_tables.py, reproduce_statistics.py and verify_claims.py | Use the historical S1–S14 filenames in the coverage matrix |

The S1–S14 filenames and the historical coverage rows refer to H1–H14 in the supplement. The v10 extension recomputes batch ranks without using the missing development scores. Streaming hybrid comparisons remain historical. See LICENSE.md for rights and restrictions. AI assistance covered implementation, checks, text and figures. It provided no experimental observations.

The post-review script scripts/guard_scoring.py combines six scoring conventions with 80 decisions. It holds every original guard decision fixed. Ignoring date-format errors is a sensitivity calculation and cannot establish that an alternative parser is correct. Check expected_outputs/guard_scoring.csv for the 480 rows.

## Additional experiments in S20–S22

* scripts/audit11.py recomputes all 622 historical influence checks and 138 exploratory jackknife contrasts. The unit is a whole template or physical ID. Each deletion reranks the remaining queue and recomputes the budget. The estimated standard error is the population standard deviation of the delete-one estimates times sqrt(m−1). Holm uses a two-sided t reference with m−1 degrees of freedom. Bonferroni intervals use the same reference. In a zero-variance cell the script conservatively assigns p=1 and the full parameter range. These diagnostics can be unstable for discrete top-k decisions.
* image_check/score.py verifies S21–S22 from per-field traces including the first transcription and the subsequent correction. For a separate, optional image-to-score replay see [image_check/README.md](image_check/README.md). Keep its virtual environment and private cache separate. Only the new control runs have per-observation times. Durations cannot be replayed exactly.
