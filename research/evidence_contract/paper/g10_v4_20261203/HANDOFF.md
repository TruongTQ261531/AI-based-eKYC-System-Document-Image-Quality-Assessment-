# G10 v4 technical verification · 3 December 2026

The local ACM candidate uses the complete scientific source at 5742e6c (including 15991efc). The source hash and output hashes are in [build.json](build.json). The PDF, main.tex and references.bib reside beside this report in the local worktree. Their exclusion from Git preserves the pending anonymous review workflow.

| Manuscript claim | Status | Evidence and verification |
|---|---|---|
| §3.2, §4.1 matched controls | PASS | Fresh development execution of d4_controls.cases and compare_pair. Same 72 cases evaluated twice. For each tier, 6 FAULT→UNKNOWN, 2 NO_FAULT→UNKNOWN, zero binary reversals. |
| §4.1 checked/flat | PASS | Invoked policy.evaluate(flat=True) with the checked inputs on both tiers. Matched state and grade in 72+72; reasons differed on 28+10. Both use the same resolver. |
| §4.2 accounting | PASS except wording | Direct proof, independent enumeration and counterexamples in [math audit](MATH.md). Applies to the labeled subset of the fixed paired frame. |
| §4.2 simulation | PASS within design | Read calibration.json and held_out.json, counting only entries with probability cells. 23×(800+1600)=55,200 simulated cohorts shared across methods. Reused prior saved-summary recount of 194 checks for the three interval procedures. All three failed the selected joint requirements in both phases at ≤200 document IDs. No new cohorts generated. |
| §4.3 eligibility | PASS as historical evidence | Read G04.5 aggregate compatibility receipt. 37 candidates on 18 IDs, 11 on 11 IDs mismatch field slot, 26 on 16 IDs mismatch precision, 0 compatible. No new private audit or reader verdict. |
| §7 historical validation | PASS as provenance | Preserve the historical local-overlay run (153 passed, one failure under an empty-trust test assumption) and subsequent tracked-trust run (224 passed). Neither full test run was repeated. |
| §7 replication | PASS for bounded scope | Reopened the existing ZIP. Verified CRC, exact manifest membership and each payload SHA-256, 62 payloads plus manifest; digest in verification.json. Reused prior isolated Windows receipt. Replays arithmetic and selected synthetic tests; excludes full legacy data, new Monte Carlo runs and original image audit. G09 RELEASE_PENDING. |
| §§1–2 significance and novelty | NOT_VERIFIABLE | Literature supports the antecedents, with incomplete full-text coverage. No direct head-to-head utility study. See [21-item bibliography audit](BIBLIOGRAPHY.md). |

## Build and review

Rechecked the [official Research Papers CFP](https://conf.researchr.org/track/ease-2027/ease-2027-papers). ACM sigconf/review/anonymous, double-anonymous supplements, PDF through EasyChair, maximum ten pages of main material and up to two more solely for references. Abstract 15 January and paper 22 January 2027 AoE. Open Science policy applies. Conditional Data Availability explains the unpublished exact-version candidate and the restricted material.

Tectonic 0.17 with cached acmart 1.83 compiled six US-letter pages. Reviewed rendered pages 1–6: opening abstract and introduction; related-methods table and method; mechanism and equations; transition/parity tables and paired results; simulation/compatibility/checklist tables and limitations; availability, conclusion and references. Six tables, no standalone figures in the source. No overfull boxes or missing characters. All 21 citation keys resolve, eleven fonts embedded, PDF Author empty. Checked source, extracted PDF text, metadata stream and URI annotations for known organizer identifiers, private paths and development labels. Underfull spacing and fifteen optional bibliographic-field warnings remain. Check the final class distribution, reference copyediting and final supplement/disclosure wording before submission. A transient build overlapping the bibliography update failed; the verified PDF was compiled after the input files were stable.

## Corrections for the manuscript owner

1. Use “fraction of cases with a withdrawn alarm” at §4.2. This wording is incorporated in the local typeset candidate.
2. Describe 94% and 98.12% as two probability-mixture targets under different conditioning, rather than a measured temporal improvement. Retain the positive-denominator condition.
3. Cite the final NIST report title, the 2021 issue for the online-2019 IEEE article and the published conference versions when appropriate. The bibliography audit records source and version. Keep the access limitation on the Jiang paper explicit.
4. Decide whether the domain-specific evaluation-design diagnosis is significant enough for the Research Papers track. Approve the exact scope and anonymous distribution route before changing Data Availability. The MIT notice must accompany any authorized G09 distribution.

GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, NOVELTY_NOT_ESTABLISHED, NOT_SUBMISSION_READY, P5B INFEASIBLE, G09 RELEASE_PENDING, TASK 6B/7B BLOCKED, G03.6/G07B blocked, C2 reference actions DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT.

[Verification receipt](verification.json) · [Prior archive hashes and implementation bindings](../technical_20261203/evidence.json)
