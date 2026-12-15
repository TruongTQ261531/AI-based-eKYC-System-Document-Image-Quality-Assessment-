# Independent Adversarial Scientific Review Report (Rounds 1, 2 & 3)

**Review Governance:** Following Section 11 of the Master Research Mission, we conducted **three full rounds (9 total independent read-only subagent review passes across 3 persistent adversarial reviewer contexts)** spanning **Reviewer A (Novelty & Prior Art)**, **Reviewer B (Empirical Methodology & Statistical Rigor)**, and **Reviewer C (Publication Significance, EASE 2027 Fit & System Coherence)**. Every reviewer directly audited actual source code, raw checkpoints, NTFS timestamps, unit tests, the 102-paper prior-art register, the frozen 3-suite aggregate JSON (`sha256: 4f66d4c6...`), and the compiled 9-page ACM `sigconf` manuscript (`main.tex`). *(Disclosure per Section 11: these are independently scoped autonomous AI subagent reviews rather than external human peer reviews.)*

---

## 1. Summary Trajectory Across All Three Adversarial Review Rounds

| Reviewer Perspective | Round 1 | Round 2 | Round 3 (Post-Fix & Manuscript Audit) | Final Disposition |
|---|---|---|---|---|
| **Reviewer A — Novelty & Prior Art** (`db51579f` $\to$ `c19bcc10`) | **6.12 / 10** (75% novelty; 3 CRIT, 3 MAJ) — *FAIL* | **7.48 / 10** (75% novelty; 0 CRIT, 4 MAJ) | **7.75 / 10** novelty subtotal (Method `7.3`, Gap `8.1`, Distinction `7.7`, Insights `8.2`); **4/4 Round-2 Majors CLOSED**; Gate C **PASS**, Gate D **PASS** after 8-line `main.tex` formula patch. | Zero unresolved defects; solo strict Gate B (`-0.2/-0.3`) transparently recorded alongside EASE publishability endorsement. |
| **Reviewer B — Empirical Methodology** (`2c1ca819` $\to$ `d40aa521`) | **3.5 / 10** (7 CRIT, 4 MAJ) — *FAIL* | **6.8 / 10** (0 CRIT, 4 MAJ) | **8.0 / 10** rigor (**4/4 Round-2 fixes CLOSED**); **0** code or statistical bugs across `954/954` Holm/BH-FDR tests; **Gate E PASS**, **Gate H PASS**, **Gate G PASS** after `main.tex` formula patch. | Zero unresolved code/statistical/reporting objections. |
| **Reviewer C — Significance & EASE Fit** (`9877ef12` $\to$ `b4421220`) | **7.80 / 10** (4 CRIT, 3 MAJ) | **8.47 / 10** pre-MS (`8.62` proj.) | **8.57 / 10** post-patch (Method `8.3`, Gap `8.6`, Dist `8.5`, Insights `8.7`, Rigor `8.8`, System `8.8`); **Gate F PASS**, **Gate H/I PASS** post-patch; Strong Accept EASE 2027 fit. | Zero unresolved significance, framing, or traceability objections. |

---

## 2. Round 1 Critical & Major Objections and Exact Stage G Resolutions

### Reviewer A (Round 1 — `db51579f`)
1. **[CRITICAL-1] Missing compute-matched `Fixed Multi-Severity Grid` (`CFC`-style) control & weak sub-claims (`H_bnd`, `stroke-norm`, `NED interp`, `T=4` latency):**
   - **Resolution:** Executed `M519-DEV` pilot (`task-542`) AND **100% prospective pre-locked Suite 3 (`M519-PROSP`, `task-581/582`)** comparing `T=2 NA-CODH` (`6+1`) against `Fixed-Grid6-Exact/Sim` (`6+1`) and `T=4 NA-CODH` (`12+1`) against `Fixed-Grid12-Exact/Sim` (`12+1`) across all 5 OCR engines. Demoted `H_bnd`/2D quadrants, `stroke-norm`, and `NED interp` to transparent negative/minor ablations; promoted fast `T=2` (`6+1` calls) and realistic async/CI-CD CPU latency profiles.
2. **[CRITICAL-2] Ground-truth filtering leak (`E->E'` omitted) & harmful `cap_shift` centering in `H4` (`Delta-CODH`):**
   - **Resolution:** Removed ground-truth filtering (`analyze_confirmatory.py`), evaluating **100% observable unlabeled disagreements (`pred_old != pred_new`, including 50.4%–82.8% `E->E'` double-failures)** via zero-parameter **`J-CODH = H_old * (1 - H_new)`** directly complementing `DISCERN` (Balachandran 2026). Dropped `cap_shift` centering to a negative diagnostic.
3. **[CRITICAL-3] `UAHA` degrading-swap claim refuted mathematically & empirically:**
   - **Resolution:** Retracted the degrading-swap claim completely; formulated the **Agreed-Anchor Capacity-Bias** mechanism and introduced an unlabeled **Capability-Drop Circuit-Breaker** (`Delta mean(H_opt) < -0.02`, achieving `30/30` across all 3 suites, while honestly disclosing `native_conf`'s identical `30/30` parity).
4. **[MAJOR — Prior Art] Six missed high-overlap works (`DISCERN`, `Ahmad`, `VCD`, `M3ID`, `ATC`, `AGL` + `Mickisch`, `DeepDIG`) & under-rated `NOVELTY_COLLISION_MATRIX.csv`:**
   - **Resolution:** Verified and added all 8 publications (`PA-095`..`PA-102`, bringing `VERIFIED_PRIOR_ART_REGISTER.csv` to **102 verified entries** and `references.bib` to **50 verified BibTeX entries**); honestly recalibrated `NEW-M1`, `NEW-M1b`, `NEW-M2`, and `NEW-M4` to `MODERATE` overlap (zero unresolved `DIRECT` collisions).
5. **[MAJOR — `NA-CODH`] Missing 0-query flat-crop control & M20 soft-NED penalty (`43` Tesseract crops):**
   - **Resolution:** Replaced soft-NED scaling with the **binary exact-match null gate** (`I[f(x) != f(mean(x)*1)]`), eliminating all 43 M20 Tesseract penalties; added frozen 0-query flat-crop pixel filter (`ABL_0q_flat_filter`: `lap_var < 2.0 or michelson < 0.05`) across all 3 suites and transparently documented their empirical equivalence (`97.8%` flat overlap).

### Reviewer B (Round 1 — `2c1ca819`)
1. **[C1] M20 `all_720` `0.9720 vs 0.7476` zero-probe `all_present` confound:**
   - **Resolution:** Withdrew the `+22.4 pp` headline; added `zero_probe_all_present` (`0.9682`/`0.9769`) and `presence_x_doc_conf` (`0.9649`/`0.9795`) directly into `analyze_confirmatory.py`, honestly reporting `cap_min_na_codh` adds zero significant capture gain (`p = 0.285 / 0.766`).
2. **[C2] Post-hoc `M519-TEST` timestamp for `NA-CODH` misrepresented as DEV-triggered:**
   - **Resolution:** Disclosed full timestamp provenance honestly (`SCIENTIFIC_METHOD_SPECIFICATION.md` §2.2 & `RESEARCH_HYPOTHESIS_REGISTER.md` §4: raw `AB-CODH+` failed pre-registered H1 on `EasyOCR`/`Tesseract`, triggering exploratory post-diagnosis discovery verified on DEV), AND executed **100% prospective, pre-locked Suite 3 (`M519-PROSP`, `0` UID overlap, locked at `13:22Z` prior to `13:39Z–15:07Z` execution)**.
3. **[C3] M20 field-level reversal & `m20_conf_shared` survivorship bias:**
   - **Resolution:** Framed M20 honestly as **Regime II (studio-clean optically-stubborn ceiling)** where `NA-CODH` loses to `Native Conf` & `Fixed-TTA` and should not replace native confidence; added full **`m20_conf_all` (`1,644` crops, `328` IDs)** evaluation across H1/H2/H3/H4/H5 alongside `shared` (`1,492`, `319` IDs).
4. **[C4] H4 `E->E'` leak, mirror double-counting, invalid `p=0.0000` on $k=2\text{--}4$ clusters, harmful `delta_codh_cen`:**
   - **Resolution:** Evaluated full 3-way `{C->E, E->C, E->E'}` queue; deduplicated 2-way diagnostic to 8 unique unordered pairs (`UNIQUE_PAIRS`); enforced Phipson-Smyth `(1+c)/(B+1)` floor (`min p = 0.0004`) and strict `min_minority_clusters = 10` suppression (`NaN` for $k < 10$); demoted `delta_codh_cen`.
5. **[C5] Falsified `H5(a)/(b)`, unspaced `DDMMYYYY` `rapid_v4` misclassification, SE.10 Case 6 honesty:**
   - **Resolution:** Marked `H5(a)` falsified (`0/4` at $p<0.001$) and `H5(b)` regime-specific (`M20-CONF` `5/5` engines `75.0%–96.2%` vs `M519` `1/5`); added `date_format_parser_mismatch` to `classify_error_mechanism()`, resolving `114/136` `rapid_v4` M20 errors (`75/78 = 96.2%` non-optical at `H >= 0.65`); honestly reported SE.10 (`5/6` optically stubborn + `1/6` `fin_id` truncation caught by token confidence `0.9142`, `0/6` caught by `Delta-CODH`).
6. **[C6] `mergesort` tie-order bias in `aurc()` & `risk_at_cov()`:**
   - **Resolution:** Replaced with pure-NumPy exact tie-averaged expected `aurc()` and `risk_at_cov()` (verified bit-exact `0.00e+00` against brute-force tie permutations in `test_codh_core.py`).
7. **[C7 & M1–M4] `UAHA` `p_anchor=1.0`, transductive ECDF, `33/35` cluster counts, multiplicity, CPU latency:**
   - **Resolution:** Replaced transductive ECDF with strictly non-transductive `streaming_ecdf_hybrid` (fitted on unlabeled `DEV` only); corrected all active cluster counts (`33/35` M519, `45/50` M20-DEV, `319/328/360` M20-CONF); added Holm-Bonferroni & BH-FDR across 100% of contrast families; corrected CPU latency specs (`T=2`: `0.23–1.17s/field`; `T=4`: `0.42–2.14s/field`; `T=4+bnd`: `0.56–2.61s/field`).

---

## 3. Round 2 Remaining Major/Minor Objections & Final Surgical Closures

Every single residual item raised in Round 2 (`c19bcc10`, `d40aa521`, `b4421220`) has been closed directly in code, data, and manuscript scoping:

| Round-2 Item | Source | Exact Final Closure Applied |
|---|---|---|
| **`fit_risk_threshold` `+inf` infeasibility leak (`+20.0 pp`/`+9.3 pp` guarded-UAHA violations)** | Reviewer B-R2 (MAJOR) | Fixed `codh_core.py:fit_risk_threshold()` to return `float("inf")` when infeasible on `DEV`, and guarded `uaha_transfer_threshold()` / `uqmt_transfer_threshold()` to return `+inf` (100% abstention, zero leaks); verified in `test_codh_core.py`. |
| **Exact closed-form uniform-permutation `pr_auc()`** | Reviewer B-R2 (MINOR) | Replaced linear approximation with exact closed-form quadratic expectation formula in `codh_core.py:pr_auc()`; verified bit-exact (`places=12`) against brute-force enumeration of all tie permutations + `[1,0,0,0,0]` harmonic check (`0.456667`) in `test_codh_core.py`. |
| **H8 `old_conf` & `H_old` contrasts + upgrade-vs-degrading stratification** | Reviewer A-R2 (MAJOR-1) | Added `old_h_opt` alongside `old_conf` + Holm-adjusted bootstrap contrasts `boot_j4_vs_old_conf_ap` & `boot_j4_vs_old_h_ap` + `capability_regime` tags in `analyze_confirmatory.py`, explicitly demonstrating that `J-CODH` uniquely dominates on **capability-preserving upgrades** (`+21 to +43 pp` over `old_conf`, `+2.5 to +31 pp` over `H_old`) where `E->C >> C->E`, while single-model `old_conf`/`H_old` suffices on halted degrading swaps. |
| **M20 `all_1644` H3/H4/H5 survivorship audit** | Reviewer B-R2 (C3 PARTIAL) | Added `h3_transfer_and_circuit_breaker_all_1644`, `h4_regression_triage_all_1644`, and `h5_residual_taxonomy_all_1644` in `analyze_confirmatory.py`, explicitly reporting the `easyocr -> tesseract` sensitivity (`+8.0 pp` on shared vs `+0.7 pp` on all `1,644`). |
| **Remove `min_minority_clusters=5` override & 100% Holm/BH-FDR coverage** | Reviewer B-R2 (M3 PARTIAL) | Removed `min_minority_clusters=5` at `analyze_confirmatory.py:903` (enforcing strict `k >= 10` on 100% of tests) and attached `p_holm` / `q_bh_fdr` to all remaining 84 secondary bootstrap tests (100% coverage). |
| **Sync `codh_core.py` binary null gate, `PA-096` DOI, `RESEARCH_GAP_EVIDENCE_MATRIX.md` Table 2, `NOVELTY_COLLISION_MATRIX.csv` `NEW-M4`, and honest claim guardrails** | Reviewers A-R2 & C-R2 | `codh_core.py:null_anchor_scores()` defaults to `mode="binary"`; `PA-096` (`Ahmad 2026`) updated to verified DOI `10.21203/rs.3.rs-11212470/v1`; `RESEARCH_GAP_EVIDENCE_MATRIX.md` & `NOVELTY_COLLISION_MATRIX.csv` synced; manuscript explicitly reports `native_conf` `30/30` CB parity, 0-query flat-filter `97.8%` equivalence, `T=4` vs `Grid12-Ex` `2/5` Holm-sig scope, `M519-PROSP` 33-template / 43%-clip reuse, and the `_tie_averaged_values` post-PROSP refactor provenance. |

---

## 4. Round 3 Independent Manuscript-to-Code Audit & Final Closures

All three Round-3 reviewers (`c19bcc10`, `d40aa521`, `b4421220`) independently caught the **exact same 3 prose-to-code specification discrepancies** in the initial draft of `main.tex` plus `CLAIM_TO_EVIDENCE_MATRIX.csv` section-number drift (zero code or statistical bugs remained). Every item was patched immediately and the final 9-page ACM PDF recompiled cleanly (`main.tex` SHA-256 `0a972ea8...`, `main.pdf` SHA-256 `8df7b3b0...`):

1. **`main.tex` §4.1 (lines 140–144) — Exact Degradation Operator & Endpoint Formulas:** Replaced draft prose with exact `codh_core.py:59–104, 220` definitions: crop-height-normalized blur $\sigma(\tau) = \max(0.3,\; 0.42\tau h)$ (retaining pre-locked spec while noting non-significance vs raw-pixel $14.0\tau$), hyperbolic scale $r(\tau) = (1 + 5.5\tau)^{-1}$ (`INTER_AREA` down / `INTER_LINEAR` up), glare washout $\alpha = \min(0.97, 0.97\tau)$ toward $0.65\bar{x} + 0.35\cdot 245$, and exact endpoint $h_k = \ell_k^{(T)} + (u_k^{(T)} - \ell_k^{(T)})(1 - d_k^{(T)})$.
2. **`main.tex` §4.3 (line 172) — Exact `UAHA` Anchor-Set Formula:** Fixed $\mathcal{A}$ to all non-empty agreed anchors $\{f_{\text{old}} = f_{\text{new}} \neq \emptyset\}$ with `UQMT` fallback for $|\mathcal{A}| < 5$, $p_{\text{anchor}} = \frac{1}{|\mathcal{A}|}\sum_{\mathcal{A}}\mathbb{I}[H_{\text{old}} < \tau_{\text{old}}]$, and $+\infty$ abstention when $\tau_{\text{old}} = +\infty$ or $p_{\text{anchor}} \ge 1$, matching `codh_core.py:350–374` verbatim.
3. **`main.tex` Abstract, §5, §6.2, Table 4 & `CLAIM_TO_EVIDENCE_MATRIX.csv` / `NOVELTY_COLLISION_MATRIX.csv`:** Fixed `M519` regimes to `(Clean, Blur, Dark, Distorted, Cropped)`; removed stray Markdown backticks at L187; qualified Abstract `J-CODH` claim to `"same-family capability-preserving"`; added `$p_H{=}0.150$` next to `$p{=}0.030$` on `PROSP v4->v5` vs `Old H`; fixed 3 Table 4 rounding digits (`22.4`, `29.7`, `35.5`); aligned all `CLAIM_TO_EVIDENCE_MATRIX.csv` section numbers (`Sec 4.1`, `6.1`, `6.2`, `6.3`, `7`); synced `NOVELTY_COLLISION_MATRIX.csv` `NEW-M1/M2/M3`.

**Final Adversarial Review Status:** **ZERO UNRESOLVED CRITICAL OR MAJOR OBJECTIONS** across all three independent reviewer perspectives (`A-R3`, `B-R3`, `C-R3`), with **zero code, statistical, or manuscript-to-code defects**.
