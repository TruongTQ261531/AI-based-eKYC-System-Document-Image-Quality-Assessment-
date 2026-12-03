# G05 v3 — Simulated independent scientific peer review and revision gate · 03/12/2026

Reviewed [G05 v3](B_MANUSCRIPT_G05_V3_20261203.md), commit `fdb510132bc3e3b7ade14fcbbdf4915cbd79fb44`, blob `8710e3ef1e1f5327407ece16cc8f1d3214e4a63d`, and [Round 3 prior art](G04_6_CITATION_CHAIN_AUDIT_20261203_VI.md). This is an AI critical read, not an actual independent human EASE review, technical replay, or official rubric. Codex owns implementation and build checks; no overlapping edits.

## Summary and provisional verdict

The paper investigates a fixed pointwise MRZ reference-admissibility guard, with 72 authored controls evaluated at two tiers, archived simulation of 55,200 cohorts, and a historical compatibility audit of 37 candidates over 18 documents. It finds withdrawals but no binary corrections and zero structurally compatible historical candidates. These are distinct evidence strata, not three empirical replications. The draft is transparent about limitations and does not claim superiority. The unresolved question is whether the integration supplies a useful, original, nontrivial methodological lesson beyond ordinary input validation and established oracle-assessment work.

Simulated verdict: major revision; **not recommended for Research Track submission in its current state**. Scores (author-created 1–5 heuristic): originality 2; significance 2; methodological soundness 3; empirical adequacy 2; reproducibility preparation 4 (not release); presentation 3. Not acceptance probabilities.

## Findings and acceptance conditions

| ID / severity | Location | Review objection | Minimum acceptance condition for v4 |
| --- | --- | --- | --- |
| R1 critical | Abstract, introduction, discussion | Equivalent guard reproduces the pointwise intervention; no distinctive architecture advantage. | Codex reports actual code scope, matched assumptions, counterexamples, and equivalence status. State guard characterization, not architectural innovation. If no nontrivial transferable insight survives, reconsider track/design. |
| R2 critical | Introduction, related work | Oracle assessment, preconditions, abstention and biased reference labels have established precedents. Domain substitution alone is insufficient. | Compare nearest methods by evaluation target, source eligibility, independent truth, intervention, endpoint and evidence. Verify strongest overlap in full text; specify one bounded contribution and its falsifier. No priority claim. |
| R3 major | Sections 3, 4.1 | Authored controls can be tailored to the guard; 144 tier evaluations are not independent. | Report how controls were constructed, provenance, expected-state rationale and counterexamples; distinguish six reachable state pairs from input-space coverage. Codex checks implementation invariants. No natural prevalence estimate. |
| R4 major | Section 4.2 | FAR and sensitivity restricted to labeled truth are not population effects; missingness may be informative. | Explicitly call H/N and K/F labeled-subset finite-frame contrasts; state matched frame and shared truth assumptions, positive denominators, missing outputs handled separately. A+B counts coverage loss; A bounds withdrawn alarms. Sharp marginal capacity bounds are not simultaneous CIs. No imputation or prevalence assumptions. |
| R5 major | Section 4.2 | P5B may look like a disconnected negative result; high simulated alternative pass rates alone do not establish calibration. | Give prespecified joint requirements, scenario design, dependence, calibration/held-out separation, conditional coverage and budget; link infeasibility to the evaluation design, not to general impossibility or measured no effect. Preserve archived results. |
| R6 major | Section 4.3 | 0/37 could be mistaken for measured failure or an empirical benchmark. Selection is historical and template-limited. | State 0 evaluable compatible cases under frozen field/precision; give 11/26 mismatch counts and selection scope. Explain unchanged pixels do not certify readability. Distinguish 37 technical candidates, 18 documents and zero empirical paired comparisons in this audit. |
| R7 major | Section 5 | Practical checklist is an implication, not validated engineering method. | One explicit ordered decision procedure from field/precision to intervention, paired outputs, truth and denominators; tie each step to demonstrated failure and state where checklist lacks validation. |
| R8 major | Section 7 | G09 checks saved artifacts and synthetic tests; not full re-execution. Release/anonymity pending. | Use exact inventory and scope from Codex; disclose skipped evaluator and Monte Carlo, unavailable private audit, release conditions; no promise of public data or reviewer access. |
| R9 minor | References/intro | Some manuscript records are preprints or working references. Citation accuracy not yet established. | Verify each bibliography record against publisher/author metadata. Remove internal evidence map from submission copy, retain traceability separately. |
| R10 major | All sections | Draft lacks a concise unifying argument. | Use one question: when can an oracle-guard intervention be interpreted as a change in test quality? RQ1 describes possible changes; RQ2 shows what truth is needed to interpret them; RQ3 diagnoses whether the historical design can even exercise that comparison. |

## Concrete low-cost revision material (proposed; not merged)

Candidate title: **When Reference Validation Withdraws Test Verdicts: A Bounded Study of Oracle Evaluation in Document Extraction**. Retain existing title if Codex build uses it until integration.

Candidate contribution paragraph:
> We examine an evaluation-design problem rather than propose a new OCR system or a superior oracle architecture. Under a fixed reference-admissibility intervention, we characterize which pointwise verdicts can change, account for the consequences of withdrawing alarms when fault truth is incomplete, and diagnose why a historical source-removal panel fails the comparator's field and precision requirements. Together these analyses identify prerequisites for interpreting a future fault-detection comparison; they do not establish effectiveness on natural reader faults.

Proposed schematic: reference eligibility → matched reader-output availability → oracle verdict → independently justified fault truth → bounded effect interpretation. A blocked upstream condition cannot be remedied by downstream statistical calculations. Distinguish a data eligibility gate from a verdict UNKNOWN.

Example, explicitly illustrative only: 100 paired cases, 80 known nonfaults, 20 known faults, 6 alarms withdrawn and 2 non-alarm verdicts withdrawn. If all withdrawn alarms are nonfaults, labeled FAR falls 7.5 percentage points with no sensitivity loss; if all six are faults, FAR is unchanged and all-fault sensitivity falls 30 points. Both yield 8 points coverage loss. This is elementary accounting, not a measured result, confidence interval, or separate scientific novelty. It illustrates why counts of withdrawn alarms cannot imply improvement.

## Evidence-gap / cost decision

| Option | Scientific value and limitation | Decision now |
| --- | --- | --- |
| Existing artifact reanalysis and better framing | Can make reasoning and scope coherent; cannot make guard novel | Do now after Codex handoff |
| Independent code equivalence/counterexample audit | Tests whether R1 is defensible; equivalence may refute stronger claim | Already assigned to Codex; do not duplicate |
| Minimal synthetic guard stress case | Can clarify construct boundary but cannot prove natural effectiveness | Only if Codex identifies missing boundary and documents it under development scope |
| New real compatible panel and independent fault truth | Could address efficacy gap; requires design, rights, compatible field/precision, paired output and independent truth | Not authorized; new scientific decision required |
| Reopen 31 C2 notes or 28 IFV decisions | Does not change frozen field/precision compatibility or supply eligible independent truth by itself | Do not reopen |
| Train OCR/VLM | Different research question and error distribution | Do not initiate |

## Track contingency (verified scope)

Official [EASE 2027 home](https://conf.researchr.org/home/ease-2027) and [dates](https://conf.researchr.org/dates/ease-2027) indexed records list Research, RENE, Short/Emerging and AI Models/Data tracks. Research abstract 15 Jan and full paper 22 Jan 2027; RENE and Short/Emerging full paper indexed as 1 Mar 2027. Direct 2027 track pages and date page open failed; exact backup abstract dates, page limits, artifact/AI policy and review rules not independently confirmed here. Do not treat a previous-year CFP as current. [EASE 2026 RENE](https://conf.researchr.org/track/ease-2026/ease-2026-reproducibility-and-negative-results) distinguishes lack of effect from inadequate rigor; use only as historical caution.

| Track | Conditional fit | Required decision |
| --- | --- | --- |
| Research | Methodological relevance plausible; originality/significance unresolved | Retain as target, not GO; require R1–R8 response and coherent contribution |
| RENE | Potential fit only if rigorous, informative negative result or qualifying reproduction/ablation is established | P5B conditional infeasibility and 0/37 eligibility alone do not prove lack of effect. Verify 2027 CFP before pivot |
| Short/Emerging | Possible bounded mechanism/eligibility insight with a clear future validation plan | Verify current scope and format; not automatic acceptance |
| AI Models/Data | Existing contribution is not a new released dataset/model | Not recommended on current evidence |

Proposed owner checkpoint by 13 Dec 2026: assess the technical handoff and nearest full-text comparison; retain Research only if a specific significant contribution survives. If it does not, prepare a narrower Short/Emerging option or a separately approved new design; evaluate RENE on rigor and actual CFP. No simultaneous duplicate submissions. Dates are proposed decision milestones, not commitments.

## G05 v4 integration checklist

- Receive Codex versioned technical report and verify baseline/hash, actual vs archived runs.
- Respond to R1–R10 individually with supporting artifact, changed manuscript section and remaining uncertainty.
- Verify all selected bibliographic metadata and nearest-source methods, resolve any mismatches.
- Prepare new version only after technical handoff; do not replace G05 v3 or Codex build inputs while active.
- Recheck results, release status and official CFP; run a final anonymous build and human author review.
- Keep NOT_SUBMISSION_READY until scientific, format and release conditions are satisfied. Preserve all current gates.

No code/test rerun or private-data access in this review. No new signatures, candidate approvals, model calls or training. Scope: public source-based peer-review simulation; not human review or scientific certification.
