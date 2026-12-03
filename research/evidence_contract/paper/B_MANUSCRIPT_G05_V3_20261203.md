# When a Test Oracle Cannot Trust Its Reference: Characterizing Evidence Validation and Abstention in AI Document Processing

**G05 v3 scientific-review draft, 3 December 2026.** Internal development version, based on [G05 v2](B_MANUSCRIPT_G05_V2_20261202.md) at commit `2726e4826f3b3ab4ef2b562f96d4345e8adaad2e`. It preserves the three RQs, the frozen intervention and all archived result tables. It adds a targeted oracle-assessment literature screen and a finite-frame accounting refinement. Incremental novelty and submission readiness remain unresolved; independent implementation-level review is pending.

## Abstract

A test oracle for AI document extraction can confuse a reader fault with a defect in its own reference or with an inapplicable comparison. We study how one reference-admissibility guard changes the oracle's decisions, rather than whether the guard improves the reader. We characterize a test oracle that validates machine-readable-zone (MRZ) literals before deciding whether a reader output violates a field-level expectation. The comparison holds the reader output and shared guards fixed and changes only the treatment of declared MRZ metadata. Across 72 constructed controls at each of two evidence tiers, literal checking withdraws eight binary decisions per tier, including six alarms, without reversing a binary verdict. Finite-frame accounting separates withdrawals of alarms from withdrawals of non-alarm verdicts and makes explicit the role of missing fault truth. An equivalent guard can reproduce the intervention; the comparison therefore supports a characterization of this guard, not architectural superiority. A previously specified simulation study of 55,200 synthetic cohorts found that none of three evaluated interval procedures jointly met the selected calibration and power requirements within a 200-document budget. A separate technical audit of a historical panel of 37 candidate comparisons across 18 mock documents found zero comparisons structurally compatible with the frozen comparator: 11 had a source-slot mismatch and 26 had incompatible date precision. The results establish bounded software behaviour and identify evaluation-design failure modes; they do not estimate population accuracy or superiority on real reader outputs.

## 1. Introduction

AI-based document extraction is an example of a system for which automated test verdicts require careful interpretation. A string mismatch can indicate a reader error, but it can also originate from an incorrect expected value, an invalid field mapping, or an image mutation that removes the only evidence of the expected value. A conventional pass/fail oracle conflates these possibilities unless reference applicability is checked separately. Conversely, refusing a verdict can reduce false alarms while also reducing useful fault detection.

This study separates the document reader, the evidence used by the test oracle, and the truth needed to assess that oracle. It asks a deliberately narrow question: when two oracle variants receive identical input and share their other checks, what changes when a declared MRZ value must also be supported by a validated literal? The objective is characterization rather than a demonstration that a new OCR model or a new document authentication method outperforms existing systems.

The assessment question is whether a change in the set of admissible references can be interpreted as a change in test quality. We provide three bounded analyses: (i) a matched-input ablation and transition invariant for a particular admissibility guard; (ii) finite-frame accounting of alarm withdrawal, decision coverage and all-fault sensitivity, together with an archived statistical feasibility study; and (iii) an eligibility audit of a historical source-removal panel that diagnoses two distinct construct mismatches. The latter two analyses constrain what an efficacy study could legitimately measure. They are not additional evidence that the guard improves fault detection. The novelty candidate is the domain-specific integration and evaluation diagnosis, not the invention of input validation, partial oracles, abstention or the elementary accounting identities. Whether the combination is sufficiently original and significant remains unresolved.

## 2. Background and related work

Test oracles determine whether a program execution satisfies an expectation [1]. Metamorphic testing specifies relations between executions and requires the relation to apply to the inputs being tested [2]. GenMorph searches for relations using both false alarms and missed faults as fitness criteria [3]. Selective classification measures the tradeoff between decision coverage and error risk [4]. These lines of work motivate reporting withdrawals on both faults and nonfaults in RQ2. Oracle quality is itself a research subject: Jahangirova et al. assess false positives and false negatives using generated tests and mutants, while OASIs operationalizes an iterative assessment process [13,14]. Their work establishes a precedent for evaluating the oracle rather than only the system under test. Valle et al. describe precondition-based and uncertainty-aware oracles for cyber-physical systems and an operational-data assessment mechanism [15]. Xu et al. apply metamorphic testing to an industrial named-entity recognizer [16]. Benchmark label defects can also destabilize comparisons [17]. These precedents rule out broad novelty claims about oracle assessment, preconditions, uncertainty, or incorrect reference labels. The present study instead holds the reader output and other guards fixed and examines one declared-reference admissibility intervention. It does not correct labels or compare effectiveness against these systems.

In identity-document processing, optical consistency checks between printed data and MRZ data are established practice [6]. Broncano Morgado et al. compare extracted VIZ and MRZ fields on Spanish identity documents and recalculate check digits [10]. Lim and Connie use OCR-driven field validation, including MRZ parsing and template rules, as input to document-level forensic classification [11]. Document extraction systems also use localization as evidence for field grounding [5]. These results motivate distinguishing a supported source slot, the precision of a value, and correctness of an independently evaluated reader output. RQ3 audits the first two requirements for a fixed comparator using historical mock documents from MIDV-2020 [7].

Recent document and visual question-answering benchmarks evaluate when an input warrants a response. VRD-UQA alters questions about multi-page documents and filters their unanswerability with a model judge [8]. MM-AQA varies evidence sufficiency and evaluates abstention strategies on answerable and unanswerable inputs [9]. Cha et al. pair original and edited views under a fixed question, separate missing information from invalid references, and use executable pixel witnesses on charts to substantiate missing-information labels [12]. In RQ1 the evaluated decision is a field-level test verdict. Both oracle arms receive the same reader output and share test guards. The intervention is the requirement that a declared MRZ source value agree with its validated literal. The targeted comparison identifies established concepts and differences in endpoints. Incremental novelty remains to be established.

## 3. Research questions and method

RQ1: Which pointwise state transitions are possible under the frozen literal-validation intervention, and which are observed on the constructed controls?

RQ2: What tradeoffs between false-alarm withdrawal, coverage and sensitivity follow from those transitions, and how feasible is the previously evaluated statistical design under its resource limits?

RQ3: Can a historical source-removal panel supply inputs compatible with the frozen comparator at the declared field and precision?

The unit for the oracle comparison is a paired case with a fixed reader, source, reference payload and before/after binding. The asserted variant accepts declared MRZ metadata at the targeted resolution point; the checked variant additionally requires a valid literal that agrees with that metadata. The remaining guards are shared, as are the evidence tier and reader outputs. The checked variant does not replace the declared value with a different literal value when they conflict. It marks the source unresolved. The original protocol distinguishes pointwise field comparison, relation comparison across a mutation, and structural checks. The mechanism claim in this draft concerns pointwise comparison only.

Each arm returns FAULT, NO_FAULT, UNKNOWN or INVALID_TEST. UNKNOWN is an abstention; INVALID_TEST is kept distinct. Missing outputs are not oracle decisions. Coverage is the fraction of the enrolled paired frame with binary decisions. The denominator of all-fault sensitivity is all labeled fault cases, including abstentions. The denominator of FAR is all labeled nonfault cases. Selective risk requires both a binary verdict and appropriate truth. An undefined denominator yields NA. Reference applicability, output-fault truth and the existence of a paired output are different conditions. The latter must be established before a matched oracle comparison can be evaluated; missing reader executions must not be counted as oracle abstentions. A valid checksum is neither evidence of the correct native field nor proof of semantic equality, readability or independent fault truth.

We use three evidence strata. Constructed controls test software behaviour, not natural failure prevalence. Simulated cohorts test statistical operating characteristics under specified assumptions, not reader accuracy. The historical technical panel audits field, source and precision compatibility, not semantic correctness or a measured oracle effect. Results from the three strata are not pooled.

## 4. Results

### 4.1 Pointwise transition characterization

The table gives counts for tier 1 / tier 2, each of which contains the same 72 authored controls. A dash denotes a transition ruled out by the documented frozen mechanism for matched, valid shared inputs.

| Asserted / Checked | FAULT | NO_FAULT | UNKNOWN | INVALID_TEST |
|---|---:|---:|---:|---:|
| FAULT | 23 / 8 | — | 6 / 6 | — |
| NO_FAULT | — | 5 / 2 | 2 / 2 | — |
| UNKNOWN | — | — | 31 / 49 | — |
| INVALID_TEST | — | — | — | 5 / 5 |

At tier 1, asserted produces 36 binary decisions out of 72 and checked produces 28 out of 72 (50.0% and 38.9% control-set coverage). At tier 2 the corresponding counts are 18 and 10 (25.0% and 13.9%). Each tier loses eight decisions, or 11.1 percentage points of coverage on this particular control set. Six of those withdrawals are alarms. These are decisions on constructed controls and must not be called six false positives removed. The 144 paired evaluations are repeated tier evaluations of 72 controls, not 144 independent observations.

The documented mechanism explains the direction of the transitions: both variants share the guards that can reject an invalid test. For checked to produce a supported binary comparison, the relevant sources must survive literal checking with the same declared values available to asserted. A failed literal check makes the source unresolved rather than substituting a different value. Thus, under the pinned implementation and shared-input assumptions, a checked binary verdict agrees with asserted. The control results exhibit all six allowed state-pair categories. This does not establish exhaustiveness over all possible fields, source combinations or input defects. A shared incorrect reference can still mislead both arms.

### 4.2 Withdrawal bounds and statistical feasibility

Let D denote the number of enrolled paired cases, C the checked coverage, N the number of labeled nonfaults and F the number of labeled faults. If H labeled nonfaults undergo FAULT to UNKNOWN, the observed paired FAR reduction is H/N (when N is positive). Consequently:

`0 <= delta_FAR <= min(1, D*(1-C)/N).`

If K labeled faults lose an alarm through the same transition, checked all-fault sensitivity equals asserted sensitivity minus K/F, for positive F. H and K are disjoint, and H+K cannot exceed D(1-C). A tighter bound uses the actual number of checked UNKNOWN outcomes rather than all nonbinary outcomes. With missing truth, N/D is the proportion of cases that are both nonfault and labeled; it is not generally one minus the underlying fault prevalence. These relations describe the mechanism, not the frequencies of real faults.

**Alarm-specific accounting.** For a matched frame satisfying the transition invariant, let A be the count of FAULT-to-UNKNOWN transitions and B the count of NO_FAULT-to-UNKNOWN transitions. The paired binary coverage difference is exactly (A+B)/D, while H+K is at most A. Hence the FAR reduction is at most min(1,A/N), which can be tighter than the coverage-only bound. Let U=D-N-F denote cases without binary fault truth. Partition the A withdrawn alarms into H labeled nonfaults, K labeled faults and L unlabeled cases. Then A=H+K+L, with 0<=L<=U. If only D,N,F,A are known, the sharp marginal count bounds are max(0,A-F-U)<=H<=min(A,N) and max(0,A-N-U)<=K<=min(A,F): a withdrawn alarm outside one truth class can occupy only the other two classes. The extrema are attainable by allocating alarms to the available class capacities; the two marginal extrema need not be jointly attainable. Divide the H bounds by positive N and the K bounds by positive F; otherwise the corresponding rate is NA. When truth is complete U=0, H+K=A. No allocation to real fault classes is asserted here.

In the saved controls A=6 and B=2 in each tier: the alarm withdrawal fraction is 6/72 (8.3%) and the binary coverage loss is 8/72 (11.1 percentage points). Neither fraction is a measured FAR reduction. This refinement is finite-frame arithmetic, not a new statistical confidence procedure or evidence of natural fault frequencies. An exhaustive integer-capacity sanity check for D=1,...,16 is documented in the scientific-review audit; it is not an execution of D4.

A panel in which every otherwise admissible case exercises an actively rejected MRZ source can produce zero checked coverage and sensitivity regardless of sample size. A different mixed panel may satisfy the target population estimands. These two designs must not be conflated.

The archived P5B experiment evaluated 23 feasible synthetic scenarios, with 800 calibration and 1,600 held-out cohorts per scenario (55,200 cohorts total). Its prespecified target was 80% power, 5% type-I error and 95% one-sided lower-bound coverage under the selected design. The table reports held-out counts from the mixed 200-ID alternative and the sensitivity-null boundary; interval coverage is conditional on issuing the bounds.

| Procedure | Joint pass, mixed alternative | Joint false pass, sensitivity null | Sensitivity coverage, mixed alternative |
|---|---:|---:|---:|
| Percentile v3 | 1553/1600 (97.1%) | 147/1600 (9.2%) | 1381/1599 (86.4%) |
| Cluster score t inversion | 1544/1600 (96.5%) | 148/1600 (9.3%) | 1366/1599 (85.4%) |
| Cluster Hoeffding bound | 0/1600 (0%) | 0/1600 (0%) | 1600/1600 (100%) |

All three procedures were classified INFEASIBLE in both phases under the selected joint requirements. High alternative power alone is insufficient: the first two procedures fail the error or coverage criteria, and the conservative bound lacks power. Rare faults, informative missingness, and dependence at a template level further challenge the design. This is a negative design result under specified assumptions, not a proof that any future design is impossible. The simulation was not rerun for this manuscript.

### 4.3 Compatibility of the historical source-removal panel

The technical panel contains 37 candidates on 18 physical document IDs across three mock-document templates drawn from MIDV-2020 [7]. It is a bounded historical scope, not a random sample of the document population. The previously reported audit found:

| Technical classification | Candidates | Distinct document IDs within category |
|---|---:|---:|
| Unsupported source slot | 11 | 11 |
| Unsupported precision | 26 | 16 |
| Structurally compatible | 0 | 0 |
| Total enrolled | 37 | 18 |

Document IDs can occur in more than one row. In the identifier cases, the literal extracted from the TD3 document-number slot refers to a different native field from the locked personal identifier. In the date cases, the body field contains a four-digit year, whereas the frozen comparator uses YYMMDD. A successful literal checksum does not establish full-date equality. Projecting a full date to YYMMDD loses century information; treating that projection as a new target would change the construct.

All 37 cases have unchanged pixels within the two MRZ polygons under the reported geometric audit. This contrasts with a design that actively corrupts the literal used by the oracle. The two interventions address different questions. An unchanged polygon does not independently establish readable or semantically correct backup evidence. The technical panel therefore contributes an incompatibility diagnosis rather than a measured comparison of oracle performance. Zero structurally compatible inputs is not 37 measured UNKNOWN verdicts. The field mismatch and precision mismatch are failures of target/comparator alignment, not measured reader errors. A candidate panel for a later efficacy study would first need eligible field/source/precision bindings, then paired reader outputs and separately justified fault truth; none can be substituted by increasing sample size or signing a reference of incompatible semantics.

## 5. Discussion and implications

A practical testing system should report why a verdict is unavailable instead of collapsing reference ineligibility, missing reader output, invalid test and abstention into a single binary outcome. The comparison illustrates a failure mode in evaluation design: increasing the number of observations cannot compensate for a mismatch between the intended intervention and the actual comparator's supported field semantics. Similarly, suppressing alarms is not equivalent to improving fault detection. Reporting all-case coverage and sensitivity together with FAR is essential for interpreting this mechanism.

The asserted arm already applies the shared test guards. A baseline that adds exactly the same literal, profile and declared-value checks as checked, with the same rule for withholding verdicts and the same resolver data, can reproduce the pointwise intervention by construction. The ablation characterizes the change caused by that admissibility requirement. Its results establish no advantage over an equivalent guard. The historical compatibility audit can identify an ineligible field binding before a reader-based evaluation. Evidence about real output errors would require a compatible frame and independent fault truth. For practitioners planning a source-removal study, the ordered checks suggested by these findings are: (1) specify the native field and precision before enrollment; (2) verify that the mutation exercises the evidence condition actually used by the comparator; (3) establish paired outputs under the same frozen reader and shared guards; (4) obtain independent fault truth with documented missingness; and (5) report alarm withdrawal, coverage and all-fault sensitivity on explicit denominators. This is an implication/checklist distilled from the current findings, not a newly evaluated framework. The 37-case audit fails the first check, so downstream effect estimation cannot rescue that panel under the frozen comparator.

## 6. Threats to validity

Internal validity: both arms can inherit the same reference error. Constructed cases expose software pathways, not observed real-world failure frequencies. The frozen mechanism assumes matched payloads and the same tier; it should not be generalized to other resolvers.

Construct validity: a checksum, source visibility, source readability, semantic equality and output correctness are different properties. The date and identifier incompatibilities show why an apparently redundant source may not satisfy the declared comparison.

External validity: the panel consists of historical mock documents from three templates. The same physical document can contribute multiple candidates. The source geometry and template-specific mapping do not establish transfer to unseen identity documents, other MRZ profiles, OCR models or deployed identity-proofing systems.

Conclusion validity: the simulation's assumptions about faults, dependence and missingness are not population estimates. The three procedures failed the joint selected requirements. The control counts and historical compatibility counts do not support confidence intervals for a real effectiveness effect. No runtime or end-to-end cost benefit is claimed.

## 7. Reproducibility and data availability

The tracked control rows, archived simulation summaries and redacted technical compatibility receipt support public arithmetic checks without images or model weights. The technical audit itself used local byte and pixel bindings; the present manuscript has not repeated that audit on private originals. The source references below identify immutable evidence at the stated baseline. A 63-file internal G09 reproduction candidate has passed a documented technical clean run, including archived result recounts and synthetic tests. This does not reproduce private-image evaluation, the frozen evaluator or the full Monte Carlo run. Distribution and the treatment of required copyright attribution under anonymous review remain pending owner approval. No public or reviewer-facing artifact link is promised here. This draft does not authorize publication of original images, raw records or private artifacts. No new inference, model training or adjudication is performed.

## 8. Conclusion

For the frozen pointwise comparator, literal validation removes decisions without directly correcting binary verdicts. Whether this produces a useful reduction in false alarms depends on which cases are withdrawn and the available independent truth. The reported calibration failure and historical field/precision incompatibility are limitations of the tested designs, not reasons to silently redefine the comparison. These results motivate a bounded evaluation-design diagnosis: changing the admissibility of a reference is not the same as correcting a reader verdict. They do not establish comparative effectiveness, superiority over a guard-equivalent baseline, a first-of-kind technique, or a submission-ready claim.

## References (working list; verify bibliographic metadata and nearest methods before submission)

1. Barr et al., The Oracle Problem in Software Testing: A Survey. https://doi.org/10.1109/TSE.2014.2372785
2. Xie et al., Testing and validating machine learning classifiers by metamorphic testing. https://pmc.ncbi.nlm.nih.gov/articles/PMC3082144/
3. Ayerdi et al., GenMorph: Automatically Generating Metamorphic Relations via Genetic Programming. https://doi.org/10.1109/TSE.2024.3407840
4. Geifman and El-Yaniv, Selective Classification for Deep Neural Networks. https://arxiv.org/abs/1705.08500
5. Perot et al., LMDX. https://aclanthology.org/2024.findings-acl.899/
6. NIST SP 800-63A-4, Identity Proofing Requirements. https://pages.nist.gov/800-63-4/sp800-63a/ial-general/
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

## Internal evidence map (remove from submission copy; retain in development repository)

| Claim | Artifact | Evidence status |
|---|---|---|
| RQ1 transition counts | [D4 control rows](../execution/master_01/d4_development_20261117/controls_01/control_results.json), [mechanism bounds](../D4_MECHANISM_BOUNDS_VI.md) | Constructed only; pointwise recount executed |
| RQ2 simulation outcomes | [Held-out summary](../execution/master_01/p5b_calibration_20261121/held_out.json), [P5B report](../P5B_STATISTICAL_CALIBRATION_VI.md) | Archived simulation; no new draws |
| RQ3 compatibility | [G04.5 receipt](../human_gate/receipts/g04_5_20261128/compatibility.json), [audit](../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md) | Reported technical metadata/pixel audit, not independently repeated here |
| Related work | [Full-text comparison](G04_NEAREST_METHODS_AUDIT_20261202_VI.md); [scientific-review extension](G04_6_SCIENTIFIC_REVIEW_20261203_VI.md) | Six earlier full-text comparisons plus five additional publication records/selected HTML sections; not a systematic review |
| Alarm-specific bounds | [Scientific-review extension](G04_6_SCIENTIFIC_REVIEW_20261203_VI.md) | Algebraic capacity argument and finite integer sanity check; no new reader or private data |
| Reproducibility | [G09 report](../replication/g09_20261129/G09_REPORT_20261129_VI.md) | Internal technical PASS, release pending |

Inherited from G05 v2, not rerun for v3: cloud check on the baseline: fetched 72 public control rows (blob `d4b3afa50416f3dc5138207321a9d2c2bbe04264`). Across each of 144 tier/case pairs, checked four assertions: allowed pointwise transition, constructed-only/no-scientific-GO/no-model-call status, expected checked state and expected asserted state. Added two divergence-count checks and one row-count check: 579 checks, zero failures. This is a JavaScript tool-runtime recount of saved rows, not execution of the frozen evaluator or a full regression suite. Held-out summary blob `4c991c83f073fb42b912e9e258b56cde65461152`; compatibility receipt blob `d9f9e2aa5d147bcd3a2f144cee110f5ec6111c25`.

**G05 v3 status: SCIENTIFIC_REVIEW_DRAFT / NOT_SUBMISSION_READY.** The result tables use saved artifacts. The three RQs use constructed controls, archived simulation and historical technical compatibility evidence. See the [claim scope audit](G05_MANUSCRIPT_SCOPE_AUDIT_20261202_VI.md) for the current submission scope.
