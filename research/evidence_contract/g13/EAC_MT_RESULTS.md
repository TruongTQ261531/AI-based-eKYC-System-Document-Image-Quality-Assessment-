# G13.12 empirical method decision · 10 December 2026

**`NO_GO_METHOD_INCREMENT`.** At a review budget of 15/50 physical-ID pairs, Full EAC-MT tied B9 on both frozen readers and caught one fewer error pair than the strongest development-selected control on each reader in the primary split. Every observed value for the three proposed identity-aligned interactions was zero. The fitted Full model could therefore use their availability patterns, while their nonzero magnitudes supplied no empirical signal. [Cached graph audit](eac_mt_pilot_aggregate.json) · [Method aggregate](eac_mt_method_aggregate.json)

## Cached graph and outcome checks

Recomputed both readers' frozen prediction statuses and exact scorer taxonomy on the 20-ID and 30-ID paired panels. File-byte hashes reconciled the same 100 source captures across readers and histories. The pipeline generated 200 graphs, with 200 token-order checks and 100 scan/photo swap checks. It executed zero OCR or verifier calls. The measured local preparation, including the provenance and MRZ-exclusion feature paths, was about 13 s per reader over 100 captures. Actual review cost is modeled as one paired review per ID.

| Quantity | PP-OCRv6 | RapidOCR |
|---|---:|---:|
| Graph edges across 100 captures | 156 | 134 |
| Document number anchors | 42/100 | 38/100 |
| DOB anchors | 40/100 | 35/100 |
| Expiry anchors | 43/100 | 38/100 |
| Same-rival term available | 24/150 runtime role pairs | 22/150 |
| Shared-alternative term available | 36/150 | 34/150 |
| Preference reversal available | 0/150 | 0/150 |
| Positive aligned interactions | 0 | 0 |
| Spatial TD3 region located | 30/100 captures | 14/100 |
| Physical IDs with at least one eligible field error | 18/50 | 21/50 |
| Error IDs with an eligible nonvalue | 17 | 20 |
| Error IDs with an emitted wrong value | 1 | 1 |
| IDs with an erroneous accepted capture under common gates | 9 | 9 |

The denominator of 150 covers the three runtime target roles per physical ID. Scoring retained 134 eligible field pairs per arm after author-reference eligibility. The two wrong values came from the frozen domain fallback, and neither reader produced a same-wrong field agreement. The graph increment depends on emitted values and shared usable anchors. In this panel it offered no positive flag beyond exact-literal support or ordinary agreement. Candidate absence, unusable anchors and frame-incomparable spatial evidence carry explicit availability states. [Graph semantics](EAC_MT_PROTOCOL.md)

## Matched-budget results

The primary unit is one physical ID and the endpoint is recall of pairs with at least one eligible critical-field error. Unreviewed risk divides missed error pairs by the 35 unreviewed pairs. This describes the observed ranking under hypothetical review. The two reader panels contain the same physical IDs.

| Policy at 15 reviews | PP-OCRv6 caught | RapidOCR caught |
|---|---:|---:|
| B0 seeded random | 4/18 | 5/21 |
| B1 quality | 5/18 | 6/21 |
| B2 native confidence | 11/18 | 9/21 |
| B3 schema, completeness and selected Line-2 checksum | 12/18 | 13/21 |
| B4 paired prediction disagreement | 11/18 | 11/21 |
| B5 conventional combined gates | 10/18 | 13/21 |
| B6 calibrated conventional fusion | 15/18 | 15/21 |
| B7 fusion with literal/spatial features | 14/18 | 14/21 |
| B8 fusion with local role evidence | 15/18 | 15/21 |
| B9 strongest nested control | 14/18 | 14/21 |
| B10 evidence-only fusion | 14/18 | 14/21 |
| Strongest control selected within development folds | 15/18 | 15/21 |
| Full EAC-MT | 14/18 | 14/21 |

Full and B9 both had 14/15 review precision. Their unreviewed risk was 4/35 on v6 and 7/35 on RapidOCR. The selected conventional controls left 3/35 and 6/35 erroneous pairs unreviewed. Full and B9 caught zero of the single wrong-value pair per reader at this budget. Full caught 7/9 harmful accepted pairs on v6 and 3/9 on RapidOCR, equal to B9. The strongest selected controls caught 6/9 and 5/9 harmful pairs, respectively.

| Full minus comparator, primary split | Caught gained / lost | Recall difference | 95% conditional paired bootstrap |
|---|---:|---:|---:|
| v6 vs B9 | 0 / 0 | 0.00 pp | [−5.26, 0.00] pp |
| RapidOCR vs B9 | 2 / 2 | 0.00 pp | [0.00, 4.76] pp |
| v6 vs strongest selected control | 1 / 2 | −5.56 pp | [−16.67, 0.00] pp |
| RapidOCR vs strongest selected control | 3 / 4 | −4.76 pp | [−14.29, 14.29] pp |

Uniform cutoff-tie sensitivity gave zero recall gain over B9 on both readers. The ordinary quality/confidence/schema/disagreement fusion B6 caught four more errors than ordinary paired disagreement on each reader. That observation supports the value of conventional fusion on these development panels. Confidence intervals resample physical IDs within type and condition on fitted cross-fold predictions. Point differences and conditional intervals have limited resolution in this panel. The separate partition sensitivity produced the same zero increment over B9 on both readers.

Pair AURC for Full was 0.0943 on v6 and 0.1238 on RapidOCR. B9 measured 0.0956 and 0.1283. B6 was lower on both at 0.0806 and 0.1183.

### Bounded development alternatives

- Dropping each aligned term left caught counts at 14/18 and 14/21 in both fold assignments. The explicit role-label permutation gave the same primary counts as Full. In the sensitivity assignment it caught one extra v6 error, showing that changed label-dependent availability and model fitting can move the ranking in this sample.
- Ridge-only Full and B9 tied on both readers and fold assignments. Forest-only Full gained one error on RapidOCR in the primary assignment and one on v6 in the second assignment. The gains did not replicate across assignments or across learner families, and all observed aligned magnitudes were zero.
- Spatial MRZ exclusion retained an incremental result of −1/18 on v6 and 0/21 on RapidOCR in the primary assignment and zero on both in the sensitivity assignment. The strict region detector's availability limits this intervention.
- The observable subset with all six target statuses emitted had one erroneous pair per reader. Full and B9 caught the same number in each assignment. The type sensitivity excluding Russian internal passports gave 11/13 vs 11/13 on v6 and 12/16 vs 11/16 on RapidOCR in the primary assignment. The RapidOCR difference fell to 11/16 vs 11/16 in the second assignment. The primary analysis includes all ten types.

## Contribution boundary and handoff

| Candidate contribution | Evidence and decision |
|---|---|
| Reusable GT-free paired graph and evaluation harness | Supported for engineering feasibility. Frozen reader statuses, image lineage, graph invariance, B0–B10 matching and all ablations are reproducible on the cached 50 IDs. |
| Role-identity interaction adds error detection over equally trained fusion | Unsupported on this panel. No positive aligned feature value and zero gain against B9 in both partitions and on both readers. |
| Conventional confidence, quality, schema and disagreement fusion | Empirically competitive. B6 caught 15 pairs per reader at the primary budget. The result concerns this exposed development sample and the shared modular stack. |
| Publication-level novelty and superiority | Unestablished. Graph binding, spatial context and budgeted review already have precedents in the reviewed design. A future claim would require a runtime-supported mechanism with observable signal and a fresh evaluation after untouched roster reservation. [Reviewed gap and prior-art boundary](G13_12_EAC_MT_DESIGN.md) |

Retain B6 as a strong conventional reference and B9 for nested graph controls. Further research should first establish that deployment-available observations provide enough competing role anchors and real wrong-value or contrary-evidence events. A larger confirmatory sample of the same zero-signal configuration is a poor next test. The prospective 778 IDs were outside this execution.

## Replay

From the research worktree root using its existing environment:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py'
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.eac_mt_core
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.eac_mt_pilot
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.eac_mt_eval
```

Compare parsed aggregate values, omitting measured wall times. The evaluation receipt contains code and configuration hashes, per-fold membership hashes, runtime versions and records for every attempted variant. AURC integrates error risk as acceptance expands from low to high estimated risk, with exchangeable tied ranks. [Local procedure](EAC_MT_PROTOCOL.md)

The graph milestone was committed at `da748de` and the matched-budget run at `d218b87`. The 38 targeted G13 tests and the core's eight synthetic assertion groups passed. The initial local AURC implementation followed review order. The accepted-risk area was corrected to use low-risk-first acceptance. A second cached replay matched both published aggregates, including corrected AURC, after excluding measured wall times.
