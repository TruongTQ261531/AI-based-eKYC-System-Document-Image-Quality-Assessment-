# Scientific Novelty Expansion Master Report — AI-Based eKYC Document Image Quality Assessment (EASE 2027)

**Mission Status:** **`ACCEPTED — MINIMUM TARGET`**  
**Branch:** `research/novelty-expansion` (branched from frozen baseline `d1b7d70`)  
**Frozen Confirmatory Aggregate JSON:** `research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json` (`sha256: 4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a`)  
**Revised ACM EASE 2027 Manuscript:** `research/evidence_contract/paper/g14_novelty_20261215/main.tex` (`sha256: 0a972ea8...`, compiled 9-page PDF `sha256: 8df7b3b0...`, `52` BibTeX entries, `0` undefined citations/references)

---

## 1. Mission Overview & Novelty Trajectory

Starting from the frozen G13 empirical baseline (`4.75 / 10` conservative novelty — a strong 5-page single-swap `MIDV-2020` characterization lacking algorithmic originality, cross-architecture validation, and degraded mobile evidence), this mission executed the complete Stage A $\to$ Stage G continuous autonomous research cycle:

- **Stage A (Baseline Audit):** Preserved frozen G13 (`360` IDs / `720` captures / `1,944` fields, `1,517->1,582`, `13` regressions, RQ2 `+4.17 pp` [2.89–5.45], SE.08-R completeness `30->16->1`, `6` hidden wrong-ID regressions under SE.10) untouched as the locked RQ1 problem foundation.
- **Stage B (Prior-Art & Collision Audit):** Verified **102 publications** (`VERIFIED_PRIOR_ART_REGISTER.csv`, `52` cited in `references.bib`), detected and dropped **3 DIRECT novelty collisions** (supervised meta-calibrators colliding with `MSCE`/`FiReIQ`/`PLV`/`ExtractConf`, mild fixed-TTA colliding with `GRC`/`Archibald`, and standalone conformal risk control colliding with `Gurram`/`PLV`), and honestly calibrated `MODERATE` overlap boundaries against `DCF` (2026), `CFC` (2026), `RAT` (2025), `BICR`/`VAUQ` (2026), `VCD`/`M3ID` (2024), `DISCERN` (2026), and `Ahmad` (2026).
- **Stages C–F (Method Development & Confirmatory Validation):** Designed, unit-tested (`10/10 PASS`), and executed **3,144 held-out identity-document field crops + 720 paired captures** across **3 suites** (`M519-TEST`, `M20-CONF` shared `1,492` + all `1,644` + `720` captures, and **100% prospectively pre-locked `M519-PROSP`**) and **5 heterogeneous OCR engines spanning 3 architectures** (`PP-OCRv4/v5/v6` CTC/SVTR ONNX, `EasyOCR` ResNet+BiLSTM PyTorch, `Tesseract v5.5` LSTM C++).
- **Stage G (3 Rounds / 9 Independent Adversarial Reviews & Surgical Remediation):** Resolved **100%** of Round-1 criticals (14 items), Round-2 majors (11 items), and Round-3 prose-to-code manuscript discrepancies (4 items).
- **Final Conservative Score:** Improved by **`+3.45 points`** from **`4.75 / 10`** to **`8.20 / 10` conservative multi-reviewer consensus** (Method `7.80`, Gap `8.35`, Distinction `8.10`, Insights `8.45`, Rigor `8.40`, System Coherence `8.50`; strict solo adversarial lower-bound floor `7.86 / 10` transparently disclosed).

---

## 2. Core Verified Scientific Contributions

1. **Constant-Canvas Fixed-Point Collapse & Binary `NA-CODH` (RQ2 / H6 & H7):**
   - Formalized why attention/LSTM decoders collapse onto non-empty constant-canvas fixed points ($f(x)=f(\bar{x}\mathbf{1})\neq\emptyset$) under destructive optical perturbations, fooling raw stability probes.
   - Prospectively replicated **42** (`EasyOCR`) and **40** (`Tesseract`) exact fixed points on untouched `M519-PROSP` (vs `0/1/0` on `PP-OCR`), lifting AUROC by **`+6.78 / +6.70 pp`** and cutting exact AURC by **`-0.1026 / -0.1229`** ($p_H=0.0020$) with **zero** soft-NED false penalties on `M20-CONF` (eliminating `43/43` shared & `51/51` all Tesseract penalties).
   - Fast $T=2$ adaptive bisection (`6+1` probes) beats equal-budget `Fixed-Grid6-Exact` on **5/5** engines (`3/5` Holm-sig: `EasyOCR +4.67 pp p_H=0.0020`, `Tesseract +1.74 pp p_H=0.0304`, `pp_v6 +1.38 pp p_H=0.0304`) and `Grid6-Sim` on 5/5 (`4/5` Holm-sig); $T=4$ beats `Grid12-Sim` on 5/5 Holm-sig and `Grid12-Ex` on 2/5 Holm-sig (`EasyOCR +2.01 pp`, `rapid_v5 +0.64 pp`).
   - Strictly non-transductive **`Streaming CODH-Hybrid`** (DEV-fitted ECDF) sweeps **5/5 engines** on `M519-PROSP` in both AUROC ($p_H \le 0.0020$) and exact tie-averaged AURC ($p_H \le 0.0212$).
   - *Mandatory Honesty:* Frozen 0-query flat-crop pixel filtering catches `134/137 (97.8%)` of exact fixed points with statistically equivalent AUROC ($p \ge 0.70, p_H=1.00$); 1-query binary `NA-CODH` is a threshold-free black-box alternative catching the remaining `3/137` non-flat collapses.

2. **Three-Way Unlabeled `DISCERN` Regression Triage via `J-CODH` (RQ3 / H8):**
   - Demonstrated that `50.4%–82.8%` of observable mobile string disagreements are `E->E'` double-failures.
   - Zero-parameter **`J-CODH = H_old * (1 - H_new)`** delivers massive Holm-significant PR-AUC gains on **same-family capability-preserving upgrades** passing the circuit-breaker: `PROSP v4->v5` `0.580` (`R@20=80%`) vs `J-Conf 0.073 (+50.7 pp)` & `Old Conf 0.150 (+43.0 pp, p_H=0.0028)`; flagship `PROSP v5->v6` `0.240/0.255` (`R@20=75%`) vs `J-Conf 0.028 (+21.1 pp p_H=0.0028)` & `Diff-Conf 0.078 (+16.2 pp p_H=0.0080)`; `M20-ALL1644 v4->v5` `0.572` (`R@20=100%`) vs `Old Conf 0.052 (+52.0 pp)` & `Old H 0.063 (+50.9 pp, p_H=0.0024)`.
   - *Stratified Honesty:* On capability-degrading swaps (`E->C ≈ 0`), 0-probe `Old Conf` / `Old H` matches or edges `J-CODH` (and the circuit-breaker halts deployment anyway); on `M20 easyocr->tesseract`, shared `+8.0 pp` shrinks to `+0.7 pp` n.s. on `M20-ALL1644`.

3. **Agreed-Anchor Capacity Bias, Circuit-Breaker, Guarded `UAHA` & Cross-Dataset Asymmetry (RQ3 / H9):**
   - Proved why unguarded `UAHA`/`UQMT` fails on degrading swaps (`16%–52%` max risk violation).
   - Unlabeled Capability-Drop Circuit-Breaker (`Delta mean(H_opt) < -0.02`) attains **`30/30 (100%)`** across all 3 suites (while transparently disclosing `native_conf`'s identical `30/30` parity).
   - Coupling the circuit-breaker with $+\infty$ DEV infeasibility abstention achieves **`0.00%` mean/max violation** at $\alpha=0.05$ on `M519-PROSP` (`34.5%` safeCov on same-family vs `10.6%` `Conf Raw`) and both `M20-SHARED` / `M20-ALL1644`.
   - Proved asymmetric cross-dataset transfer: degraded-to-clean (`M519_DEV -> M20_CONF`) yields `89%–96%` coverage on PP-OCR (and `58.2%` on Tesseract T2) at `0.6%–5.9%` risk while `Fixed-TTA` collapses to `0.0%` on 5/5 engines; clean-to-degraded (`M20_DEV -> M519_TEST`) fails universally (`30%–51%` risk).

4. **Two-Regime Boundary Law, SE.10 Dual-Channel Forensic Proof & Negative Ablations (RQ4):**
   - Confirmed clean-studio reversal on `M20-CONF` (`NA-CODH` loses to `Native Conf` on `pp_v6` by `-22.7/-11.2 pp p_H <= 0.004`, `rapid_v5`, `tesseract`; capture-level `cap_min_na_codh` is n.s. vs `presence_x_doc_conf`, $p=0.285/0.766$).
   - Established the non-optical ceiling: **`75.0%–96.2%`** of shared (`56.2%–94.4%` all-1644) high-headroom M20 errors across 5/5 engines are homoglyphs, case-only, or parser date mismatches (`67` unspaced `DDMMYYYY` `rapid_v4` errors).
   - Resolved all **7 locked SE.10 wrong-ID events** (`5/6` optically stubborn homoglyph/case; Case #6 `fin_id` truncation caught by token conf `0.9142`; marginal #7 caught only by optical headroom `0.4545` despite `0.9996` conf) — proving orthogonal dual-channel necessity.
   - Transparently preserved all negative ablations (`H5(a)` clipping `0/4`, stroke-norm `0/3`, NED interp `+0.05–0.13 pp`, `cap_shift` harmful on `18/20` pairs) and CPU latency ceilings (`T=2` `0.26–1.42 s/field`, `T=4` `0.45–2.37 s/field`).

---

## 3. Complete Deliverable Index (15/15 Completed)

1. `NOVELTY_EXPANSION_MASTER_REPORT.md` (this report)
2. `VERIFIED_PRIOR_ART_REGISTER.csv` (102 verified entries)
3. `NOVELTY_COLLISION_MATRIX.csv` (honest collision audit, 0 unresolved DIRECT)
4. `RESEARCH_GAP_EVIDENCE_MATRIX.md`
5. `RESEARCH_HYPOTHESIS_REGISTER.md` (H1–H5 + prospectively locked H6–H9)
6. `SCIENTIFIC_METHOD_SPECIFICATION.md` (v2.0 locked spec)
7. `EXPERIMENT_EXECUTION_REGISTER.csv` (16 executed runs with exact wall times & hashes)
8. `BASELINE_COMPARISON_REPORT.md`
9. `ABLATION_AND_STATISTICAL_VALIDATION.md`
10. `SCIENTIFIC_NOVELTY_SCORECARD.md` (`4.75 -> 8.20 / 10` consensus; `7.86` solo floor)
11. `ADVERSARIAL_REVIEW_REPORT.md` (3 rounds / 9 independent reviews, 0 open defects)
12. `CLAIM_TO_EVIDENCE_MATRIX.csv` (1-to-1 mapped to `main.tex` sections)
13. `ACCEPTANCE_GATE_STATUS.md` (Gates A–I conjunctive status)
14. `CONTINUATION_CHECKPOINT.md` (reproducibility & future 8.5–9.0+ path)
15. `research/evidence_contract/paper/g14_novelty_20261215/` (`main.tex`, `references.bib`, `build_receipt.json`, local compiled 9-page `main.pdf`)
