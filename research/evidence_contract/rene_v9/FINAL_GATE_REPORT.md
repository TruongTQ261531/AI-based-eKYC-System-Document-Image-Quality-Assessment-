# RENE v9 · Author decision record

**READY_FOR_INTERNAL_REVIEW.** All four simulated recommendations were Weak Reject on the draft before changes. This is a record of analytical and engineering work. It does not authorize a deposit or submission.

[Paper](../../../manuscript_v9/main.pdf) · [Supplement](../../../manuscript_v9/supplementary/supplementary_results.pdf) · [Reviewer archive](reproducibility/reviewer_artifact_v9.zip) · [Machine-readable record](FINAL_GATE_REPORT.json) · [Hosted verification](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/actions/runs/52202978120)

## What changed

On identical v6 predictions the transferred threshold admits 30 more erroneous and 34 more correct captures. Reconstructed frequencies give a conditional stratified 95% t interval of 2.8854–5.4479 pp. The bootstrap sensitivity is 2.9167–5.4167 pp. The worst-case discrete lower endpoint under the design is 2.0710 pp. These address a different question from replacement of the reader, where six hidden failures pass both gates. A confidence-only signature at three decimals reproduces the four crop transitions without independently identifying a capture.

On PROSP, the v4 to v5 warning catches 30/35 while inspecting 201/406. The v5 to v6 warning catches 6/12 while inspecting 82/327. The jointly resampled recall difference spans zero. The observed v6 studio AUROC loss is large but its adjusted significance is method-dependent. At the 20% review budget neither adjacent migration establishes an incremental gain from adding candidate T2 to incumbent T2. Introducing the incumbent-only strategy and selective probes changes the price ranges. See the [depth-matched comparisons](cost_analysis/depth_matched.csv) and [review response](reports/REVIEW_RESPONSE.md).

## Completion

| Task | Status | Evidence and remaining issue |
|---|---|---|
| [Stage 0](BASELINE_AUDIT.md) | PASS | V8 replay and recovery inventory |
| [P0.1](linkage/linkage_sensitivity.csv) | PROXY_ONLY | 0 independent keys, 6 unique four-score matches |
| [P0.2](threshold/threshold_sufficient_statistics.csv) | PASS | Sufficient statistics B, distribution C and bound D only |
| [P0.3](literature/novelty_matrix_v9.csv) | PARTIAL | Program and abstract checks do not cover all primary sources |
| [P0.4](claim_ledger.csv) | PASS | 145 mapped claims, with verification levels |
| [P1.1](headroom/paired_headroom_results.csv) | PASS | Twelve forward within-family warnings and cross-family controls |
| [P1.2](external_validation/dataset_eligibility_matrix.csv) | BLOCKED_INPUT | Screen and frozen protocol completed, empirical cohort absent |
| [P1.3](statistical_robustness/statistical_sensitivity.csv) | PARTIAL | Hybrid per-field scores absent |
| [P1.4](sensitivity/GUARD_REPORT.md) | PARTIAL | Retrospective analysis complete. No prospective stress observations |
| [P1.5](sensitivity/SYSTEM_BOUNDARY_REPORT.md) | PARTIAL | Private annotations and field strings unavailable |
| [P1.6](cost_analysis/selective_probing.csv) | PASS | Comparisons include post-review selective scenarios |
| [P2.1](../../../manuscript_v9/main.tex) | PASS | Full review version |
| [P2.2](../../../manuscript_v9/supplementary/supplementary_results.pdf) | PASS | Four main figures and four tables, additional S15 plot |
| [P2.3](reproducibility/reviewer_artifact_v9.zip) | PASS | Offline delivery only |
| [P2.4](reproducibility/clean_room_results.json) | PASS | Pinned Python replay and fresh PDF builds |
| [P2.5](reports/REVIEW_RESPONSE.md) | PASS | One simulated round with explicit objections |

## Gates

| Gate | Status | Scope |
|---|---|---|
| [G0 · Historical integrity](BASELINE_AUDIT.md) | PASS | 400 pre-edit path hashes. All 399 preserved files match. README is the updated index. |
| [G1 · Independent linkage](linkage/LINKAGE_REPORT.md) | PROXY_ONLY | Zero independent links. Seven keys unavailable. Independent ambiguity unknown. Four crop regressions among six score matches. |
| [G2 · Locked threshold at the sufficient-statistic level](threshold/LOCKED_THRESHOLD_REPORT.md) | PASS | B, C and D pass within scope. Reconstructed t interval and bootstrap frequency law. Individual replay A, original draw order and calibration E remain unavailable. |
| [G3 · Paired warning](headroom/PAIRED_HEADROOM_REPORT.md) | PASS | All twelve comparisons, including v4 to v6, with matched workload, confusion and support-based uncertainty. |
| [G4 · External replication](external_validation/EXTERNAL_VALIDATION_REPORT.md) | BLOCKED_INPUT | Thirteen candidate groups screened. No eligible enrollment, no new observations. Source and licensing checks limited by access. |
| [G5 · Statistical robustness](statistical_robustness/STATISTICAL_ROBUSTNESS_REPORT.md) | PARTIAL | Three of twenty adjusted decisions changed and are disclosed. Hybrid sensitivity needs unavailable per-field inputs. |
| [G6 · Novelty](literature/related_work_revision.md) | PARTIAL | Fifteen prior works compared. Some accessible records contain only abstracts or program metadata. |
| [G7 · References](literature/reference_audit_v9.csv) | PARTIAL | 43 entries and 50 uses mapped. Seven unverified and 21 partial. Verify PCT edition, DOI, locator and remaining primary records. |
| [G8 · Cost-aware analysis](cost_analysis/PRACTITIONER_DECISION_REPORT.md) | PASS | Matched T2, 15-policy sensitivity, three budgets and two cache states. No measured financial or service costs. |
| [G9 · Semantics and extraction](sensitivity/SYSTEM_BOUNDARY_REPORT.md) | PARTIAL | Score and aggregate sensitivities only. Original labels, owner-level geometry and normalization contract unavailable. |
| [G10 · Anonymous ZIP, offline scope](reproducibility/clean_room_results.json) | PASS | 130 entries. Release copy verified. Historical Figshare is separate. Anonymous online handoff is pending. |
| [G11 · Review manuscript](../../../manuscript_v9/main.pdf) | PASS | Full draft and S1–S19 including the selective-query correction. Claims scoped to available evidence. |
| [G12 · Venue and citation checks](../../../manuscript_v9/GATE_RECEIPT.json) | PARTIAL | 11 pages, references from page 10, only references on page 11. Separate 17-page supplement. Bibliographic and author sign-off outstanding. |
| [G13 · Clean-room replay](reproducibility/replay.log) | PASS | 47 isolated tests plus four author-side tests passed. 2,640 numerical cells agree exactly. Both clean builds match the published PDFs. |
| [G14 · Adversarial review conducted](reports/REVIEW_RESPONSE.md) | PASS | Four simulated Weak Reject reports on the draft. Corrections applied. No rescoring. |
| [G15 · GitHub synchronization](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/commit/daf9cac46ebbb01fe2c21ede8b0cd985ec2800c1) | PASS | Verified the research, paper, release and workflow commit on main. This report is a later delivery record. |

## Outstanding actions

See the [input and release matrix](missing_input_matrix.csv) for paths, columns, reuse of local caches and remaining decisions. Resolve the seven locally sourced entries and partial metadata. Check the primary text against each cited claim. BibTeX warns about missing pages for the two program-verified papers. The final column balance advisory does not cause clipping. The visual audit covered all 28 pages.

The [four draft critiques](reports/reviews/) and [response](reports/REVIEW_RESPONSE.md) document which objections survive. The local [cache protocol](linkage/linkage_protocol.md) must precede outcome comparison. A new empirical test requires a separate enrollment using the [external protocol](external_validation/external_validation_protocol.md). Limit transfers to reviewed aggregate results. Do not send source images or keys. Use the [anonymous release checklist](README.md#anonymous-delivery) after author authorization.
