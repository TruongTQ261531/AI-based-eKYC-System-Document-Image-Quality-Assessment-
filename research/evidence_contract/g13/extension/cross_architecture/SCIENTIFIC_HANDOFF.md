# WP-C.2 scientific handoff · 2026-12-13

**NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL.** Close the bounded diagnostic. For [WP-D claim C8](../WP_D_CLAIM_EVIDENCE_AND_RELEASE_CHECK_20261213.md), the pending measurement is resolved by the [results](WP_C2_RESULTS.md) and [numeric receipt](cross_architecture_dev_receipt.json). Keep the author draft and frozen primary study unchanged.

On previously exposed dev30, complete Vintern outputs with literal agreement still admitted four wrong captures across three IDs. Ordinary same-role PP-OCRv6 agreement left zero, with a loss of seven correct admissions. The combined gate retained 13/42 captures. On pilot20 it retained 8/28 with zero observed errors. No measured residual reaches the five-ID screen. The coverage cost and infeasible budgets rule out treating the zero count as a general safety or dominance result.

Vintern lacks native confidence and remains diagnostic. The requested-role projection was selected after exposure. Eight pilot20 IDs overlap adapter training. Keep panels separate and exclude this diagnostic from confirmatory inference. No evidence here establishes independent threshold-transfer replication, method novelty, deployment value or external validity. G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain in force.

## Provenance and replay

Run at the research root in the existing Python 3.11.4 environment with authorized private development caches. No fresh inference or acquisition is part of these commands.

```powershell
.\.venv\Scripts\python.exe -B -m unittest -v research.evidence_contract.g13.extension.cross_architecture.test_replay
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.extension.cross_architecture.preflight
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.extension.cross_architecture.replay --check
```

Seven synthetic tests passed. The replay without `--check` creates a missing receipt exclusively. A second replay verified identical bytes, SHA-256 `59935a0d14961647ca072afaf6f97999ab6c0af88cb8b150b5708b6175f488a0`. The receipt contains numeric leaves only. No row-level evidence is released.

- [Preflight](preflight.py) checks ancestry and source compatibility with `4cbb7bcba29f59f080d165fe9f32f4d19e45343d`, the seven-type contract and WP-C.1 at `d1e03f7c4c555f0e2835c7e81ecbf4d4c1e205e8`. Both [manifest pins](../../qualification.py), four archived [OCR checkpoint chains](../../eac_mt_method_aggregate.json), and ordered joins for all 100 unique image hashes across all three readers passed. Each physical ID has one scan and one photo. Panels are disjoint.
- PP-OCRv6 model and dictionary configuration hashes, Vintern base asset receipt and revision, adapter weights and configuration, reader locks, prompt, protocol, generation cap and archived timings matched. The historical Vintern run lock has an empty model hash map. Adapter identity is checked against the separate model receipt. The archive has no prior Vintern raw-output chain. The two Vintern chains in preflight were first computed at WP-C.2 intake and protect subsequent replays. Historical consistency is supported by the run locks and exact reproduction of the entire published Vintern JSON object (Git blob `21882eec52c1d545701d40f9a93b71a3612074a8`). Earlier byte-level identity of each generated response cannot be independently certified.
- [Replay](replay.py) hashes the manifests and skips reference sections before decoding metadata. It materializes all six gate flags for both panels from predictions, quality and tokens before calling `records`, `dev_refs` or `judge` for scoring. Only historical B0 is reported outside the fixed scope. The original qualification comparison is replayed last. Gate decisions are never changed based on outcomes.
- [Tests](test_replay.py) cover reference isolation and ordering, role swaps, missing outputs, exact literals and leading zeros, date normalization, quality rejection, workload bounds and distinct physical-ID counting.
