# G13.11 GT-free evidence contract

Call `qualification_evidence.capture_evidence(raw, quality)` with the native reader observation and the image-only Module 1 decision. A caller may pair the returned records with `paired_evidence` after checking same-document lineage. Neither call takes annotation values, annotation availability, benchmark type, outcome labels, or hand-entered correctness. Keep all returned records in the restricted local cache. Use the separate scored rows to measure correctness and test operational signals.

| Evidence | Modular OCR/KIE | End-to-end Vintern |
| --- | --- | --- |
| Critical-field value and status | Native OCR plus frozen role-binding adapter produces value, missing, malformed or abstained. | JSON parsed into the same output roles and explicit statuses. |
| Native confidence | Mean retained OCR token confidence, for within-reader ranking. OCR scores are not calibrated field correctness probabilities. | Missing. |
| Literal support and ambiguity | Exact standalone OCR token indices and multiplicity for each emitted value. Several equal tokens can correspond to different roles. | Missing natively. `auxiliary_support` yields counts when a separately costed OCR verifier is supplied. |
| Source regions | Native OCR boxes in the predicted rectified view. The v6 runner stores source-space quadrilaterals. Older replay has the view-space boxes. | Missing natively. |
| Role and extraction provenance | Reader/adapter configuration, boxes and per-value literal indices. Selected label-to-value binding or full candidate conflict trace needs additional instrumentation. | The model supplies JSON roles. Native supporting coordinates and candidate traces are absent. |
| Visual/MRZ agreement | Requires spatially separated visual and MRZ extraction and applicable region detection. G13.11-D routine-level replay shares OCR and does not establish this independence. | A verifier with explicit cost and provenance would be required. |
| Cross-capture evidence | Three role-specific value agreement states and standalone support presence when observed in both captures. | Value agreement only. |
| Quality, schema and cost | Image-only quality, prediction-only schema, conjunction, and observed execution time. | Same common gates. Runtime covers visual encoding and generation, and no extra verifier is included. |

Mixed states with missing or abstained outputs produce an unknown value-agreement outcome. OCR literal support is distinct from role grounding. A confidence/quality/disagreement stack and methods based only on available evidence remain required comparators. Compare random, quality, native confidence, common gates, paired disagreement, and fused or calibrated policies at the same review budget. Calibrate on development clusters and use a separate evaluation panel for method performance. A future EAC-MT contribution would need incremental detection or better risk at matched budget from role-aware evidence comparability, with the strongest conventional fusion and evidence-only controls included.
