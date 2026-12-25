# Scientific Novelty & Generalization Scorecard — BASS-Cert V2

> **Integrity Mandate:** Weights and rubric scales are fixed by the Master Research Mission protocol and have NOT been modified. Scores are grounded in independent simulated adversarial reviews (Rounds 1–3) and are **never inflated** to clear the `8.0 / 10` mission threshold.

---

## 1. Fixed 6-Dimension Scientific Novelty Scorecard

| Dimension | Fixed Weight | Round 1 (Pre-Rem) | Round 2 (R2-ABC) | Round 3 (Verified) | Post-Hotfix Estimate | Evidence & Remaining Cap |
|---|---:|---:|---:|---:|---:|---|
| Algorithmic & Methodological Originality | 25% | 5.2 | 6.5 | **7.2** | **7.2** | Two-factor `F-SD-VGS` + signed dual `S` + `C3` and Document-Clustered zero-IPW `CP-AVU` with exact doc-level $\hat{\eta}_{\text{GT}}^{\text{doc}}$; capped by heuristic asymmetric $R$ (`Old-SH FPR` 24–94%) and WSR/DISCERN/GateAudit/Gurram lineages. |
| Research Gap Originality & Significance | 15% | 6.4 | 7.6 | **8.3** | **8.3** | Real eKYC CI/CD Double-Error Dominance (`70.6%–75.4%`), `(0,0)` waste (`31.4%–46.9%`), IPW inflation, and document clustering (`deff=1.40–2.01`). |
| Distinction from Closest Prior Art | 20% | 4.8 | 7.2 | **8.0** | **8.0** | 41 live-verified citations (`41/41` cited, incl. Nov–Dec 2026 arXiv); honest `MODERATE` `DISCERN` Sec. 5.4 & `GateAudit` positioning; linear `RiskBlend` & 1-engine `Aux-OCR` proxies transparently scoped. |
| Original Scientific Insights | 15% | 7.2 | 7.8 | **7.7** | **7.7** | Double-Error Dominance Regime Law, ratio-inversion forensics, precision-vs-antisymmetry tradeoff, `(0,0)` break-even threshold, `MIDV-2020 code='AZE'` semantic-shift counterexample, $N\ge 116$ Mode B floor; elementary bounding proofs. |
| Empirical Evidence & Methodological Rigor | 15% | 5.8 | 6.3 | **6.9** | **7.6** | Atomic SHA-256 freeze, 0% 3-way leakage, Holm-8 doc-clustered bootstrap, `0/560` non-vacuous unsafe-$H_0$, 100% exogenous `MIDV-2020` validation (`N_phys=180` primary), `38/38` V2 tests, `0` P0s post-hotfix. |
| Coherent System-Level Contribution | 10% | 6.5 | 6.4 | **7.6** | **7.6** | End-to-end eKYC qualification pipeline with fail-closed guard & 1-command replay; capped by loose Core 1/Core 2 coupling, CPU `C3` `4.11×` marginal cost, offline-only VLM (`6.36–8.17 s`), and underpowered Mode B/DriftGuard. |
| **Weighted Overall Novelty** | **100%** | **5.82 / 10** | **6.96 / 10** | **7.60 / 10** | **~7.70 / 10** | **Below mandatory `8.0 / 10` mission target** due to intrinsic scientific & resource boundaries (not mechanical flaws). |

---

## 2. Ten-Criterion Generalization Scorecard (Strict Zero-Shot 5-Axis Evaluation)

| # | Generalization Criterion | Round 3 Verified (/10) | Grounded Empirical Evidence & Cap |
|---|---|---:|---|
| 1 | Unseen eKYC Templates (Stage-D 24 templates) | **8.4** | `StdAP 0.623–0.815`, `AUROC 0.860–0.958`, `p_H8<=0.045` vs `ECDF-Only` on 3/4; sparse T2/T2b regs (`10/7`). |
| 2 | Unseen Countries (`MIDV-2020`, Core 1 + Exogenous Core 2) | **7.5** | Strong T1/T1b/T4 Core 1 + 100% exogenous Core 2 (`0/1,080` unseen date defects; `+7.9%–20.2%` on 3/5 at $N_{\text{phys}}=180$); Core-1 T2 losses, `code='AZE'` `28.0%` shift, `-40.9%/-58.5%` Core-2 losses. |
| 3 | Cross-Domain Transfer (`CORD-v2` Receipts, `FUNSD` Forms) | **6.0** | Wins on CORD T1/T1b/T4/INT8 & FUNSD T2 (ns); significant losses on CORD T2 (`p=0.022/0.028`) & FUNSD T4; `0.0%` unadapted Core-2 savings (`+0.0%` regret). |
| 4 | Non-Latin Scripts (`XFUND-ZH` + Multilingual Breadth) | **5.8** | Strong CJK win on `XFUND-ZH T1` (`0.671 vs 0.236`, `p=0.0020`, `429` CJK fields), but single script (`n_reg=14`), loses `XFUND-ZH T3`, and `380` Cyrillic/Greek `MIDV-2020` crops excluded. |
| 5 | Upgrade Transition Classes (`T1`–`T4` incl. VLM & Quant) | **6.3** | 21 real transitions across 10 models (`T1`–`T4`), but bimodal: `6/11` valid GPU/VLM losses (`7/12` incl. 0-reg T3) and **`0/2` T3 VLM wins** (`PaddleOCR-VL 0.9B`); `TrOCR-INT8` `max_new_tokens=20` confound (`n_docs=8`). |
| 6 | Field Structure Slices (`checksum`, `structured`, `free_text`) | **7.8** | Contract-free `free_text` wins across all 4 Stage-D pairs (`0.576–0.794`), `XFUND-ZH T1`, and `CORD T1`; fixed CORD monetary taxonomy (`0` `checksum_invariant`). |
| 7 | Physical Degradations & $h_{\text{char}}$ Failure Envelope | **7.6** | Smooth degradation from Clean (`0.735`) to Distorted (`0.496`, still `+0.209` vs `WordTS`) and `<18 px` (`AUROC 0.730`). |
| 8 | Strict Zero-Shot Parameter Portability (0 target tuning) | **8.3** | Stage-C frozen `F-SD-VGS` params transfer strictly zero-shot across 17 transitions; Core-2 validators require domain engineering + Dev audit. |
| 9 | Core-2 Safety & Cross-Schema Certification Generalization | **7.2** | `0/560` non-vacuous unsafe-$H_0$ False-SAFE and `+0.0%` regret on unadapted foreign schemas; constrained by $N_{\text{phys}}=180$ $\hat{\eta}=0.0203$ floor, `+38%–245%` doc-horizon cost, and `code='AZE'` shift. |
| 10 | Compute/Hardware Pareto & Auxiliary Rigor Generalization | **5.9** | GPU STR probing (`9.5–44.7 ms`) CI-practical; CPU `C3` `4.11×` marginal Aux cost (`313.8 ms`), VLM offline-only (`6.36–8.17 s`), Mode B `0%` `Cal->Conf` cov, DriftGuard `3.0%` shift power at `N_ref=100`. |
| **Unweighted Mean (10 Criteria)** | — | **7.08 / 10** | **Below `8.0 / 10` generalization target** due to real Regime-II, VLM, single-script, and schema-engineering boundaries. |

---

## 3. Distinct Four-Label Summary (Per Campaign Transparency Rule)

1. **Pre-Remediation Conservative Baseline (Round 1):** Novelty **`5.82 / 10`**, Generalization **`6.00 / 10`**
2. **Post-Remediation Verified Independent Adversarial Score (Round 3):** Novelty **`7.60 / 10`**, Generalization **`7.08 / 10`**
3. **Post-Hotfix Conservative Estimate (0 P0s Verified):** Novelty **`~7.70 / 10`**, Generalization **`7.08 / 10`**
4. **Master Mission Status (§16):** **`INCOMPLETE — CONTINUATION REQUIRED`** *(EASE 2027 Track Readiness: **Weak Accept**, cleanly compiled & reproducible; conservative novelty/generalization honestly capped `< 8.0` by verified intrinsic scientific/resource boundaries).*
