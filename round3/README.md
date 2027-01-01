# Round 3 reproducibility

The starting revision is `b1e75c97c2dc26b08f152f4396fc828889ac71d2`. [Main paper](../manuscript_unified/Ekyc.pdf) and [supplement S41, pages 62–64](../manuscript_unified/supplementary/supplementary_results_ekyc.pdf) contain the changes. This analysis requires no network, OCR, GPU, raw images or new timing runs once dependencies are installed.

## Replay from a checkout

Use Python 3.12 and Poppler (pdfinfo and pdftotext). Run from the repository root.

~~~sh
python -m pip install -r round3/requirements.txt
python -B round3/test_validation.py
python -B round3/verify.py
~~~

The default check builds all five original deidentified CSVs in a temporary directory from existing repository rows. It runs the supplied Round 3 script, matches all 2,765 numeric leaves within absolute error strictly below 0.000001, compares 134 Boolean flags exactly, checks the summary CSV byte for byte, and independently checks the purge resampling, all 27 layout deletions, allocation and five candidate rows. Platform metadata can differ. The supplied summary has 109 data rows and covers phase 1A. The JSON contains the additional analyses. The log records an earlier execution. We replaced absolute directory prefixes in the log and script with relative defaults. The script's calculations are unchanged.

[INPUTS.sha256](INPUTS.sha256) contains the five original file hashes from the report. All five separately supplied originals matched those pins. The default check regenerates them byte for byte from the pinned sources, including CSV field order, anonymous group ordinals, empty image rows and CRLF line endings. To verify an existing export directly, use `python -B round3/verify.py --inputs DIRECTORY` to require all five names and hashes before replay. A missing input or hash mismatch fails this mode. The default run verifies the preserved input evidence and [Round 3 digests](SHA256SUMS) separately. Use `--static` for paper and hash checks alone.

### Input lineage

| Source | Repository rows | Interpretation |
|---|---|---|
| 03 | `revision13/{test,scene_groups}.json`, `antigravity_delta/data/width.jsonl`, `reviewer_artifact_v12/results/doc_scores.json`, frozen dimensions | Match 1,800 field positions, scene groups and nine layouts. Preserve pandas CSV parsing for floating-point score ties. |
| 04 | `antigravity_factorial/data/p0_factorial_records.jsonl` | Expand the four recorded conditions of 198 fields. Only the regression taxonomy audit uses cached error categories. |
| 05 | `antigravity_delta/data/extended.jsonl` | Preserve the 180 explicit `no_field` rows excluded from scoring. 3,885 annotations include 93 invalid and 70 outside fields. 1,379 images contribute 3,722 scored fields. |
| 06 | Frozen v11 deidentified score records inside the reviewer artifact | Preserve within-field equality and ordered cluster membership, without transcriptions. |
| 07 | All 14 frozen `round2/out/*.csv` files | Read 860 existing records. No Round 2 runner is invoked. |

### Interpretation and corrections

* **Scene overlap.** Exclude 481 test fields across 433 shared scenes. S33c separately removes 485 validation rows. At 50 reviews, forward and reverse observed gaps are 15.15 and 10.53 pp. The corresponding bootstrap means are 13.29 and 11.54 pp. [Tail diagnostics](out/tails.json) show strict and zero-inclusive summaries. Zero differences occur in 100 and 276 draws respectively. These are unadjusted descriptive summaries.
* **Layout and budget.** Delete each layout and rerank the other eight using both 20% and the fixed original review count. Deleting L4 removes 136 in-frame and 64 out-of-frame fields together. It cannot identify clipping as the cause. The pooled and quota comparisons at 99 reviews hold total workload constant.
* **Counting.** The supplied JSON key `small_to_medium_same_len_sub` tests equality of predicted lengths. Of 26 such changes, one is case-only. The repository classifier assigns 25 to the same-length substitution category and 14 have different lengths. Neither measure implies a particular minimum edit path. The MRZ planning MDE of 48.4 pp is the first passing 0.1 pp grid point above the continuous threshold of 48.33 pp.
* **Fusion decision.** The supplied script omits the cycle 2 implementation. We reconstruct equal-weight sums of average ranks and half-queue screens. The reconstructed methods reproduce every candidate cell. Across five dependent queues the largest combination total is 141 versus 152 for confidence and 156 for low entropy. A local gain against one comparator does not justify adopting the combination. Retain all negative outcomes.

### Simulation and release boundaries

[Power simulation](reproducibility/round3_results.json) uses 2,000 draws per cell with seed 20270303. The assumed ICC is for event occurrence. Conditional swaps are independent. Sparse scenarios can have degenerate standard errors. The script counts nonzero estimates with zero SE as rejections. With 304 and 450 independent templates the adverse scenario reaches only 58.55% and 72.90%. These are planning assumptions, not new physical validation or evidence of acceptance.

The previous reviewer ZIP, Figshare record, G4 blocks and human calibration status are unchanged. The Round 2 workflow remains available manually and on changes to its analysis or inputs. Round 3 CI checks the frozen Round 2 hashes and PDF assertions and replays only the new validation script.
