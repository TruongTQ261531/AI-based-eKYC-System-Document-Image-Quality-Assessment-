# Current Research Baseline (WS-0 Reconstructed Repository State)

**Audit Timestamp (UTC+7):** `2026-12-16`  
**Verified Git Branch:** `research/novelty-expansion` (actual ref `research/novelty-expansion`, NOT `research-novelty-expansion`)  
**Verified Base Commit HEAD:** `8e492aa5a3f2a6f7b652eea1b86e73db5fa9c27f` (2,725 git-tracked files; untouched local working-tree file `research/evidence_contract/oracle_reliability/production_trust.json` preserved read-only and unstaged)  
**Isolation Guarantee:** All prior locked artifacts (`research/evidence_contract/`, G05.6, G06, G09, G10, G13, SE.03–SE.10, `novelty_expansion/` commit `8e492aa`, `main`, `.github/workflows/g06-public-replay.yml`) are preserved **100% READ-ONLY**. All BASS-Cert V2 work is strictly isolated under `research/bass_cert_v2/` (plus V2 scripts/tests/CI).

---

## 1. Reconstructed Prior Evidence Graph (Layer 0 — Read-Only)

| Stage / Milestone | Verified Repo Location | Locked Scientific Conclusion & Scope | Preservation Status |
|---|---|---|---|
| **Core Framing & RQ1–RQ3** | `research/evidence_contract/RESEARCH_QUESTIONS.md`, `METHOD_SPEC.md`, `CONTRACT_SPEC.md` | Versioned eKYC document extraction pipeline (`geometry -> reader -> parser/normalizer -> structured fields`); strict separation of test preconditions, verdicts, and independent truth (`Z`). | **PRESERVED READ-ONLY** |
| **G05.6 / G06 / G09 / G10** | `research/evidence_contract/paper/g05_6_20261203/`, `.github/workflows/g06-public-replay.yml`, `replication/g09_20261129/`, `paper/g10_final_20261205/`, `paper/EASE_2027_FINAL_PEER_REVIEW_20261205.md` | P5B synthetic cohort calibration (`23` feasible scenarios -> `INFEASIBLE` under strict joint gate), `37`-case historical compatibility audit (`0/37` structurally compatible), G06 public CPU replay CI, G09 internal replication candidate (`62` payloads, `RELEASE_PENDING`). Simulated EASE review scored `Weak Reject` (`Novelty 2/5`, `Significance 2/5`). | **PRESERVED READ-ONLY** |
| **G13 Confirmatory (`MIDV-2020`)** | `research/evidence_contract/g13/`, `paper/g13_20261214/` (`49/49` unit tests PASS) | `360` physical IDs / `720` paired captures / `1,944` fields (`PP-OCRv4 -> PP-OCRv5` swap): `1,517 -> 1,582` correct (`+4.17 pp` [2.89–5.45]), `13` regressions (`6` hidden wrong-ID regressions passing combined quality/schema gate). | **PRESERVED READ-ONLY** |
| **SE.03 – SE.10 Audits** | `research/evidence_contract/g13/extension/se_testing/` | `SE.03/04`: threshold requalification & naive union filters lack algorithmic novelty vs RiskBlend. `SE.05/08-R`: exact `720`-capture replay confirms `30 -> 16 -> 1` marginal errors and `6` hidden wrong-ID regressions across `4` IDs. `SE.09/09.1`: `HOLD_PREFLIGHT_ONLY` (EasyOCR Latin weights absent; Latvia ceiling `2/36`). `SE.10`: forensic dissection of all `6` hidden + `1` marginal wrong-ID events (`3` digit changes, `1` alnum change, `2` case-only; `12/12` tests PASS). | **PRESERVED READ-ONLY** |
| **G14 Novelty Expansion (`NA-CODH`/`J-CODH`/`Guarded UAHA`)** | `research/evidence_contract/novelty_expansion/`, `paper/g14_novelty_20261215/` (commit `8e492aa`, `10/10` unit tests PASS) | `3,144` held-out ID fields + `720` captures across `M519-TEST`, `M20-CONF`, `M519-PROSP` × `5` OCR engines (`PP-OCRv4/v5/v6`, `EasyOCR`, `Tesseract v5.5`). Demonstrated constant-canvas fixed-point collapse (`NA-CODH`), 3-way disagreement triage (`J-CODH = H_old*(1-H_new)`), Guarded UAHA (`0.00%` violation), and Two-Regime Boundary Law (`75%–96%` non-optical errors on clean M20). Conservative novelty **`8.20/10`** (solo floor `7.86/10`, `ACCEPTED — MINIMUM TARGET`); explicitly identified VLM/non-MIDV/asymmetry ceiling as remaining barrier to `8.5–9.0+`. | **PRESERVED READ-ONLY** (direct empirical comparator for V2!) |
| **Licensing & Governance** | `research/evidence_contract/MIDV2020_LICENSE_AUDIT_VI.md`, `AGENTS.md` | `MIDV-2020` verified under `CC BY-SA 2.5 Generic` (no raw image redistribution in public artifacts); `MIDV-500/2019` under `CC-BY`/public domain; raw human forms and private analyst joins excluded from Git. | **PRESERVED READ-ONLY** |

---

## 2. Why BASS-Cert V2 Is Scientifically Necessary Beyond G14 (`8.20 -> 8.5–9.0+`)

G14 (`NA-CODH`/`J-CODH`, `8.20/10`) established optical perturbation probing on `MIDV-500/2019/2020`, but leaves **four structural scientific ceilings** that BASS-Cert V2 directly resolves:
1. **Asymmetry & New-Model Stable Hallucinations (`P0.1`):** `J-CODH = H_old * (1 - H_new)` is strictly asymmetric and penalizes only `g`'s instability—missing **new-model stable hallucinations** (`H_new ≈ 1` across all degradations, critical in CTC $\to$ Transformer/VLM upgrades!) and lacks a formal black-box non-identifiability theorem + 3-way `ABSTAIN`.
2. **Anytime-Valid Statistical Certification vs DISCERN Sec. 5.4 (`P0.2`):** G14 had no anytime-valid sequential upgrade certificate exploiting deterministic field contracts $V_{\text{nec}}$. BASS-Cert V2 introduces **`CP-AVU`** (Contract-Tightened Tier-0 + zero-label `(0,0)` pruning without IPW $2/\pi_{\min}$ inflation + half-range conditional bounds under the **exact same estimand** as Stratified DISCERN).
3. **Multi-Domain, Non-Latin & 4-Class Transition Generalization:** G14 tested only identity documents (`MIDV-500/2019/2020`) and 3 deterministic OCR families (`PP-OCR`, `EasyOCR`, `Tesseract`). BASS-Cert V2 expands across **5 orthogonal axes**: `MIDV-500/2019/2020` (eKYC primary) + `CORD-v2` (CC-BY-4.0 receipts) + `FUNSD`/`XFUND` (forms + non-Latin ZH/JA) + `T1`–`T4` transitions (`PP-OCRv4/v5/v6`, `CRNN -> PARSeq`, `PARSeq -> PARSeq-tiny`, `PP-OCRv5 -> TrOCR-base-printed`, `PP-OCRv5 -> PaddleOCR-VL 0.9B` Apache-2.0) + explicit free-text vs structured vs checksum slices.
4. **Independent Evidence Verification (`P0.3` / `G-O1`):** Recomputes AP, Delta-AP, leakage, and provenance directly from raw JSONL tied to atomic `protocol/freeze_manifest.json` (25/25 adversarial tests PASS).

---

## 3. Verified Local Hardware, Runtime & Campaign Tier Selection (WS-0 Measured)

| Resource | Measured Value (2026-12-16) | Implication for Campaign Tier |
|---|---|---|
| **GPU** | **NVIDIA GeForce RTX 3050 Laptop GPU — 6,144 MiB VRAM (`~4,714–4,894 MiB free`), Driver 591.66, CUDA 13.1** | Sufficient for FP16/BF16 GPU inference of `PARSeq`, `PARSeq-tiny`, `CRNN`, `TrOCR-base-printed` (~1.5 GB VRAM), and `PaddleOCR-VL 0.9B` (~2.0 GB VRAM)! |
| **CPU & RAM** | AMD Ryzen 5 7235HS (4C / 8T), 15.69 GB RAM | Fast ONNX/CPU execution for `PP-OCRv4/v5/v6`, `Tesseract v5.5`, `EasyOCR`, and clustered bootstrap (`B=2000`). |
| **Storage** | `D:` 21.59 GB free; `C:` 151.76 GB free | Keep HuggingFace/Pip caches and isolated CUDA venv on `$BASS_CERT_CACHE_DIR\` so `D:` retains >15 GB free! |
| **Network (HTTPS)** | `pypi.org` (200), `huggingface.co` (200), `arxiv.org` (200), `CORD-v2` (200, CC-BY-4.0), `FUNSD` (200), `XFUND` GitHub (200), `PARSeq` GitHub (200, Apache-2.0), `TrOCR-base-printed` (200), `PaddleOCR-VL` (200, Apache-2.0) | Full authorized access to clean-license open datasets and checkpoints; zero paid APIs needed. |
| **Local On-Disk Datasets** | `MIDV-500` (2,500 frames / 50 templates), `MIDV-2019` (1,000 hard frames / 50 templates; 38,220 total annotated fields including free-text + dates + IDs + MRZ), `MIDV-2020` (720 paired captures / 360 physical IDs across 10 types) | Immediate zero-download execution of WS-1 Stage A Pilot on clean template-disjoint eKYC Dev split! |
| **Antigravity Surface** | Running in IDE/Agent runtime (`agy` CLI not on `PATH`; `python3` is Windows Store stub, `python` is Python 3.11.4). `.agents/hooks.json` configured with `python ../scripts/...` and verified via dry-run; CI workflow `.github/workflows/bass-cert-v2-verify.yml` provides independent trust boundary. | Documented transparently per §15.1 & §14.1. |

**Selected Campaign Tier:** **`PRIMARY HIGH-NOVELTY CAMPAIGN`** (targeting Novelty **8.5–9.0/10** and Generalization **≥ 8.0/10** across all 5 axes, with **C3 Budget-Adaptive Multi-Fidelity Probing** included in Stage B/D Factorial Ablation; fallback to *Minimum Defensible* only if `PaddleOCR-VL 0.9B` hits an unresolvable VRAM/runtime blocker on RTX 3050 6GB).

**Current V2 Proven Novelty Score:** **`0/10` (UNESTABLISHED — Preflight Only; G14 baseline remains `8.20/10` separately in Layer 0).** V2 novelty and generalization will ONLY be scored at WS-6 after real Confirmation Holdout evidence passes `verify_acceptance_gates_v2.py --mode full --strict`.
