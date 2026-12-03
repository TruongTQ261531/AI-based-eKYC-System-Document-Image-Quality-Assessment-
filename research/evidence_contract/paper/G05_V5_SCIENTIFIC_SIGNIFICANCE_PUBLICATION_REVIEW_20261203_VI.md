# G05 v5 — Scientific Significance & Publication Review · 03/12/2026

**Decision (AI-assisted review recommendation, not owner approval): SCIENTIFIC_REVIEW_COMPLETE / RESEARCH_SUBMISSION_HOLD / NOVELTY_NOT_ESTABLISHED / NOT_SUBMISSION_READY.** Continue preparation of Research Paper B conditionally; no authorization for new experiments, new labels, release or submission. V5 is a publication-decision report plus proposed text, not a replacement for the G05 v4 manuscript or the ongoing G10 build.

## 1. Scope and sources

Read remote main `5742e6c9eccc390bdda73e29ee398e898d5e672f` before writing. [G05 v4](B_MANUSCRIPT_G05_V4_20261203.md) blob `339567b06254fdaaee81a208dc5f9f1685be5ac1`; [v4 integration receipt](G05_V4_SCIENTIFIC_INTEGRATION_20261203_VI.md); [Codex technical handoff](technical_20261203/HANDOFF.md) blob `61d578462fd120f6a53f574b2dedcaeb5a391600`; [D4 archived rows](../execution/master_01/d4_development_20261117/controls_01/control_results.json) blob `d4b3afa50416f3dc5138207321a9d2c2bbe04264`; [P5B held-out](../execution/master_01/p5b_calibration_20261121/held_out.json) blob `4c991c83f073fb42b912e9e258b56cde65461152`; [design](../execution/master_01/p5b_calibration_20261121/design.json) blob `467889e40a2d7779ffef793d4747bd888e72a965`; [G04.5 compatibility receipt](../human_gate/receipts/g04_5_20261128/compatibility.json) blob `d9f9e2aa5d147bcd3a2f144cee110f5ec6111c25`. Existing v4 independent technical delta verification/build was not yet present at this baseline. Local artifacts and reviewer records not inspected. No new model calls, experiments, evaluator runs, or human decisions.

## 2. Research-track review against the actual 2027 CFP

The [official Research Papers CFP](https://conf.researchr.org/track/ease-2027/ease-2027-papers) was opened and read in this pass, including topics, submission, review criteria, dates and AI policy. The venue welcomes meta-science, software testing, SE for AI, quantitative simulation and negative findings. It evaluates soundness, significance, novelty, verifiability/transparency, presentation. Research abstract 15 Jan 2027 AoE; full paper 22 Jan 2027 AoE; notification 12 Mar. Main text max 10 pages including appendices, two reference-only pages extra, ACM sigconf/review/anonymous, EasyChair, double anonymity, SIGSOFT Open Science Policy. Human-subject policy applies if relevant. [SIGSOFT empirical standards](https://www2.sigsoft.org/EmpiricalStandards/) also provide methodology/simulation-specific standards; full checklist was not accessible in this pass, so do not claim checklist compliance.

| Actual review criterion | Indicative internal score /5 | Evidence and remaining weakness |
| --- | ---: | --- |
| Soundness | 3.5 | Frozen controls, code-bound mechanism, conditional calibration; no compatible empirical effect frame; v4 delta review pending. |
| Significance | 2.5 | Real design decisions can change: reject a misaligned panel before annotation/inference; distinguish withdrawal from improvement; inspect joint-test calibration. Transfer and cost savings are unmeasured. |
| Novelty | 2 | Equal-information classifier parity and established prior work undermine method novelty; bounded diagnostic integration is a candidate, not established original contribution. |
| Verifiability/transparency | 3.5 | Pinned artifacts, archived recounts, selected clean-run tests; private audit and full rerun not reproduced by G09, distribution pending. |
| Presentation | 3.5 | Unified RQs in v4; bibliography and actual v4 anonymous PDF still unverified. |

These are heuristic AI-assisted assessments, not actual conference scores or acceptance probabilities. Technical completion does not compensate for insufficient significance.

## 3. Strongest defensible publication contribution

The question is not whether MRZ checking or abstention is new, but when a reference-validation intervention can support a valid software-test quality comparison. The study can provide a concrete worked example of three failure modes: (i) endpoint and intervention mismatch, (ii) missing-truth and decision-rule interpretation, (iii) source/field/precision mismatch before evaluation. Each has an actionable decision, not a claim of demonstrated utility or new framework.

### 3.1 Fresh descriptive extraction from the archived D4 rows (not a new run)

| Tier | Pointwise changes | Relation changes | Structure changes | Pointwise-only changes | Relation-only changes | Pointwise FAULT→UNKNOWN | Relation FAULT→UNKNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 8 | 5 | 0 | 3 | 0 | 6 | 4 |
| 2 | 8 | 5 | 0 | 3 | 0 | 6 | 4 |

Same 72 authored cases twice, not 144 independent cases. Counted inequality of stored states for each endpoint and arm; do not infer a general relation/structure invariant from these rows. Three pointwise-only changes per tier show why the pointwise theorem cannot be substituted for a relation endpoint evaluation. Checked pointwise/relation states differ on 13/72 and 4/72 cases respectively; differences include nonbinary states. The prior 144/144 checked-versus-flat parity is a different comparison sharing the checked resolver. It does not establish independent end-to-end architecture equivalence, nor establish a surprising empirical superiority/negative effect. Action: lock endpoint and matched information; report diagnostics separately.

### 3.2 A concrete preflight finding

The archived G04.5 technical receipt records all 37/37 candidates passing the TD3 literal checks, both MRZ polygons pixel-identical in 37/37, and 0/37 compatible at the intended field/precision (11 slot and 26 precision mismatches). 25/26 full-date projections match six digits and one does not; 7/11 optional-data strings match the locked identifier but do not establish that native slot mapping. The isolated literal-check condition alone would retain all 37; adding the locked comparator's compatibility requirement retains none. This is a logical contrast of two recorded conditions, **not** an executed competing baseline, a new pixel audit, 37 false accepts, measured readability or ground truth. The two conditions evaluate different properties. It demonstrates why a checksum-valid, preserved source does not suffice to enroll a test case. Action: preflight field/slot/precision before gathering additional output or truth for that design.

### 3.3 Fresh arithmetic on the archived P5B probability cells and held-out counts

| Scenario | Latent sensitivity from probability cells | Labeled sensitivity from cells | Percentile v3 issued bounds | Joint pass |
| --- | ---: | ---: | ---: | ---: |
| missing_mcar | 94.00% | 94.00% | 1569/1600 (98.06%) | 1281/1600 (80.06%) |
| missing_mnar | 94.00% | 98.12% | 1186/1600 (74.13%) | 1044/1600 (65.25%) |

These are archived simulated probability models, not natural reader rates. The 4.12 percentage-point labeled sensitivity increase does not change latent sensitivity; the v3 joint-pass rate falls 14.81 points (1281−1044)/1600. Bound issuance and joint pass use all 1600 as denominator; coverage when bounds issue is conditional. In the archived joint-null scenario all three procedures produce 0/1600 joint passes; at the isolated sensitivity null, percentile v3 and cluster t yield 147/1600 and 148/1600, respectively. Looking only at the joint-null corner would miss these failures. In the rare-fault scenario all three methods issue 0/1600 because of sparse contributing units, not because no fault exists. Prespecified 200-ID ceiling, coverage/sensitivity floors .80, FAR reduction >.05, power target .80 and error/calibration criteria remain unchanged. Do not reinterpret these conditional design findings as a universal impossibility or evidence of no reader benefit. Action: distinguish latent and labeled estimands; assess isolated null boundaries, issuance, and cluster structure before claiming feasible superiority.

All six validation predicates passed (see receipt below). These calculations are deterministic read-only aggregation of saved evidence; no new empirical study, no new control authoring, no Monte Carlo regeneration. P5B contrasts and G04.5 facts partly appeared in earlier reports; the new value here is their integration into explicit decision criteria, not claiming previously unreported data.

## 4. Prior-art challenge: is the contribution transferable and nontrivial?

Fresh targeted search on oracle/reference validity, false-alarm evaluation, EASE methodological papers; verified publisher/institutional/conference abstracts and metadata, not systematic full-text review. [Jiang et al. 2022](https://researchportal.hkust.edu.hk/en/publications/on-the-effectiveness-of-testing-sentiment-analysis-systems-with-m/) show relation satisfaction may hide a failing execution in sentiment-analysis testing. [Kang, Aw and Lo, ICSE 2022](https://doi.org/10.1145/3510003.3510214), [institutional record](https://smusg.elsevierpure.com/en/publications/detecting-false-alarms-from-automatic-static-analysis-tools-how-f/), examine false-alarm detectors and show that choice of reference revision affects warning distributions and heuristic labels can disagree with human judgments. This is a particularly strong new comparison for G05: evaluation validity and flawed reference oracles already have concrete empirical precedents. Neither abstract establishes the same MRZ matched intervention; neither permits claiming the domain-specific integration first. Earlier GAssert and oracle-assessment work already assess or improve oracle errors. Do not equate D4 withdrawals with Jiang false satisfactions, or MRZ validity with Kang's warning-label truth.

[EASE 2026 Short/Emerging: The Replication Assessment Problem in Software Engineering](https://conf.researchr.org/details/ease-2026/ease-2026-short-papers-and-emerging-results/7/The-Replication-Assessment-Problem-in-Software-Engineering) illustrates a methodological paper with a targeted review of 11 replications and worked examples. It is a topic/genre precedent, not an acceptance threshold. The present paper is weaker in breadth: one domain/comparator, deliberately authored controls, one historical incompatible panel and simulation scenarios not estimated from real faults. A reviewer can reasonably ask why this is more than a project-specific design postmortem.

Falsification standard: if existing methods provide equivalent actionable diagnosis of eligibility, endpoint and truth for the same comparison, or if the checklist cannot be applied to another well-defined evaluation design without bespoke changes, the purported transferable contribution is weakened. Do not claim validated portability or measured annotation savings from this pass. Stop broad citation accumulation unless a source could materially change this decision.

## 5. Manuscript insertion candidate (English; not merged into v4)

Suggested paragraph for discussion:

> The central methodological lesson is that a reference may pass its literal checks and still be ineligible for a test of the intended field. In the historical panel, the literal check passed for all 37 candidates, whereas the locked field and precision requirements admitted none. The constructed controls further show that a change in pointwise decisions cannot be treated as a change in relation-level decisions: eight pointwise and five relation-level state changes occurred per tier. The archived simulation distinguishes a change in labeled sensitivity from a change in latent sensitivity under selective truth availability. Together, these examples motivate an ordered preflight of endpoint, reference applicability, paired outputs, independent truth and statistical decision rule. They do not establish that the preflight improves reader performance or generalizes to other document schemas.

Related-work addition: Kang, H. J., Aw, K. L., and Lo, D. (2022). Detecting False Alarms from Automatic Static Analysis Tools: How Far are We? ICSE, 698–709. DOI 10.1145/3510003.3510214. Their work motivates checking reference construction before interpreting apparently strong alarm-detector performance; different domain/endpoint, no head-to-head comparison. Verify against complete references before insertion.

## 6. Publication decision and minimal evidence plan

| Route | Decision | Condition to advance |
| --- | --- | --- |
| Research B, existing bounded design | Continue preparation, HOLD submission | Independent v4/v5 delta review, demonstrate a distinct transferable methodological insight against nearest prior art, accountable author review and exact final build/availability plan. |
| Short/Emerging | Preferred fallback if Research significance remains weak | Scope narrower to demonstrable endpoint/eligibility diagnosis with clear future evaluation; verify actual 2027 CFP and rules before switching. |
| RENE | Conditional fallback, not default | Informative rigorous negative result or qualifying comparative ablation/replication. Underpowered or incompatible panel alone is not evidence of no effect. |
| New prospective real study | Not authorized | Requires specific RQ, compatible comparator/field, eligible rights, matched outputs and independently justified fault truth, new design approved before outcomes. |
| New training, reopen C2/IFV | Not required for current manuscript | Do not initiate simply to add results. |

The [2027 Short/Emerging](https://conf.researchr.org/track/ease-2027/ease-2027-short-papers-and-emerging-results) and [2027 RENE](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) pages accessible in this pass returned placeholder CFP content in a cached snapshot. Do not infer current requirements or exact dates from placeholders. [2026 RENE](https://conf.researchr.org/track/ease-2026/ease-2026-reproducibility-and-negative-results) historically welcomed simple-baseline parity and methodology critiques but explicitly rejected mere lack of power/misaligned expectations. Not a confirmed 2027 rule. Research deadline is independently confirmed from the actual Research CFP and date index.

Proposed next scientific work (only if needed for significance; no new study run in v5): specify a second independent evaluation design (public, rights-cleared or entirely symbolic), predeclare what constitutes an eligibility/endpoint mistake, compare a literal-only screening rule with the full documented preflight, and audit decisions against independently specified field/precision requirements. First define the intended claim and falsifier; no claims about accuracy or cost savings unless actually measured. If no credible independent design or nontrivial new evidence can be established under the available time and rights, prefer an explicitly bounded Short/Emerging contribution over an inflated full paper. Do not retroactively redefine the frozen comparator or use C2 results to choose a new target. Owner decision checkpoint proposed 13 Dec; not a commitment or authorization.

## 7. Submission integrity, AI-use disclosure, human responsibilities

The current [ACM Policy on Authorship, updated 14 May 2026](https://prod-www.acm.bloomreach.cloud/publications/policies/new-acm-policy-on-authorship) distinguishes AI used to assist writing (no disclosure required under that policy) from AI used in the research lifecycle relevant to conclusions (specific uses must be described in detail in Methods). EASE explicitly adopts ACM policy. This project used AI for research design assistance, code/testing, data analysis/recounts, literature screening and drafting, not merely language polishing. Prepare an accurate methods statement identifying actual tools, versions where known, tasks, validation, provenance and human responsibilities. Do not invent model versions or say human verification happened until the author has done it. AI is not an author; named human authors must make substantive intellectual contributions and take responsibility for all content. The author must independently review claims, citations, methodology and results and consent to the submission. Respect double anonymity and human-subject policy; no private reviewer data or identities in manuscript/supplement. Verify latest requirements at final submission.

Suggested disclosure template (owner to verify and complete from actual logs before submission): "AI-assisted tools [identify actual tools and versions where recorded] were used for [specific research-design, implementation, test, analysis and artifact-preparation tasks], as described in the corresponding method sections. The reported results distinguish archived computations, executed tests and generated symbolic controls from independent empirical observations. [Describe actual human validation and limitations; complete only after verification]." This is not a claim of completed author review.

G09 remains RELEASE_PENDING. Preserve MIT notices, exact-version rights and anonymous sharing route; no upload or waiver. The v2 four-page PDF is not a v4/v5 build. Final author decisions: scientific contribution/track, authorship and AI disclosure, rights and release, human-subject compliance where applicable, final content and submission. No additional R02/R03/ADJUDICATOR work is required for the present claims.

## 8. Exit and handoff

Keep G05 v4 unchanged until Codex completes its delta checks/build. Include this report's actual archival contrasts and source challenge in the next targeted revision only after checking the specific wording and arithmetic; not a request for another full test suite. The main result tables remain frozen. No new scientific GO. Preserve GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, G03.6/G07B blocked, C2 reference work DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. No automatic change to project percent or venue. Review completed within scope; publication approval remains open.

### Machine-readable validation (read-only)

```json
{
  "rows": 72,
  "endpoint_counts": {
    "1": {
      "point": 8,
      "relation": 5,
      "structure": 0,
      "pointOnly": 3,
      "relationOnly": 0,
      "pointAlarm": 6,
      "relationAlarm": 4,
      "checkedPointVsRelation": 13
    },
    "2": {
      "point": 8,
      "relation": 5,
      "structure": 0,
      "pointOnly": 3,
      "relationOnly": 0,
      "pointAlarm": 6,
      "relationAlarm": 4,
      "checkedPointVsRelation": 4
    }
  },
  "missingness": {
    "missing_mcar": {
      "latent": 0.94,
      "labeled": 0.94,
      "issued": 1569,
      "joint": 1281,
      "n": 1600
    },
    "missing_mnar": {
      "latent": 0.94,
      "labeled": 0.9812108559498957,
      "issued": 1186,
      "joint": 1044,
      "n": 1600
    }
  },
  "guards": {
    "pointwise": true,
    "relation": true,
    "structure": true,
    "eligibility": true,
    "missingness": true,
    "threshold": true
  }
}
```

Recompute endpoint counts by iterating the 72 rows and both tiers, comparing the stored state of each endpoint of asserted versus checked. Compute latent sensitivity as the sum of probability of fault-and-checked-FAULT divided by all fault probability; restrict both terms to known=true for labeled sensitivity. Read issuance and joint counts directly from each scenario's methods.v3. Verify eligibility and literal counts in the aggregate receipt; do not inspect or re-run the private audit.
