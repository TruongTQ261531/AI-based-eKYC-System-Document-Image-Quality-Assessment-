# Reviewer D — ACM formatting, references and scientific writing

Independent, single-pass review of the supplied v9 snapshot against the EASE 2027 RENE call. Citation numbers below refer to the 43-entry review PDF.

## 1. Paper summary

The paper asks whether optical perturbations help maintainers detect errors introduced by a replacement OCR reader. It distinguishes threshold reuse on fixed predictions, changes in accepted content across readers, and prioritization of a finite disagreement queue. The proposed motivation is plausible. Newly incorrect strings might be fragile, yet an incorrect decoder output can persist under degradation. The most persuasive counterexample at the system level is that six accepted identifiers became incorrect while the admission decision stayed constant.

## 2. Strengths

- The four research questions translate a software maintenance decision into measurable outcomes. Figure 1 conveys why checking only decisions can miss failures.
- The paper distinguishes fixed-budget yield from average precision and charges for scoring the entire queue. The warning and joint ranking are different operations.
- The discussion acknowledges overlap between panels, sensitivity to inference, and the limits of the post-hoc linkage. The paper offers a concrete release test even if the candidate probes add no value.

## 3. Major weaknesses

1. **Evidence for the central example.** Section 5 calls these “four reproduced crop errors.” The linkage summary reports zero independent links. Four is the number of regressions among six rows selected partly by the scores under investigation. The confidence-only sensitivity helps, but at two decimals the feasible range changes. Use “four crop regressions among the six score matches” consistently. State explicitly that the application observations alone cannot determine optical stability on the originating crops. Avoid attributing the six application failures to a demonstrated probe failure.
2. **Citation support.** The audit classifies [1, 2, 3, 26, 33, 39, 40] as unverified local records. This is a verification gap, not evidence of fabrication. Most consequentially, §3.4 calls the supervised comparator an adaptation of [40] without a checked methodological source. Identify the exact borrowed components and document the source, or describe the implemented control on its own terms while retaining appropriate attribution. For [42], resolve the mismatch between 14294–14303 in the paper and 14299–14308 in the author project against the edition cited. Verify the DOI separately. Do not infer that the two editions necessarily share pagination.
3. **Availability and provenance.** Section 8 names a zip and links an earlier archive. It gives no way to establish from the PDF alone that an anonymous reviewer can obtain this version. Confirm attachment or provide a tested anonymous route. Explain the specific reasons for omissions, distinguishing materials that were never retained from restrictions on sharing. The RapidOCR audit notes a v6 registry digest discrepancy. Identify the recorded timing model explicitly and distinguish any historical model whose identity cannot be established. A current repository link cannot identify the binary that generated an earlier result.

## 4. Minor weaknesses

- Section 3.2 describes a gate before bisection. Section 5 reports that the batch implementation evaluated the gate after probing. Separate the mathematical rule from actual execution order where cost is introduced.
- S1 panel B labels columns “v5 or transfer” and “v6 or refit.” The row with 499 correct and 145 erroneous captures is a v6 result. Mark the reader per row or split the panel. S1 panel C is clearer.
- The supplementary introduction ends its guide at S14. Include S15–S19 and point to the additional S11 analysis on page 16. Define AUROC and the PP-OCR version shorthand in the abstract.
- The S11 sensitivity table labels losses at or below zero “non degrading,” although positive losses up to five points also fall below the degradation criterion. Use explicit numeric bands.

## 5. Soundness

The confidence and old-headroom controls share the queue and budget with joint probing. Excluding a learned baseline requiring unavailable model outputs is defensible. Preserve this access qualification when discussing relative performance. Internal validity remains limited by selection of v6 boxes, absent development records and lack of a separate linkage key. Exact case-sensitive matching makes two of six cases dependent on identifier semantics. Mock identities, repeated templates and overlapping clips constrain external validity.

The Shared v6 change of −22.73 AUROC points survives in direction under the jackknife, but the adjusted tail summary changes from 0.0040 to 0.0696. This supports a large observed difference with method-sensitive inference. A mobile comparison with only ten regression-bearing templates cannot exclude a useful incremental benefit. The 304-template projection is conditional planning evidence. The non-significant contrasts would be insufficient as a stand-alone RENE contribution.

## 6. Significance

The evidence supports inspecting changed values on still-accepted captures. The trade of 34 additional correct admissions for one additional error under the full stack is practically useful. Neither a monetary optimum nor production latency follows from those counts. The observed ranking reversal and missed accepted errors fit RENE's emphasis on informative boundary conditions.

## 7. Novelty

The defensible gap is the incremental yield of a second set of black-box OCR probes at a fixed review budget, alongside admission replay. Negative flips, prioritizing uncertain cases and testing consistency already have precedents. The comparisons with RiskBlend, DISCERN and the Decision Consistency Framework help distinguish the task. The limited source access warrants a bounded novelty claim.

## 8. Verifiability and transparency

The coverage matrix distinguishes aggregate arithmetic from score-based analyses. I checked the 82-review confidence result of 11 hits against the matched-budget file. This is a different budget from the 65-review example with ten hits. The package supports checking both kinds of summary without establishing the origin of individual captures. I did not independently rerun OCR, verify a remote anonymous download or certify all publisher records.

## 9. Presentation and conference compliance

The source uses the requested sigconf, review and anonymous options, venue and dates. The main PDF has 11 letter pages. Main content ends on page 10 and page 11 contains only references. I found no obvious identifying author metadata or visible page overflow. The balance warning and uneven final reference columns are cosmetic. The 16-page landscape companion must remain a separate anonymous supplement. Its nonacm layout and custom margins would be inappropriate in the main submission. I found no page-limit basis for desk rejection. Section 3 is dense with score names. A shorter explanation of the operational choice before the equations would aid readers.

## 10. Questions for the authors

- Can a reviewer retrieve the exact v9 archive anonymously, and which historical model identifiers are independently recoverable?
- Which properties of [40] were implemented, and what documentary evidence establishes those properties?
- Which claims about individual errors survive if the capture-to-crop association is omitted entirely?

## 11. Recommendation

**−1 Weak Reject** on the simulated scale. The informative negative evidence merits consideration. The main concerns are overstatement of case provenance, the unsupported attribution of a comparator and uncertainty about access to the exact evidence.

## 12. Confidence

**High** for local PDF compliance and wording consistency. **Moderate** for the overall assessment because primary publication records and online artifact availability remain partly unverified.

## 13. What would change the recommendation?

Separate observed application failures from proxy-linked crop outcomes throughout. Resolve or narrow unsupported citations and explicitly identify the implemented comparator. Demonstrate anonymous access to the reviewed materials, documenting model and data limits. Keep the main inference centered on observed failures and the observed reversal. No positive mobile result is necessary.

## Evidence inspected

- Official call snapshot at /workspace/cfp, especially evaluation criteria, interpretation of negative results, open science, page limits, template and anonymity.
- manuscript_v9/main.tex, references.bib, main.log, rendered main.pdf including page overview, metadata and reference text, supplementary/supplementary_results.tex and the rendered companion PDF including selected tables and the final guard analysis.
- research/evidence_contract/rene_v9/claim_ledger.csv and literature files literature_search_log.md, source_notes.csv, reference_audit_v9.csv, citation_claim_mapping.csv and novelty_matrix_v9.csv. I tallied 21 partial, seven unverified, seven secondary, six primary and two program-verified records in the supplied audit.
- reviewer_artifact_v9/README.md, artifact_coverage_matrix.csv, linkage/linkage_summary.json, headroom/matched_budget_results.csv and statistical_robustness/statistical_sensitivity.csv.
