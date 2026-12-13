# WP-C.2 integration and final method-investment decision · 2026-12-13

Reviewed remote ba1765db479cbbef6a14d29189bb42dcc9f9c2d7, identical to research branch at review. Source: [WP-C.2 results](cross_architecture/WP_C2_RESULTS.md), [handoff](cross_architecture/SCIENTIFIC_HANDOFF.md), [role-assignment receipt](role_assignment/role_assignment_dev_receipt.json) (bec90f1cf041e83aabdf662a51bb5c54b6c6670a), [cross-architecture receipt](cross_architecture/cross_architecture_dev_receipt.json) (ed33c03f6e727d85cd9058869c1f42b930fb8cd8). All scope and count reconciliation assertions passed in cloud. No cache access or new inference.

## Descriptive resource-matched-scope comparison
Sum only the seven fixed three-role document types (42 dev30 + 28 pilot20 captures, 35 physical IDs) from the existing type aggregates. Do not pool for inference: pilot20 includes adapter-training overlap and both panels are exposed. This is a cross-receipt arithmetic comparison, not a new experiment.

| Policy | Correct admissions | Erroneous admissions | Coverage |
|---|---:|---:|---:|
| Vintern common / completeness | 34 | 17 | 51/70 |
| Vintern + RapidOCR literal | 33 | 8 | 41/70 |
| Vintern + PP-OCRv6 literal | 32 | 8 | 40/70 |
| Vintern + PP-OCRv6 same-role agreement (with/without literal) | 21 | 0 | 21/70 |
| PP-OCRv6 only + completeness (frozen) | 52 | 1 | 53/70 |
| PP-OCRv6 only + completeness + extrema (exploratory) | 62 | 1 | 63/70 |

The single-reader completeness policy retains 31 more correct captures than dual-reader B5, with one additional erroneous admission; its coverage is 75.71% versus 30%. The extrema diagnostic retains 41 more, coverage 90%, but remains an exposed heuristic with a known issue/expiry ambiguity. No policy dominance asserted, since error counts differ. At a pooled illustrative budget of 21, any subset of the frozen single-reader admissible set has 0–1 errors (uniform sampling expectation 21/53=0.396 errors); B5's observed 21 accepts have none. This is a finite-set bound, not a measured matched-workload ranking, nor an inferential comparison; it does not replace separate panel reporting. Do not claim extra inference is justified: B5 requires VLM plus v6 and archived component timers differ in scope. Choosing B5 can sacrifice valid outputs even when the standalone OCR pipeline already performs well.

WP-C.2 exact per-panel results remain primary for the diagnostic: dev30 B0 20 correct/11 erroneous, B3 20/4, B5 13/0 on 42; pilot20 B0 14/6, B3 12/4, B5 8/0 on 28. Completeness did not remove wrong-value admissions here, while it removed most omission-only failures in WP-A. Literal support alone is not semantic correctness. Role agreement removed all observed residual harms, at coverage 30.95% and 28.57%; Finnish/Slovak types had no B5 admits. Zero error count is not a safety guarantee. No competitive architecture qualification and no native VLM confidence; no independent threshold replication. Raw Vintern checkpoint chains were first sealed at intake; historical aggregate reconciliation is not proof of earlier byte-level identity.

## Decision
NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL; close the currently specified WP-B methods on available evidence. Do not treat the five-ID screen as a general impossibility result: a high-coverage method could still be useful if separately supported by independent data, strong single-reader and same-information baselines and adequate events, but current cohort and resource gates do not justify that investment. Preserve G13's locked primary contrast, its post-confirmation scope limitations, and G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD. No new methods, acquisition, holdout, surveys, training, raw records or release. Integrate this bounded diagnostic into author-review manuscript and claim ledger; prioritize rigorous paper and artifact review. No acceptance claim.
