# Reviewer A — Empirical software engineering

Independent simulated review of the v10 draft, before revisions prompted by this review. **Score +1 on −3 to +3 (weak accept). Confidence 4/5.**

The most useful result for a maintainer is that a release can repair many fields while leaving newly broken identifiers on accepted captures. The design separates a reader replacement from a cutoff change on identical outputs. It also compares inexpensive controls on the full disagreement queue, including changes between two wrong values. These choices support a bounded negative result about release checks.

I read the manuscript, S1–S19 and historical tables, and the artifact README. I independently grouped the released field scores by field and reader, filtered on unequal prediction groups and ranked by incumbent confidence and the joint T4 product. On M519-PROSP I obtained 12 versus 28 hits at 81 reviews and 10 versus 9 hits at 65 reviews. Neither ordering had a boundary tie in these four lists. Combining each pair of lists would require 130 and 95 reviews, confirming S9. The strict warning found 30/35 and 6/12 at different workloads. These are distinct estimands. Capture-level conclusions rely on the archived aggregates because the release lacks the original paired records.

## Objections and requested changes

1. **A1 — Construct validity of the guard comparison (major).** All four studio degradations caught by T4 and missed by confidence in H11 depend on the scoring of dates. In `reference/semantic_sensitivity.csv`, treating date-format parser mismatches as immaterial leaves 22, 20 and 18 errors for v4, v5 and v6 on Shared, and 48, 47 and 38 on All. For v5 and v6 replaced by v4, the resulting losses are 2/1,492 and 4/1,492 on Shared, and 1/1,644 and 10/1,644 on All. All fall below 5 percentage points. With signal decisions fixed, these four T4 stops become false alarms. Report this as a retrospective sensitivity. The lexical tags alone cannot establish semantic equivalence. A parser contract matters to any recommendation about the guard.

2. **A2 — Practical significance of RQ1 (moderate).** Using `reference/S1c_validation_replay.csv`, after both validation checks the accepted error fractions are 14/510 and 13/475, approximately 2.75% and 2.74%. Recalibration gives up 34 correct admissions for one fewer erroneous admission. This does not establish equivalence or an economically preferable policy. Recommend evaluating both cutoffs under the intended checks and loss assumptions. The locked 4.17-point difference concerns all captures before extra validation.

3. **A3 — Internal validity and reporting (minor).** H11 describes all 40 added directions as reversals. In `reference/guard_boundary_results.csv`, 24 reverse original directions and 16 cover both directions between v4 and EasyOCR or Tesseract. S16 attributes four-decimal inputs to H8, which displays three decimals for headroom. Cite `reference/S8_forensic_6_plus_1.csv` for the matching precision.

4. **A4 — Scope of RQ3 and RQ4 (residual limitation).** The mobile task uses annotated fields. Equal inspection counts assume comparable work, and a human might resolve multiple fields in one document review. The six hidden capture errors have no independently verified crop links. Thus the queue experiment cannot estimate how many hidden application errors probing would find. Preserve this distinction in the abstract and conclusion. A future test needs untouched templates, keyed capture and crop records, and measured review effort.

## Grounds for rejection

I would reject a claim of general guard superiority, an unconditional cutoff prescription, or an assertion that the crop study validates detection of hidden application errors. The score release cannot establish those claims, and the nested studio populations and reused mobile sources cannot provide independent replication. The finite-queue findings and documented limits justify weak acceptance as a negative-results study.
