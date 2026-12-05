# When Literal Checks Do Not Establish Reference Eligibility: A Bounded Study of Test-Oracle Evaluation in AI Document Extraction

**Scientific finalization — readiness-reviewed author-review candidate, 5 December 2026.** Development source; not submission-ready. Retains G05 v4 as an immutable predecessor and incorporates the G05 v5/G05.7 decision review and G10 mathematical/QA corrections. The main evidence remains the same three bounded strata. G05.6 is retained separately as an exploratory boundary example, not a fourth empirical result. Remove this development note from any anonymous typeset version.

## Abstract

A reference can satisfy its literal checks without supporting the intended test of an AI document reader. In a historical source-removal panel of 37 candidates across 18 mock documents, all 37 pass machine-readable-zone (MRZ) literal checks but none satisfies the frozen comparator's native field and precision requirements (11 source-slot and 26 precision mismatches). We examine what this incompatibility means for a proposed efficacy comparison. Holding reader outputs and shared guards fixed, a literal-validation intervention on 72 authored controls at each of two evidence tiers withdraws eight binary pointwise verdicts, including six alarms, without reversing a binary verdict. A flat classifier sharing the checked resolver matches all 144 tested pointwise state-and-grade pairs. Finite-frame accounting shows that withdrawn alarms alone cannot identify changes in false-alarm rate or sensitivity without independent fault truth. In an archived simulation of 55,200 synthetic cohorts, none of three procedures meets the selected joint calibration and power requirements within the 200-document budget. The findings document why this evaluation cannot establish the intended efficacy claim and motivate an ordered preflight of reference eligibility, matched endpoints and outputs, truth availability and statistical design. They do not establish algorithmic novelty, natural reader-fault effectiveness or a validated general evaluation framework.

## 1. Introduction

A mismatch between an extracted document field and a declared expected value is not necessarily a reader fault. The declared value can refer to a different field, represent a different precision, or rely on evidence that no longer supports the comparison. Conversely, rejecting an inadmissible reference can remove an alarm without correcting an erroneous reader output. An evaluation that reports only the number of alarms may therefore reward a guard for withholding judgments.

Our organizing question is: **under what conditions can a change in reference admissibility be interpreted as a change in test quality?** We study a frozen pointwise comparator for document extraction, not a new OCR model, authentication mechanism or general oracle architecture. The comparison isolates acceptance of declared MRZ metadata. A stricter arm additionally validates the literal and its agreement with the declared value. Neither arm may silently change the target field.

The motivating design problem is concrete: a historical source-removal panel passed all 37 literal checks, yet none of its candidates was compatible with the locked field and precision. The decision affected is whether to enroll a panel for an efficacy comparison, not whether its documents are authentic. We provide three linked, bounded analyses: a matched mechanism characterization on authored controls (RQ1), exact finite-frame accounting with an archived design-calibration study (RQ2), and a diagnosis of the historical panel's compatibility (RQ3). These distinguish what can change in the software, what truth and statistical design are needed to interpret that change, and whether the proposed comparison can be instantiated at all. A favorable alarm count cannot rescue an incompatible endpoint.

A practical implication is an ordered evaluation checklist that separates reference eligibility, paired outputs, oracle decisions and independent fault truth. It is derived from the observed and analyzed failure modes, not validated as a new general framework. The individual concepts of oracle assessment, reference validation, preconditions, abstention and finite counting are established. We make no priority or architectural superiority claim; the significance of their domain-specific integration must be judged against that prior work.

## 2. Background and related work

Test-oracle assessment is distinct from testing the system under test [1]. Jahangirova et al. identify assertion deficiencies with generated tests and mutants and study human-assisted oracle improvement [13,14,18]. GAssert uses evidence about correct and incorrect program states to search for improved Boolean assertions [19]. Our intervention does not search for an improved assertion, correct a declared reference or improve a reader. It can withhold an existing binary decision. Metamorphic testing has been applied to classifiers and entity extraction [2,16], including work that optimizes relations for both fault exposure and false-alarm avoidance [3]. Jiang et al. show that satisfied metamorphic relations can mask failing executions and distort evaluations of sentiment-analysis systems [20]. Their relation-level finding motivates scrutiny of the test outcome; our pointwise guard is a different intervention and does not measure the same endpoint. We do not equate a satisfied relation with a verified nonfault. In static analysis, Kang, Aw and Lo [22, Sections 5.1–5.3] vary the reference revision used by a warning-label heuristic, examine disagreement with human judgments and distinguish unconfirmed warnings from supported labels. They already demonstrate why reference construction can affect evaluation conclusions. Their intervention changes the basis for labeling warning actionability; ours holds the declared reference payload and reader outputs fixed while varying literal admission at a native-field comparator. We separate pre-comparison eligibility from post-comparison withdrawal and derive the truth allocation needed to interpret the latter. This is a distinction between study designs, not a priority claim, a new general reference-validation principle or evidence of superiority over their method.

Uncertainty-aware oracle specifications and preconditions [15], selective classification [4], and the effect of benchmark label errors [17] are established research directions. Diagnostic accuracy studies also distinguish missing reference-standard observations, missing tests and inconclusive outcomes [21]. This is a methodological analogy, not a claim that clinical diagnostic estimates apply to software testing. For our fixed matched frame, a missing reader output, an ineligible reference, an oracle abstention and missing independent fault truth must be recorded separately.

In document processing, comparing printed and machine-readable fields and verifying check digits are established practices [6,10,11]. LMDX explicitly localizes extracted document information [5]. Document QA benchmarks vary answerability or evidence sufficiency and evaluate model abstention [8,9,12]. These studies challenge any broad claim about validation, grounding or abstention novelty. The present intervention instead operates on an oracle with fixed reader outputs and reference payload; its objective is to characterize the interpretation of that intervention, not to outperform these methods.

| Prior approach | Evaluation target and intervention | Truth or evidence and endpoint | Relationship to this study |
| --- | --- | --- | --- |
| Oracle assessment and GAssert [13,14,18,19] | Assess or repair executable assertions | Generated tests, mutants, assessed states; oracle deficiencies | D4 changes reference admissibility only; no repair or effectiveness comparison. |
| False satisfaction in MT [20] | Relation-level evaluation of sentiment systems | Failing executions despite relation satisfaction | D4 analyzes pointwise verdict withdrawal, not false-satisfaction frequency. |
| False-alarm detector evaluation [22] | Static-analysis warnings; reference revision and labeling heuristic | Warning labels and human judgments | Reference design matters in both domains; this case isolates a document-field guard, not a new generic lesson or competing detector. |
| Uncertainty-wise oracles [15] | Preconditions and uncertainty-aware oracle definitions | Operational assumptions; oracle assessment | Preconditions are not new; source eligibility and independent fault truth are separate here. |
| MRZ/VIZ checks and document grounding [5,6,10,11] | Extraction, localization or consistency/authentication | Field values, literals, templates or document classification | Checksum validity is not native-field identity or independent reader-fault truth. |
| Selective prediction and answerability [4,8,9,12] | Prediction or response abstention | Correctness/answerability and coverage | Here the abstaining component is a test oracle, not the reader. |
| Missing labels and inconclusive diagnostic results [17,21] | Accuracy evaluation with imperfect/missing references | Label validity or missingness | No assumption that labeled-subset contrasts identify full-frame effects. |

This is a targeted positioning comparison, not a systematic literature review or a head-to-head effectiveness study. The candidate contribution is a worked evaluation-design diagnosis for the specified document-source comparator. Its added value must be a material decision about the intended comparison beyond ordinary schema and protocol validation, not simply a different application domain. Existing reference-quality, oracle-assessment and task-aware scoring practices are credible alternatives. The targeted review does not establish priority or rule out equivalent diagnoses in prior work.

## 3. Research questions and method

RQ1: Which pointwise state transitions are possible under the frozen literal-validation intervention, and which are observed on the constructed controls?

RQ2: What tradeoffs between false-alarm withdrawal, coverage and sensitivity follow from those transitions, and how feasible is the previously evaluated statistical design under its resource limits?

RQ3: Can a historical source-removal panel supply inputs compatible with the frozen comparator at the declared field and precision?

### 3.1 Matched comparators

The unit of RQ1 is a paired case with the same immutable reference payload, reader outputs, image/field bindings, mutation, authority/approval set, contract, endpoint and evidence tier (1 or 2). Both arms use the same evaluation function; the asserted arm changes a single resolver call to accept canonical MRZ metadata at the supported field and kind. The checked arm additionally requires a valid TD3 literal that agrees with that declaration. Neither arm substitutes a conflicting literal value for the declaration. Removal is handled before literal parsing; unresolved active sources propagate uncertainty rather than being silently discarded. Shared guards check structural validity, provenance, source inventory and evidence tier.

For an additional negative control, a flat field classifier uses the same checked resolver and information. On a resolved field it tests presence and canonical equality; on an exhaustively removed field, absence satisfies the predicate. It is not a raw-string-only OCR baseline and does not independently implement the resolver. This controls for information and separates field-classifier form from the admissibility guard. Diagnostic reason strings and runtime are not constrained to match.

Pointwise decisions are FAULT (alarm), NO_FAULT, UNKNOWN (withheld) and INVALID_TEST (shared invalidity, not an abstention). Relation and structure are separate endpoints; the transition argument concerns pointwise only. Missing paired outputs and exceptions are not classified as UNKNOWN for this analysis.

### 3.2 Evidence strata and denominators

Three strata are retained and never pooled. The 72 authored development cases extend 58 frozen symbolic controls with 14 additions. The original checked expectations come from the published frozen run; the new cases and selected ablation expectations are specified in the control generator. They exercise checksum and literal defects, incompatible precision, common binding guards, source support, valid-reference parity and correlated wrong references. Authored truth for symbolic examples is not passed to the arms and is not independently observed fault truth. These cases are deliberately constructed, not randomly sampled. The same 72 cases are evaluated at both tiers.

The P5B archived simulation is a design feasibility study, not a real reader benchmark. The historical technical audit uses a fixed 37-candidate panel from MIDV-2020 mock documents [7]; it evaluates compatibility, not oracle efficacy. No private reviewer judgments or new empirical labels enter the manuscript.

For RQ2, define a complete matched analysis frame of D>0 cases with both oracle evaluations. Binary coverage is the fraction of all D cases returning FAULT or NO_FAULT, so shared INVALID_TEST and UNKNOWN are nonbinary. FAR is the fraction of labeled nonfault cases with FAULT; all-fault sensitivity here is the fraction of labeled fault cases with FAULT, retaining abstentions and invalid verdicts in the denominator. These are labeled-subset finite-frame estimands, not latent population parameters. Truth is shared across arms and defined independently of their decisions. Missing outputs must be reported upstream, outside this paired frame; missing truth remains within D for coverage but not in the binary truth denominators. N=0 or F=0 makes the respective rate undefined (NA). Selective risk, when reported, uses binary decisions with available truth and a nonzero denominator.

### 3.3 AI-assisted research activities

OpenAI ChatGPT and Codex assisted with research planning, development and review of analysis code and tests, targeted literature screening, and drafting and revising the manuscript. Codex also assisted with recounting archived results, checking finite-frame calculations, verifying references, and typesetting and inspecting the earlier anonymous paper. The evaluation distinguishes executable checks on authored controls, saved simulation results and historical compatibility evidence. AI-assisted critical readings were internal development activities, not external peer review. ChatGPT assisted with the present evidence integration and wording revision; no new experimental execution is reported for this revision. Historical per-run model snapshots and some human validation details are not established by the available records. No claim of independent human validation is made by this disclosure.

## 4. Results

### 4.1 Withdrawal-only mechanism and equal-information comparison

| Asserted / Checked | FAULT | NO_FAULT | UNKNOWN | INVALID_TEST |
|---|---:|---:|---:|---:|
| FAULT | 23 / 8 | — | 6 / 6 | — |
| NO_FAULT | — | 5 / 2 | 2 / 2 | — |
| UNKNOWN | — | — | 31 / 49 | — |
| INVALID_TEST | — | — | — | 5 / 5 |

Entries are counts at tier 1 / tier 2, each using the same 72 controls. A dash is a transition ruled out by the pinned pointwise mechanism under the shared-input assumptions. Tier 1 has 36 asserted and 28 checked binary verdicts (50.0% and 38.9%); tier 2 has 18 and 10 (25.0% and 13.9%). Each loses eight binary verdicts (11.1 percentage points), six of which are alarms. The 144 tier-case evaluations are not 144 independent cases. All six reachable state-pair categories occur in the controls, not all possible input combinations. The six withdrawn alarms must not be described as six independently verified false alarms. A separate descriptive recount of the saved rows finds eight pointwise changes, five relation-state changes and zero structure-state changes at each tier; three cases per tier change only the pointwise endpoint (no relation-only changes). This is an observed finite-control contrast, not a theorem about the relation or structure endpoints, nor a new evaluator run.

The implementation review confirms the following invariant. Shared pre-resolution guards cannot yield an INVALID_TEST difference. If checked resolves a supported field or establishes exhaustive removal, the corresponding asserted path has the same accepted canonical values, source IDs and grade. Checked does not continue with a surviving source after rejecting an unresolved active source; it also handles removal before literal parsing. For the matched inputs and tier, any checked binary verdict therefore agrees with asserted. This is a code-derived statement for the pinned implementation, not a universal property of reference validation.

A technical follow-up executed the existing development cases against the equal-information flat classifier.

| Evidence tier | Cases | Checked / flat state and grade matches | Reason-string differences |
| --- | ---: | ---: | ---: |
| 1 | 72 | 72/72 | 28 |
| 2 | 72 | 72/72 | 10 |
| Total tier-case evaluations | 144 | 144/144 | 38 |

The implementation argument and the 144 matches establish parity at the evaluated pointwise interface, not parity of reason traces, other endpoints or cost. The reason differences have not been evaluated for debugging utility. The outcome is consistent with an equivalent flat predicate when the resolver is held fixed, so no architecture advantage follows. A simple predicate deprived of the checked resolver's information is not a matched alternative.

The assumptions matter. If a different resolver replaces a disagreeing declaration A with a valid literal B, the reader output A could change from NO_FAULT to FAULT; the invariant no longer applies. A post-hoc checksum gate could also reject a removed source that the frozen resolver never parses. Finally, a body value and a valid literal can agree on an incorrect identity; correlated wrong-reference controls show why both arms can be wrong despite agreement. These are boundary examples, not new empirical frequencies.

### 4.2 Alarm-specific accounting and statistical feasibility

Let C be checked binary coverage, A the count of FAULT-to-UNKNOWN and B the count of NO_FAULT-to-UNKNOWN in the matched frame. Under the invariant, binary coverage loss is exactly (A+B)/D. With shared independent truth, let N and F denote the labeled nonfault and fault counts, U=D−N−F the count without binary truth, and H, K and L the allocation of A withdrawn alarms to these three classes. Then

A = H + K + L, with 0≤H≤N, 0≤K≤F, 0≤L≤U.

For N>0, the labeled-subset FAR reduction is H/N. For F>0, the labeled-subset all-fault sensitivity loss is K/F. Hence

0 ≤ ΔFAR ≤ min(1,A/N) ≤ min(1,D(1−C)/N).

The last term is the original coverage bound; the alarm-specific bound is no weaker. Jointly H+K≤A; if truth is complete, H+K=A. If only D,N,F,A are given, eliminating L gives the joint feasible set max(0,A−U)≤H+K≤A within the class capacities. The sharp marginal count limits are

max(0,A−F−U) ≤ H ≤ min(A,N),
max(0,A−N−U) ≤ K ≤ min(A,F).

Each endpoint is attainable by distributing A alarms among available class capacities, but the two marginal extremes need not be jointly attainable. Division by a positive denominator yields labeled-subset rate limits. These are exact elementary count constraints, not confidence intervals; they use no missing-at-random assumption. When N=0 or F=0, the respective rate is NA. A prior finite integer-capacity check over D=1,…,16 found no discrepancy in 12,596 count configurations and 74,612 feasible allocations. This check is algebraic sanity testing, not evaluation of a reader.

For the saved controls, A=6 and B=2 at each tier. The fraction of cases with a withdrawn alarm is 6/72=8.3%, while the loss of binary coverage is 8/72=11.1 percentage points. Conditional on an asserted alarm, the withdrawal fractions are 6/29 (tier 1) and 6/14 (tier 2); these are different denominators. Neither number is a measured real-world FAR reduction. As an illustration only, suppose a complete 100-case frame has 80 nonfaults and 20 faults and loses six alarms and two non-alarm verdicts. All six withdrawn alarms could be on nonfaults (7.5-point FAR reduction, no sensitivity loss), or all on faults (no FAR reduction, 30-point sensitivity loss). Coverage falls eight points either way. No empirical allocation is asserted.

A panel in which every otherwise admissible case exercises an actively rejected MRZ source after mutation yields zero checked binary coverage. Its labeled-subset all-fault sensitivity is zero **only if F>0**, and otherwise NA. Increasing the sample size under this design cannot repair zero coverage. Mixed intervention designs can have different estimands. Missing truth is not equivalent to the unknown frequency of faults, and N/D is not generally one minus fault prevalence.

The archived P5B design evaluated 23 feasible synthetic scenarios of 24 planned entries (one infeasible probability mixture excluded before sampling), with 800 calibration and 1,600 held-out cohorts per scenario, total 55,200. The design was recorded before execution; the phases use different data seeds and the same thresholds/procedures. Each cohort is shared across methods; document ID is the budget unit (50, 100, 150 or 200), with four cases per ID or a fixed cycling case count. The simulation includes within-ID dependence, optional dependence among IDs of the same template, sparse faults and truth missingness that may depend on outcomes. D4-compatible mixed/active families are distinguished from stress scenarios allowing transitions outside the D4 invariant. The locked decision targets were a binary-coverage floor of 0.80, a sensitivity floor of 0.80 and a FAR-reduction margin of 0.05. The simulated operating-characteristic targets were 80% power, 5% type-I error and 95% one-sided lower-bound coverage. For method selection, each stage used pointwise 95% Wilson limits on simulated proportions: FEASIBLE required the lower power limit to be at least 0.80, the upper size limit at most 0.05 and lower coverage limits at least 0.95 at the prespecified decision points. A method was INFEASIBLE if the upper power limit fell below 0.80, any lower size limit exceeded 0.05 or any upper coverage limit fell below 0.95; otherwise the decision was INSUFFICIENT_EVIDENCE. Both stages had to qualify separately, without tuning a winner on the held-out results. The Wilson limits address Monte Carlo uncertainty pointwise, not a simultaneous confidence guarantee. The table reports the held-out mixed 200-ID alternative and sensitivity-null boundary; coverage is conditional on issuing all three bounds.

| Procedure | Joint pass, mixed alternative | Joint false pass, sensitivity null | Sensitivity coverage, mixed alternative |
|---|---:|---:|---:|
| Percentile v3 | 1553/1600 (97.1%) | 147/1600 (9.2%) | 1381/1599 (86.4%) |
| Cluster score t inversion | 1544/1600 (96.5%) | 148/1600 (9.3%) | 1366/1599 (85.4%) |
| Cluster Hoeffding bound | 0/1600 (0%) | 0/1600 (0%) | 1600/1600 (100%) |

All three procedures are classified INFEASIBLE in both phases under the selected joint criteria. The first two exhibit high simulated alternative pass rates but inadequate calibration at the sensitivity-null boundary or undercoverage. The conservative procedure lacks power under the budget. This negative finding pertains to the particular procedures, dependence and missingness scenarios, thresholds and resource limit; it does not establish universal impossibility or a zero effect. Under the same hypothetical informative-missingness mixture, sensitivity among all faults is 94%, whereas sensitivity conditional on observed fault truth is 98.12%. The quantities are probability targets under different conditioning, not a temporal change in measured reader performance. Observed truth and latent truth cannot be conflated. The archived held-out results also show why evaluating only a joint null is insufficient: all three methods have zero joint passes among 1,600 cohorts at that null, yet the first two exceed the target error rate at the isolated sensitivity-null boundary (table above). In the rare-fault scenario all three issue no bounds among 1,600 cohorts because of sparse contributing units; zero joint passes in this case are not evidence of successful inference. These are distinct failure modes of the fixed design. The present integration did not regenerate the simulations.

### 4.3 Eligibility of the historical source-removal panel

The technical panel comprises 37 historical candidates over 18 physical document IDs and three mock-document templates, not a random sample. It is the 37-case rights-limited subset of an earlier 45-case candidate set; the eight exclusions are not based on observed oracle effects. The prior technical audit compared the locked field and precision with the frozen TD3 comparator. All 37 candidates pass the recorded TD3 literal checks; the compatibility condition admits zero. The contrast compares two recorded predicates, not executed screening algorithms. Literal validity therefore cannot establish that this panel supports the intended test; it does not imply 37 false accepts, independently verified faults or any measured reader benefit.

| Technical classification | Candidates | Distinct document IDs within category |
|---|---:|---:|
| Unsupported source slot | 11 | 11 |
| Unsupported precision | 26 | 16 |
| Structurally compatible | 0 | 0 |
| Total enrolled | 37 | 18 |

Document counts overlap between categories. In the identifier cases, the TD3 document-number slot is not the locked personal-identifier field. In the date cases, the body carries a four-digit year and the comparator accepts YYMMDD. Projecting the full date to six digits loses century information: the historical audit reports 25 matching projections and one differing projection, but all 26 remain incompatible at the locked precision. A projection would redefine the target construct, not validate the original one.

The historical pixel audit reports 100% geometric footprint intervention at the primary region and unchanged pixels in both MRZ polygons for all 37 candidates. Whole rectangular crop-byte identity is a separate property (32 candidates), and neither pixel preservation nor a matching checksum establishes readability, semantic equality or correct independent reference. The historical intervention removes primary evidence geometrically while retaining MRZ pixels; it is not a direct active-literal corruption. A pre-existing invalid literal could still trigger withdrawal, but the audit does not attribute such an effect to mutation. There are zero structurally compatible candidates and zero measured paired real-output oracle comparisons in this audit. Zero eligible is not 37 UNKNOWN verdicts or 37 reader failures.

## 5. Discussion: interpreting an oracle-guard comparison

The results address successive prerequisites, not three independent empirical demonstrations. RQ1 identifies the mechanism (withdrawal without binary correction, and no state/grade advantage over an equal-information classifier). RQ2 identifies what is needed to turn that mechanism into an accuracy contrast (known truth allocation and a design with adequate calibration). RQ3 tests the upstream compatibility of one intended study frame and finds that it cannot supply the locked comparison. These constraints explain why completing more annotations or increasing sample size cannot by itself fix a field/precision mismatch. The concrete decision is to stop an efficacy comparison on this panel under its locked target, rather than interpret missing eligible comparisons as evidence that the guard succeeds or fails. Reference checks should precede further output collection and labeling for that design; any claimed savings from such sequencing would require a separate evaluation.

| Ordered check before an efficacy study | Failure mode demonstrated or analyzed | Action if unmet |
| --- | --- | --- |
| Lock native field, source slot and precision | 11 slot and 26 precision mismatches (RQ3) | Report ineligibility; do not redefine the endpoint post hoc. |
| Verify the intervention actually exercises the target source condition | MRZ polygons preserved; active rejection differs from primary removal (RQ1/RQ3) | Separate intervention families; do not infer active corruption. |
| Verify matched reader outputs and shared guards | Pointwise invariant conditional on shared inputs (RQ1) | Report missing pairs separately; do not count them as abstention. |
| Obtain independently justified fault truth and track missingness | Same alarm count permits very different FAR and sensitivity changes (RQ2) | Keep unidentified effects bounded or NA; avoid population claims. |
| Report joint denominators, coverage and calibrated uncertainty | Three selected procedures infeasible under the archived design (RQ2) | Limit conclusions to the finite frame; redesign separately if needed. |

The checklist records design checks already motivated by the broader oracle and reference-quality literature, instantiated here with explicit failure conditions and denominators. The case makes three distinct decisions inspectable: exclude an incompatible panel before estimating an effect; treat withdrawal as a change of coverage rather than demonstrated correction; and withhold a superiority conclusion when the prespecified statistical requirements fail. A checksum-only criterion would admit all 37 under the recorded literal predicate, whereas native-field eligibility admits none; this contrast is a diagnostic of the study design, not an evaluation of two implemented screening algorithms. The remaining two decisions follow from the matched intervention and the fixed calibration study, not from the schema mismatch alone. It is a derived practical implication, not a new general-purpose algorithm. It has not been prospectively validated, and we have no evidence that it saves annotation time or improves deployment outcomes. No claim is made that the current architecture outperforms a flat classifier with identical evidence, or that an equivalent guard is a novel algorithm. Reason-string differences may motivate a future diagnostic-utility study but do not provide such evidence. A different native field mapping, a new precision policy, a changed oracle or an efficacy design would require a new protocol rather than altering the frozen comparison after observing these results.

## 6. Threats to validity

**Internal:** Authored cases intentionally exercise branches and can favor the implemented mechanism. The shared resolver may propagate the same erroneous reference in both arms. No independent natural reader-fault truth or diagnostic-utility evaluation is available. The parity run shares a resolver; it does not independently reproduce the entire architecture. A configuration-sensitive regression initially failed and was subsequently run under the tracked trust configuration, not the production overlay.

**Construct:** Geometric coverage, pixel identity, readable support, semantic equality, reference eligibility and output correctness are different properties. A withheld verdict is not a corrected error. Missing outputs, invalid tests and missing fault truth have different meanings. The study cannot substitute a six-digit projection for the original full-date construct.

**External:** The constructed controls are not representative observations; the historical panel has repeated document IDs and a narrow template scope. The result does not establish transfer to unseen documents, other readers or MRZ profiles, deployed eKYC systems, or the relation endpoint. Other oracle policies may substitute values or retain partially supported sources.

**Conclusion:** The simulation uses assumed probability mixtures and cluster structures, not estimates from the real panel. Conditional coverage among cohorts issuing bounds must not be mistaken for unconditional coverage or a natural effectiveness estimate. Labeled-subset contrasts need not identify latent effects under informative missingness. The finite-count constraints do not supply statistical confidence bounds. The observed state/grade equivalence limits the contribution; a difference of diagnostic strings is not evidence of practical utility. The literature comparison is targeted, with incomplete full-text coverage (including the publisher text for [20]); the positioning against [22] is based on the author-accessible paper text, particularly Sections 5.1–5.3, and the institutional publication record. No external or independently authored transfer study validates the checklist. In particular, the feasibility diagnosis may be explainable by established schema, reference and statistical-design checks; added practical or scientific value has not been measured.

## 7. Reproducibility and data availability

The evidence is versioned in three strata: authored control rows, archived simulation summaries and aggregate technical compatibility records. A technical follow-up on the pinned implementation executed the 144 checked/flat pointwise comparisons and 224 targeted tests of D4, P5B and oracle reliability using the tracked trust configuration. An initial run reported 153 passes and one configuration-sensitive failure under a local production overlay; the follow-up used a temporary copy of the tracked configuration without editing evaluator or trust files. Separate arithmetic verification of saved rows and summaries yielded 9 D4 and 194 P5B checks without reported failures. These counts are not a fresh Monte Carlo study or natural-label evaluation.

A 63-file internal reproduction candidate (62 payload files and manifest) has a prior isolated Windows clean-run receipt and a subsequent successful integrity check of all 62 payloads. Its documented scope covers archive recounts and selected synthetic tests. It does not rerun the frozen D4 evaluator or Monte Carlo generator, reproduce the original private pixel audit, or provide the full legacy G02/G06 datasets. Raw images, reviewer records, rationale, weights and private outputs are not part of the candidate. Distribution remains pending an exact-version rights and anonymity decision; no reviewer-facing link or release is promised. Required copyright notices must be preserved. A final availability statement will describe what is actually accessible at submission and explain restricted or unavailable components, consistent with applicable conference policy. The present development repository is not an anonymous conference supplement.

## 8. Conclusion

In the historical panel, all 37 candidates pass the recorded TD3 literal checks yet supply zero compatible inputs to the locked native-field comparator. The matched pointwise intervention withdraws rather than reverses binary verdicts, and an equal-information flat classifier reproduces the tested states and grades. Exact counting and archived calibration results show why alarm withdrawal and a favorable labeled-subset statistic cannot substitute for independent truth and a feasible joint design. The actionable conclusion is that this particular efficacy comparison should not be interpreted as designed. The case illustrates the need to separate eligibility, endpoint, paired outputs, independent truth and statistical decision criteria. It does not demonstrate a new algorithm, practical benefit of the checklist, natural fault-detection effectiveness or an architectural advantage. A compatible frame and separately justified truth and design would be needed for a prospective efficacy study.

## References (working list; verify complete metadata and publication types before final typesetting)

1. Barr et al., The Oracle Problem in Software Testing: A Survey. https://doi.org/10.1109/TSE.2014.2372785
2. Xie et al., Testing and validating machine learning classifiers by metamorphic testing. https://pmc.ncbi.nlm.nih.gov/articles/PMC3082144/
3. Ayerdi et al., GenMorph: Automatically Generating Metamorphic Relations via Genetic Programming. https://doi.org/10.1109/TSE.2024.3407840
4. Geifman and El-Yaniv, Selective Classification for Deep Neural Networks. https://arxiv.org/abs/1705.08500
5. Perot et al., LMDX. https://aclanthology.org/2024.findings-acl.899/
6. NIST SP 800-63A-4, Digital Identity Guidelines: Identity Proofing and Enrollment (2025). https://pages.nist.gov/800-63-4/sp800-63a/ial-general/
7. Bulatov et al., MIDV-2020. https://doi.org/10.18287/2412-6179-CO-1006
8. Napolitano et al., Benchmarking Visual LLMs Resilience to Unanswerable Questions on Visually Rich Documents. AAAI 2026. https://ojs.aaai.org/index.php/AAAI/article/download/37759/41721
9. Madhusudhan et al., Knowing When Not to Answer: Evaluating Abstention in Multimodal Reasoning Systems (preprint). https://arxiv.org/html/2604.14799v1
10. Broncano Morgado et al., Information Extraction and Homogeneity Validation of an Identity Document. ICAI 2025. https://www.icai2025.ubi.pt/Proceedings_ICAI_2025.pdf#page=80
11. Lim and Connie, An Explainable AI Framework for Identity Document Authentication in AML/KYC Verification. Future Internet 18(9), 485, 2026. https://doi.org/10.3390/fi18090485
12. Cha et al., When Does an Image Determine the Answer? Benchmarking Visual Answerability across Charts and Scenes (preprint). https://arxiv.org/html/2609.34480v1

13. Jahangirova et al., Test Oracle Assessment and Improvement. ISSTA 2016. https://doi.org/10.1145/2931037.2931062
14. Jahangirova et al., OASIs: Oracle Assessment and Improvement Tool. ISSTA 2018. https://doi.org/10.1145/3213846.3229503
15. Valle et al., Defining and Generating Multi-Level and Uncertainty-Wise Test Oracles for Cyber-Physical Systems. https://doi.org/10.1007/s10270-025-01271-8
16. Xu et al., Metamorphic Testing of Named Entity Recognition Systems: A Case Study. https://doi.org/10.1049/sfw2.12058
17. Northcutt, Athalye and Mueller, Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks. NeurIPS Datasets and Benchmarks 2021. https://arxiv.org/abs/2103.14749

18. Jahangirova, G., Clark, D., Harman, M., and Tonella, P. An Empirical Validation of Oracle Improvement. IEEE Transactions on Software Engineering (2021 issue; online 2019). https://doi.org/10.1109/TSE.2019.2934409
19. Terragni, V., Jahangirova, G., Tonella, P., and Pezzè, M. Evolutionary Improvement of Assertion Oracles. ESEC/FSE 2020, 1178–1189. https://doi.org/10.1145/3368089.3409758
20. Jiang, M., Chen, T. Y., and Wang, S. On the effectiveness of testing sentiment analysis systems with metamorphic testing. Information and Software Technology 150 (2022), 106966. https://doi.org/10.1016/j.infsof.2022.106966
21. Missing values and inconclusive results in diagnostic studies – A scoping review of methods. Statistical Methods in Medical Research (2023). https://doi.org/10.1177/09622802231192954
22. Kang, Hong Jin, Khai Loong Aw, and David Lo. Detecting False Alarms from Automatic Static Analysis Tools: How Far are We? ICSE 2022, 698–709. https://doi.org/10.1145/3510003.3510214
