# SE.05 — EASE scientific contribution and reviewer risk resolution · 2026-12-13

**COMPLETE_BOUNDED_SCIENTIFIC_REVIEW / GO_SCOPED_EMPIRICAL_PAPER_PREPARATION / MATERIAL_NOVELTY_RISK_REMAINS / RESEARCH_SUBMISSION_HOLD.** Reviewed bb589702517f3d85483c9385de0220383e1de0d8. User authorized SE.05 (A/B/C scientific contribution, robustness, SE implications); not a manuscript rewrite, new algorithm, dataset, model, human gate, production modification or submission authorization. Read existing G13 author draft, WP-D, SE.03/04, locked confirmatory report/aggregate. No row-level outcomes, fresh holdout, new inference or human tasks.

## 1. Applicable standards and source limits
ACM SIGSOFT General and Benchmarking (of Software Systems) standards, https://www2.sigsoft.org/EmpiricalStandards/docs/standards, checked 2026-12-13. Benchmarking is appropriate: automated fixed workload and comparative system behavior, not human study or a novel optimization method. General essential attributes include appropriate question/method, collection and analysis, assumptions, evidence-linked conclusions, limitations, knowledge contribution, ethics; benchmarking requires benchmark choice, reproducible setup/workload, fair configuration comparison, stability/reliability and construct validity. Desirable includes usable supplements and independent replication; not an arbitrary mandatory number of datasets/readers. General standard cautions against HARKing, overscoped immature studies and additional unrelated analysis. Official EASE home and dates accessible (https://conf.researchr.org/home/ease-2027 and https://conf.researchr.org/dates/ease-2027); full Research CFP URL https://conf.researchr.org/track/ease-2027/ease-2027-papers failed on this pass. Use earlier verified WP-D CFP record provisionally (10 main + 2 refs, double anonymous, Open Science, 15 Jan abstract / 22 Jan paper AoE), recheck direct page before formatting/submission. No official numerical severity or acceptance score.

| Essential check | Evidence and assessment | Proportional action |
|---|---|---|
| Purpose and SE relevance | RQ1–RQ3, fixed modular pipeline, acceptance behavior | Explicitly name controlled paired benchmarking, not generic OCR optimization |
| Benchmark relevance/workload | MIDV-2020 annotated mock identities, scan/photo, 10 equal strata, 360 IDs, 720 captures, 1944 fields per reader | Justify paired physical capture and role-level ground truth, not representative real applicant traffic |
| Fairness | Identical rectified pixels on all 720, shared detector/KIE, same scorer, model-specific native preprocessing | State this is controlled component swap, not optimized vendor full-stack comparison; no SOTA claim |
| Collection/analysis | Pre-inference lock 740859c; 8 reserve replacements before inference; clustering at physical ID; thresholds from separate 50-ID dev set | Explain locked +2 pp practical margin as study-design value, not regulatory threshold; confidence-only vs stack explicit |
| Stability/reliability | 1440 archived executions, no recorded failure, 49 pre-lock tests, repeated aggregate byte-equivalence | Analysis replay != independent repeated inference. Check model/environment and deterministic behavior in existing receipts; if absent disclose, not a blanket new OCR sweep. Independent end-to-end replay not verified here |
| Construct validity | Exact eligible field correctness, value/missing/abstention distinctions | No identity authentication, fraud, real review cost, safety or calibrated probability claim |
| Conclusions/knowledge | RQ1–RQ3 and negative baseline sensitivity | Retain contribution boundary below; substantive originality still review risk |
| Ethics/transparency | Synthetic public benchmark source/attribution receipts reported, local raw/rights-controlled assets | Release-safe anonymous supplement and availability explanation outstanding; G09 release remains pending |
| Presentation | Author-review Markdown, 8 working references, no ACM build confirmed | Later page-budget build; no new sections for internal stages |

## 2. New executed robustness analysis: stacking the existing gates
Source research/evidence_contract/g13/confirmatory_aggregate.json, Git blob ae48ff25b78b60a4bd34d5129e28a102faa7c6f8. RQ2 is confidence-only same-output threshold contrast, not the common quality/schema gate. Let S be transfer-only target captures; G be target common-gate accepts. Error and correct subpopulations are disjoint, within each stratum. Given counts a=|S|, b=|G|, n=subpopulation size, max(0,a+b-n)<=|S intersect G|<=min(a,b). Compute separately for errors and correct, sum across ten types, also across two modalities, intersect valid intervals. This is an outer bound (no claim of globally sharp joint bounds across partitions), not confidence interval, fresh experiment, refitting or row-level replay. Gate and scores remain fixed; no new primary endpoint. Code checked both partitions total 720 captures, 220 target errors, 30 marginal errors, 34 marginal correct, 3 marginal wrong-value-containing errors, 100 target common-gate errors, 497 target common-gate correct and 7 hidden regressions. Exact core executed twice, identical receipt; wrapper not run on local Git environment.

| Type (nonzero margin) | Confidence-only marginal errors | With common gate: error bounds | Confidence-only marginal correct | With common gate: correct bounds |
|---|---:|---:|---:|---:|
| est_id | 14 | 11–14 | 0 | 0–0 |
| fin_id | 7 | 0–4 | 3 | 3–3 |
| grc_passport | 1 | 0–0 | 0 | 0–0 |
| lva_passport | 0 | 0–0 | 2 | 2–2 |
| rus_internalpassport | 8 | 0–4 | 0 | 0–0 |
| srb_passport | 0 | 0–0 | 21 | 21–21 |
| svk_id | 0 | 0–0 | 8 | 7–8 |
| Total | 30 | 11–22 | 34 | 33–34 |

- The transfer-only error effect with common quality/schema gate is bounded 11–22/720 = 1.53–3.06 pp; correct admissions lost by requalification 33–34/720 = 4.58–4.72 pp. The 2 pp practical margin lies inside the error interval; cannot claim it survives or is excluded. This is an illustrative conditional stack on unchanged predictions, not an actual composed-policy point estimate. At least 11 of the 14 Estonian nonvalue-only marginal errors pass common gate given the margins (69/72 erroneous target captures pass it); Greek marginal error cannot pass (0 common errors). No proof of specific mechanism beyond measured gate and error taxonomy.
- Prior independently specified full-presence condition bounds marginal erroneous admissions 0–3/720 = 0–0.42 pp; adding common gate cannot increase this fixed-output upper bound. Correctly specified full presence alone preserves correct captures. No runtime applicability classifier validated, no population claim. 27/30 marginal errors are nonvalue-only (missing/abstention/malformed category, not necessarily omissions alone), three contain wrong value; wrong-value cases may also lack fields.
- Under hypothetical two-term loss H per erroneous admit and C per rejected correct capture, stacked break-even H/C between 33/22=1.5 and 34/11=3.09 from outer bounds, not observed economics. Confidence-only 34/30=1.13; ideal presence at least 34/3=11.33 if nonzero. Optional discussion; not needed as extra table.
- Hidden common-gate regressions: 7/13 newly harmful occur with stable decision; margins do NOT identify how many of those seven contain a wrong value (0–7). Do not transfer six field-level wrong-value regressions into that capture subset. No evidence that hidden-regression finding survives independently validated completeness. Ordinary semantic diff remains necessary-condition baseline per SE.04. No new test-selector claim.

## 3. Contribution decision: one coherent empirical study
KDD 2020 Srivastava et al. https://www.kdd.org/kdd2020/accepted-papers/view/an-empirical-analysis-of-backward-compatibility-in-machine-learning-systems.html establishes ML upgrade regressions and downstream OCR example; Xu 2026 https://doi.org/10.3389/fmed.2026.1969081 addresses decision disagreement and fixed-capacity churn; UiPath guidance https://docs.uipath.com/document-understanding/automation-cloud/latest/classic-user-guide/training-high-performing-models already advises threshold reassessment; ConfBench https://arxiv.org/abs/2608.01792 studies KIE confidence under degradation; RiskBlend https://arxiv.org/abs/2608.27704 is relevant only if discussing test ranking (not proposed). No exhaustive absence claim; no novelty for paired transitions, threshold transfer, ordinary contracts or semantic diff.

Retain three linked contributions, not a list of internal phases:
1. Controlled empirical extension of ML backward compatibility to matched physical document captures and downstream role-specific extraction/admission, quantified regressions and stable-decision failures (13 field regressions, 7 hidden harmful admissions).
2. Prospectively specified confidence-only transfer effect isolated on identical target outputs, including coverage cost and same-workload reader comparisons as a separate contrast. Locked +4.17 pp [2.89,5.45] retained; 30 errors +34 correct, no claim requalification dominates at fixed coverage.
3. Boundary condition of the effect: observed nonvalue concentration and ordinary-validation sensitivity (new stack bounds +1.53–3.06 pp; full-presence upper +0.42 pp, exploratory). This strengthens interpretation, not causal proof of general interaction. Key knowledge is contextual quantification and conditions under which simple field validation can reduce the observed marginal effect. All comparisons bounded to one benchmark/pipeline/reader pair. Novelty remains material: a reviewer may judge empirical extension insufficient even with accurate reporting.

Engineering takeaway: qualification checklist, not a novel method or measured practitioner benefit: freeze input/roles/scorer; compare paired semantic outputs AND decisions; count newly erroneous/resolved and separate nonvalue/wrong-value; validate applicability/completeness before treating confidence cutoffs as interchangeable; evaluate transferred vs requalified threshold on identical target outputs and compare candidate readers separately at equal workload; log cost/coverage tradeoffs. Use full semantic-diff/change union for candidate coverage, verify correctness with oracle. Never equate unchanged output with correct output.

## 4. Reviewer risk disposition and stop rules
| Risk | Disposition | Residual / action |
|---|---|---|
| P0.1 novelty | MITIGATED_NOT_CLOSED | Three scoped contributions, closest prior art; still real significance/novelty rejection risk; no artificial novelty |
| P0.2 weak baseline | MITIGATED_NOT_CLOSED | New bounds and previous presence sensitivity; actual strong-policy paired effect not identified; no new raw replay required for bounded claims |
| P0.3 overclaim | CLAIM_BOUNDARY_RESOLVED_FOR_PLAN | Draft already cautious; verify final wording incl. confidence-only and posthoc bounds |
| P0.4 format/anonymity | DEFER_TO_FINAL_BUILD | Mandatory before submission; no claim done |
| P1.1/2 two models/one benchmark | ACCEPTED_LIMITATION | Scope controlled comparative study, not broad population; independent replication desirable, not mandatory |
| P1.3 concentration | MITIGATED | Type bounds and 22/30 two floor types, retain all strata |
| P1.4 construct | CLAIM_BOUNDARY_RESOLVED_FOR_PLAN | Extraction-admission only |
| P1.5 artifact | OPEN | Anonymous rights-compatible minimal package, clean replay check |
| P1.6 significance | MITIGATED_NOT_CLOSED | Checklist tied to measured outcomes, no actual practitioner validation claim |
| P1.7 closest prior art | AUDIT_COMPLETE_INTEGRATION_PENDING | Cite focused sources in later paper pass |
| P1.8 confirmatory vs exploratory | CLAIM_BOUNDARY_RESOLVED_FOR_PLAN | No endpoint changes; SE.03/05 posthoc, SE.04 dev, no new significance tests |

No extra experimental stage justified by these bounded claims. Do not reopen SE.04, G11/G12/G14 algorithms, fault injection, human surveys, broad dataset shopping or new inference. If author later requires actual composed-gate point estimate rather than valid bounds, targeted cached join could be considered under separate authorization and labelled posthoc, not new confirmation; optional not a gate for this plan. Stop scientific expansion here unless a specific evidence contradiction is discovered.

## 5. Next work: artifact readiness and single paper integration
Prepare minimum anonymous reproduction package from current G13 only: code/configs/pins, data selection/eligibility and source rights/attribution, environment, aggregate receipt + replay commands, no private identities/images/raw survey data, Data Availability statement with restrictions. Check clean local build/replay of allowed assets (Codex only if local dependency is necessary); do not reopen previously deferred G09 release or distribute ZIP. Then one concise author-review manuscript integration + ACM build, use 10 content pages as provisional ceiling. Main text: locked RQ1–3, one baseline-sensitivity paragraph/table, concise SE.03 observation, validity and checklist; supplement SE.04 finite abstraction, cross-architecture diagnostics, history and detailed receipts. No manuscript edits in this milestone. Author/mentor decisions and final format/rights checks remain outstanding; RESEARCH_SUBMISSION_HOLD unchanged. No acceptance probability claim.

Reproduce: node research/evidence_contract/g13/extension/se_testing/se05_stacked_gate_bounds.cjs from repo root. Receipt se05_stacked_gate_bounds.json.
