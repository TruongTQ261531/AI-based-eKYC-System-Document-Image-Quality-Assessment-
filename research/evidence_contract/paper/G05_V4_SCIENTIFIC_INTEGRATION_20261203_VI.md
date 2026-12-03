# G05 v4 · Scientific integration and revision receipt · 03/12/2026

**Status: SCIENTIFIC_INTEGRATION_DRAFT / NOT_SUBMISSION_READY / NOVELTY_NOT_ESTABLISHED.** Research Paper B stays the conditional target. No new experiment or human gate is authorized. V4 is a development manuscript, not the final anonymous paper.

## Inputs and validation

Merged baseline: `d32e23bc776c53d4d9a20623765d7d71558b6ac5`. Source G05 v3 blob `8710e3ef1e1f5327407ece16cc8f1d3214e4a63d`, [technical handoff](technical_20261203/HANDOFF.md) blob `61d578462fd120f6a53f574b2dedcaeb5a391600`, [R1–R10 review](G05_V3_INDEPENDENT_PEER_REVIEW_20261203_VI.md) blob `2380b1dd95851e9fdafa7b6513420ed5a6020610`, [citation audit](G04_6_CITATION_CHAIN_AUDIT_20261203_VI.md) blob `24ea86bc38b9b52e267252dade88eeb09d2f14ed`. Read the actual archived [D4 rows](../execution/master_01/d4_development_20261117/controls_01/control_results.json), [P5B report](../P5B_STATISTICAL_CALIBRATION_VI.md), G04.5 audit and G09 report. D4 control generator explicitly extends the frozen 58 controls, and specifies expectations, source mutations and authored truth. No private evidence accessed.

Fresh JS read-only recount in this integration: 72 rows; 864 stored endpoint-vs-expected checks (72 × 2 tiers × 2 arms × 3 endpoints), 720 development flag checks (mode, scientific_go, independent_gold, model calls, training runs), two matrix comparisons against technical recount; 0 discrepancies. Family counts: {"frozen_guard_regression":54,"literal_mrz_intervention":8,"valid_reference_parity":1,"common_guard":8,"correlated_wrong_reference":1}. All three existing result table blocks retained byte-for-byte as Markdown strings. New parity table transcribed from technical handoff. This is a saved-row consistency check, not an evaluator rerun. Earlier 144 checked/flat executions, 224 targeted tests and 203 archived arithmetic checks are **Codex's** reported results; initial 153-pass/1-fail local-trust run retained. No new inference, training, private-image review, simulation, signatures or tests of executable evaluator were performed in v4 integration.

## Response to simulated review

| ID | V4 response and evidence | Residual issue |
| --- | --- | --- |
| R1 | §§3.1,4.1,5: 144/144 state/grade matches, 28/10 reason differences, shared checked resolver, explicit assumptions and substitution/removal/common-mode counterexamples from HANDOFF. | Architectural superiority rejected as unsupported; diagnostic utility unmeasured. |
| R2 | §2: prior-method matrix by target, intervention, evidence/endpoint; GAssert formulation and Jiang institutional abstract verified; explicitly no priority claim; falsifier stated. | Novelty/significance remain unresolved, full-text review incomplete. |
| R3 | §§3.2,4.1,6: 58+14 authored cases, expected-state provenance from d4_controls.py, repeated tier counts, correlated references, distinction of state-pair coverage and input coverage. | No natural generalization or independent truth. |
| R4 | §§3.2,4.2: labeled-subset frame, separate missing outputs, D>0/N>0/F>0, alarm and coverage decomposition, joint feasible set plus marginal bounds, illustrative example clearly hypothetical. | New v3/v4 algebra requires independent technical review; no population identification. |
| R5 | §4.2: design registration, 23/24 scenarios, separate seeds/phases, shared cohorts, document-ID clustering, conditional coverage and targets; all saved result rows kept. | No fresh simulation or universally infeasible claim. |
| R6 | §4.3: 37/18, 11/26, 0 compatible, 25/1 projection, geometry vs crop-byte identity, no measured verdicts. | Private audit not repeated, real effectiveness NA. |
| R7 | §5: ordered checks linked to actual failures, explicitly derived not validated. | No demonstrated practical benefit. |
| R8 | §7: actual 63-file candidate, 62 hash checks, archived clean run, skipped/unavailable scope, required attribution and release pending. | Owner decision and final availability wording. |
| R9 | Working references expanded from 17 to 21; added-source identifiers checked; internal evidence map moved out of article body into this development receipt. | Full metadata and final BibTeX not complete. |
| R10 | Abstract/intro/§5/conclusion: unified interpretation question, not pooled evidence or three independent replications. | Strength of contribution remains for scientific/author decision. |

## Source verification and limits

Fresh public source checks on 03/12: [GAssert author manuscript](https://valerio-terragni.github.io/assets/pdf/terragni-esecfse-2020.pdf), introduction and problem formulation, including visual inspection of p.2; [conference metadata](https://2020.esec-fse.org/details/fse-2020-papers/184/Evolutionary-Improvement-of-Assertion-Oracles); [empirical oracle improvement](https://discovery.ucl.ac.uk/id/eprint/10079134/); [Jiang et al.](https://researchportal.hkust.edu.hk/en/publications/on-the-effectiveness-of-testing-sentiment-analysis-systems-with-m/) abstract and DOI (publisher full text inaccessible); [missing/inconclusive diagnostic observations](https://pmc.ncbi.nlm.nih.gov/articles/PMC10540494/) abstract/excerpts. Also spot-checked Barr, Xie, GenMorph, LMDX, MIDV-2020, VRD-UQA, Lim/Connie, Valle, Xu, Jahangirova 2016 and OASIs records. Not all bibliographic fields and all preprint versions verified; retain working list and final normalization gate. Earlier six-source review and targeted citation chain remain the literature basis; no claim of systematic coverage. EASE 2027 [dates](https://conf.researchr.org/dates/ease-2027) indexed deadline 15 Jan abstract/22 Jan full paper; track page direct access failed in this integration, so use Codex's dated official CFP verification in HANDOFF and recheck final submission rules.

## Evidence map for final build (internal only)

- RQ1: [D4 control rows](../execution/master_01/d4_development_20261117/controls_01/control_results.json), [mechanism bounds](../D4_MECHANISM_BOUNDS_VI.md), [generator](../oracle_reliability/d4_controls.py), [technical handoff](technical_20261203/HANDOFF.md) and [evidence bindings](technical_20261203/evidence.json).
- RQ2: [P5B report](../P5B_STATISTICAL_CALIBRATION_VI.md), [held-out](../execution/master_01/p5b_calibration_20261121/held_out.json), [v3 algebra review](G04_6_SCIENTIFIC_REVIEW_20261203_VI.md). Joint feasible set from L=A−H−K with 0≤L≤U; illustrative example not data.
- RQ3: [G04.5](../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md), [compatibility receipt](../human_gate/receipts/g04_5_20261128/compatibility.json). No new local audit.
- Reproduction: [G09 report](../replication/g09_20261129/G09_REPORT_20261129_VI.md), [integrity](technical_20261203/integrity.json), [recount](technical_20261203/recount.json). Local v2 PDF [build receipt](technical_20261203/build.json) is not a v4 build. ZIP hash 82c6912c74303668064b15d2607fb673da0f574094a49ec7156329496f57684c; 174483 bytes; RELEASE_PENDING.

## Decision and handoff

The title is revised to emphasize reference validation and bounded evaluation. All three RQ texts and the three prior quantitative result tables are retained. No claim of new algorithm, superiority, novel dataset, empirical effectiveness or calibrated population accuracy. Research Track remains conditional; do not treat completion of manuscript revision as resolution of R1/R2 scientific significance. Before deciding to submit, independently review the added accounting, verify bibliography, decide whether the coherent but limited contribution is significant enough, and build the actual v4 anonymous paper. G09 owner approval remains separate. The 4-page v2 PDF is local and was not inspected or rebuilt in this integration.

Next Codex: consume [G05 v4](B_MANUSCRIPT_G05_V4_20261203.md) and this report, verify changed statements and formulas (including joint feasible set, NA conditions, 94%→98.12% simulated missingness example and parity reason counts), verify all bibliography entries and compile a versioned ACM anonymous v4 candidate; inspect pages, metadata, citation links and current CFP. Reuse earlier validated artifacts; no unnecessary full rerun. Final owner decision on track, release, attribution and submission. If novelty remains insufficient, evaluate a narrower Emerging Results option or a separately authorized study; no automatic pivot or new experiments.

Preserve GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, G03.6/G07B blocked, C2 reference actions DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. No new R02/R03/ADJUDICATOR work.

## Fresh validation summary

```json
{
  "rows": 72,
  "families": {
    "frozen_guard_regression": 54,
    "literal_mrz_intervention": 8,
    "valid_reference_parity": 1,
    "common_guard": 8,
    "correlated_wrong_reference": 1
  },
  "expected_state_checks": 864,
  "development_flag_checks": 720,
  "errors": 0,
  "matrices": {
    "1": [
      [
        23,
        0,
        6,
        0
      ],
      [
        0,
        5,
        2,
        0
      ],
      [
        0,
        0,
        31,
        0
      ],
      [
        0,
        0,
        0,
        5
      ]
    ],
    "2": [
      [
        8,
        0,
        6,
        0
      ],
      [
        0,
        2,
        2,
        0
      ],
      [
        0,
        0,
        49,
        0
      ],
      [
        0,
        0,
        0,
        5
      ]
    ]
  },
  "prior_technical_checks": {
    "d4": 9,
    "p5b": 194
  },
  "table_blocks_preserved": 3
}
```
