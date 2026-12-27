# Reviewer D — Scientific writing and ACM presentation

Independent review of the pre-correction v8 snapshot. I inspected the main and supplementary TeX sources, PDFs (SHA-256 prefixes `3a8af17a3303` and `377263b078f1`), rendered figures, logs, selected supplementary CSVs and local package instructions. I compared the v7 abstract and figure inventory. I used the EASE 2027 RENE call’s published criteria. I did not rerun OCR or verify remote access.

## Summary

The paper asks whether stability under image degradation helps maintainers identify newly broken OCR outputs. Its strongest result is that the system can keep accepting a document whose identifier has regressed. Of six such cases, four recurred when the crops were read separately. None of those four became less stable. There is also substantial evidence that standalone stability can rank errors poorly on studio crops. The incremental value of probing a second engine remains uncertain.

## Strengths

- The paper now gives a concrete test a maintainer can perform. Figure 1 shows precisely why a changed-decision test misses six of nine newly erroneous admissions under the stated gate. Figure 4 translates ranking metrics into hits for a fixed number of inspections.
- The revised four-of-six account is a material improvement over v7’s abstract. S8 identifies the discordant crop reads and documents the score-based linkage. This changes the interpretation of the result.
- The text separates thresholds on identical v6 predictions from cross-version admission changes. The locked and subsequent analyses are identified. The authors disclose AI assistance.

## Major weaknesses and corrections

1. **The headline needs the acceptance policy and denominator.** The abstract and first sentence of the conclusion can be read as saying six failures passed both complete stacks. Figure 1 uses quality, schema and presence checks only. The discussion reports five of eight when each reader’s own cutoff is included. Add the 1,944 fields and 720 captures, and state which policy produced six. Suggested wording follows. “Of 720 captures, six acquired incorrect identifiers yet passed both versions’ quality, schema and required-field checks. Five still passed when we added each version’s confidence threshold.” Preserve the separate four-of-six crop finding.
2. **The abstract changes both score and dataset between adjacent claims.** A reader might infer that the same hybrid lost 22.73 points. Figure 2 shows standalone v6 differences of +1.79 points on mobile and −22.73 on Shared. Only the latter excludes zero. The hybrid’s Shared estimate is −9.72 with adjusted p = 0.1264. Lead with the two standalone estimates, describe the mobile estimate as uncertain and report the hybrid gains separately. A causal claim about image quality would exceed these observational comparisons.
3. **Traceability of the newer results needs work.** Figure 4 cites S13 for paired uncertainty, but the S13 PDF works through only v5 to v6 at 20%, and its CSV has no interval columns. Cite S7a for both upgrades and budgets, and S13 for the worked example. The data statement identifies the earlier archive by URL but gives no access route for the separate companion. Identify the anonymous attachment or repository for the new analyses, figures and tables. The inspected v8 manuscript README still instructs readers to build v7 and discusses only S1–S12.

## Minor weaknesses

- In Figure 1 the correct/incorrect labels appear upstream of “Gate”. To prevent the impression that the gate uses a reference, label the comparison as an offline audit inside the graphic. The caption already makes the distinction.
- Replace “fields” by “crops” in the two studio rows of Table 1. A role can contribute two boxes. Expand AUROC at first use and give “T2” and “T4” a short plain-language definition before the equations.
- The list of six controls and the four negative ablations are unusually dense. Explain what “zero-cut accuracy” measures or move the unexplained median-centering result to S9. State how the bisection updates the lower and upper bounds after a match or mismatch.
- The single term “Guarded” is easy to misread. Keep Table 3’s note that the stored confidence policy uses a T4 stop. Point readers from that note to S11 for the later disagreements.

## Novelty

Moderate. The contribution lies in showing how a known update failure survives application checks, and in distinguishing the cost and value of candidate probes from those of incumbent probes. The setting and comparison are more original than the underlying stability heuristic.

## Soundness

The evidence supports a counterexample to treating stability as correctness. It also supports a substantial ranking deficit for a specific studio population. With only 12 regressions on ten templates in the prospective v5 to v6 queue, the uncertainty around a gain of one hit is consequential. The paper appropriately avoids claiming equivalence. RENE’s standard for meaningful negatives is met most clearly by the observed studio loss and concrete failure cases.

## Significance

The distinction between decisions and returned content is useful beyond this reader. The same number of reviews can retrieve 28 versus 12 regressions in one upgrade and 9 versus 10 in the next. That comparison gives practitioners a reason to evaluate actual yield before spending on probes.

## Verifiability and transparency

S1/S1c, S7a, S8 and S13 make central counts and contrasts inspectable. S14 explains how the missing pixel mask was reconstructed. The local reviewer README distinguishes aggregate checks, score replay and unavailable fresh inference well. The absence of paired capture inputs and an independent linkage key prevents a reviewer from independently reconstructing the full admission story. Retain these limitations in the paper itself.

## Presentation and ACM compliance

The review PDF uses the requested anonymous, numbered, two-column sigconf format and conference metadata. Text ends on page 10, references continue alone on page 11, within the ten-plus-two limit. I found embedded fonts, no visible author identity in the inspected PDF metadata, no unresolved citations or overfull boxes in the logs and no visible figure clipping. All four figures have descriptions. Figure 2 flags the different axis scales. Figure 3 uses shape and underlining alongside color. Table 1 first appears on page 4, well after the design begins on page 2. Moving it earlier would help. The separate 11-page landscape companion should remain external to the article. The call requires anonymous supporting material and does not itself establish an upload slot.

## Threats to validity

The six cases span four IDs and include two changes of case. The proxy join, overlap between cohorts, use of v6 boxes, shared video sources and the shift in extraction procedure constrain mechanism and generalization claims. The four reproduced errors demonstrate possibility. Their frequency outside these examples is unknown.

## Questions for the authors

1. What would be required to verify the six capture-to-crop matches without relying on rounded scores?
2. Which anonymous resource gives reviewers the expanded eight-ordering results and their intervals?
3. Would the release policy count case-only differences as regressions? Keep the exact-match result and its sensitivity visible together.

## Recommendation and confidence

**+1 Weak Accept**, using the simulated −3 to +3 scale because the public call lists criteria without an internal scoring rubric. The observed failures, practical testing recommendation and improved qualification of the negative evidence justify publication. The abstract’s scope, traceability of the new comparisons and limited independent verification temper my enthusiasm.

**Confidence 4/5** in the writing and format assessment. Lower confidence in end-to-end reproducibility because the historical inference inputs are unavailable.
