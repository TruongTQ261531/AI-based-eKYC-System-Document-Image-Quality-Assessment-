# Evidence Verification Architecture (BASS-Cert V2)

## 1. Independent Recomputation Chain (`scripts/verify_acceptance_gates_v2.py`)

No self-reported summary metric is trusted without raw recomputation:
`protocol/freeze_manifest.json` (atomic anchor) $\to$ `protocol/frozen_config.json` (SHA-256 verified) + `manifests/splits.json` (0% overlap on `doc_id`, `clip_id`, `template_id`, `vendor_id`) + `audits/prior_art_register.json` (regex-validated unique DOIs/arXiv IDs, 0 unresolved HIGH/DIRECT collisions) + `raw/ground_truth.jsonl` (SHA-256 matched) + `raw/predictions.jsonl` (SHA-256 matched) $\to$ **Independent Recomputation** of `y_reg`, exact `AP`, `Delta-AP`, CI containment, finite-value guards, and required baselines $\to$ exact numerical tolerance check ($|\Delta| \le 10^{-5}$) against `results/experiment_summary.json` + cryptographic verification of `receipts/execution_receipt.json`, `receipts/pytest_stdout.log`, and duplicate-free `receipts/experiment_ledger.jsonl`.

## 2. Adversarial Test Suite Verification (`tests/test_verifier_adversarial_v2.py`)

Verified directly via `pytest -v tests/test_verifier_adversarial_v2.py`:
- **Clean control:** `1/1 PASS`
- **Mandatory adversarial attacks (Sec. 14.2):** **`25/25 CAUGHT (100.0%)`** (missing artifact, empty result, duplicate paper record, fake DOI/citation, malformed JSON, wrong schema, missing provenance, modified frozen config, incorrect metric value, stale GT hash, inconsistent raw prediction keys, duplicate GT key, invalid p-value > 1, inverted CI, NaN score, Infinity score, negative count, impossible probability > 1, missing required baseline, fake exit code contradicting pytest log, fabricated receipt SHA-256, duplicate `experiment_id`, split leakage contamination, missing/invalid model checkpoint SHA-256, inconsistent sample counts).
- **PreToolUse Guard (`scripts/guard_pre_tool_v2.py`):** `4/4 PASS` (protojson `toolCall.name/args` parsing, fail-closed on malformed JSON, staging writes allowed prior to freeze, locked after atomic `protocol/freeze_manifest.json`).

## 3. Trust Boundary Disclosure (Transparent Limitation)

Local SHA-256 digests guarantee byte-level consistency against a local anchor, not cryptographic non-repudiation against an agent with local write permissions. BASS-Cert V2 enforces three practical separation layers:
1. Independent CI workflow (`.github/workflows/bass-cert-v2-verify.yml`) executing on isolated GitHub Actions runners against git-committed freeze manifests.
2. OS read-only file protection on Confirmation Holdout artifacts after Stage C freeze.
3. Fail-closed PreToolUse hook (`.agents/hooks.json` + `scripts/guard_pre_tool_v2.py`) tested via §22.7 dry-runs (noting transparently that current execution runs in Antigravity IDE/Agent runtime where `agy` CLI is not installed on `PATH`, making CI + git commit immutability the binding external audit anchor).
