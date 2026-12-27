# V8 author handoff · EASE 2027 RENE

**READY_FOR_INTERNAL_REVIEW.** The review build and the new offline reanalysis package are complete. Bibliographic verification, release approval and anonymous delivery remain open. No conference submission or external deposit update has taken place.

[Paper](../../../manuscript_v8/main.pdf) · [Supplement](../../../manuscript_v8/supplementary/supplementary_results.pdf) · [Figure sources](../../../manuscript_v8/README.md) · [Reviewer ZIP](artifact/reviewer_artifact_v8.zip) · [Independent critiques](reviews/) · [Git history](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/commits/main/)

## 1. Executive summary

The strongest negative evidence concerns application failures that survive an admission check, a substantial studio ranking loss for v6 and the uncertainty surrounding extra queries at a fixed review budget. The analyses reuse historical outputs. No independent deployment cohort or fresh OCR accuracy is claimed.

## 2. Completion matrix

| Work | Status | Basis |
| --- | --- | --- |
| Stage 0 / G0 | PASS | [Baseline](BASELINE_AUDIT.md), [173 historical hashes](historical_manifest.sha256), [inventory](evidence_inventory.json) |
| P0.1 / G1 | PARTIAL | [14-work comparison](literature/literature_overlap_matrix.csv), [search scope](literature/literature_search_log.md). The six requested full papers could not all be inspected. |
| P0.2 / G2 | PARTIAL | [40 references](literature/reference_audit.csv) and [47 citation uses](literature/citation_claim_mapping.csv) checked internally. External verification incomplete. |
| P0.3 / G3 | PARTIAL | [Control analysis](controls/cheap_baseline_report.md). Raw features and some per-field predictions are unavailable. |
| P0.4 / G7 | PASS for declared offline scope | [Clean-room results](artifact/clean_room_results.json), [coverage](artifact/artifact_coverage_matrix.csv). External distribution pending. |
| P0.5 / G4 | PARTIAL | [Statistical audit](statistical_audit.md), [claim ledger](claim_ledger.csv), [registry](hypothesis_registry.csv). The locked cluster interval is inherited. |
| P1.1 | PARTIAL | [RiskBlend assessment](literature/riskblend_compatibility.md). Five readers checked, faithful reproduction infeasible. |
| P1.2 / G5 | PASS for historical scores | [936 comparisons](analysis/regression_prioritization_comparison.csv) and [cost bounds](analysis/cost_effectiveness.csv) |
| P1.3 / G6 | BLOCKED_INPUT | [Cohort feasibility](cohort/independent_cohort_feasibility.md), [pre-existing protocol](cohort/INDEPENDENT_VALIDATION_PROTOCOL.md) |
| P1.4 | BLOCKED_INPUT for prospective test | [Retrospective report](cohort/guard_boundary_report.md) and [loss intervals](cohort/guard_boundary_figure.pdf) |
| P1.5 | PARTIAL | [Selection sensitivity](controls/detection_recognition_audit.md). New detection runs blocked. |
| P1.6 | PARTIAL | [Case and taxonomy sensitivity](controls/interpretation_limits.md). Raw string re-scoring blocked. |
| P2.1–P2.9 / G8 | PASS for checked evidence | Four TikZ figures, S1–S14, anonymous PDFs, AI disclosure, [numerical audit](numerical_consistency_report.md) |
| Stage 4 / G9 | PARTIAL | [Build receipt](../../../manuscript_v8/GATE_RECEIPT.json), [CI](CI_STATUS.md). Format checked, final author and artifact review pending. |
| Stage 5 / G10 | PASS for simulated review | Four independent agent reviews. See dispositions below. |
| Stage 6 / G11 | Verify after push | The commit and remote verification are returned in the delivery message. No self-referential commit hash is embedded here. |

## 3. Empirical findings

* Six of nine newly erroneous admissions passed both versions' quality, schema and presence gates. Seven earlier errors resolved. Net change was +2/720 (descriptive 95% interval −0.97 to +1.53 pp). Five of eight new errors remained hidden with version-specific cutoffs.
* **Correction to the interpretation of S8.** Six capture failures span four IDs. Four rounded scores matched each to one Shared crop. Only four crop re-reads also regressed. One pair agreed correctly and one agreed incorrectly. None of the four reproduced regressions showed a headroom decline. Without a direct crosswalk, this is a within-export linkage.
* Standalone v6 loses 22.73 AUROC points on Shared (18 errors, 14 IDs). The original Holm-adjusted bootstrap tail is 0.0040. Removing one affected ID at a time leaves losses of 16.39–25.60 points. The 152 additional boxes have a 1.15-point loss. These are dependent subsets.
* Against gated confidence, T4 gains 6.29 points [3.32, 9.53] on v4 and 2.16 [0.47, 3.95] on Tesseract in M519-PROSP. The other three unadjusted intervals contain zero. The three unidentified flatness labels leave gated confidence invariant.
* At 65 reviews on v5 to v6, old confidence retrieved 10/12, old T4 and joint T2 each 8/12, and joint T4 9/12. Compared with old confidence the joint T4 estimate is −8.3 pp [−45.5, +30.0]. Compared with old T4 it is +8.3 [−15.8, +28.6]. Both are exploratory. The 8,502-call ceiling is a model for ranking all 327 disagreements. The separate serial CPU timing sample cannot identify elapsed queue time.
* Of the 80 historical guard decisions, three fall in the 4–7 pp band. Every loss interval includes 5 pp. None provides a non-degrading near-boundary example. The stability guard made two false stops and missed two degradations. Confidence missed five with zero false stops.

## 4. Novelty

[RiskBlend, DCF and DISCERN](literature/novelty_audit.md) bound the novelty claim. The study joins application-level admission changes to isolated field checks and compares retrieval per review budget. It makes no priority claim for disagreement selection, perturbation consistency or ranking itself. The eight score orderings include uniform sampling and candidate uncertainty. Scalar scores cannot reconstruct RiskBlend's probability, neighbourhood and validation inputs or DeepGini's class probabilities. See [fidelity](literature/baseline_fidelity_report.md).

## 5. Manuscript

The [official call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) was accessible in this run. The ACM anonymous sigconf review build uses 11 pages, with references starting on page 10 and only references on page 11. The separate landscape supplement has 11 pages. Both documents were rendered for inspection. All fonts are embedded. There are no unresolved citations, missing glyphs or overfull horizontal boxes. The last reference page has a 1.152 pt vertical balance diagnostic, with no visible clipping. No margins or line spacing were reduced.

Six primary and four secondary checks, three corrections, three partial claim checks and 24 unverified items are individually listed in the [reference audit](literature/reference_audit.csv). This is not a certification of all cited metadata. Check the PCT DOI conflict, IDTrust pagination, preprint versions and Research Square records first. See [corrections](literature/bibliography_corrections.md).

## 6. Reproducibility

See the [clean run](CLEAN_ROOM_REPORT.md) and [anonymous release checklist](artifact/anonymous_artifact_checklist.md). The companion replays de-identified rankings and checks aggregate arithmetic. It cannot replace full input-level inference. A proxy refused the Figshare tunnel. The URL's validity and contents remain undetermined. The new ZIP is a separate local and repository deliverable.

## 7. Independent review

The simulated recommendations from [A](reviews/A.md), [B](reviews/B.md), [C](reviews/C.md) and [D](reviews/D.md) are each +1 Weak Accept. They concern the drafts examined in one round, with no rescoring after corrections. No matched numerical v7 review is available.

| Criterion | Before | After | Evidence |
| --- | --- | --- | --- |
| Soundness | Six cases could be read as six crop failures | Four reproduced, two agreements | S8 cross-check |
| Significance | Relative ranking gains | Absolute yield and query ceilings | Figure 4 and S13 |
| Novelty | Narrow modern baseline context | Explicit overlap and interface limits | RiskBlend source audit |
| Verifiability | Historical archive | New sealed replay and 35 claim checks | G7 receipt |
| Presentation | Two plots | Four vector figures and two new tables | PDF inspection |
| Overall | No matched score | Four +1 recommendations | Individual reports |
| Confidence | No matched score | A high on design, moderate on capture replay. B and D 4/5. C moderately high for score-backed results. | Reports A–D |

We corrected the capture/crop distinction, gate denominators, S11 scope, S7a pointer and reference-audit placement in Figure 1. We added the locked estimator, tie handling, signal definitions, deletion analysis, net admissions and sensitivity to extraction. The within-type capture contributions, primary bibliographic sources and new cohort remain unavailable. We did not reconstruct missing measurements.

## 8. Outstanding inputs

* **Independent validation and boundary grid.** The [private schema and asset pins](cohort/independent_cohort_feasibility.md) require lineage, prior exposure, rights, new mock captures, coordinates and independent reference labels. Lock enrollment before inference. Historical inputs support conditional evidence only.
* **Capture intervals, detection and semantic scoring.** Recover authorized within-type ID contributions, per-owner detection coordinates and original field outputs locally. See the [extraction audit](controls/detection_recognition_audit.md) and [scoring limitations](controls/interpretation_limits.md). Missing inputs prevent fresh threshold fitting, direct linkage and re-scoring. Do not replace the locked v6 model with the current registry file.
* **Bibliography and anonymous handoff.** Resolve primary-source metadata in the flagged CSV rows, approve rights and release copy, then arrange an anonymous delivery channel for the verified ZIP. A public author repository is unsuitable for double-anonymous review. No deposit or submission change is authorized by this report.

## 9. Delivery

The requested destination is main. See [the canonical README](../../../README.md), [CI record](CI_STATUS.md) and [verification receipt](artifact/artifact_verification_receipt.json). Private inputs, temporary TeX installations, build intermediates and screenshot mosaics are local only.

## 10. Verdict

**READY_FOR_INTERNAL_REVIEW · simulated Weak Accept.** The review PDFs and reanalysis package are ready to inspect. Unresolved references and anonymous delivery still prevent submission sign-off.
