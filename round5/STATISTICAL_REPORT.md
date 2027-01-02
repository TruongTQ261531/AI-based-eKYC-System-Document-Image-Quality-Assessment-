# How much independent support do the regression counts provide?

Retrospective Small to Medium, frozen default width and C00 only. No transformed observations added. The first analysis unit is a field, not necessarily an independent document.

| Sample | R / all | Queue | Regressions / queue | Fixes | Both wrong / queue | Reviews | Confidence / Joint hits | Shared |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DocXPand | 83/1800 | 338 | 24.56% | 77 | 178/338 | 68 | 48 / 32 | 23 |
| MIDV C00 | 8/198 | 47 | 17.02% | 7 | 32/47 | 9 | 6 / 6 | 4 |

On DocXPand the recall gap is +19.28 pp. At 20% the scene-only range is [7.69, 29.49], layout-only [0.00, 29.41], and crossed [−4.00, 37.18]. The latter also spans zero at 68 fixed reviews [−2.67, 37.52]. Of 1,568 scenes, 206 span layouts. Drawing scene and layout multiplicities independently and multiplying at observed intersections varies both mixes without fabricating observations. The two-way range is a stress diagnostic. It cannot exclude a practical benefit prospectively, even though the observed lower endpoint exceeds −10 pp. Report layout coverage and test ranking with the release's actual queue composition.

83 distinct event scenes reduce to eight event-bearing layouts, with up to 23 events in one. The layout-cluster incidence variance ratio is 6.04 versus 0.99 for scenes. The resulting 298 layout-adjusted field equivalents describe prevalence precision only. S42 gives the formula. No conversion to independent errors or power is valid.

On MIDV, 33 physical IDs contributed six observations each in distinct clips. Seven IDs support the eight regressions. Exactly one of 495 within-ID pairs has two regressions. Restricting to the same ID and field key retains 124 pairs and that single joint occurrence. This descriptive comparison cannot separate field difficulty from capture dependence. Each method alone detects two events the other misses. Their zero recall difference has a resampling range of [−50.00, 42.86] pp. This is inconclusive. Maintain a paired regression ledger even when counts match.

Each diagnostic uses 10,000 draws including empty clusters, complete reranking and a fractional cutoff. S42 reports invalid draws, seeds and the two review rules. CLUSTER_DEPENDENCE.json provides input digests, anonymous cluster counts in sorted order, and unrounded results. No new timing, OCR, power simulation or external validation.
