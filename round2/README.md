# Round 2 evidence for S40 and A6

This is a retrospective review of the caches at `fb5a212`. The new work uses no OCR inference. Point estimates from the initial review were known. [Protocol](PROTOCOL.md) and [input and result digests](SHA256SUMS) accompany the analyses.

## Reproduce

Use Python 3.12, NumPy 2.4.6, SciPy 1.17.1 and Poppler (`pdfinfo`, `pdftotext`) on Linux. Run `python -B round2/verify.py` at the checkout root. The check hashes the frozen inputs and outputs, regenerates 14 CSVs, verifies G4 receipts and 503 review weights per policy pass, runs unit tests, compares generated S40 with source and checks the two PDFs. Use a clean checkout with LF endings and enabled assertions.

For an optional metadata check with licensed DocXPand inputs, install the v12 image dependencies and Pillow, then run `python -B round2/geometry.py CACHE_ROOT`. The cache must contain the pinned test.json and front/0000.jpg through front/1799.jpg. The included dimensions are ordinal and padded width/height only. The routine checks the front digests and reads JPEG headers without OCR.

## Results and limits

| Check | Status | Interpretation |
|---|---|---|
| [Inventory](out/ledger.csv) and [extra-query rows](out/paid.csv) | PASS | The 17 settings in audit section 2.1 comprise 15 underlying queues plus two allocations of 99 reviews. For historical traceability only. Revised S40A in [Round 7](../round7/README.md) supersedes this selection. Among 34 extra-query comparisons, 13 lose, 4 tie and 17 gain relative to incumbent confidence. Five additional comparisons needed for the proposed denominator of 39 were unspecified. No independence or win probability is assumed. |
| [MRZ](out/mrz.csv) | PASS | 718/1,045 changes and 3/24 regressions. The other fields have 21/327 regressions. Layout sides differ in field availability. The extension has no ranking scores. |
| [Screening](out/queues.csv), [methods](out/methods.csv), [paired overlap](out/overlap.csv) | PASS | At 68 reviews, the half screen loses 6/83 and 20/77 at entry and retrieves 39 and 25. Confidence retrieves 48 and 27. At C11, Small and v5 incumbents retain the same 7 and 9 regression hits as full Joint T4. S19c gets 8 and 8. |
| [Bootstrap](out/bootstrap.csv) | PASS | 10,000 paired resamples in each direction or cell from 1,568 scenes or 33 IDs. All eight factorial cells are reported. Only Small to Medium C10 has ten or more affected IDs. Empty or underfilled draws are counted. Sparse ranges are diagnostics. |
| [Marginal admissions](out/marginal.csv), [odds](out/descriptive_odds.csv) | PASS | Refitting forfeits 34 correct admissions for 30 errors before validation and for one error after both checks. Fisher calculations ignore clustering and post-hoc type selection. They are arithmetic checks only. |
| [ICC](out/incidence.csv), [ROC](out/roc.csv), [planning](out/planning.csv) | PASS | Separate one-way incidence ICCs use all 1,800 fields. The paired ROC sensitivity uses centered placements, class-specific cluster corrections and a shared-ID covariance. Its p-values are unadjusted. The 24-event power calculation depends on assumed discordance. |
| [Projected widths](out/width_bands.csv) | Metadata PASS, contrast HOLD | All 1,800 are below 320. No Fisher test between width strata or attention attribution is possible. |
| Hybrid CPU | HOLD | At 101 reviews, full, half and S19c return exactly the same 25 regression hits. The half screen retains 252 vs 202 for S19c. The proposed three-way timing comparison omits this smaller screen. No time inferred from calls. |
| [Additional timing](out/g4_partial.csv) | INCOMPLETE | The [receipts and log](g4_partial.json) cover eight same-session blocks. Blocks 3 and 4 are missing. Four earlier-session blocks are excluded. The archived six-block snapshot is unchanged. S35 is primary. |
| Physical validation | BLOCKED | No local MIDV aggregate was supplied. No new physical cohort is verified. No 90-scene run, bulk download or 366-scene probing was performed. |

## Reading the tables

`Q` counts disagreements, `R` regressions, `F` fixes and `D` double failures. Recall and precision are proportions. Interval differences are percentage points. `45`, `5S`, `5M`, `SM` and `MS` identify old and new readers in order, where S and M are v6 Small and Medium. `J_CONF` is old confidence times one minus new confidence. S19c applies the confidence shortlist of size twice the review budget, including boundary ties, followed by joint T4. On both REUSE queues it reproduces the original shortlist hits and calls (27/4,212 and 9/3,380). Final fractional ties use expected inclusion, with independent tie breaks for paired intersections. Methods outside the selected inventory do not enter the 34 comparisons.

Call counts for factorial Joint T4 and its screens sum logged per-field calls. Other paid counts are ceilings under the indicated policy. Costs per net additional hit are omitted for nonpositive gains. The prior reviewer ZIP does not contain S40 or the new A6 receipts. Hosting is unchanged.
