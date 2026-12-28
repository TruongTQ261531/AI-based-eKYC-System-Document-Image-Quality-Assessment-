# Reviewer A — Empirical Software Engineering

## 1. Summary

The paper asks whether black-box optical probes help maintainers find newly broken OCR fields after a component replacement. RQ1 separates the impact of reusing a confidence cutoff on fixed v6 predictions from changes across readers. RQ2 studies discrimination and transfer, RQ3 studies inspection yield, and RQ4 examines missed failures and costs. The strongest negative result is a large observed loss in correctness discrimination on studio v6. The incremental benefit of querying the candidate during mobile regression review remains open.

## 2. Strengths

- The gap between average discrimination and actionable regression yield is well motivated. Retaining disagreements where both readers are wrong avoids giving the prioritizer an oracle.
- Using the same queue and budget, averaging boundary ties and counting queries across the whole queue makes the comparisons interpretable. The cheap controls include incumbent confidence, confidence changes, pixel filtering and random ordering.
- The authors distinguish threshold effects, field changes and admission changes, disclose shared observations, and report sensitivity to the inference method. Table S17 makes the primary interval unusually easy to audit from frequencies.

## 3. Major weaknesses

**The study's principal motivation and strongest evidence concern different endpoints.** The gap in the introduction concerns whether extra candidate queries find more regressions. The locked endpoint is erroneous admissions on identical v6 scores without the application gates. Standalone correctness AUROC uses all crops, while the prioritizer uses a product on disagreements. A failure of the former need not imply a failure of the latter. Even the strict decrease rule and the product behave differently. On Shared v5→v6, the rule finds one of five regressions at two inspections (S15). This direct, albeit sparse, observation deserves priority over the four inferred links. The proposed bridge to the application depends on matching the very scores being studied. In `linkage/linkage_comparison.csv`, Hidden 4 maps to two incorrect crop readings and Hidden 6 to two correct ones. Confidence-only matching is useful corroboration, but no independent provenance check exists. Remove “reproduced crop errors” from the discussion or establish a keyed link.

**The strategy set materially affects the economic conclusion.** S19 clearly limits optimization to eight orderings, but omits incumbent T2 and a simple two-stage policy. I recomputed the following from `reviewer_artifact_v9/data/deidentified_field_scores_v2.jsonl.gz`, joining by field within M519-PROSP, filtering unequal prediction groups and using incumbent correctness as the hit indicator. For a budget of B, shortlist the top 2B by incumbent T2 including boundary ties, query candidate T2 only there, then rank that shortlist by the paper's joint T2 product and average ties at B. No labels enter either ranking.

| Policy, no cache | v4→v5 hits in 81 | Call ceiling | v5→v6 hits in 65 | Call ceiling |
|---|---:|---:|---:|---:|
| Incumbent confidence | 12 | 0 | 10 | 0 |
| Incumbent T2 | 23.5 | 2,842 | 9 | 2,289 |
| Two-stage T2 | 29.5 | 3,976 | 8 | 3,199 |
| Exhaustive joint T2 | 28 | 5,684 | 8 | 4,578 |

The shortlists contain 162 and 130 fields. The ceiling is seven times queue size plus seven times shortlist size. In the first queue this policy gains 1.5 expected hits while saving 1,708 calls over exhaustive T2. This is an exploratory counterexample to extrapolating S19's optimum. The paper's pairwise break-even arithmetic is correct. Add this comparison with paired uncertainty and keep claims conditional on the strategy set. Candidate queries should be compared at both matched depth and matched cost. The serial timings in S12 also show that equal prices per query are a consequential assumption.

**The incremental-value question lacks precision.** Only four of twelve within-family queues support intervals. On mobile v5→v6, the 12 regressions span ten templates. A3 admits −15.8 to +28.6 pp at 20%. Both a useful improvement and material harm remain plausible. All three supported same-family mobile A3 estimates are positive. Counting intervals above zero across dependent comparisons cannot demonstrate an absence of benefit. The authors properly acknowledge this. S10 and `scripts/power.py` extrapolate square-root scaling to 304 independent templates for 80% power at 10 pp. This is a useful planning scenario, with no evidence that 10 pp is the team's minimum worthwhile effect. The RENE call explicitly cautions against grounding a negative contribution mainly in low power. Center the paper on directly observed counterexamples and method sensitivity, or supply independent event-rich data for the stronger claim.

## 4. Minor weaknesses

- The term “prospective” needs its qualification at first use. All 33 active templates and 43% of clips overlap the diagnostic sample.
- Explain the practical bases for the 2 pp admission margin, 5 pp degradation definition, −0.02 guard and 20% inspection budget. The two risk denominators are particularly easy to confuse.
- Give the per-type concentration of the locked result in the main text. Estonia alone contributes 14 of 30 extra errors, and six types contribute none (`threshold/threshold_sufficient_statistics.csv`).

## 5. Soundness

**Construct validity.** Two of six hidden identifiers differ only by case. The sensitivity analysis is important. A transcription discrepancy is observable, while actual user harm and the cost of obtaining a reference remain unmeasured.

**Internal validity.** The matched v6 comparison isolates the realized cutoffs, conditional on development fitting. The unavailable development scores prevent accounting for fitting variability or boundary ties. Selecting v6 boxes on overlaps and changing extraction and acquisition together confound explanations of the mobile/studio difference.

**Conclusion validity.** The stratified ID calculation is credible conditional on the supplied counts. The locked estimate is 4.17 pp with a 2.89–5.45 pp interval (`threshold/threshold_ci_reproduction.csv`). With presence checks only one extra error remains. The historical uncentered bootstrap sign tails lack exact null calibration. In `statistical_robustness/alternative_inference.py` and S18, jackknife Holm adjustment changes Shared v6 from .0040 to .0696. Both pointwise intervals remain negative. Holm within a panel and contrast does not control selection across all endpoints. Present the observed loss and uncertainty together wherever significance is encoded.

**External validity.** The mock IDs, clustered templates, nested studio panels, common reader lineage and oracle mobile boxes limit generalization. S11's three near-boundary losses all exceed 5 pp and include no same-family change. Guard performance near the decision boundary remains untested on the safe side.

## 6. Significance and RENE fit

The official EASE 2027 RENE call welcomes informative failures, inexpensive baselines and method-sensitive reversals. The studio loss and the practical recommendation to check changed values even among unchanged admissions fit well. The distinction between 30 excess admissions without gates and one with presence is operationally useful. The single remaining error trades against 34 correct admissions, so deployment advice needs local loss weights. This is a negative-result study with retrospective sensitivity analyses, with no claim to direct replication.

## 7. Novelty

Negative flips and perturbation consistency have precedents. The useful extension is estimating the marginal yield of probing both black-box readers on realistic disagreement queues. The paper motivates fragility as a hypothesis but gives limited evidence that practitioners expect this particular bisection score or product to work. Explain how the expected relationship follows from prior findings and where it fails.

## 8. Verifiability and transparency

I independently obtained Shared v6 AUROCs of 0.861375 for confidence and 0.634083 for T4 from the released scores using half credit for ties. I also recovered 30/35 and 6/12 warning hits at loads of 201/406 and 82/327, matching S15 and `headroom/matched_budget_results.csv`. The field export supports substantive independent checks. The coverage matrix correctly distinguishes aggregate checks from recomputation. Capture gates, development refitting, the full hybrid inputs and individual timings remain unauditable from the bundle. Report why each omitted input is unavailable and release de-identified paired gate flags and a frozen protocol if recoverable. I did not rerun OCR or the entire artifact pipeline.

## 9. Presentation and compliance

The main PDF has 11 pages, references begin on page 10, and page 11 contains references. The anonymous ACM class, conference metadata, blank author metadata and AI disclosure are visible. This appears consistent with the official 10-page main-text limit plus up to two references-only pages. I did not verify anonymity or availability of the linked historical archive. Make the current package accessible anonymously and explain release limits under the call's open-science guidance. The many acronyms, populations and secondary tests obscure the answer to the release question. Move guard extensions to the supplement and use the space for a clear mapping from each RQ to its population, unit and evidence status.

## 10. Questions for the authors

1. Can an independent key or archived gate-level replay resolve the two discordant application/crop outcomes?
2. How does the choice of policy change when candidate calls are restricted to an incumbent shortlist and priced separately by reader?
3. Which prespecified hypothesis concerns regression retrieval itself, and what gain would justify the queries?

## 11. Recommendation

**−1, Weak Reject** on the simulated −3 Strong Reject to +3 Strong Accept scale, with 0 Borderline. The directly verifiable negative observations merit publication consideration. The connection to application failures and the choice of cost-effective review strategy are less secure than the paper's framing suggests.

## 12. Confidence

**4/5.** I checked the score-level comparisons, supplementary analyses and archived frequency evidence. Original OCR execution and the lost linkage remain outside the verifiable record.

## 13. What would change my recommendation

I would move toward acceptance if the paper made the directly observed failure cases and discrimination reversal primary, kept the six application cases separate from the unverified crop links, and tested the inexpensive staged and incumbent T2 controls. A stronger conclusion about negligible incremental yield would additionally need independently sampled templates and intervals excluding a justified worthwhile gain.
