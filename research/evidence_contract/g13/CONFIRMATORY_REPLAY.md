# EASE 2027 Work Package 2 replay

The reviewed prospective protocol specifies 360 project-unexposed physical IDs, 36 per document type, with one author photo and one upright scan each. The rank key is SHA-256 of `ease-gate-confirm-v1/midv2020/<type>/<member stem>`, ascending within each type. Candidate membership is established from the complete three-archive annotation frame and the historical exposure ledger before the selected files are read. An invalid pair can be replaced before the lock by the next same-type candidate. A transport failure leaves acquisition incomplete. [Prospective protocol](EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md)

The development caches verified 100 native-confidence scores per reader. The whole-tie 80% policy froze RapidOCR at **0.8693748584397717** and PP-OCRv6 at **0.9018063934947688**, each with 80 accepts. The receipts seal the candidate ranking, calibration membership, checkpoints and thresholds. These receipts mark preparation. The separate pre-inference lock seals the acquired cohort and executable analysis. [Preflight receipt](confirmatory_preflight.json) · [Author source probe](confirmatory_source_receipt.json)

## Preparation and lock

Use the existing research worktree, Python environment and access to the author FTP source. Author images, annotation values, checkpoint tokens, private roster and replacement log reside under the ignored `research/evidence_contract/local/g13/confirmatory` directory. The source entitlement receipts are the pinned MIDV-2020 license and author README, with CC BY-SA 2.5 and Generated Photos portrait attribution.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -B -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py'
& $python -B -m research.evidence_contract.g13.confirmatory_acquire prepare
& $python -B -m research.evidence_contract.g13.confirmatory_acquire probe
& $python -B -m research.evidence_contract.g13.confirmatory_acquire receipt
& $python -B -m research.evidence_contract.g13.confirmatory_indexed --workers 6
& $python -B -m research.evidence_contract.g13.confirmatory_run lock
```

The range acquisition checks the author TAR member headers, byte lengths and modality-specific metadata. It verifies JPEGs, decoded geometry, field-reference agreement and uniqueness. The author annotation polygons support the archived scan/photo content checks. Source, template and capture hashes are retained privately with an aggregate lineage receipt. Indexed reads can reuse validated private index and pair checkpoints. If complete verified author TARs are already local, the offline extraction path is `python -B -m research.evidence_contract.g13.confirmatory_acquire collect`.

Review and commit the resulting `confirmatory_lock.json` separately before inference. This commits the roster fingerprint, capture hash chain, thresholds, runtime and analysis pins. The runner verifies the committed lock, image hashes and checkpoint payloads on each run.

## Execution and scoring

```powershell
& $python -B -m research.evidence_contract.g13.confirmatory_run run
& $python -B -m research.evidence_contract.g13.confirmatory_analysis
```

The runner applies the frozen quality and completion geometry once per capture, then supplies the same rectified pixel array to both readers. Each paired checkpoint records that array’s hash and inverse transform. A failed OCR execution contributes missing fields and receives no confidence acceptance. Only the scorer accesses eligible field truth and retrospective TD3 applicability.

The analysis prints aggregate JSON after verifying all 720 checkpoints. The primary interval uses the locked stratified physical-ID variance and 350 degrees of freedom. Its 10,000 paired bootstrap draws are a sensitivity check. The exact-budget comparisons re-rank both arms within each resample, keeping both captures of each physical document together. Secondary paired intervals are descriptive. The inherited scan-to-photo summary uses 6,000 draws.
