# SE.10 · Local semantic validity decision · 15 December 2026

**Retain six hidden exact-match regressions on four physical documents. Limit the content-discrepancy claim to four captures.** Two of the six differ in case alone. Their semantic equivalence remains unresolved without an independent, type-specific identifier contract. The separate marginal error also shows a content discrepancy. This posthoc result qualifies the interpretation of [SE.08-R](SE08R_RESULTS.md) and leaves all scores unchanged.

## What changed in the identifiers

| Target versus reference | Hidden regressions | Separate marginal error |
|---|---:|---:|
| Different ASCII digit sequence | 3 | 0 |
| Different alphanumeric sequence with identical digit sequence | 1 | 1 |
| Case only | 2 | 0 |
| Separator only or case plus separator | 0 | 0 |
| Unsupported representation | 0 | 0 |
| Total captures | 6 | 1 |

The hidden group was correct under the source reader and wrong under the target, with both passing common quality/schema and required-field presence. All six passed the target-specific cutoff. Five also passed the source reader's own cutoff. The marginal capture passed the transferred cutoff and failed the target-specific cutoff on the same target prediction. It is a distinct capture. Counts of physical documents across these groups must not be added. Four content discrepancies count captures, with no claim of four independent affected documents.

The frozen scorer preserves case, internal separators and leading zeros. The diagnostic compared alphanumeric sequences after accounting for case and permitted separators. The four differences that persist in the hidden group and the one in the marginal group concern the benchmark identifier content. No equivalence rule or reference was changed.

## Cached evidence and attribution

| Exact bounded literal in target tokens | Hidden | Marginal |
|---|---:|---:|
| Prediction only | 6 | 1 |
| Reference only | 0 | 0 |
| Both | 0 | 0 |
| Neither | 0 | 0 |

All seven target predictions had exact support within a single cached token. No reference had such support. The check is case-sensitive and uses ASCII alphanumeric boundaries. It cannot rule out split-token evidence or a differently represented reference. **Causal attribution remains UNKNOWN for all seven captures.** Reproducing the adapter outputs cannot distinguish recognition, segmentation, field selection or other upstream causes.

## Local verification

[Audit specification](SE10_SEMANTIC_VALIDITY_20261215.md) · [Unmodified runner](se10_semantic_audit.py) · [Aggregate stdout, LF](se10_validation.json)

At `ef9cf6b9b8957e7ecc6b9ee5ff149c26a17b1b51`, the locked environment passed 12/12 synthetic checks. Both passes verified the original lock and aggregate, source and asset pins, environment, roster, 720 capture hashes and the SE.08-R chain of 720 paired checkpoints. All three 720-capture matrices matched the archive exactly under common plus presence, covering gate-only replacement, same-target cutoff transfer versus requalification and reader-specific replacement. Per pass, all 14 frozen combined-domain adapter replays matched stored predictions across both readers. No OCR inference ran.

The two runs took 50.9461 and 18.0837 seconds wall time. Their stdout matched byte for byte. SHA-256 after LF normalization was `ae15b7cb06fbc935e6bbae6c26d669416035870cd88fbe9e7441c4ea597e2800`. Zero-count categories above are implicit in the sparse JSON counters.

Close SE.10 here. Frozen RQ1–RQ3 and SE.08-R results, SE.09 HOLD, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain unchanged.
