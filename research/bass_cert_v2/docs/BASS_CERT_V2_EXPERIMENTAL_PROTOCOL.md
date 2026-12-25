# BASS-Cert V2 Experimental Protocol (4-Stage Anti-P-Hacking Firewall)

## 1. Stage A — Core Feasibility Pilot (Dev Split Only)
- **Scope:** Clean template-disjoint eKYC Dev split (`16` MIDV-500/2019 templates; `0%` overlap with Calibration `10` templates and Confirmation Holdout `24` templates on `doc_id`, `clip_id`, `template_id`, `vendor_id`), spanning all 3 Axis-5 field structure slices (`checksum_invariant`, `structured_no_checksum`, `free_text`).
- **Measured Quantities:** Exact $N_{\text{fields,dis}}$, $N_{\text{docs,dis}}$, $N_{\text{reg}}$, natural Type-1/Type-2 & Old-SH/New-SH rates (defined independently via GT + softmax confidence per Hu et al., TOSEM 2025), audited Dev $\eta_{\text{GT}}$, optical separation curve vs $h_{\text{char}}$, empirical `ICC`/`deff`, document-clustered bootstrap SD, updated power analysis, and wall-clock ms/crop.

## 2. Stage B — Exploratory Scientific Optimization (Dev Split Only)
- All algorithmic tuning (band perturbation grid calibration relative to $h_{\text{char}}$, $\eta$ smoothing, `SD-VGS-Ratio` vs `SD-VGS-LogZ` vs `C3 Adaptive Multi-Fidelity`, `ABSTAIN` thresholds $(\tau_{\text{abs}}, h_{\min})$, `CP-AVU` Tier-0/Tier-1 split, and MPIES calibration) occurs **strictly on Dev Split**.
- Every trial (including negative results) is appended to `receipts/experiment_ledger.jsonl` with unique `experiment_id`, `hypothesis_id`, and `config_id`, labeled `EXPLORATORY_DEV`.

## 3. Stage C — Atomic Protocol Freeze (`protocol/freeze_manifest.json`)
- Before touching Confirmation Holdout: atomically seal `protocol/frozen_config.json`, `manifests/splits.json`, `raw/ground_truth.jsonl`, checkpoint SHA-256 digests, hypotheses `H1`–`H4`, MPIES thresholds, and `alpha`/`delta` into `protocol/freeze_manifest.json`.
- Post-freeze lock activates automatically in `scripts/guard_pre_tool_v2.py`, and Confirmation Holdout files are marked read-only. Any pre-confirmation change requires a versioned amendment (`v2.1`), never silent overwrite.

## 4. Stage D — One-Shot Confirmatory Evaluation & Three Fair Baseline Groups
Executed **exactly ONCE** on the frozen Confirmation Holdout (no post-hoc tuning; negative results preserved verbatim):
1. **Ranking Baselines (11 comparators, identical splits/GT/caches):** `Random`, `Raw Conf Diff`, `MaxP`, `DeepGini` (Feng 2020), `Token Entropy`, `Word-Level T-Scaling` (Slossberg 2022, Dev-fitted), `Naive Perturbation / J-CODH`, `ECDF-Only Perturbation` (Dev-fitted), `V1 Asymmetric S_BP`, `RiskBlend-Adapted Proxy` (Srinivasan 2026, explicitly tagged `SUPERVISED_DEV_LABELED`), and `Auxiliary-OCR Disagreement Proxy` (LOCUS/DocOCR-Eval-inspired).
2. **Certification Baselines (Exact Same Estimand $\epsilon_{\text{glob}} = \sum p_k w_k \epsilon_k$):** `Uniform`, `Global-Weighted DISCERN`, **`Stratified DISCERN (Sec. 5.4)`** (primary competitor), `Stratified DISCERN + IPW Routing`, and Mode B `Field-IID LTT` vs `ltt.neff` vs `Document-Level Exact PAC` (Gurram 2026).
3. **Iso-Compute & 5-Level Factorial Probing Ablation (Same GPU/CPU, warm-up + `torch.cuda.synchronize()`):** (A) Sequential Bisection + Exact Match, (B) Sequential Grid + Exact Match, (C) Sequential Grid + NED, (D) Batched Grid + NED, (E) Batched Grid + NED + C3 Adaptive Early-Exit, plus 3-OCR Ensemble and `PaddleOCR-VL 0.9B` (Apache-2.0) on raw latency logs.
