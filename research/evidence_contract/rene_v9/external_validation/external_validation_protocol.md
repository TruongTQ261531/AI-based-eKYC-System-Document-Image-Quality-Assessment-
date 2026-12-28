# V9 external mobile mock-document protocol

Internal prospective design frozen before enrollment. This is an extension of the historical follow-up plan. It has no registration, data or test results. The dated digest in protocol.sha256 identifies this text. Use the unchanged [follow-up code and enrollment specification](../../rene_followup/README.md), with the stricter private checks and separate runner here.

## Question and estimand

On previously unseen document templates, how does regression retrieval at a fixed review budget change when adding candidate optical probes? Primary contrast in percentage points is joint T4 minus incumbent T4 Recall@20% for PP-OCRv5 Latin Mobile → PP-OCRv6 Medium. Use all disagreement fields including double errors. A regression is old exact match followed by new mismatch. Keep reference text blinded to ordering. Ties at the nearest-even budget of 20% (at least one item on a nonempty queue) contribute proportionally. Score descending by old H times (one minus new H) versus old H. No confidence cutoff, threshold fitting, detector selection, calibration or capture admission test enters this endpoint.

Secondary descriptive outcomes include old native confidence, zeroing that confidence on flat crops (Laplacian variance below 2 or Michelson contrast below .05), joint T2, correct counts, recoveries, strict H decreases at T4 across fields, disagreements and regressions (regressions less stable-or-increased). No secondary hypothesis tests. V4 is outside this two-reader lock.

## Enrollment

Use a single authorized, prelisted source of new mobile captures of fictitious documents. Enroll all eligible clips from the frozen frame, with one eligible frame of minimum encoded SHA-256 per clip and canonical frame ID as tie breaker. Record source, version, device, license, full inclusion and exclusion log, sampling frame and development split privately. Check parser on development data first. Exclude unknown provenance, previous templates, physical documents, reference instances, videos, images, duplicate crops and uncertain aliases across all sources including model selection and development. Review resizes, near duplicates and template variations manually. Reject missing evidence. One physical document can have multiple new clips. Templates are the independent clusters, conditional on provenance and design.

Take visible single-line fields of length 4–24 after NFC normalization and whitespace collapse, preserving case and requiring a digit and a compatible script. Use valid card and field quadrilaterals and reference text fixed independently by provider or double blind reading with adjudication. Preserve every eligible field even for empty outputs. Stop on invalid metadata, missing input, unreadable crops or operational failures. Retain failure receipts. No replacements, post hoc expansion or optional stopping.

## Execution and precision

Apply the existing 1,000-pixel long-side card warp, 14% padding and null-anchored two- and four-step probes. Use the G13 v5, v6 and v6 dictionary SHA-256 pins in [the source lock](../../g13/confirmatory_lock.json) checked by cohort.fingerprint. CPU ONNX Runtime 1.22.1, RapidOCR 1.4.4, four intra-op and one inter-op thread, recognition batch one, v6 shape 3 × 48 × 320. Follow the parent requirements file. Keep all inputs and locks private. Bind code, assets, versions and roster before inference and verify again on exit.

Use 5,000 paired template bootstrap draws with replacement including non-disagreement templates, seed 20261226. Recompute ranks and budget each time. Two-sided 95% percentile interval for the sole primary comparison. Suppress if fewer than ten templates per class in the queue or below 99% valid draws. Recall is undefined without regressions. Report whether the interval spans zero and the planning gain of ten points (one more detection per ten regressions). Inclusion of zero cannot establish equivalence.

The historical pilot gave 12 regressions among 750 fields on ten of 33 templates. Use [scenario calculations](power_scenarios.csv) only for design. At pilot variance and 80% normal power for ten points, 304 comparable templates are suggested. Evaluate actual cluster diversity, number of supporting templates, precision and event concentration independently. A smaller or materially different sample is exploratory. Never promote it based on the sign of an effect.
