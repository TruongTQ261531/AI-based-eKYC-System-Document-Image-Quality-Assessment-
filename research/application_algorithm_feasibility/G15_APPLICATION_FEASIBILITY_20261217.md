# Application algorithm feasibility — exploratory G15 screen

Base: 212c08ca916447f588f987e12e641baa5a22a681. This is a separate exploratory branch; G13/G14/BASS-Cert V2 and all frozen endpoints are unchanged. No production or release authorization changes.

## Decision
Stop expanding OCR recognition, optical regression probing, and generic certification as the primary novelty direction. Preserve their existing evidence as testing support. Prioritize downstream KIE/semantic field binding, then bounded field-level recovery, because these directly improve the eKYC application. Do not claim novelty before independent evidence.

## Existing project evidence
- research/layout_kie.py uses Hungarian matching of label/value boxes and fixed geometric thresholds.
- research/evidence_contract/g12_r3/VALIDATION_VI.md: same OCR text, 170/170 -> 153/170 KIE correct on two-column layout; coordinate-only intervention recovered 17/17. Main test includes 16 interaction failures on 14 IDs. Coordinate remapping alone is known, not a novelty claim.
- research/RECOVERY_RESULTS_VI.md: locked cascade failed superiority vs fixed completion on all four reader/source comparisons.
- research/evidence_contract/g13/extension/independent_ocr/RECOVERY_RESULTS.md: 260 full-frame fallback calls, 25 oracle crops, zero exact runtime number recovery across 15 unresolved captures.
- G13 paired field union upper bound: 1517+78=1595/1944; target already 1582/1944. Oracle switching between only these outputs adds at most 13 fields (0.669 pp). Capture union 508/720 vs target 500/720, maximum 8 extra correct captures.
- BASS-Cert V2 scorecard: novelty 7.60 (~7.70 post-hotfix), generalization 7.08, 0/2 generative VLM transition wins, 6.36–8.17 s/crop VLM probing, no coverage in one Mode B configuration. Do not pursue V3 by default.

## Executed synthetic mechanism screen (not real dataset validation)
CPU Python/NumPy/SciPy, seed 20261217; 600 constructed layouts per distortion regime, 1800 total, 5400 field assignments; 300 edge-margin comparisons with exhaustive enumeration passed. Three fields, two distractors, all type compatible, affine distortions with imperfect correction estimate. Geometry costs adapted from layout_kie.py, not a replay of full production parser.
At exactly 80% field coverage, wrong bindings / 1440:
| Regime | Raw Hungarian | Nominal rectified | Mean scenario costs | Scenario vote | Worst scenario gap |
|---|---:|---:|---:|---:|---:|
| Mild | 168 | 169 | 172 | 240 | 252 |
| Moderate | 230 | 212 | 197 | 262 | 270 |
| Severe | 442 | 321 | 309 | 358 | 368 |
Mean scenario marginal gains vs nominal in moderate/severe; worse mild. Worst-scenario gap and voting lose at equal coverage; reject as primary improvement. Positive scenario gap establishes stability relative to sampled cost matrices, not semantic correctness.
Code and results produced in the chat execution environment; this GitHub note records the result, not a full replay package. Code SHA256 fc18e03296cfbeae5c5f0d8a19fe5ce2292ce6ed991c5a1b8d04af78efae2354; result SHA256 01c2f27b3bf14e09f1c52ff335544ae7d5e15e9e83b20d89f38bf4de78915747. No OCR inference, new human labels, raw identity images or caches used.

## Prior art boundaries
- dPGM, PMID 38285573: partial graph matching for KIE, field drift/outliers.
- SEG-Doc, DOI 10.1016/j.neucom.2025.130493: graph construction/layout attention for KIE.
- Identify, Locate, Link, ICDAR 2026: joint key/value localization and association.
- Robust assignment with interval costs, DOI 10.1016/j.cor.2010.11.009: robust assignment is established.
- Optimal stopping for text recognition in a video stream, DOI 10.1007/s10032-019-00333-0: multi-frame recognition integration and stopping are established.
No claim of new Hungarian matching, robust optimization, ordinary multi-frame voting, coordinate normalization, or novel method proved by simulation.

## Next scientific gate
Use existing V4 development/calibration caches and G12-R3 archived text/boxes, not exposed confirmatory data for optimization. Measure exact source-supported field candidate availability, semantic binding errors, and oracle upper bound after fixed coordinate correction. Compare original parser, coordinate-corrected parser, ordinary Hungarian with typed constraints, and a proposed joint candidate-selection mechanism only if residual support is substantial. Keep OCR weights unchanged. Evaluate matched coverage, critical wrong bindings, complete correct records and latency. If simple baseline eliminates residual or no viable candidates exist, close this direction and inspect field-level recovery/action allocation instead. Any novel method requires a fresh locked evaluation frame, prior-art full text, and no production changes until validated.

## Scope pruning
Keep capture/quality/localization/OCR/parser/schema/application gate and user confirmation as runtime; keep G13/SE10 as test evidence; G14/BASS-Cert as separate research artifacts and scoped comparison, not mandatory runtime. Archive historical D4/P5B/G11/G12 negative work and repeated paper builds; preserve evidence and privacy decisions. Pause Mode B/DriftGuard, full VLM probing, extra reviewer paperwork and repeated OCR fallback unless new evidence justifies them. Do not remove checks that demonstrably prevent harmful admissions. README/status consolidation is desirable but not done here. No release or submission status changed.
