# Scientific Novelty Assessment Scorecard (Fixed Section 10 Rubric)

**Evaluation Date:** 2026-12-16  
**Rubric Governance:** Fixed internal weights per Section 10 of the Master Research Mission (unmodified). Every final score is grounded directly in the three independent Round-3 adversarial subagent reviews (`Reviewer A-R3`, `Reviewer B-R3`, `Reviewer C-R3`), verified code (`codh_core.py`, `test_codh_core.py`), frozen 3-suite aggregate JSON (`sha256: 4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a`), and the final compiled 9-page ACM EASE 2027 manuscript (`main.tex` `sha256: 0a972ea8...`, `main.pdf` `sha256: 8df7b3b0...`).

---

## 1. Baseline vs. Final Weighted Scorecard (Exact Fixed Weights)

| Dimension | Weight | Stage A Baseline (G13 Only) | Reviewer A-R3 (Novelty Hawk) | Reviewer B-R3 (Rigor Hawk) | Reviewer C-R3 (EASE Significance) | **Final Conservative Consensus** | Delta vs. Baseline | Strict Solo Lower-Bound Floor (Min A/B) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1. Algorithmic & methodological originality** | **25%** | `3.0` | `7.3` | — | `8.3` | **`7.80`** | **+4.80** | `7.30` |
| **2. Research gap originality & significance** | **15%** | `6.0` | `8.1` | — | `8.6` | **`8.35`** | **+2.35** | `8.10` |
| **3. Distinction from closest prior art** | **20%** | `4.0` | `7.7` | — | `8.5` | **`8.10`** | **+4.10** | `7.70` |
| **4. Original scientific insights** | **15%** | `5.5` | `8.2` | — | `8.7` | **`8.45`** | **+2.95** | `8.20` |
| **5. Empirical evidence & methodological rigor** | **15%** | `6.5` | — | `8.0` | `8.8` | **`8.40`** | **+1.90** | `8.00` |
| **6. Coherent system-level scientific contribution** | **10%** | `5.0` | — | — | `8.8` | **`8.50`** | **+3.50** | `8.50` |
| **WEIGHTED OVERALL SCORE** | **100%** | **`4.75 / 10`** | *7.75 (75% sub)* | *8.00 (15% sub)* | *8.57 / 10* | **`8.20 / 10`** | **+3.45** | **`7.86 / 10`** |

**Exact Arithmetic Check:**
- **Stage A Baseline:** `0.25(3.0) + 0.15(6.0) + 0.20(4.0) + 0.15(5.5) + 0.15(6.5) + 0.10(5.0) = 0.750 + 0.900 + 0.800 + 0.825 + 0.975 + 0.500 = 4.75 / 10`.
- **Final Conservative Panel Consensus (mean of independent reviewers per dimension, system coherence conservatively capped at `8.50 < 8.80`):** `0.25(7.80) + 0.15(8.35) + 0.20(8.10) + 0.15(8.45) + 0.15(8.40) + 0.10(8.50) = 1.950 + 1.2525 + 1.620 + 1.2675 + 1.260 + 0.850 = 8.20 / 10`.
- **Strict Solo Adversarial Lower-Bound Floor:** `0.25(7.30) + 0.15(8.10) + 0.20(7.70) + 0.15(8.20) + 0.15(8.00) + 0.10(8.50) = 1.825 + 1.215 + 1.540 + 1.230 + 1.200 + 0.850 = 7.86 / 10`.

---

## 2. Dimension-by-Dimension Justification, Evidence & Critical Objections

### Dimension 1 — Algorithmic and Methodological Originality (`25%`: Baseline `3.0` $\to$ Final Conservative `7.80`; Solo Floor `7.30`)
- **Evidence References:** `codh_core.py`, `SCIENTIFIC_METHOD_SPECIFICATION.md`, `BASELINE_COMPARISON_REPORT.md` (§2, §5, §6), `main.tex` (§4, §6).
- **Closest Prior Art:** `RAT/RR-BS` (Yan & Weng 2025), `CFC` (Cenacchi et al. 2026), `BICR` (IJCNLP 2026), `VAUQ` (ACL 2026), `VCD`/`M3ID` (CVPR 2024), `DISCERN` (Balachandran 2026), `ATC` (ICLR 2022).
- **Justification:** Introduces a cohesive black-box, zero-logit, zero-training OCR testing family: (a) Constant-Canvas Fixed-Point Collapse formalization + parameter-free 1-query binary exact-match null gate (`NA-CODH`), (b) low-budget adaptive bisection ($T=2$ beats equal-cost `Grid6-Ex` on 5/5 engines, 3/5 Holm-sig; $T=4$ beats `Grid12-Sim` on 5/5 Holm-sig and `Grid12-Ex` on 2/5 Holm-sig) + strictly non-transductive `Streaming Hybrid` (sweeping 5/5 engines Holm-sig in AUROC & AURC on `M519-PROSP`), (c) zero-parameter `J-CODH = H_old*(1 - H_new)` over realistic 3-way `{C->E, E->C, E->E'}` `DISCERN` queues (`+21.1 to +52.0 pp` PR-AUC on same-family capability-preserving upgrades, $p_H \le 0.0028$), and (d) `Guarded UAHA` with unlabeled Capability-Drop Circuit-Breaker and $+\infty$ DEV infeasibility abstention (`0.00%` violation on `M519-PROSP` & `M20-CONF`).
- **Critical Objections & Uncertainty:** Reviewer A-R3 legitimately caps solo methodological originality at `7.3` because the primitives adapt boundary-distance probing, blank-image falsification, probability-product scoring, and mean-shift gating to black-box OCR, and empirical gains narrow against simpler controls (`0q_flat` `97.8%` parity, `native_conf` `30/30` CB parity, `T=4` vs `Grid12-Ex` `2/5` Holm-sig). Consensus `7.80` honestly balances Reviewer A-R3 (`7.3`) and Reviewer C-R3 (`8.3`).

### Dimension 2 — Research Gap Originality and Significance (`15%`: Baseline `6.0` $\to$ Final Conservative `8.35`; Solo Floor `8.10`)
- **Evidence References:** `RESEARCH_GAP_EVIDENCE_MATRIX.md`, `VERIFIED_PRIOR_ART_REGISTER.csv` (102 verified papers), `main.tex` (§1–§3).
- **Closest Prior Art:** `Srivastava et al.` (KDD 2020), `Xu` (2026), `ConfBench` (2026), `DCF` (2026), `DISCERN` (2026), `Ahmad` (2026), `IDTrust` (2025).
- **Justification:** Unifies four concrete, high-impact eKYC SE testing gaps: whole-card DIQA blindness to field OCR regressions, unexamined constant-canvas collapse of black-box OCR perturbation probes across architectures, massive `50.4%–82.8%` `E->E'` double-failure pollution inside unlabeled `DISCERN` regression queues, and agreed-anchor capacity bias during unlabeled cutoff transfer.
- **Remaining Uncertainty:** Both benchmarks consist of mock identity documents (`MIDV-2020`, `MIDV-500/2019`); live production PII traffic remains outside authorization scope.

### Dimension 3 — Distinction from Closest Prior Art (`20%`: Baseline `4.0` $\to$ Final Conservative `8.10`; Solo Floor `7.70`)
- **Evidence References:** `VERIFIED_PRIOR_ART_REGISTER.csv` (102 papers), `NOVELTY_COLLISION_MATRIX.csv`, `paper/g14_novelty_20261215/references.bib` (52 resolved entries), `main.tex` (§2).
- **Closest Prior Art:** `DCF` (2026), `CFC` (2026), `DISCERN` (2026), `BICR`/`VAUQ` (2026), `Ahmad` (2026), `MSCE` (2026).
- **Justification:** Zero unresolved `DIRECT` collisions (3 naive candidates dropped/demoted to comparators); all `MODERATE` overlaps transparently disclosed and directly tested head-to-head (`Grid6/12` for `CFC`, `0q_flat` for classic blank filters, `Old Conf`/`Old H`/`J-Conf`/`Diff-Conf` for `DISCERN`, `MSCE-GBDT` for supervised calibrators, `native_conf` CB parity).
- **Critical Objections & Uncertainty:** Reviewer A-R3 rates solo distinction at `7.7` because `97/102` register entries remain abstract/metadata-only (`fulltext_Y_N = N`) and empirical separation over simpler controls is narrow on H7/H9/M20. Consensus `8.10` reflects A-R3 (`7.7`) + C-R3 (`8.5`).

### Dimension 4 — Original Scientific Insights (`15%`: Baseline `5.5` $\to$ Final Conservative `8.45`; Solo Floor `8.20`)
- **Evidence References:** `ABLATION_AND_STATISTICAL_VALIDATION.md`, `BASELINE_COMPARISON_REPORT.md`, `CLAIM_TO_EVIDENCE_MATRIX.csv`, `main.tex` (§6–§7).
- **Justification:** Six prospectively supported, non-overclaimed empirical laws: (1) Constant-Canvas Fixed-Point Collapse (`42`/`40` prospective FPs on attention/LSTM vs `0/1/0` on CTC/SVTR); (2) `50.4%–82.8%` mobile `E->E'` queue pollution + upgrade-vs-degrading `J-CODH` stratification; (3) Agreed-Anchor Capacity Bias; (4) Asymmetric Cross-Dataset Portability (degraded-to-clean succeeds while clean-to-degraded fails universally); (5) Two-Regime Studio Reversal (`75.0%–96.2%` high-headroom non-optical ceiling across 5/5 engines, including `67` `DDMMYYYY` `rapid_v4` parser mismatches); and (6) SE.10 7-event orthogonal dual-channel forensic proof + four preserved negative ablations.

### Dimension 5 — Empirical Evidence and Methodological Rigor (`15%`: Baseline `6.5` $\to$ Final Conservative `8.40`; Solo Floor `8.00`)
- **Evidence References:** `confirmatory_novelty_aggregate.json` (`sha256: 4f66d4c6...`), `test_codh_core.py` (`10/10 PASS`), frozen G13 suite (`49/49 PASS`), `EXPERIMENT_EXECUTION_REGISTER.csv`.
- **Justification:** 3,144 held-out fields + 720 paired captures across 3 suites (including pre-locked prospective `M519-PROSP`) and 5 OCR architectures; bit-exact uniform-permutation tie-averaged AUROC/AURC/PR-AUC; $B=5{,}000$ cluster bootstrap with Phipson-Smyth floor (`0/954` `p==0`), strict `k >= 10` suppression (`0` violations), and `954/954 (100%)` Holm-Bonferroni & BH-FDR adjustments; full `M20-ALL1644` survivorship audit; zero unresolved code or prose-to-code defects.
- **Remaining Uncertainty:** `M519-PROSP` reuses the 33 unseen templates and 43% of video clips (`0` UID overlap) and uses GT quadrilaterals (mitigated by `M20-CONF` runtime detector crops).

### Dimension 6 — Coherent System-Level Scientific Contribution (`10%`: Baseline `5.0` $\to$ Final Conservative `8.50`; C-R3 `8.80`)
- **Evidence References:** `paper/g14_novelty_20261215/main.tex`, `build_receipt.json` (9 pages: 7 main + 2 refs, 7 tables, 52 BibTeX items, 0 undefined refs/cites), Table 7 SE Deployment Matrix.
- **Justification:** Tight, cohesive 4-RQ EASE 2027 research narrative linking locked upgrade forensics (RQ1) $\to$ black-box field failure prediction (RQ2) $\to$ CI/CD disagreement triage & guarded cutoff transfer (RQ3) $\to$ Two-Regime Deployment Law with realistic CPU latency constraints (RQ4).

---

## 3. Why Higher-Value Improvement Paths Toward `8.5–9.0+` Are Exhausted Under Authorized Constraints

Per Section 9 & Section 12, we investigated credible paths toward `8.5+` and `9.0` and confirmed why further iteration within current repo constraints is bounded:
1. **No Holdout P-Hacking:** `M519-TEST`, `M519-PROSP`, and `M20-CONF` have all been evaluated; inventing new algorithmic mechanisms after observing `M519-PROSP` and re-testing on the same 33 templates would violate Section 13 (test-set-driven development).
2. **Intrinsic Dataset/Engine Ceilings:** On `MIDV-500/2019`, `97.8%` of fixed points occur on physically flat crops and `native_conf` already attains `30/30` on the circuit-breaker across these 5 installed deterministic OCR engines; on `MIDV-2020`, `75.0%–96.2%` of high-headroom errors are non-optical homoglyphs/case/parser mismatches.
3. **Path to `8.5–9.0+` in Future Authorized Follow-Up:** Requires a new unexposed real-world identity corpus and/or confidence-free generative VLM document extractors (outside current local weights and dataset rights). Consequently, we honestly classify the completed mission as **`ACCEPTED — MINIMUM TARGET` (`8.20 / 10` conservative consensus; `7.86 / 10` strict solo floor)** rather than overclaiming `HIGH NOVELTY (8.5+)`.
