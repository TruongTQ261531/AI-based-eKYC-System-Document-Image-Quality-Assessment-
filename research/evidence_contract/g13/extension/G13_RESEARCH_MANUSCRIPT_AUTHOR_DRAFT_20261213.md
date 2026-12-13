# When Better OCR Changes Acceptance Decisions: A Paired Study of Component Upgrades in Identity-Document Processing

Author-review draft · 2026-12-13 · NOT FOR SUBMISSION · RESEARCH_SUBMISSION_HOLD. This is a new G13 manuscript draft, not a revision of the frozen G11 manuscript or a claim of independent validation. Internal provenance and links belong in the claim ledger, not in the submitted anonymous manuscript.

## Abstract

Replacing an AI recognizer can improve aggregate extraction accuracy without preserving downstream acceptance decisions. We examine this issue in a modular identity-document processing pipeline through a paired benchmark study of two OCR recognizers sharing localization, detection and field extraction. We used 50 mock physical identities for development and a prospectively locked cohort of 360 additional project-unexposed identities, comprising 720 matched scan/photo captures. Replacement increased critical-field correctness from 1,517/1,944 to 1,582/1,944, while introducing 13 field regressions. On identical target predictions, transporting the incumbent's development-derived confidence cutoff instead of requalifying it admitted 30 additional erroneous captures (4.17 percentage points, prespecified clustered 95% interval 2.89–5.45) and 34 additional correct captures. The common quality-and-schema gate concealed 13 newly erroneous admissions behind 15 resolutions. However, post-confirmation aggregate analysis shows that 27 of the 30 marginal errors had only non-value errors; conditioning both policies on independently specified required-field presence bounds the observed marginal effect to at most 0.42 percentage points if applicability is complete and correct. On development, an ordinary completeness gate and chronological recovery rule recovered ten correct captures without additional erroneous admissions, obviating the targeted new-method proposal. The findings support evaluating component upgrades jointly with downstream field contracts, admission transitions and workload; they do not establish universal confidence-transfer harm or a new algorithm.

## 1. Introduction

AI components are commonly replaced inside larger software systems rather than deployed in isolation. In document processing, a recognizer emits text and confidence scores, a field adapter assigns values to semantic roles, and an acceptance policy determines which outputs proceed. An improvement in a component metric need not imply that the system's established operating policy retains its intended behavior. This matters for identity-document extraction, where a correctly recognized string can be assigned to the wrong field and a plausible but incomplete record can satisfy a prediction-dependent schema.

Existing work on backward compatibility establishes that improvements in aggregate model accuracy can coincide with instance-level regressions, including downstream consequences of OCR changes [1]. Selective classification and confidence calibration already supply tools for choosing operating points [2–4]. Our question is narrower: how do downstream critical-field correctness, admission transitions, and acceptance workload change when an OCR recognizer is replaced inside a fixed modular pipeline, and how sensitive is the observed threshold-transfer effect to stronger ordinary field validation?

We contribute (i) a paired characterization of component replacement with physical-ID clustering, (ii) a prespecified same-target-output comparison isolating numeric cutoff transport from changes in reader outputs, and (iii) a transparent negative baseline challenge showing that much of the observed threshold effect depends on incomplete extraction and a permissive validation policy. The practical contribution is evidence about conditions under which requalification is useful, not a novel optimizer, calibrator, detector, or dataset. The negative findings are part of the evidence and not excluded from the analysis.

## 2. Background and related work

Backward compatibility in ML systems concerns instances previously handled correctly that regress under replacement; Srivastava et al. study this problem and include an OCR-derived downstream example [1]. Our experiment extends that setting with matched physical-document captures, role-specific downstream correctness and explicit acceptance decisions. This is an empirical extension, not first discovery of component regressions. Confidence calibration [2], selective prediction [3], and risk-control frameworks [4] address distinct objectives: probability calibration, selective ranking, and statistical guarantees. Transporting a numeric score threshold is different from changing ranking on a fixed set of scores. Monotone transformations cannot improve an exact-budget ranking when ties are unchanged. ConfBench [5] studies KIE confidence under degradation and review budgets; our comparison instead locks a source and target cutoff before applying both to identical target outputs.

Document benchmarks such as MIDV-2020 [6] provide annotated mock identity documents and modalities, while constrained field extraction such as Glean [7] already uses typed candidates and role constraints. Recent identity-document authentication work [8] also uses OCR-driven semantic checks; it targets authentication rather than the extraction-admission endpoint here. We do not claim novelty for completeness, chronological assignment, MRZ checks, or OCR comparison itself. The distinction between missing fields and wrong values is central to interpreting our empirical results. The proposed joint assignment and active-qualification extensions were not pursued as algorithmic contributions because conventional mechanisms were sufficient or covered by prior work.

## 3. Study design

### Research questions
RQ1: How does replacement of the recognizer change correctness at field, capture and physical-ID levels?
RQ2 (primary): On identical target outputs, what excess erroneous-admission prevalence results from transporting the incumbent's numeric confidence cutoff rather than using the target-specific cutoff?
RQ3: How do fixed gate decisions and erroneous admissions change after replacement, including at identical acceptance workloads?

The later stronger-baseline and error-composition analyses are exploratory sensitivities of these questions, not additional prespecified confirmatory hypotheses.

### Data and configurations
We used MIDV-2020 mock documents [6]. Development consisted of 50 physical IDs (100 captures, 268 eligible fields per reader). The prospective cohort was selected from a project exposure-audited 778-ID frame after exclusion of 192 historical and 30 additional development identities. It contains 360 physical IDs, 36 per document type, with matched author photo and upright scan (720 captures, 1,944 eligible field observations per reader). Selection used deterministic within-type SHA-256 ranking. Eight candidates with incompatible author quadrilateral/decoded EXIF geometry were replaced by the next eligible same-type reserve before the pre-inference lock. Archive-member and annotation joins established lineage; content corroboration uniquely matched 355/360 pairs. The remaining five retained author archive/template joins. Project exposure checks cannot establish vendor pretraining independence.

RapidOCR Latin v5 is the incumbent, PP-OCRv6 Medium the target. Both use the same rectified input pixels, shared detector and frozen domain field adapter, with native recognizer preprocessing. The adapter outputs document number, date of birth and expiry where applicable. Its status distinguishes value, missing, abstained and malformed. The benchmark scorer compares eligible normalized values to author annotations; capture correctness requires all eligible fields correct. No reference values enter the reader or acceptance policy. The legacy common gate combines image quality with a prediction-dependent schema requiring an identifier and validating supplied dates; missing or abstained dates do not become mandatory in this policy. This is an explicit limitation, not an independently specified completeness contract.

### Outcomes and estimands
For capture j of identity i, let Y_m=1 if all eligible fields are correct under reader m, A_m=1 if its policy accepts, H_m=A_m(1-Y_m), and C_m=A_mY_m. Report coverage mean(A), erroneous-admission prevalence mean(H), correct-admission prevalence mean(C), accepted risk sum(H)/sum(A), and error-conditioned false pass sum(H)/sum(1-Y) when denominators are nonzero. The word 'erroneous admission' denotes benchmark extraction errors accepted by a gate, not measured fraud, identity verification, regulatory harm or actual onboarding.

Native confidence is the mean emitted OCR-token confidence (empty list zero), not a calibrated probability of document correctness. On 100 development captures each reader's frozen whole-tie quantile-80 rule accepts 80; cutoffs are 0.8693748584397717 and 0.9018063934947688. Apply both cutoffs to the same target scores for RQ2. For each ID compute the mean of the two paired H differences (transfer minus requalified); estimate the equally weighted ten-type mean. The practical margin +0.02 was frozen in the protocol. The primary two-sided 95% interval uses within-type cluster variance and 350 degrees of freedom; a 10,000-draw stratified paired bootstrap is a sensitivity. Secondary intervals are descriptive. For RQ3, exact-budget comparisons rerank both readers at 50/70/80/90% coverage, keeping physical IDs and both captures paired in resampling. The reader-specific and same-target comparisons answer different questions. The pre-inference roster, hashes, thresholds, models, evaluator and analysis were committed before inference. No retrospective change to the primary endpoint.

## 4. Results

### RQ1: improvements coexist with regressions
| Unit | Correct→correct | Correct→error | Error→correct | Error→error | Accuracy before→after |
|---|---:|---:|---:|---:|---:|
| Field | 1504 | 13 | 78 | 349 | 1517/1944→1582/1944 |
| Capture | 452 | 8 | 48 | 212 | 460/720→500/720 |
| Physical ID (both captures) | 197 | 5 | 25 | 133 | 202/360→222/360 |

The field increase is 3.34 pp (descriptive 95% interval 2.47–4.22); capture increase is 5.56 pp (3.75–7.36). Six field regressions are missing, six wrong values and one abstention; ten occur on photos and three on scans. The target remains at zero correct fields among 144 Russian internal-passport observations. This is an important capability limitation, not a reason to remove that stratum. Spanish IDs account for eight of 13 field regressions. The effects reflect the fixed benchmark mixture.

### RQ2: numeric cutoff portability
| Policy on target output | Accepted | Correct accepted | Erroneous accepted | Accepted risk |
|---|---:|---:|---:|---:|
| Transfer incumbent cutoff | 644 | 499 | 145 | 22.52% |
| Requalify target cutoff | 580 | 465 | 115 | 19.83% |

The prespecified excess erroneous-admission prevalence is 30/720=4.17 pp (95% interval 2.89–5.45; stratified bootstrap 2.92–5.42), exceeding the +2 pp margin for this locked policy contrast. The policies are nested; transfer adds 64 admissions, 30 erroneous and 34 correct. Thirty distinct physical IDs contribute one additional erroneous capture each. The marginal error fraction is 46.88% (paired bootstrap 35.85–58.21). This is a coverage trade-off, not an improvement at equal coverage. Seventeen marginal errors occur on photos and 13 on scans. Counts by type are Estonian 14, Russian internal passport 8, Finnish 7, Greek 1; all other types zero. Neither score threshold is a guarantee of low risk.

### RQ3: acceptance churn and workload
The common quality/schema gate accepts 558/720 incumbent captures (102 errors) and 597/720 target captures (100 errors). Thirteen newly erroneous admissions and 15 resolutions explain the net reduction of two; seven of eight capture regressions pass the common gate in both configurations. Erroneous-admission prevalence changes -0.28 pp (descriptive interval -1.81 to +1.25); error-conditioned false pass changes +6.22 pp (+2.50 to +10.05), because the total erroneous-capture denominator changes. Do not conflate these metrics. Native TD3 results are retrospective for an applicable subset, and do not imply verified downstream field binding.

| Exact budget | Incumbent erroneous / accepted | Target erroneous / accepted | Risk difference, pp [descriptive 95%] |
|---|---:|---:|---:|
| 50% | 83/360 | 59/360 | -6.67 [-10.28,-3.33] |
| 70% | 141/504 | 92/504 | -9.72 [-13.10,-6.94] |
| 80% | 171/576 | 114/576 | -9.90 [-12.50,-7.12] |
| 90% | 209/648 | 148/648 | -9.41 [-11.42,-6.94] |

At matched 80% workload the target has 57 fewer erroneous admissions; this contrasts reader rankings and correctness, not numeric threshold requalification on fixed target scores.

## 5. Exploratory baseline challenge and boundary of the primary finding

### Error composition and stronger field contracts
Of the 30 marginal erroneous admissions in RQ2, 27 have only non-value errors and three contain at least one wrong value. The latter category may also contain omissions. Twenty-two errors occur in two strata where all target captures contain at least one field error. This concentration limits generalizability. Excluding both strata descriptively leaves 8/576=1.39 pp, changing the estimand; it is not an alternate primary test.

Consider a fixed mask M requiring value presence in each independently specified applicable required role, and intersect both existing confidence policies with M. Their nesting is preserved, and the residual excess equals the count of original marginal errors passing M. If the same seven-type completeness scope used in development is independently supplied, at least 20 non-value-only marginal errors cannot pass; the cohort residual is at most 10/720=1.39 pp. Under complete and correct independent applicability across all types, at most the three wrong-value-containing errors could survive, giving at most 3/720=0.42 pp, potentially zero. These are deterministic post-confirmation upper bounds on fixed outputs, not confidence intervals, observed runtime policy outcomes, or population effects. They do not establish an effect after repair or refitting. The original result remains valid for its prespecified contrast, but does not support a claim that a practically large effect persists under strong field contracts.

### Ordinary recovery on exposed development
A type-conditional completeness overlay applied to the original target common gate retains all 72 correct admissions and rejects 12 non-value-only erroneous captures (85 accepts/13 erroneous before; 73/1 after). A frozen earliest/latest date rule then fills 22 omitted dates correctly, recovers ten complete captures on six physical IDs, and increases admissions to 83 with one erroneous admission. A naive singleton rule fills ten dates correctly and three incorrectly, creating one additional erroneous admission; an ordinary label/geometry assignment fills none because recognized date anchors are absent. The chronology rule resolves the targeted residual on these development cases, so a proposed new role-disambiguation method was stopped. It can confuse issue and expiry dates in other cases and is not a generally valid extraction guarantee.

Combining the published development margins yields exactly one marginal erroneous admission under transfer versus none under requalification after the stronger gate, in both historical cross-fitted splits (original excess 6 and 5 pp). Both splits reuse the same identities. After repair, the aggregate permits 8–13 or 6–10 marginal correct admissions lost by requalification, not a single exact coverage estimate. Among the 83 repaired-gate accepts, 82 are correct; selecting exactly 80 of these allows at most one error, but this bound does not measure a new ranking or justify dropping required-field validation to reach 90% coverage. All findings in this paragraph are exploratory, conditional on known type applicability and previously exposed data. No fresh cohort was used to validate the repaired pipeline.

## 6. Implications for software engineering

The evidence suggests a qualification procedure, not a novel algorithm: hold the input and downstream field definitions fixed when comparing recognizers; record paired correctness and admission transitions; establish required roles independently of emitted outputs; separate missing/abstention from wrong values; compare raw threshold transfer on identical target outputs and reader rankings at identical budgets; verify scope and workload before deploying a new policy. A permissive schema can amplify an apparently large cutoff effect, while a completeness rule can reduce coverage unless extraction itself is repaired.

A two-term illustrative loss assigns Hcost to each erroneous admission and Ccost to each rejected fully correct capture. Under the original RQ2 contrast requalification changes loss by 34*Ccost - 30*Hcost, so its preference depends on Hcost/Ccost > 34/30. Under ideal independent full-field presence, at most three marginal errors remain and the 34 marginal correct captures remain eligible for this presence check; the illustrative break-even ratio is at least 34/3 (infinite if no errors remain). These are hypothetical weights, not measured operational costs or recommended deployment thresholds. No claim about fraud or regulatory compliance follows.

## 7. Threats to validity

Construct: field correctness is author-annotation exactness, not the authenticity or identity verification of real applicants. Native token confidence is not a calibrated document risk. The prediction-dependent schema is weak, and stronger type-conditioned contracts are conditional diagnostics rather than validated runtime classification. Annotation eligibility and date normalization define the endpoint. Internal: common rectification hashes, fixed scorer, frozen thresholds and pre-inference enrollment reduce confounding for the recognizer contrast, but recognizer-specific preprocessing changes and unknown pretraining exposure remain. Eight replacements preceded inference; all attrition and scope decisions are disclosed. The diagnostic date rule was investigated on already exposed data, and all later composition bounds are explicitly post-confirmation. Conclusion: physical-ID clustering preserves paired dependence; secondary intervals are descriptive, rare wrong-value and TD3 endpoints have limited precision, and two development splits do not constitute independent replications. External: mock MIDV-2020 benchmark, balanced type distribution, two related modular OCR systems, shared KIE, Russian and Estonian failure strata, and finite workload range constrain generalization. A cached weaker Vintern model is diagnostic only; a competitive independent architecture or benchmark has not qualified. Do not claim all real documents, OCR versions or VLMs share these effects.

## 8. Reproducibility and conclusion

All 1,440 reader-capture executions completed without recorded failure, on identical rectified pixels per capture. Paired compute was 7,150.16 s in the archived run, not a universal latency estimate. The lock, aggregate counts, code and exact replay commands exist in the research repository; 49 pre-lock tests passed and repeated analysis produced identical aggregate bytes under LF normalization. Source rights and attribution receipts are retained locally. Independent verification requires the pinned assets, official source access and the restricted/private artifact boundaries. An anonymized, rights-compatible supplement is not yet approved or released; it must be verified against the SIGSOFT Open Science Policy before submission. The final paper must not point to the identified development repository as an anonymous supplement. AI use and author verification must be disclosed under applicable ACM policy.

Component accuracy and downstream acceptance are distinct quantities. The controlled study establishes a particular threshold-transfer effect and paired admission churn, but ordinary completeness and recovery explain a substantial portion of the signal. The strongest justified contribution is a bounded empirical account of when a confidence transfer effect appears and why stronger baselines matter, not an algorithmic superiority claim.

## Working references (verify final BibTeX before ACM build)
[1] Srivastava et al. An Empirical Analysis of Backward Compatibility in Machine Learning Systems. KDD 2020. https://arxiv.org/abs/2008.04572
[2] Guo et al. On Calibration of Modern Neural Networks. ICML 2017. https://proceedings.mlr.press/v70/guo17a.html
[3] Geifman and El-Yaniv. Selective Classification for Deep Neural Networks. NeurIPS 2017. https://arxiv.org/abs/1705.08500
[4] Angelopoulos et al. Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. https://arxiv.org/abs/2110.01052
[5] ConfBench. 2026 preprint. https://arxiv.org/html/2608.01792v1 (verify final metadata)
[6] Bulatov et al. MIDV-2020: A Comprehensive Benchmark Dataset for Identity Document Analysis. https://arxiv.org/abs/2107.00396
[7] Tata et al. Glean: Structured Extractions from Templatic Documents. PVLDB 2021. https://research.google/pubs/glean-structured-extractions-from-templatic-documents/
[8] Lim and Tee. An Explainable AI Framework for Identity Document Authentication in AML/KYC Verification. Future Internet 2026. https://doi.org/10.3390/fi18090485 (indexed abstract only in this review)
