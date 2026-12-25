# SE.06 — Minimal artifact readiness · 2026-12-14
**AGGREGATE_CANDIDATE_READY / FULL_REPLAY_NOT_VERIFIED / RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD.** Reviewed b98d3e95b88c0d90a602f8b7635123702cf26a16. New internal candidate, separate from G09. No ZIP, no anonymous hosting or publication approval, no raw/private material, no new OCR, no manuscript edits. Source files pinned:
- research/evidence_contract/g13/confirmatory_aggregate.json : ae48ff25b78b60a4bd34d5129e28a102faa7c6f8
- research/evidence_contract/g13/confirmatory_lock.json : 430329252e394d357d15468a61f53857cc909eed
- research/evidence_contract/g13/extension/role_assignment/role_assignment_dev_receipt.json : bec90f1cf041e83aabdf662a51bb5c54b6c6670a
- research/evidence_contract/g13/extension/se_testing/se05_stacked_gate_bounds.json : bf09502969f0b5751f9f67d8f6315d0371bbf17d
- research/evidence_contract/g13/extension/se_testing/se03_decision_audit.json : e97ab98069206334c80d3c9e45bf0a7b1f0ad2a2
- research/evidence_contract/g13/confirmatory_analysis.py : 0370e1323446fa7bce6bcdaedb3dec3ed12cd0f7
- research/evidence_contract/g13/CONFIRMATORY_REPLAY.md : 8633d5b7ba38eaf87e80b197d1d51460b036ec5d

## Artifact layers
A: candidate/ contains README.md, aggregate_input.json, verify.cjs, expected_results.json. Minimal explicit allowlist only. No repository identifiers, author names, contact details, paths to private data or row identifiers in the candidate. Third-party scientific attribution retained. This is an aggregate verification artifact, not a standalone end-to-end replicator. Node built-ins only; no npm. Core executed against pinned connector data and cross-checked SE.03/05 receipts, CI recomputed from cluster event histogram and type-level counts; t quantile independently evaluated in SciPy. Exact original bootstrap and score reranking not reproduced. A separate validation receipt records fresh isolated core execution and mutation tests if completed. Do not claim a clean Node CLI run unless actually executed.

B: original research pipeline and full inference replay. Existing lock records 22 source pins, 7 asset hashes plus MRZ tree hash, frozen score thresholds and environment. Original replay instructions research/evidence_contract/g13/CONFIRMATORY_REPLAY.md; original analysis research/evidence_contract/g13/confirmatory_analysis.py; source research/evidence_contract/g13/confirmatory_source_receipt.json. Runtime versions as archived (not fresh installation):
```json
{
  "mrz": "5.0.2",
  "node": "v26.13.1",
  "numpy": "2.4.6",
  "onnxruntime": "1.24.4",
  "opencv": "5.0.0",
  "pillow": "13.0.0",
  "python": "3.11.4",
  "pyyaml": "6.0.3",
  "scipy": "1.17.1",
  "torch": "2.14.1"
}
```
Asset filenames (hashes remain in original lock): fastvit_sa24.onnx, latin_PP-OCRv5_rec_mobile.onnx, lcnet100.onnx, quality_original_transfer.pth, rapidocr-1.4.4.whl, v6_rec.onnx, v6_rec.yml. Need authorized original MIDV-2020 source archives, exact private roster/exposure exclusions/reserve log and calibration data, source code dependencies incl. quality, geometry, KIE, original model/dictionary assets, matching runtime and checkpoint files. The historical preflight/49 tests and byte-identical original aggregate replay are archived evidence, not a newly verified clean environment. No assets or raw data copied. Full inference reproducibility is NOT established by candidate A. Exact roster release and legal/technical restrictions require owner review; do not claim impossible or prohibited when only unapproved. No broad rerun necessary for the current aggregate claim. Optional one bounded local check of existing cache and pins (not acquisition or inference) if final artifact requires it. Preserve source attribution/license: root MIT notice identifies copyright holder; do not remove it to achieve anonymity. Existing G09 conflict not resolved by this task. New author-written verifier does not relicense original code.

## Open Science / release
SIGSOFT policy https://github.com/acmsigsoft/open-science-policies/blob/master/sigsoft-open-science-policies.md checked 2026-12-14: research artifacts should in principle be accessible; justified restrictions and Data Availability explanation, anonymous supplements. Official MIDV source page and paper verified. Detailed EASE 2027 CFP URL inaccessible in this pass; verify before submission. Candidate includes a conditional Data Availability draft, not an assertion of public release. No external share or upload. Before actual submission choose an authorized anonymous hosting route, validate final files and any required attribution, provide exact availability statement and link; do not cite identified internal repository. If full reproduction cannot be offered, accurately explain specific missing inputs and why. G09 RELEASE_PENDING unchanged. Artifact is a substantial mitigation of P1.5, not closure; final anonymity, release approval and original inference replay not verified. Next: single manuscript integration + ACM build after bounded artifact verification. No new studies.

## Verified candidate receipt (2026-12-14)
[Internal validation receipt](internal_validation_receipt.json) pins the four candidate blobs and exact allowlist, outside reviewer payload. Fresh execution of committed JS in a restricted in-memory filesystem harness produced exact expected results twice; 8/8 deliberately corrupted inputs/expected-result cases rejected. Six categories of identifying/secret patterns produced zero hits. This is a smoke/reconciliation test and a limited scan, not a real Node CLI/clean-machine run or independent inference reproduction; no public release/anonymity certification. The original MIT notice must be preserved when redistributing covered code. Final local smoke command `node verify.cjs` is optional until actual anonymous artifact review; full reproduction remains open as described.
