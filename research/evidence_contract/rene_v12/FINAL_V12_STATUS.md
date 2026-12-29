# OCR replacement study · v12 review record

[Paper](../../../manuscript_v12/main.pdf) · [Supplement](../../../manuscript_v12/supplementary/supplementary_results.pdf) · [Review ZIP](artifact/reviewer_artifact_v12.zip) · [Replay guide](../../../reviewer_artifact_v12/README.md) · [Design](PROTOCOL.md) · [Execution record](receipts/design.json)

The design was committed at bbfcd2190fcdcb985585e8b899339255b68c88ca before inference. We used the complete eligible roster. This is an author-side lock. All effects below describe the observed fields. The archival results and the new comparison have different denominators and estimands.

## Review revision and delivery

The [review handoff](artifact/anonymous_supplement.zip) contains the exact frozen [S1–S28 archive](artifact/reviewer_artifact_v12.zip), the companion PDF, the 19-source screening records and the exploratory [S29 materials](doc45/). The [receipt](artifact/review_handoff.json) keeps verification of local files separate from anonymous hosting. The original archive downloaded from the author repository at 724e282 matched SHA-256 009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5. A clean extracted replay passed 58 tests. The recursive scan covered 225 payload files. No author repository link belongs in the submission. Anonymous hosting remains unverified. No submission or public DOI was created.

All main and companion figures and tables label the second mobile sample M519-REUSE. Historical keys remain intact in machine-readable data. The paper distinguishes single-field means of 12.58 and 14.16 times the respective base latencies from the ceiling of 26 extra calls per disagreement. Sparse events limit inference. They do not establish equivalence or an economic break-even point.

### Exploratory extension on existing inputs

The plan at 0be398e fixed the v4 to v5 comparison after the original study. We reread all 1,800 DocXPand test fronts. All v5 correctness flags and five decoder or confidence measures per field agreed with S24. At 103 inspections of 517 disagreements, low v4 entropy retrieved 45 of 84 regressions, confidence 44, incumbent T4 26 and joint T4 26. Both inexpensive signals exceeded joint T4 on all nine leave-one-layout-out queues. The rank order between entropy and confidence varied. Joint T4 minus confidence was +45.7 pp on the historical mobile comparison and −21.4 pp here. The historical v4 bytes are not independently verified. No causal dataset effect or independent physical validation follows.

### Physical benchmark gap

The bounded screen documented 12 ineligible sources and seven missing essential evidence. The new synthetic analysis does not add mobile regressions or independent templates. S14 and the discussion specify what a future release needs for a defensible external test.

## Primary result

On the DocXPand-25k synthetic recognition test fronts, exact document-number accuracy rose from 1,180/1,800 to 1,335/1,800 (+8.61 percentage points). There were 204 repairs and 49 regressions. All nine layout changes were positive. Removing any one layout left +6.0 to +9.625 points. Case and spacing insensitive scoring gave +8.50 points. The analysis retains 64 clipped fields and the low-performing layout. See [counts](../../../reviewer_artifact_v12/results/doc_summary.json) and [exposure audit](../../../reviewer_artifact_v12/results/exposure.json).

## Seven objections

| Question | Evidence added or checked | Residual constraint |
| --- | --- | --- |
| 1. Can reviewers run OCR? | S28 adds the completed private crop replay. S23–S26 expose image-to-score code, immutable sources and all three historical model/config digests. The [native reader check](../../../reviewer_artifact_v12/results/wrapper.json) agrees on correctness and confidence for 3,600 predictions. The numerical guard interruption at field 601 excluded zero fields. | The [operator receipt](../../../reviewer_artifact_v12/results/private_audit.json) confirms refits against 200 pinned checkpoints. Original scores stay private. Historical application extraction and per-call timing traces remain outside public replay. New calibration uses its own DEV fields. No repeat of P4. |
| 2. Was the studio difference caused by capture conditions? | [S23 paired MIDV](../../../reviewer_artifact_v12/results/midv_summary.json) holds ID fixed across scan/photo and two box rules. Both photo window errors disappear with detection. S25 varies cropping on 360 DocXPand fields, retaining 27 detector misses in the denominator. | The replay gap is −23.28 pp on Shared. Both box policies gave the same correctness flags but the number of distinct boxes is unknown. The historical −22.73 pp contrast has only 18 errors on 14 IDs and adjusted jackknife p = 0.0696. It cannot identify a studio effect. |
| 3. Is the review comparison adequately powered? | The new queue has 49 regressions, reported separately from the 12 historical events. S25 reports every comparator under one fixed review budget. | Nine synthetic layouts do not meet the 304-template planning scenario for a 10 pp effect. Neither equivalence nor absence of an effect follows. |
| 4. Can the six capture errors be attributed? | Preserved the application gate audit separately from 30 cutoff transfer errors. New images are joined by source key and field before reading. [Private recovery tools](../rene_v11/local/README.md) remain available. | S27 records six unique metadata links, four crop regressions and zero T4 drops. The follow-up matched 720 view hashes and checked all 1,644 ordered role and ownership records. The one correctness change implies preservation of the four linked crop regressions under the fixed-cache assumption. Individual T4 changes, independent cache origin and causal attribution remain unresolved. |
| 5. Is the validation independent? | A separate publisher's benchmark supplies 1,800 distinct numbers. No overlap with its training or validation fronts by key, filename or number. | 1,472/1,568 scenes recur and original model training exposure is unknown. No independent physical ID cohort. M519-PROSP remains a reused panel. |
| 6. Are there competitive baselines? | [S25](../../../reviewer_artifact_v12/tables/dx-ranks.tex) includes CTC entropy, margin, minimum posterior and token Gini. Low incumbent entropy found 31 of 49 regressions, confidence 26 and joint T4 25 with 101 inspections of 503 disagreements. | These secondary comparisons are descriptive. Token Gini is a decoder adaptation. No original RiskBlend result or claim of T4 superiority. |
| 7. What changed and what is an error? | S25 gives a common-alphabet v3/v4 control (216 to 222 correct of 360), label sensitivity and crop controls. Keep the two case-only capture errors and 67/78 date-format cases explicit in prior analyses. | v5 Latin Mobile to v6 Medium changes the package including capacity and alphabet. An exact mismatch need not be a semantic failure. |

## Audit after the first review build

The [S27 receipt](../../../reviewer_artifact_v12/results/private_audit.json) supersedes the missing-input status of the gated refit at design time. Each reader used 60 DEV and 40 pilot checkpoints. The exact two cutoffs matched the lock with one boundary observation per reader. Six metadata links use all six shared boxes. Four cached crops regressed, one remained incorrect and one remained correct. The raw return and machine information stay private. See [Desktop12 instructions](local/README.md) and the [diagnostic package](local/Desktop12.zip) for a geometry check before further OCR. It checks the original frozen manifest, has an allowlist of failure codes and uses the v12 floating-point guard. The operator located the failure in the view digest check at line 124. Desktop11 used OpenCV 4.11.0 while the historical lock required 5.0.0. A subsequent replay matched the stored views. The first failure cannot be attributed to a single version change.

## Geometry-only operator return

The [second receipt](../../../reviewer_artifact_v12/results/geometry_audit.json) supersedes the first geometry error. The manifest fingerprint, all linkage groups, both refits and three asset checks agree with the first return. The operator used the pinned geometry runtime. All 720 views matched with the stored inverse and no fallback. The 1,644 checked box records match by capture, count, order, role and owner. The 3,136 reader links imply 1,492 shared and 152 exclusive boxes. The six cases are included, with four regressions in existing cached predictions. The receipt contains no fresh recognition results, per-crop hash comparisons or independent verification of cache origin. The historical 30 transfer errors remain a different population.

Run [audit_geometry.py](../../../reviewer_artifact_v12/audit_geometry.py) to check the released summary. The optional private ZIP argument checks the exact input. The original failure is retained as a regression case. Do not reuse the geometry-only ZIP as an OCR receipt.

## Completed private recognition replay (S28)

[Operator aggregates](../../../reviewer_artifact_v12/results/crop_replay.json) · [Reconstructed comparison](../../../reviewer_artifact_v12/results/crop_comparison.json) · [Verifier](../../../reviewer_artifact_v12/audit_crop.py) · [Generated table and TikZ plot](../../../manuscript_v12/supplementary/dx-replay.tex)

The third ZIP contains a geometry preflight and a separate CROP_REPLAY outcome. Its runner digest matches the shipped Desktop12 script. It shares the previous manifest, input checks, both exact cutoffs and metadata assignment. It used the stored inverse on 720 views and evaluated both readers on 1,644 reference crops.

| Reference readings | Matched out of 3,288 | Differences |
| --- | ---: | ---: |
| Normalized predicted strings | 3,276 | 12 |
| Strict correctness | 3,287 | 1 |
| Anchored T4 within absolute tolerance below 1e-7 | 3,182 | 106 |

Mismatch sets may overlap. The archived code groups up to 32 crops per recognition batch. The operator used single inputs. This design does not identify why the readings differ. No historical estimates were overwritten.

Shared retained five regressions. Repairs increased from seven to eight. All retained seven regressions and repairs increased from 17 to 18. The only correctness flip is consistent with v5 going from correct to wrong on a shared crop where v6 remained correct. Conditional on the archived field alignment, the four linked regressions therefore remained regressions. No per-case replay T4 values were returned.

The v6 AUROC gap between standalone T4 and confidence on Shared changed from −22.73 to −23.28 points. On All, the corresponding gap changed from −11.17 to −11.39 points. At 20% of 18 Shared disagreements, confidence found three of five regressions and joint T4 found two. At 20% of 46 All disagreements each found five of seven. After folding case, All has six regressions, with five found by confidence and four by joint T4. None of these descriptive rechecks supplies a new cohort or a new multiplicity-adjusted test.

## Computation and release

The progressive scheduler used 9,418 versus 13,078 additional calls in trace replay with identical review weights on all 503 cases. A [full online check](../../../reviewer_artifact_v12/results/live_all.json) recomputed the base readings on the 503 disagreements and preserved the weights with 9,364 calls (28.4% saved). Floating-point order changes which interval gets refined first. Replaying both upper-endpoint calculations reproduces the separate counts exactly. A [nine-item live software check](../../../reviewer_artifact_v12/results/live_check.json) used 156 versus 234. These checks measure no elapsed time. See S26 for unequal reader costs.

Run the author checks from the [build instructions](../../../manuscript_v12/README.md). The [archive manifest](artifact/manifest.json) pins the review package. Public repository URLs identify authors. An anonymous download and its byte match are unverified. The review build is separate from main, historical editions, Figshare and submission.

## Follow-up checks

The original [G13 transform](../../e2e_pipeline.py) passes a white border to OpenCV. The [historical M20 replay](../novelty_expansion/run_m20_confirmatory.py) and Desktop11 use the default black border with the saved inverse. Both historical source digests and the error location inform the new diagnostic. No alternative pixels are admitted without the complete locked view digest. [Public replay receipt](receipts/public_replay.json) documents checks using the first published v12 archive. The present ZIP adds S27, S28 and the full online comparison.

## Controlled check of the view mismatch

After the Windows operator located the error at the view hash check, we compared OpenCV 4.11.0.86 and 5.0.0.93 with NumPy 2.4.6 held fixed. The [diagnostic](view_probe.py) uses the first 48 of 51 hash-pinned photos in lexical order, including index 00. This reproduces the order of the initial debugging check. It differs from the S23 roster. Each input has an artificial perspective transformation fixed in code. Neither document text nor scores enter the test.

Both environments gave byte-identical decodes on 48/48 images. With the same inverse matrix the warped pixels differed on 48/48. For an additional test we used a forward transform and white padding under the G13 OpenCV version to generate a control target, saving its inverse. Inverse replay with default padding reproduced 48/48 target hashes in the matched environment and 0/48 in the earlier environment. See the [aggregate receipt](receipts/view_probe.json). This isolates a compatibility issue for the tested transformation and builds. This controlled diagnostic uses no private historical observations. Its counts are separate from the subsequent operator check of 720 views.

To reproduce in private, use two Python 3.12 environments with NumPy 2.4.6. Install opencv-python 4.11.0.86 in the first and 5.0.0.93 in the second. From this directory run the following with the authorized S21 image cache. Individual digests stay in memory.

~~~sh
python view_probe.py /path/to/cache /path/to/earlier/python /path/to/locked/python
~~~

The Windows CI job extracts the published Desktop12 archive, parses the launcher, installs the package requirements and exercises the Python entry points on synthetic images and an empty checkout. Validation with the original private checkout requires its operator receipt. The operator should keep private logs and manifests local.
