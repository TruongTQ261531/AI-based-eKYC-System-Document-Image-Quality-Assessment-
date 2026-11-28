# When a Test Oracle Cannot Trust Its Reference: Characterizing Evidence Validation and Abstention in AI Document Processing

**G05 development manuscript, 29 November 2026.** Internal working draft, not submission-ready; novelty not established. Evidence baseline: `a25bb6e01136e659944feac6cb9a023e88e2c33e`. This version uses only constructed controls, existing simulation summaries and public technical audit artifacts. It does not use reviewer submissions, adjudication, or newly collected observations. It does not replace the frozen protocol or earlier manuscripts.

## Abstract

Testing an AI document reader requires more than comparing its output with a declared reference: a reference may describe the wrong field, omit relevant precision, or rely on a source that is no longer supported. We characterize a test oracle that validates machine-readable-zone (MRZ) literals before deciding whether a reader output violates a field-level expectation. The comparison holds the reader output and shared guards fixed and changes only the treatment of declared MRZ metadata. Across 72 constructed controls at each of two evidence tiers, literal checking withdraws eight binary decisions per tier, including six alarms, without reversing a binary verdict. A code-derived bound explains why alarm withdrawal alone cannot establish improved effectiveness: reductions in false alarms may be accompanied by missed fault detections and decreased decision coverage. A previously specified simulation study of 55,200 synthetic cohorts found that none of three evaluated interval procedures jointly met the selected calibration and power requirements within a 200-document budget. A separate technical audit of a historical panel of 37 candidate comparisons across 18 mock documents found zero comparisons structurally compatible with the frozen comparator: 11 had a source-slot mismatch and 26 had incompatible date precision. The results establish bounded software behaviour and identify evaluation-design failure modes; they do not estimate population accuracy or superiority on real reader outputs.

## 1. Introduction

AI-based document extraction is an example of a system for which automated test verdicts require careful interpretation. A string mismatch can indicate a reader error, but it can also originate from an incorrect expected value, an invalid field mapping, or an image mutation that removes the only evidence of the expected value. A conventional pass/fail oracle conflates these possibilities unless reference applicability is checked separately. Conversely, refusing a verdict can reduce false alarms while also reducing useful fault detection.

This study separates the document reader, the evidence used by the test oracle, and the truth needed to assess that oracle. It asks a deliberately narrow question: when two oracle variants receive identical input and share their other checks, what changes when a declared MRZ value must also be supported by a validated literal? The objective is characterization rather than a demonstration that a new OCR model or a new document authentication method outperforms existing systems.

The current evidence supports three limited contributions: (i) a paired, controlled comparison and a characterization of its possible pointwise transitions; (ii) an analysis of the relationship between withdrawal, coverage and fault sensitivity, including previously reported simulation evidence about feasibility; and (iii) a technical compatibility audit identifying why a geometrically plausible source-removal panel cannot automatically be used to evaluate the frozen comparator. Whether this combination constitutes a sufficiently original research contribution remains an open question.

## 2. Background and related work

The test oracle problem and contract-based or metamorphic approaches are established [1]. Testing whether a metamorphic relation applies to a particular algorithm is also established [2]. Optimizing relations for fault exposure and false alarms has precedent [3]. Reject-option classifiers explicitly trade decision coverage against error risk [4]. Document entity grounding [5] and optical comparisons of printed data with MRZ or barcode data [6] are likewise not new concepts.

Our intervention is narrower than these general ideas. It changes a reference resolver while holding the reader outputs and other oracle guards fixed. Unlike selective classification, the refusal is at the test-oracle layer, not a learned confidence threshold of the reader. A document answerability task [8,9] can expose missing evidence, but does not by itself demonstrate the effect of a matched oracle-layer literal check on the same reader output. The closest direct identity-document and recent evidence-sufficiency methods require additional full-text comparison before asserting an incremental novelty claim. This paragraph is based on the existing targeted screen, not a new systematic literature review.

## 3. Research questions and method

RQ1: Which pointwise state transitions are possible under the frozen literal-validation intervention, and which are observed on the constructed controls?

RQ2: What tradeoffs between false-alarm withdrawal, coverage and sensitivity follow from those transitions, and how feasible is the previously evaluated statistical design under its resource limits?

RQ3: Can a historical source-removal panel supply inputs compatible with the frozen comparator at the declared field and precision?

The unit for the oracle comparison is a paired case with a fixed reader, source, reference payload and before/after binding. The asserted variant accepts declared MRZ metadata at the targeted resolution point; the checked variant additionally requires a valid literal that agrees with that metadata. The remaining guards are shared, as are the evidence tier and reader outputs. The checked variant does not replace the declared value with a different literal value when they conflict. It marks the source unresolved. The original protocol distinguishes pointwise field comparison, relation comparison across a mutation, and structural checks. The mechanism claim in this draft concerns pointwise comparison only.

Each arm returns FAULT, NO_FAULT, UNKNOWN or INVALID_TEST. UNKNOWN is an abstention; INVALID_TEST is kept distinct. Missing outputs are not oracle decisions. Coverage is the fraction of the enrolled paired frame with binary decisions. The denominator of all-fault sensitivity is all labeled fault cases, including abstentions. The denominator of FAR is all labeled nonfault cases. Selective risk requires both a binary verdict and appropriate truth. An undefined denominator yields NA. Reference applicability, output-fault truth and the existence of a paired output are different conditions.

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

All 37 cases have unchanged pixels within the two MRZ polygons under the reported geometric audit. This contrasts with a design that actively corrupts the literal used by the oracle. The two interventions address different questions. An unchanged polygon does not independently establish readable or semantically correct backup evidence. The technical panel therefore contributes an incompatibility diagnosis rather than a measured comparison of oracle performance. Zero structurally compatible inputs is not 37 measured UNKNOWN verdicts.

## 5. Discussion and implications

A practical testing system should report why a verdict is unavailable instead of collapsing reference ineligibility, missing reader output, invalid test and abstention into a single binary outcome. The comparison illustrates a failure mode in evaluation design: increasing the number of observations cannot compensate for a mismatch between the intended intervention and the actual comparator's supported field semantics. Similarly, suppressing alarms is not equivalent to improving fault detection. Reporting all-case coverage and sensitivity together with FAR is essential for interpreting this mechanism.

A guard-only or metadata-validation baseline that already implements the same applicability checks is a necessary challenge to novelty. The present controls isolate the effect of a single validation change; they do not demonstrate an advantage over every existing validation method. Additional synthetic tests may check generality of the mechanism within the frozen code, but cannot substitute for natural errors or independent output truth.

## 6. Threats to validity

Internal validity: both arms can inherit the same reference error. Constructed cases expose software pathways, not observed real-world failure frequencies. The frozen mechanism assumes matched payloads and the same tier; it should not be generalized to other resolvers.

Construct validity: a checksum, source visibility, source readability, semantic equality and output correctness are different properties. The date and identifier incompatibilities show why an apparently redundant source may not satisfy the declared comparison.

External validity: the panel consists of historical mock documents from three templates. The same physical document can contribute multiple candidates. The source geometry and template-specific mapping do not establish transfer to unseen identity documents, other MRZ profiles, OCR models or deployed identity-proofing systems.

Conclusion validity: the simulation's assumptions about faults, dependence and missingness are not population estimates. The three procedures failed the joint selected requirements. The control counts and historical compatibility counts do not support confidence intervals for a real effectiveness effect. No runtime or end-to-end cost benefit is claimed.

## 7. Reproducibility and data availability

The tracked control rows, archived simulation summaries and redacted technical compatibility receipt support public arithmetic checks without images or model weights. The technical audit itself used local byte and pixel bindings; the present manuscript has not repeated that audit on private originals. The source references below identify immutable evidence at the stated baseline. A future anonymous code-only package and its release scan are separate tasks. This draft does not authorize publication of original images, raw records or private artifacts. No new inference, model training or adjudication is performed.

## 8. Conclusion

For the frozen pointwise comparator, literal validation removes decisions without directly correcting binary verdicts. Whether this produces a useful reduction in false alarms depends on which cases are withdrawn and the available independent truth. The reported calibration failure and historical field/precision incompatibility are limitations of the tested designs, not reasons to silently redefine the comparison. These results motivate a bounded characterization of oracle reliability; they do not establish comparative effectiveness or a submission-ready claim.

## References (working list; verify bibliographic metadata and nearest methods before submission)

1. Barr et al., The Oracle Problem in Software Testing: A Survey. https://doi.org/10.1109/TSE.2014.2372785
2. Xie et al., Testing and validating machine learning classifiers by metamorphic testing. https://pmc.ncbi.nlm.nih.gov/articles/PMC3082144/
3. Ayerdi et al., GenMorph. https://arxiv.org/abs/2312.15302
4. Geifman and El-Yaniv, Selective Classification for Deep Neural Networks. https://arxiv.org/abs/1705.08500
5. Perot et al., LMDX. https://aclanthology.org/2024.findings-acl.899/
6. NIST SP 800-63A-4, Identity Proofing Requirements. https://pages.nist.gov/800-63-4/sp800-63a/ial-general/
7. Bulatov et al., MIDV-2020. https://doi.org/10.18287/2412-6179-CO-1006
8. Napolitano et al., VRD-UQA. https://arxiv.org/abs/2511.11468
9. Madhusudhan et al., MM-AQA (preprint). https://arxiv.org/abs/2604.14799

## Internal evidence map (remove from submission copy; retain in development repository)

| Claim | Artifact | Evidence status |
|---|---|---|
| RQ1 transition counts | [D4 control rows](../execution/master_01/d4_development_20261117/controls_01/control_results.json), [mechanism bounds](../D4_MECHANISM_BOUNDS_VI.md) | Constructed only; pointwise recount executed |
| RQ2 simulation outcomes | [Held-out summary](../execution/master_01/p5b_calibration_20261121/held_out.json), [P5B report](../P5B_STATISTICAL_CALIBRATION_VI.md) | Archived simulation; no new draws |
| RQ3 compatibility | [G04.5 receipt](../human_gate/receipts/g04_5_20261128/compatibility.json), [audit](../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md) | Reported technical metadata/pixel audit, not independently repeated here |
| Related work | [G04 targeted screen](../G04_NOVELTY_SCREEN_20261124_VI.md) | Novelty not established |

Fresh cloud check on the baseline: fetched 72 public control rows (blob `d4b3afa50416f3dc5138207321a9d2c2bbe04264`). Across each of 144 tier/case pairs, checked four assertions: allowed pointwise transition, constructed-only/no-scientific-GO/no-model-call status, expected checked state and expected asserted state. Added two divergence-count checks and one row-count check: 579 checks, zero failures. This is a JavaScript tool-runtime recount of saved rows, not execution of the frozen evaluator or a full regression suite. Held-out summary blob `4c991c83f073fb42b912e9e258b56cde65461152`; compatibility receipt blob `d9f9e2aa5d147bcd3a2f144cee110f5ec6111c25`.

**G05 status: DRAFT_TECHNICAL_CORE / NOT_SUBMISSION_READY.** No private reviewer data used. Preserve GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE and TASK 6B/7B BLOCKED. Remaining independent work: deepen nearest-method comparison (G04), public G06 v2 replay, G09 code-only reproduction candidate and G10 anonymous manuscript build. No change to frozen protocols or rights gates.
