# G11 controlled benchmark · results and research decision · 06/12/2026

**EXECUTED_FULL for the registered synthetic logical endpoint. RESEARCH_SUBMISSION_HOLD for Paper B.** The prerelease selection checkpoint is `d0081a1`, and the code/protocol checkpoint before any final test is `e4f9807433e8e0f0916849a080dccc8a6e9df8b5`. Input selection, hashes and setup are in [protocol](PROTOCOL.md), [selection](SELECTION.md), [reproduction](README.md) and [receipt](receipt.json). Part of the experimental work strengthens a negative result. The conventional independently implemented MRZ baseline reproduces the frozen pointwise classifier on every paired row.

## Final execution and causal boundaries

An earlier development attempt stopped at a missing local dependency before invoking any case. The completed development run used 24 profiles, 960 planned, 720 paired and 240 missing-output rows. Final used 192 independently seeded profiles, 7,680 planned, 1,920 prespecified missing-output rows, and **5,760 paired rows**. The paired frame contains 4,608 ineligible and 1,152 eligible reference rows. Its independent constructed truth labels are 4,224 output faults and 1,536 nonfaults. Coverage and reference admission are related by design because all methods make one binary comparison on admission. Natural claims involving document-level documents, physical images, OCR predictions and reviewer behavior remain outside this run. No produced reference or signature. Actual runtime 66.25 s, including 54.84 s in row evaluation. Python traced allocation peak was 19.0 MB, excluding Node and native allocations outside tracing.

| Method | Execution status | Unsupported binary / 4,608 | Overall binary / 5,760 | FAR / 1,536 | Sensitivity / 4,224 |
| --- | --- | ---: | ---: | ---: | ---: |
| Frozen D4 checked | EXECUTED_FULL | 1,152 | 2,304 | 192 | 1,344 |
| Frozen D4 asserted | EXECUTED_FULL | 2,880 | 4,032 | 192 | 2,304 |
| Cheminfo native TD3 | EXECUTED_FULL, official parser + constructed adapter | 1,152 | 2,304 | 192 | 1,344 |
| ExtractBench attributed text | EXECUTED_FULL, pinned official component | 1,560 | 2,712 | 192 | 1,616 |
| LMDX single-segment | EXECUTED_FULL of the reimplementation with limitations | 1,152 | 2,304 | 192 | 1,344 |
| Bound declared scalar | EXECUTED_FULL control | 3,456 | 4,608 | 192 | 2,688 |
| Checksum/format plus binding | EXECUTED_FULL control | 2,304 | 3,456 | 192 | 1,920 |
| Native TD3 plus segment | EXECUTED_FULL ablation | 576 | 1,728 | 192 | 960 |

All eight admit 1,152/1,152 eligible rows. Names here identify components and adapters. No end-to-end extractor or source paper dataset was reproduced. All rows, omissions, errors and abstentions are in the [aggregate JSON](aggregate.json) and saved local raw outputs.

### Prespecified inference and robustness

- Checked minus independent MRZ and checked minus LMDX both give 0 pp difference in unsupported admission rate. Each simultaneous-analysis interval under the planned Bonferroni-Hoeffding procedure is [−22.3, +22.3] pp. The paired delta against attributed text is −8.85 pp [−31.19, +13.48]. No interval supports the planned directional superiority conclusion. Exact finite-panel parity of independent MRZ and D4 holds on 5,760/5,760 states. LMDX has 1,152 pointwise disagreements despite matching the summary rates. Checksum damage and segment misbinding swap which cases receive verdicts. Report per-family outcomes when designing a diagnostic evaluation.
- D4 checked withdraws 1,728 binary judgments from asserted. Its FAR remains 12.5%, while sensitivity falls 54.5%→31.8% on the known constructed faults. This rejects any interpretation that reduced unsupported admission here implies fewer false alarms, higher sensitivity or effectiveness. Conditional error among issued binary verdicts is 16.7% for checked and independent MRZ, 14.2% for attributed text, 16.7% for LMDX and 22.2% for the native-plus-segment ablation. These risks use different issued subsets. The ablation removes 576 segment-misbinding admissions but also removes correct verdicts on that family under stipulated output truth. It leaves 576 ineligible hidden-substitution admissions.
- In the hidden-substitution family, clean and corrupted worlds have identical observable input hashes and opposite truth labels for the two nonempty injected modes. All methods return identical results across these twins. Checked makes **384 incorrect decisions** in the corrupted worlds and no such mistakes in their clean twins. That identifies the need for independent provenance, without estimating a natural prevalence.
- Under the locked masking rule, hiding 1,920 truth labels retains 40% checked coverage. Worst/best compatible FAR ranges from 5.3% to 41.7% and sensitivity from 21.2% to 42.3%, separately. Both full-truth estimates lie within their respective bounds. Layout strata use three synthetic position labels and do not establish out-of-distribution or natural robustness.
- **Exploratory after the run.** In 136/192 full-year profiles, the pinned attribution comparator's `date` rule accepts a six-digit value against a full date, producing 408 unsupported admissions. It uses dateutil with an implicit two-digit-year window and accepts a parse when it agrees with the declaration. Re-check of the same 192 records reproduces 136 cases under the observed calendar year 2026. A diagnostic pivot of 2076 yields zero. This is a fragile normalization result on these fixtures, not a claim about the full ExtractBench benchmark. Only the diagnostic changes the parser's year. [Diagnostic](date_diagnostic.json)

### Independent checks

The [Node recount](independent.json) reconstructs the raw SHA-256 digests, unique row IDs, split disjointness, bindings, truth rules, all 768 twin pairs and per-method confusion counters, and recomputes the paired deltas and bounds. Independent code, shared constructed input assumptions. Python tested 226 relevant exercises across G11 and the nonproduction D4/oracle regression suite, with one production-registry probe deselected. The tracked frozen policy and comparator bytes retain SHA-256 `c30218c6e0727ac9a56efa4addd7390f2a68527af29d2ae60c0524a7b5518a26` and `6e4228d501e4f32e37d366c97406442710bc7fc20c5b83cf326275ecf34f3bd8`. The previous P5B, G04.5, G05.6 and G09 receipts remain historical.

## Claim-to-evidence and remaining decisive gaps

| Gap | Supported now | Required to extend the claim |
| --- | --- | --- |
| U1 · novelty and significance | **PARTIAL.** Independent standard-parser parity defeats any architectural gain on these inputs. Disaggregated error analysis and the identical-input/opposing-truth witness explain failure modes hidden by a summary rate. | Establish incremental utility beyond careful schema, typed validation, grounding and provenance. The current study offers a reusable diagnostic and outcome distinction. No observation of practice change, savings or comparative usefulness. |
| U2 · natural efficacy and independent comparison | **PARTIAL.** Actual independent method executions on constructed inputs. No natural reader outputs or approved endpoint-equivalent reference frame. | A separate rights-cleared non-duplicate panel with an eligible native field and exact precision, independent source truth and bound matched actual outputs. Candidate MIDV metadata and the existing 0/37 panel cannot establish this. A public MRZ extraction score measures text recognition and is not a substitute for this oracle endpoint. No new adjudication required for the current benchmark. |
| U3 · statistical and external validity | **PARTIAL.** Locked paired-profile analysis, uncertainty, missing-label bounds and failure strata. None of three primary tests establishes superiority. | Obtain empirical scenario weights, fault/truth prevalence and dependence at the physical-document or higher cluster level before prospective sizing. P5B remains INFEASIBLE. No use of controlled proportions as estimates of deployment realism. |

The historic 37-case panel, the MIDV mock-document corpus family and extractors that publish MRZ recognition checks offer potential engineering context. Unmodified annotation-to-native-field and source eligibility, exact image/version rights and all-truth on natural outcomes have not been established for a qualifying prospective panel. A synthetic pixels/reader exercise could test a different engineering question. It would not cure the natural independent-reference blocker. [MIDV source index](https://smartengines.ru/science/dataset/) · [Public MRZ extraction check](https://docsaid.org/en/models/mrzscanner) · [G04.5 historical scope](../../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md)

| EASE readiness gate | Status | Basis |
| --- | --- | --- |
| A · Baseline selection | PARTIAL | Three technically grounded executable components selected for the common controlled frame. None is a verified full reproduction of a three-algorithm SOTA leaderboard. |
| B · Implementation and reproduction | PASS | Official pinned method components and scoped LMDX reimplementation tested against known inputs. Commands, provenance and deviations recorded. |
| C · Execution | PASS | Full fixed 192-profile controlled benchmark with all planned rows accounted. Natural efficacy extension remains blocked. |
| D · Fairness and truth | PASS | Same exposed records, separate constructed truth, exact paired membership, disjoint development/final groups. Scope limited to the controlled endpoint. |
| E · Statistics | PASS | Prespecified familywise bounds and analyzed actual denominators. Clinical or operating thresholds are not validated. |
| F · Contribution | PARTIAL | Evidence shows independent parity, different decisions with identical aggregate rates, and source-truth nonidentification. Added practical significance remains unmeasured. |
| G · U1–U3 | PARTIAL | Limits identified with concrete counterexamples and gaps above. |
| H · Transparency | PARTIAL | Local repeatable package and public sanitized aggregate. Anonymous, rights-approved reviewer access is still pending. |
| I · EASE research readiness | PARTIAL | Design and negative results fit Research Papers. Significance, novelty and verifiability still constrain competitive readiness. |
| J · Rights, ethics, anonymity | PARTIAL | G11 uses constructed nonparticipant data. No approval is inferred for releasing historic evidence or the conference supplement. |

Soundness improved for the bounded controlled endpoint. Significance and novelty are still the weak points. Verifiability is supported by committed code and hashes within allowed scope. Presentation uses the verified prior ACM class and a versioned anonymous build. Do not declare Research Submission Ready or change tracks. [CFP](https://conf.researchr.org/track/ease-2027/ease-2027-papers)

## Author-review build

The [versioned G11 manuscript](../../paper/B_MANUSCRIPT_G11_20261206.md) retains RQ1–RQ3 and all earlier result tables. It adds the controlled design, the eight-method counts, the paired uncertainty and failure analysis, and the scope for reproducibility. The anonymous local build at `research/evidence_contract/local/g11_paper_20261206/main.pdf` has 10 pages with 9 main-text pages, SHA-256 `f99a454778c360b0b74e8de409b4f90a2d3ed38f32eba11fa409a79f1fad811b`, and 27 resolved references. All pages were rendered and inspected. AI disclosure is visible and Data Availability follows Conclusion. Tectonic retained 14 ancillary BibTeX warnings and a 1.166 pt final-page vertical box warning with no visible clipping. [Build receipt](build-receipt.json)

The build receipt records the manuscript at `2cf9d77`. The current source expands the Related Work comparison with the three November studies and retains the G11 results. Build from `paper/g11_20261206/` with `tectonic main.tex` using ACM `acmart` 2.22 and `ACM-Reference-Format.bst`. [LaTeX](../../paper/g11_20261206/main.tex) · [Bibliography](../../paper/g11_20261206/references.bib)
