# G11 / Paper B — Contribution synthesis and decision sensitivity (2026-12-07)

Status: EXPLORATORY_AGGREGATE_REANALYSIS_COMPLETE / NOVELTY_NOT_ESTABLISHED / RESEARCH_SUBMISSION_HOLD. Baseline b440d7ee110bd3cd494f0ea0ed127a868d3f273d. Input experiments/g11_20261206/aggregate.json Git blob 6ce87859036b27a1eaed6b7e319a3b8260c83986; manuscript Git blob 302fc4795e2045f7ac17ef9e5738c0f451ca4a26. This is a post-hoc sensitivity analysis of fixed constructed outputs, not a fresh preregistered experiment, independent validation, new oracle, operational cost estimate, or proof of novelty. No local cache access, new inference, labels, human tasks or release changes.

## 1. Preserve the scientific estimand

G11 RQ1 asks which verdict transitions arise from a frozen literal-validation intervention; RQ2 asks what can be inferred about FAR/coverage/sensitivity and design feasibility; RQ3 asks whether the historical panel supplies the native field and precision. G12-R1 paired accounting directly supports the interpretation of RQ2 under masked truth, but has no new general optimization method or independent source-eligibility frame. R2 external rescoring illustrates benchmark sensitivity; its tested rankings retain signs under the specified repairs. R3 coordinate-frame mechanism concerns OCR-to-KIE pipeline changes, not the frozen oracle intervention. R4 DocXPand release audit concerns train/test document/scene grouping and target population, not RQ3 field compatibility. Do not pool these outcomes or present the latter two as confirmation of G11. A benchmark-split paper would have a distinct question and need an explicit scope decision.

## 2. New scenario-mixture robustness audit

G11 has 192 constructed profiles, 10 scenario families, 576 paired rows per family, 5760 paired rows overall; 1920 planned missing-output rows stay outside the matched frame. Executed JavaScript checks over eight methods and ten scenario families, using counts directly rather than rounded rates:

- Within every family, all eight methods have identical fault, nonfault and false-positive counts. Thus for any common nonnegative scenario weights (not all zero) applied uniformly to rows within each family, FAR is identical across all eight whenever the weighted nonfault denominator is positive. This is stronger than equality only at the observed uniform mixture. A family with no nonfaults does not have a defined standalone FAR. Nothing here constrains changes in conditional behavior within a family or an unseen population.
- Checked never has more true positives or more unsupported admissions than asserted in any family. The only nonzero differences (checked minus asserted) are checksum_damage: TP -384, unsupported -576; agreement_mismatch: TP -192, unsupported -576; missing_mrz: TP -384, unsupported -576. Under any such common reweighting, checked cannot increase sensitivity, and cannot increase unsupported admission count/rate (when the relevant denominators exist). Sensitivity strictly decreases when any of these three families has positive weight and the denominator is defined. This is a tradeoff, not a superiority result.
- D4 checked and LMDX have identical aggregate counts, yet differ on checksum_damage and segment_misbinding: LMDX admits all 576 rows in the former, D4 all 576 in the latter; each admitted family has 384 TP, 0 FP and 0 incorrect binary decisions on its stipulated truth. Other families match in the aggregate counts used here. Consequently their weighted TP difference (D4 minus LMDX) is 384*(w_segment-w_checksum), with common weighted fault denominator. Weighted unsupported difference is 576*(w_segment-w_checksum). The sign can reverse with scenario weights despite exact equal aggregate rates at equal weights. This is a conditional illustration of transport sensitivity, not an observed reversal on natural data.
- All eight admit every eligible row, have zero INVALID_TEST, and satisfy unknown + unsupported = ineligible at aggregate and family level. This is a property of G11 design, not a general property of oracles.

## 3. New decision-loss sensitivity (equal archived mixture)

Let E be incorrect issued binary verdicts, U withheld verdicts, A unsupported binary verdicts. Define a stylized additive loss L = E + a U + b A, a,b >=0, normalizing unit loss for an incorrect issued verdict. Unsupported and incorrect can overlap: additive charging deliberately reflects two distinct concerns, not a disjoint confusion count. No empirical a,b, no downstream review outcome or fault-specific cost is available; these are hypothetical costs. Divide by 5760 if reporting per paired row. Since U+A=4608, L = 4608a + E + d A, d=b-a.

| Method | E | A | U |
|---|---:|---:|---:|
| D4 checked | 384 | 1152 | 3456 |
| D4 asserted | 768 | 2880 | 1728 |
| Native MRZ | 384 | 1152 | 3456 |
| Attributed text | 384 | 1560 | 3048 |
| LMDX segment | 384 | 1152 | 3456 |
| Declared schema | 768 | 3456 | 1152 |
| Checksum only | 768 | 2304 | 2304 |
| Native MRZ + span | 384 | 576 | 4032 |

Exact lower envelope of these eight lines:
- d < -16/79: declared schema minimizes stylized loss.
- d = -16/79: declared schema and attributed text tie.
- -16/79 < d < 0: attributed text minimizes.
- d = 0: D4 checked, native MRZ, attributed text, LMDX and native MRZ+span tie.
- d > 0: native MRZ+span minimizes.

Breakpoint: 384 + 1560d = 768 + 3456d implies d=-384/1896=-16/79. D4 checked vs asserted alone ties at d=-2/9, with checked lower for d>-2/9. Checked is never a unique minimizer among the eight, even ignoring its pointwise native-MRZ parity. This is not a deployment recommendation: alternative cost structure, eligibility, action-specific harms, review accuracy, unequal scenario weights and missing-output costs may change the result. In particular, a withheld true fault may differ in harm from a withheld nonfault. Do not confuse the component adapters with fully reproduced end-to-end systems.

This analysis explains why an unsupported-admission decrease alone does not establish better test quality. It provides an explicit tradeoff for the existing RQ2, not a new scientific method. The lower-envelope calculation is ordinary weighted loss optimization. It cannot solve the missing independent truth or evidence of incremental practical utility (U1-U3).

## 4. Reproducibility recipe and checked invariants

Using the pinned aggregate JSON j, enumerate Object.entries(j.methods); for each scenario s compare faults, nonfaults and fp to the d4_checked scenario, compare checked tp and unsupported <= asserted, and assert eligible_admitted===eligible, invalid===0, unknown+unsupported===ineligible for each method's aggregate and family counts. All four checks returned true (including common scenario truth/FP, TP monotonicity, unsupported monotonicity, and identity). For each method calculate E+d*A from counts.binary_wrong and counts.unsupported; evaluate the intersections exactly by rational arithmetic and verify the lower envelope with d=-2,-16/79,-0.1,0,0.1,2. Executed via JavaScript on connector-fetched JSON; no independent clean-machine recount claimed. The exact envelope follows from min/max A within each E class (384 or 768). No primary metric or locked result changed.

## 5. Claim-to-evidence and next decision

| Candidate | Current status | What could change decision |
|---|---|---|
| Literal validity implies eligible native source/precision | REFUTED on historical 37-case panel | Already bounded; no repeat required. |
| Checked oracle reduces FAR or improves sensitivity | REFUTED on constructed G11, now also under common scenario-mixture reweighting | Actual paired eligible outcomes with independent source and fault truth, or materially different intervention and protocol. |
| Incremental utility of a specialized oracle over conventional typed validation | NOT ESTABLISHED; exact native MRZ parity and no unique weighted-loss optimum | Demonstrable decision improvement over ordinary validation on a qualified independent frame. |
| Conditional decision-sensitivity interpretation for RQ2 | SUPPORTED within G11 counts | Document practical costs, real scenario distribution and independent truth before claiming operational utility. |
| R3/R4 external empirical contribution | Separate estimands; scope-limited mechanisms/metadata audit | Genuine independent KIE observations or matched split experiment. No automatic addition to Paper B. |

Suggested bounded author-facing sentence, not manuscript edit: "Across the ten constructed scenario families, false-positive counts were identical for all eight implementations. Reweighting these families therefore cannot yield a false-alarm advantage for the checked resolver under fixed family outcomes, while its sensitivity relative to the asserted arm is nonincreasing." If considered for manuscript, label post-hoc and verify the delta once; do not add a large new section or claim novelty. A stronger paper requires empirical significance or incremental utility, not another algebraic example. Leave manuscript and master status unchanged while Codex handles G12-R4. Continue the existing experiment only after the specified rights, lineage, pairing and protocol gates; avoid further redundant synthetic runs. Do not reopen P5B, D1-D3, C2-37, G09 or owner approvals.
