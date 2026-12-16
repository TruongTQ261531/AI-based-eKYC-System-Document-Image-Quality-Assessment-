---
trigger: always_on
description: Hard scientific, anti-mocking, protocol-freeze, license-hygiene, and continuous execution invariants for BASS-Cert V2 (EASE 2027).
---

# BASS-Cert V2 Scientific & Execution Invariants

1. **Preserve Prior Evidence**: Never modify locked prior artifacts (`research/evidence_contract/`, G05.6, G06, G09, G10, G13, SE.04–SE.10, `novelty_expansion/` commit `8e492aa`, or `main`). Isolate all V2 work under `research/bass_cert_v2/`.
2. **Zero Fabrication & Zero Holdout Tuning**: Never fabricate metrics, never treat pseudo-labels/confidence/checksums as independent ground truth, never tune algorithms on confirmation holdout, and never edit thresholds after Stage C atomic freeze (`protocol/freeze_manifest.json`).
3. **Strict Separation of Ranking & Certification**: Keep `SD-VGS` antisymmetric and zero-target-leakage. Do NOT claim plain stratified CS (DISCERN Sec 5.4) or field-level CRC/LTT (Gurram 2026) as novel contributions.
4. **License & Split Hygiene**: Enforce 0% overlap on `doc_id`, `clip_id`, `template_id`, and `vendor_id`. Never redistribute FUNSD, XFUND, MIDV raw images, or unverified datasets (SROIE, WildReceipt, MC-OCR, BID) in public artifacts. Use PaddleOCR-VL (Apache-2.0), not Qwen2.5-VL-3B (Qwen Research License), as the Apache-2.0 VLM baseline.
5. **Continuous Checkpointed Execution**: Update `research/bass_cert_v2/STATE_SUMMARY.md` (<200 lines) after each milestone. Never declare `ACCEPTED` without `verify_acceptance_gates_v2.py --mode full --strict` passing 100%.
