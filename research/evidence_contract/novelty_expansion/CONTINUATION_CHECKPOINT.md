# Continuation & Reproducibility Checkpoint

**Timestamp:** 2026-12-16 (UTC+7)  
**Branch:** `research/novelty-expansion`  
**Mission Status:** **`ACCEPTED — MINIMUM TARGET`** (`8.20 / 10` conservative panel consensus; `7.86 / 10` strict solo floor; Gates A–I satisfied; 15/15 deliverables completed; 0 unresolved critical/major reviewer objections).

---

## 1. Exact Frozen Artifact Fingerprints

| Artifact | Path | SHA-256 |
|---|---|---|
| Core Library | `research/evidence_contract/novelty_expansion/codh_core.py` | Verified via `10/10` unit tests (`test_codh_core.py`) |
| Final 3-Suite Aggregate | `research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json` | `4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a` |
| Revised EASE 2027 Manuscript | `research/evidence_contract/paper/g14_novelty_20261215/main.tex` | `0a972ea87f85c67adf29a3054f23cc63ecc3b0e2fbc6003bf4b04b3e4d092e70` |
| BibTeX Bibliography (50/52 items) | `research/evidence_contract/paper/g14_novelty_20261215/references.bib` | `00eb8f4d680c8afda2197de81ac4fe46d55ca46fb5ab13210ab8e7f521557109` |
| Compiled 9-Page ACM PDF (local) | `research/evidence_contract/local/paper_builds/g14_novelty_20261215/main.pdf` | `8df7b3b078482f3b0e2d2d154a912be90f22518fb8d8315b06bc646100200fe9` |
| Frozen G13 Baseline Aggregate | `research/evidence_contract/g13/confirmatory_aggregate.json` | Unchanged (`49/49` unit tests PASS) |

---

## 2. Exact Reproducibility Commands

Run from `d:\laptrinhcuatao\Ekyc\versions\research-document-recovery`:

```powershell
# 1. Verify all unit tests (10 novelty_expansion + 49 frozen G13 = 59 tests)
.\.venv\Scripts\python.exe -B -m unittest research/evidence_contract/novelty_expansion/test_codh_core.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s research/evidence_contract/g13 -p "test_*.py" -v

# 2. Re-run aggregate statistical analysis from local cached OCR predictions (deterministic seed=20261215)
.\.venv\Scripts\python.exe research/evidence_contract/novelty_expansion/analyze_confirmatory.py

# 3. Recompile 9-page ACM EASE 2027 PDF via local Tectonic 0.17.0
.\research\evidence_contract\local\tools\tectonic_0_17_0\tectonic.exe -X compile `
  research/evidence_contract/paper/g14_novelty_20261215/main.tex `
  --outdir research/evidence_contract/local/paper_builds/g14_novelty_20261215 --keep-logs
```

*Privacy & Licensing Boundary:* Raw identity-document images (`MIDV-2020`, `MIDV-500/2019`), per-field inference caches under `research/evidence_contract/local/novelty_expansion/`, compiled PDFs under `research/evidence_contract/local/paper_builds/`, and untouched `research/evidence_contract/oracle_reliability/production_trust.json` remain strictly local and excluded from Git commits.

---

## 3. Authorized Future Path Toward `8.5–9.0+` Novelty (Optional Post-Mission Extension)

All non-leaking experimental paths on the authorized local datasets (`MIDV-500/2019` and `MIDV-2020`) and installed deterministic OCR engines (`PP-OCRv4/v5/v6`, `EasyOCR`, `Tesseract`) are **exhausted**. Pushing past `8.5+` or Reviewer A's solo `8.0` distinction floor in future work requires external authorized assets:
1. Evaluating `NA-CODH`, `J-CODH`, and the Capability-Drop Circuit-Breaker on **generative VLM document extractors** (e.g., Qwen2.5-VL / Pixtral / commercial black-box APIs where native token confidences are unexposed or severely miscalibrated, breaking `native_conf`'s `30/30` CB parity).
2. Evaluating on a **fourth, non-MIDV real-world identity corpus** with runtime text detectors under mobile video degradation (eliminating the `M519` GT-quadrilateral and 43%-clip-reuse constraints).
3. Expanding full-text inspection in `VERIFIED_PRIOR_ART_REGISTER.csv` for the top 20 arXiv preprints and completing anonymized artifact packaging prior to EASE 2027 submission (subject to owner authorization).
