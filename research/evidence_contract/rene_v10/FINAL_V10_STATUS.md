# RENE v10 | Decision record

[Review paper](../../../manuscript_v10/main.pdf) · [Supplement](../../../manuscript_v10/supplementary/supplementary_results.pdf) · [Reviewer ZIP](artifact/reviewer_artifact_v10.zip) · [Gate ledger](gates/status.csv) · [Evidence digests](evidence.sha256)

## 1. Executive summary

**Review build. Hold submission and main integration.** The strongest new result is that the practical threshold conclusion depends on the observed mix of document types. A second result concerns scoring. A rule that catches four severe studio losses missed by confidence also triggers four false alarms if date-format differences are counted as correct. The original endpoint remains unchanged. These findings qualify both the upgrade advice and the negative result.

The analyses are retrospective, except for the preserved locked contrast and planning scenarios. No new OCR, timing run, training, external observation, Figshare change or submission occurred. The offline ZIP is reproducible. Its GitHub link reveals the project account. Anonymous reviewer delivery is unverified.

## 2. Three critical resource questions

| Question | Evidence and result | Consequence |
|---|---|---|
| Independent links | [Inventory](linkage/linkage_recovery_inventory.csv) and [validation](linkage/linkage_validation_report.md). **PROXY_ONLY**. No independent links among six hidden cases. The seventh key concerns a different capture. | Keep application findings. Four crop transitions and zero drops describe the four-score proxy only. At two decimals confidence permits 1–4 breaks and 0–4 drops. No detector attribution. |
| Composition | [10 single](composition_robustness/leave_one_type_out.csv) and [45 double](composition_robustness/leave_two_types_out.csv) exclusions. **REPRODUCED**. None inestimable. | The locked lower limit exceeds 2 pp for the observed mix. The criterion fails on 11 of the 55 exploratory mixes. No estimate for a deployment population. |
| External enrollment | [19 screened groups](external_validation/dataset_eligibility_matrix.csv), including six new leads and renewed MIDV-Holo checks. **BLOCKED_INPUT**. No source satisfied all enrollment checks. | Use a bounded historical study. No claim of external replication. A separate [locked runner](external_validation/external_validation_runner.py) requires reviewed rights, lineage, truth and a prior-exposure ledger. |

## 3. P0–P2 completion matrix

The [v9 crosswalk](reports/v9_to_v10.csv) maps each of 15 original issues to input, task, test, result, evidence file, residual uncertainty and affected claim. The [claim ledger](reports/claim_audit_v10.csv) includes 145 historical entries, 23 v10 evidence groups and 29 wording checks. These rows include repetitions across paper sections.

| Task and issue | Action and result | Status and remaining risk |
|---|---|---|
| P0.1 identity | [Blind protocol](linkage/linkage_protocol.md) and search over 357 commits, 805 ZIP members | PROXY_ONLY. Missing original roster, token alignment and crop lineage |
| P0.2 sample mix | [Decomposition, weighting, bootstrap, influence](composition_robustness/composition_robustness_report.md) | VERIFIED within scope. No exact clip deletion or population weights |
| P0.3 external source | [Time-limited discovery, design and software checks](external_validation/external_validation_report.md) | BLOCKED_INPUT. No enrolled units |
| P0.4 incumbent baseline | [All queues, equal budgets and caches](baseline_analysis/baseline_analysis_report.md) | REPRODUCED. Staging remains post hoc |
| P0.5 inference | [Adjusted decisions, endpoint bounds and hybrid comparison](statistical_robustness/README.md) | PARTIAL. Streaming sensitivity blocked |
| P0.6 sources | [43 records](literature/reference_audit_v10.csv), [46 uses](literature/citation_claim_mapping_v10.csv) | PARTIAL. Seven withheld, 21 partial records, seven secondary, two program and six primary. Publisher reconciliation remains open |
| P0.7 archive | [Offline test](artifact/clean_room_reproduction_report.md) and [download receipt](artifact/download_receipt.json) | PARTIAL. GitHub bytes verified, reviewer channel unverified |
| P1.1 complementarity | [Intersections, unmatched hits, workload and paired intervals](baseline_analysis/paired_incremental_value.csv) | REPRODUCED on observed queues. No validated hybrid ordering |
| P1.2 processing | [Bounds](statistical_robustness/normalization_bounds.csv), [crop overlap](statistical_robustness/crop_overlap.csv), [guard recodings](statistical_robustness/guard_scoring.csv) | PARTIAL. No raw common-parser or geometry replay |
| P1.3 OCR provenance | [Reader audit](provenance/model_audit.md) compared historical v6 hash with three registry snapshots | PARTIAL. No matched binary comparison |
| P1.4 power | [28 planning scenarios](external_validation/sample_size_plan.csv) with reranking | VERIFIED as design sensitivity only |
| P1.5 cost | [Break-even analysis](baseline_analysis/cost_break_even_v10.csv) distinguishes measured increments and modeled queue costs | PARTIAL. Memory under deployment load, human prices and production timing unknown |
| P1.6 positioning | [Main paper](../../../manuscript_v10/main.tex) separates acceptance, transfer, ranking and probing | VERIFIED within stated populations |
| P2.1–2.3 paper, displays, companion | [Paper checks](../../../manuscript_v10/GATE_RECEIPT.json), [TikZ inputs](../../../manuscript_v10/figures/asset_manifest.json), S1–S19 and historical H1–H14 | VERIFIED review build. No author sign-off |
| P2.4 disclosure and anonymity | [Venue and build checks](../../../manuscript_v10/build_logs/README.md) | PARTIAL. Blind hosting pending |
| P2.5 editorial passes | [Reviewer objections and corrections](reviews/reviewer_objection_matrix.csv) | VERIFIED review process. No acceptance inference |

Separate incomplete receipts cover the [streaming hybrid](statistical_robustness/streaming_hybrid_receipt.json), [matched migration](provenance/matched_migration_receipt.json), [untouched staged policy](baseline_analysis/untouched_staging_receipt.json) and [raw pipeline](provenance/raw_ocr_receipt.json). No historical outputs were regenerated from raw images.

## 4. Statistical results

* **Locked threshold.** The archived cutoffs round to 0.8694 and 0.9018. The development sample cannot be refitted. Applying them to identical v6 predictions gives 145/644 versus 115/580 wrong among admissions. Of 64 extra admissions, 30 were wrong and 34 correct. The primary excess is 30/720 or 4.17 pp [2.89, 5.45]. Accepted risk differs by 2.69 pp. With both validation filters, 14/510 versus 13/475 remain wrong, with one additional error and 34 additional correct. The six gate-only hidden errors compare different readers and are separate.
* **Composition.** The [interval audit](composition_robustness/threshold_intervals.csv) gives stratified bootstrap [2.92, 5.42], pooled ID bootstrap [2.78, 5.69] and jackknife [2.73, 5.60] pp. The photo–scan difference is 1.11 [−1.88, 4.11] pp. With 324 IDs and 648 captures, 9/10 lower limits exceed 2 pp. With 288 IDs and 576 captures, 35/45 do. Bonferroni within each family gives 7 and 21. Estonia alone leaves 16/648, 2.47 [1.37, 3.57]. Without Estonia and Russia, 8/576, 1.39 [0.50, 2.28]. Fixed post-hoc stress weights give 2.08 [1.44, 2.72] to 6.25 [4.33, 8.17] pp at 20% and 60% total event-type mass. Both have effective size 308.6 IDs.
* **Multiple comparisons.** Standalone v6 AUROC losses are −22.73 and −11.17 pp on Shared and All, jackknife intervals [−40.81, −4.65] and [−20.21, −2.14]. Holm values change from .0040 to .0696 and .0020 to .0775. Tesseract on PROSP changes from .0432 to .0696. The separate [batch hybrid](statistical_robustness/hybrid_batch_sensitivity.csv) reproduces all 20 AUROCs with test-batch ranks. It cannot stand in for streaming development ranks.
* **Budget.** Twelve historical within-family warnings reproduce. On PROSP v4 to v5, 81 reviews give 12 old confidence, 23.5 old T2 and 28 joint T2 hits. At 65 reviews v5 to v6 gives 10, 9 and 8. Incremental T2 recall differences are +12.86 [−12.12, 45.45] and −8.33 [−36.36, 20.00] pp. Joint T4 and confidence share seven hits in the latter comparison. The two and three unique hits require 95 reviews in the union. Equal-budget ranking intervals are unadjusted and exploratory. The historical measurement covers 100 crops. Modeled incremental time for the latter queue falls from 322.69 to 168.45 seconds with early stopping under fixed scores.
* **Design.** Only ten of 33 pilot templates contribute the 12 regressions. At 304 planned units and a 10 pp shift, conservative, pilot and optimistic detection probabilities are .613, .960 and .983. Corresponding 80% detectable shifts are 12.0, 7.9 and 7.1 pp. These are conditional planning calculations. M519-PROSP shares sources with TEST.

## 5. Manuscript changes

The abstract names the denominator and validation filters. RQ1 covers dependence on type composition. RQ2 includes the date-format counterexample. RQ3 compares both incumbent depths and staged workload. RQ4 separates application failures from crop proxies. The closest-work comparison distinguishes certification, prioritization and single-model stability. Table 3 now contrasts raw and guarded transfer with alignment alone in H5c. Figures 3 and 4 include old T2. The discussion and conclusion advise comparing policies with validation in place. The supplement adds S1–S14 and retains S15–S19 plus all historical numerical panels. Four main figures and both PDFs rebuilt byte-for-byte.

## 6. Reviewer assessment

[Empirical SE](reviews/A.md), [OCR](reviews/B.md), [statistics](reviews/C.md) and [editorial](reviews/D.md) simulations each scored the draft +1 with confidence 4/5 before the documented changes. See the [synthesis](reviews/decision_synthesis.md). Scoring sensitivity, box selection, denominators, guard directions, bootstrap counts, precision and table navigation were corrected. No post-correction rescoring is claimed.

## 7. Final quality gates

[Seven PASS, three PARTIAL, one PROXY_ONLY and two BLOCKED_INPUT](gates/status.csv). G2 and G4 have narrowed claims. Neither has the missing empirical evidence. G10 prevents blind release even though G9 passes. The 11-page paper starts references on page 10. Page 11 contains only references. The supplement has 20 pages. AI disclosure retained. This is a review build.

## 8. GitHub integration

Branch [research/rene-v10-evidence-recovery](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/research/rene-v10-evidence-recovery). No merge. Verified main remains c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de. The paper and archive are pinned at 194a821d9b6a6f8cfc78cb253873b3ff7a3d6391. The [hosted checks](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/actions/runs/52240936170) cover 9ddc517f9a8c2bace53b42bf1303085f7b0c8a19. This delivery record follows those commits. Use the Git tree revision containing this report for the delivery SHA.

[Author tests](reports/author_tests.txt) · [Isolated run](artifact/replay.txt) · [Raw download and SHA-256](artifact/download_receipt.json). The 162-member ZIP passed 47 offline tests with 19 additional author tests. The coverage check matched 2,640 numeric cells exactly and compared 25 new outputs. Do not send the author links in this report to reviewers.

## 9. Recommendation

**Weak Accept for the bounded scientific contribution. Hold release.** The evidence that changes the assessment from the earlier weak-reject draft is the complete composition analysis, the low-cost comparator at matched depth, and the demonstrated sensitivity of guard performance to date scoring. They support concrete advice on what a release test should inspect. They cannot establish a universally better ordering or identify the six original crops. The immediate release condition is a verified anonymous channel for the exact ZIP, with author confirmation of cited editions, rights and disclosure. Independent identity or generalization claims would require new provenance or new data.
