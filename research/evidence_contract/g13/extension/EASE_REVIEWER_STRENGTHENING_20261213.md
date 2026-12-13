# EASE 2027 · G13 reviewer-strengthening audit · 2026-12-13

Decision: **GO_STRENGTHEN_EMPIRICAL_EVIDENCE / HOLD_NEW_METHOD_CLAIM / RESEARCH_SUBMISSION_HOLD**. G14 is optional, not a required direction. Preserve G09 RELEASE_PENDING and frozen G13 confirmation; no new human labels, surveys, acquisition, training, new permissions, OCR or fresh holdout access. This is a post-confirmation aggregate audit, not a new confirmatory experiment or a release decision.

## Sources and venue
Reviewed snapshot d1d715d792e47f795ee9755165d2d819e59a3a0a. Inputs: ../CONFIRMATORY_RESULTS_20261211.md; ../EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md; ../confirmatory_aggregate.json (Git blob ae48ff25b78b60a4bd34d5129e28a102faa7c6f8); LOCAL_VALIDATION_RESULTS.md; role_assignment/ROLE_ASSIGNMENT_RESULTS.md and SCIENTIFIC_HANDOFF.md. The aggregate recount used only published numeric summaries, not per-ID outputs or fresh data.
EASE is ICORE2026 A (https://portal.core.edu.au/conf-ranks/1022/). Research track abstract 2027-01-15 and paper 2027-01-22 AoE (https://conf.researchr.org/dates/ease-2027; official announcement https://www.linkedin.com/posts/easeconference_ease2027cfpresearchtrack-activity-7502306346302640128-0O-k). The announcement references SIGSOFT Empirical Standards (https://www2.sigsoft.org/EmpiricalStandards/docs/standards). Direct detailed 2027 CFP could not be opened; previous-year criteria (https://conf.researchr.org/track/ease-2026/ease-2026-research-papers) guide the provisional audit, not a substitute for checking the final instructions.

## New aggregate result: sensitivity to a stronger field-presence contract
On identical target outputs, transfer accepts 644 (145 errors, 499 correct) and requalification accepts 580 (115 errors, 465 correct). The policies are nested; the 64 marginal accepts contain 30 errors and 34 correct. The original predeclared effect +4.17 pp, 95% CI [2.89,5.45] remains valid for the locked comparison. This does not establish a same-workload policy improvement.

Recount by subtracting after from before in rq3.confidence.target_only_transfer_vs_requalification.accepted_error_composition, also in each type stratum, and reconcile correct marginal admissions against rq2_primary.sensitivity. Disjoint error-capture classes: nonvalue-only and at least one wrong value (the latter may also have omissions).

| Type | Nonvalue-only marginal errors | Marginal errors with wrong value | Marginal correct |
|---|---:|---:|---:|
| alb_id | 0 | 0 | 0 |
| aze_passport | 0 | 0 | 0 |
| esp_id | 0 | 0 | 0 |
| est_id | 14 | 0 | 0 |
| fin_id | 6 | 1 | 3 |
| grc_passport | 1 | 0 | 0 |
| lva_passport | 0 | 0 | 2 |
| rus_internalpassport | 6 | 2 | 0 |
| srb_passport | 0 | 0 | 21 |
| svk_id | 0 | 0 | 8 |
| Total | 27 | 3 | 34 |

All reconciliation assertions passed: 27+3=30, 30+34=64, zero target-only admissions.
Consider a fixed independent contract presence mask M(x) requiring value status in every eligible required role. This is a conditional analysis assuming correct externally specified applicability, not a runtime classifier or ground-truth-dependent deployment policy. Same target outputs and numeric cutoffs; no repairs, fitting or threshold changes. The excess harmful count after intersecting both policies with M is the number of originally marginal errors passing M, hence nonnegative and never increases. Every nonvalue-only error in the covered scope fails presence. The seven-type conditional completeness scope already used in development (alb, aze, esp, est, fin, srb, svk) contains at least 20 such marginal errors (14 est + 6 fin). With even that limited scope, excess is at most 10/720 = 1.389 pp. If all eligible required roles are independently known across all types, excess is at most 3/720 = 0.417 pp (possibly zero because wrong-value captures may also omit fields). Both point-effect upper bounds are below the original +2 pp practical margin. These are deterministic bounds on the published cohort, not confidence intervals or new population inferences. This does not invalidate the original result or prove any effect for repaired predictions or newly calibrated cutoffs. A mere presence check retains all marginal correct captures under the assumed correct contract; an additional quality/syntax gate need not do so. No assumption that complete values are correct.

## New significance and heterogeneity analysis
22/30 (73.33%) marginal errors are in Estonian and Russian internal-passport strata; all 72 target captures in each stratum have at least one error. Removing both strata descriptively leaves 8/576=1.389 pp, below the locked margin; this changes the estimand and is not a new confirmatory test. Report both all-cohort and sensitivity, never hide low-performing types. 27/30=90% marginal errors are nonvalue-only, not identity-value mistakes. Wrong-value marginal error count is 3 (0.417 pp over 720 captures), not a measured identity fraud rate.

A simple illustrative loss model weights each erroneous admission by H and each rejected fully correct capture by C (positive weights; no measured costs; no claims about actual manual review or user behavior). For unchanged target outputs, loss difference requalified minus transferred = 34*C - 30*H; requalification preferable only if H/C > 34/30=1.1333 under this two-term model. Under perfect independent presence applicability on all roles, at most 3 marginal erroneous admissions remain while 34 marginal correct remain; break-even H/C at least 34/3=11.333 (infinite if zero errors remain). This is not deployment advice nor cost measurement. Equal-budget reader comparisons are distinct from this threshold contrast.

## Reviewer objection -> repair
- Novelty: Srivastava et al. KDD 2020 (https://arxiv.org/abs/2008.04572) already treats downstream regression from ML updates including OCR; selective classification under shift (https://pmc.ncbi.nlm.nih.gov/articles/PMC12470254/) already treats risk/coverage and threshold choice. Keep scoped empirical extension, no novel calibrator, optimizer, or new algorithm claim. G14-A and semantic assignment retain their NO-GO decisions.
- Soundness: preserve same-output primary comparison and clustered uncertainty; add explicit stronger-baseline sensitivity bound, no relabeling or posthoc exclusions from primary. Distinguish omission, wrong value, syntactic validation, correctness and admission.
- Significance: present marginal admission trade-off and type dependence, practical margin conditional on baseline; no claim that confidence transfer causes identity fraud or a generally unsafe system.
- External validity: two readers share geometry/detector/KIE; synthetic benchmark; balanced type mixture and floor strata; one qualified architecture family. Independent architecture or rights-cleared benchmark replication would improve this, but feasibility has not been established. Do not reopen broad dataset/model search.
- Verifiability: publish allowed code, configs, test receipts, deterministic reproduction recipe and numeric aggregate tables with explicit rights and anonymity limitations. Existing local cache not independently rerun here; verify artifact readiness without releasing raw data or changing G09.
- Presentation: one coherent paper on component replacement and downstream acceptance policy; separate original locked results, exploratory development fixes and post-confirmation aggregate sensitivity. No inflated novelty scores or acceptance estimates.

## Bounded next investment decision
First, strengthen the G13 paper and artifact against the above objections; do not start another speculative algorithm. On existing exposed development only, freeze independent role applicability (conditional if runtime type unknown), ordinary completeness, extrema as diagnostic (issue/expiry ambiguity counterexample), and conventional risk/coverage comparators. A single targeted cache diagnostic may estimate the residual under these policies at matched coverage/workload and identify whether incorrect *values* (not omissions) remain with sufficient independent support. No fresh holdout or raw confirmatory outcomes for method selection. If later a retrospective comparison on already-opened G13 confirmation is separately authorized, label it posthoc and do not tune it. A new confirmation requires separate protocol, rights, untouched data and authorization.

Algorithmic novelty is optional and not established. An eligible method candidate must solve a consequential residual under equally informed conventional baselines, have a mechanism not reducible to existing selective prediction, constrained assignment, or risk control, and demonstrate an incremental benefit with feasible independent evaluation. No GO for a new algorithm at this snapshot. If no residual passes these criteria, prioritize independent replication feasibility and a transparent empirical paper over new heuristics. The current +4.17 pp result alone is not sufficient evidence that the effect survives a strong field contract. Submission remains HOLD. No claim of EASE acceptance.
