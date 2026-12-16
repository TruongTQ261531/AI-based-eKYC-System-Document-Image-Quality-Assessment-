# Statistical Validation & Document-Clustered Power Plan (BASS-Cert V2)

## 1. Primary Unit of Analysis & Clustering Discipline
- **Primary Analysis Unit:** Unique `doc_id` / `clip_id` (NEVER individual field crops, same-clip frames, or repeated perturbations of one crop).
- **Confidence Intervals & Hypothesis Tests:** Document-Clustered Paired Bootstrap ($B \ge 2000$, fixed seed `20261216`) resampling documents with replacement synchronously across compared methods.
- **Multiple Testing Control:** Holm-Bonferroni step-down adjustment across the pre-registered primary hypothesis family in `protocol/freeze_manifest.json`. Every reported $p_{\text{Holm}}$ and 95% CI matches the exact PASS/FAIL endpoint (`Prevalence-Standardized AP` at $\pi_{\text{ref}}=0.20$ and `AUROC`).

## 2. Prevalence-Invariant & Cost-Aware Metrics
- Replaces raw $PR\text{-}AUC_{\text{OOD}}/PR\text{-}AUC_{\text{ID}}$ (distorted by prevalence shifts, P1.4) with:
  - **Prevalence-Standardized AP ($\pi_{\text{ref}} = 0.20$)** (`prevalence_standardized_ap`),
  - **Exact tie-aware AUROC** (`auroc_exact`),
  - **Recall@20% / Precision@15% / Cost-Aware APFDc** (weighting critical ID fields $4\times$ auxiliary free-text),
  - **Old-SH FPR@20% & New-SH Recall@20%**,
  - **Worst-Group Floor**, **Transfer Gap (with 95% CI)**, and **Same-Estimand Label-Reduction Factor**.

## 3. Document-Clustered Power & MPIES Calibration Rule
- Required disagreeing documents for 80% power under Holm-$m$ correction:
  $$N_{\text{docs,dis}} \ge \left\lceil \left(\frac{(z_{1-\alpha/(2m)} + z_{0.80})\cdot \hat{\sigma}_{\text{doc}}}{\text{MPIES}}\right)^2 \right\rceil.$$
- Empirical $\hat{\sigma}_{\text{doc}}$ and $\mathrm{deff} = 1 + (\bar{m}-1)\cdot\mathrm{ICC}$ are measured in Stage A Pilot on Dev BEFORE locking MPIES thresholds in Stage C `protocol/freeze_manifest.json`. Underpowered corpora are strictly labeled *supplemental diagnostic*, never primary confirmation.
