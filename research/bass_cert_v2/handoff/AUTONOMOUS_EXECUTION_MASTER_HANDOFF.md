# Autonomous Execution Master Handoff — BASS-Cert V2

- **Branch:** `research/novelty-expansion` (repo `versions/research-document-recovery`)
- **Layer-0 Isolation:** 100% preserved (`research/evidence_contract/`, `.github/workflows/g06-public-replay.yml`, `main`, and `research/evidence_contract/oracle_reliability/production_trust.json` left completely untouched).
- **Mission Status (§16):** **`INCOMPLETE — CONTINUATION REQUIRED`** (Conservative Novelty: **`7.60 / 10`** verified Round-3 / **`~7.70 / 10`** post-hotfix; Generalization: **`7.08 / 10`**; **0 active P0 defects**; EASE 2027 submission status: **Weak Accept ready**).

---

## 1. One-Command Reproducibility & Verification Suite

Run from `d:\laptrinhcuatao\Ekyc\versions\research-document-recovery`:

```powershell
# 1. Sealed Stage-C/Stage-D independent verifier (strict mode + 25 adversarial + 8 math tests)
python scripts/verify_acceptance_gates_v2.py --mode full --strict --run-pytest

# 2. Companion extended hygiene, 3-way leakage, splits_sha256, non-NaN JSON, ledger & anonymity audit
python scripts/verify_extended_audit_v2.py

# 3. Deterministic 1-command replay of ALL finalized manuscript tables (Tables 1, 2A, 2B, 3, Sec. 5.4)
python research/bass_cert_v2/experiments/replay_all_tables.py

# 4. Complete V2 + frozen Layer-0 pytest suite (38 V2 + 110 Layer-0 = 148 tests)
pytest -q
```

To compile the anonymized EASE 2027 PDF locally via Tectonic 0.17.0:

```powershell
$env:TECTONIC_CACHE_DIR = "research\evidence_contract\local\tools\tectonic_cache"
research\evidence_contract\local\tools\tectonic_0_17_0\tectonic.exe -X compile research\bass_cert_v2\paper\main.tex --outdir research\bass_cert_v2\local\paper_build --keep-intermediates --keep-logs
```

---

## 2. Key Verified Deliverables Index

| Artifact | Purpose |
|---|---|
| `research/bass_cert_v2/paper/main.tex` | Finalized anonymized EASE 2027 ACM `sigconf` manuscript (`<= 10` main + `<= 2` refs) |
| `research/bass_cert_v2/paper/references.bib` | 41 live-verified BibTeX references (`41/41` cited, 0 placeholders) |
| `research/bass_cert_v2/paper/ACM_SIGSOFT_CHECKLIST.md` | ACM SIGSOFT Empirical Standards & May 2026 GenAI compliance checklist |
| `research/bass_cert_v2/paper/CLAIM_TO_EVIDENCE_MATRIX.csv` | 18-claim 1-to-1 manuscript-to-artifact traceability matrix (exact JSON keys) |
| `research/bass_cert_v2/docs/ADVERSARIAL_SCIENTIFIC_REVIEW.md` | Rounds 1–3 independent simulated adversarial review archive & full closure log |
| `research/bass_cert_v2/docs/NOVELTY_GENERALIZATION_SCORECARD.md` | Uninflated 6-dim Novelty & 10-criterion Generalization scorecard |
| `research/bass_cert_v2/docs/FINAL_SCIENTIFIC_DESIGN_DECISION.md` | Final design lock, regime laws, and 3-step continuation roadmap to `8.5+` |
| `research/bass_cert_v2/protocol/acceptance_gates_v2.json` | Honest gate-by-gate verification status (`G-A1`..`G-O1`) |
| `research/bass_cert_v2/results/confirmation_full_report.json` | Locked one-shot Stage-D Confirmation results (24 unseen templates, 2,370 fields) |
| `research/bass_cert_v2/results/ws5_generalization_5axis_summary.json` | WS-5 GPU/VLM 5-axis strict zero-shot transfer results (12 transitions) |
| `research/bass_cert_v2/results/ws5_nonlatin_and_midv2020_cpu_summary.json` | WS-5 non-Latin Chinese (`XFUND-ZH`) + `MIDV-2020`/`CORD-v2` CPU results (5 transitions) |
| `research/bass_cert_v2/results/ws6_remediation_audit_summary.json` | All WS-6 + Iter-3 audits (Holm-8, doc-level $\hat{\eta}_{\text{GT}}^{\text{doc}}$, exogenous `MIDV-2020`, `0/560` unsafe $H_0$, CPU latency, fixed-grid Mode B, dual-channel `DriftGuard`, Audit 5 regime diagnosis) |

---

## 3. First Executable Actions for Future Continuation (Targeting `>= 8.5 / 10`)
1. Implement **Hybrid `CP-AVU` + Online Hypergeometric Spot-Checks** inside `core/cp_avu.py` (sampling pruned $(0,0)$ cells at rate $q_{\text{spot}}\in[0.05,0.10]$) and verify distribution-free Type-I error protection on the `MIDV-2020 code='AZE'` schema-shift stream without assuming Dev-to-Target exchangeability.
2. Add **Cyrillic & Greek OCR recognizers** (`EasyOCR`/`PP-OCR` Cyrillic/Greek models) to evaluate the 380 currently excluded `MIDV-2020` Cyrillic/Greek crops, plus an **Arabic/Devanagari** corpus, lifting non-Latin generalization beyond single-script Chinese.
3. On a `>= 16 GB` VRAM GPU, implement **Context-Perturbation Probing** for `T3` generative VLMs (e.g., padding/neighbor-crop distraction perturbations targeting contextual over-generation) across `>= 2` open-weight VLMs, and re-run `TrOCR-INT8` with matched `max_new_tokens=32` on `>= 50` documents.
