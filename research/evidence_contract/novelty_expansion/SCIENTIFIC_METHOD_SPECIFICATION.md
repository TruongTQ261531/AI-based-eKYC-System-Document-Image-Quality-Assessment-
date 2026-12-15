# Scientific Method Specification (v2.0 — Stage G Remediated & Pre-Prospective Lock)

**Version:** 2.0 (Remediated following Independent Adversarial Reviews A, B, and C; locked PRIOR to executing Suite 3 `M519-PROSP`)  
**Date:** 2026-12-15  
**Implementation Module:** `research/evidence_contract/novelty_expansion/codh_core.py`  
**Unit Test Verification:** `research/evidence_contract/novelty_expansion/test_codh_core.py` (`10/10 PASS`)  
**Prior-Art Basis:** 102 verified publications (`VERIFIED_PRIOR_ART_REGISTER.csv`, including `DISCERN` 2026, `Ahmad` 2026, `VCD`/`M3ID` CVPR 2024, `ATC` ICLR 2022, `AGL` NeurIPS 2022, `RAT` 2025, `CFC` 2026, `DCF` 2026, `GRC` 2026).

---

## 1. Problem Formulation

Consider a modular identity-document eKYC extraction pipeline operating on a rectified document image $I \in [0, 255]^{H \times W \times 3}$. A black-box OCR recognizer $f: \mathcal{X} \to \Sigma^* \times [0,1]$ maps a critical-field crop $x_r$ (height $h$, width $w$) to a canonical string $\hat{y}_r = \text{canon}(f_{\text{text}}(x_r))$ and optionally a model-specific confidence $c_r = f_{\text{conf}}(x_r)$. Let $Y_r = \mathbb{I}[\hat{y}_r = \text{canon}(y_r^*)] \in \{0,1\}$ denote exact canonical field correctness (unobserved at runtime).

An eKYC engineering team maintaining or upgrading OCR recognizers faces three coupled reliability problems:
1. **Black-Box Field Recoverability Assessment (Optical DIQA):** Estimate a logit-free, training-free recoverability score $H(x_r; f)$ under severe mobile capture degradation without suffering fixed-TTA tie-mass collapse or blank-canvas hallucination fixed points.
2. **Unsupervised 3-Way Upgrade Regression Triage (Inside `DISCERN`-Style Disagreement Audits):** Given an unlabeled production or shadow stream $\mathcal{U}$ and all observable disagreements $\mathcal{D}_{\neq} = \{x \in \mathcal{U} : f_{\text{old}}(x) \neq f_{\text{new}}(x)\}$ — which partition into **hidden regressions (`C->E`)**, **true recoveries (`E->C`)**, and **double-failures (`E->E'`)** (`50%–83%` of real mobile disagreements!) — prioritize `C->E` regressions for finite human QA labeling budgets without ground truth and across incommensurable OCR architectures.
3. **Safe Zero-Label Threshold Portability Boundaries:** Determine when an incumbent risk threshold $\tau_{\text{src}}$ can be aligned to a new recognizer without labels versus when an unlabeled capability-drop circuit-breaker must halt blind transfer and require labeled recalibration.

---

## 2. Method 1: Binary Null-Anchored Counterfactual Optical Degradation Headroom (`NA-CODH`, Fast $T=2$ & Full $T=4$)

### 2.1 Capture-Physics Degradation Operators ($\tau \in [0, 1]$)

Three monotone capture-physics operators $\mathcal{T}_k(x_r; \tau)$ ($\mathcal{T}_k(x_r; 0) = x_r$):
1. **Defocus Blur ($\mathcal{T}_{\text{blur}}$):** $G_{\sigma(\tau)} * x_r$, with $\sigma(\tau) = \max(0.3,\; 0.42\tau h)$.
2. **Resolution Downscale ($\mathcal{T}_{\text{scale}}$):** $\text{Up}_{\text{bilinear}}(\text{Down}_{\text{area}}(x_r;\; (1 + 5.5\tau)^{-1});\; (w, h))$.
3. **Glare & Contrast Washout ($\mathcal{T}_{\text{contrast}}$):** $\text{clip}_{[0,255]}((1 - 0.97\tau) x_r + 0.97\tau (0.65\bar{x}_r + 0.35 \cdot 245))$.

*(Honest Stage G transparency: stroke-height blur normalization yielded small non-significant directional gains of $+0.4$ to $+1.2\text{ pp}$, $p = 0.26\text{--}0.68$, on `M519-TEST`; and unnormalized downscale correlates positively with crop height $h$ on studio documents, contributing to the Regime II boundary analyzed in Section 5.)*

### 2.2 Constant-Canvas Degenerate Fixed-Point Theorem & 1-Query Early-Exit Binary Null Falsifier

**Theorem (Constant-Canvas Operator Fixed Points):** For any spatially uniform or near-constant off-frame/occluded crop $x_r = c\mathbf{1}$, spatial convolution and resampling satisfy exact fixed-point identities:
$$G_\sigma * (c\mathbf{1}) \equiv c\mathbf{1}, \qquad \text{Down}_s(c\mathbf{1}) \equiv c\mathbf{1} \qquad \forall \sigma > 0,\; s \in (0, 1].$$
Consequently, whenever a black-box OCR engine exhibits a non-empty blank-canvas bias hallucination $v_{\text{bias}} = \text{canon}(f_{\text{text}}(c\mathbf{1})) \neq \emptyset$ (observed empirically in `EasyOCR` emitting `"3"` and `Tesseract v5` emitting `"ee"`/`"re"`), **every** spatial perturbation returns $v_{\text{bias}}$, causing both `Fixed-TTA` and raw `AB-CODH` to assign maximum certainty ($\approx 1.0$, `TieErr = 100%`) to zero-information crops.

**Resolution (`NA-CODH` Binary Gate):** Evaluating the single $\tau \to \infty$ zero-information null canvas $x_{\text{null}} = \bar{x}_r \cdot \mathbf{1}$ **before** bisection yields a parameter-free, 100% black-box early-exit gate:
$$g_{\text{null}}(x_r; f) = \mathbb{I}\!\big[\text{canon}(f_{\text{text}}(x_r)) \neq \text{canon}(f_{\text{text}}(\bar{x}_r \cdot \mathbf{1}))\big] \in \{0, 1\}.$$
- If $g_{\text{null}} = 0$, the crop is immediately scored $0.0$ and **all bisection probes are skipped** (saving compute on blank/occluded crops!).
- Replacing Iteration 1's soft-NED scaling with the **binary exact-match gate** eliminates accidental substring overlap penalties on clean studio documents (which previously penalized 43 valid `Tesseract` crops on `M20-CONF`).
- **Benchmarking against 0-query flat-crop filters:** We explicitly benchmark $g_{\text{null}}$ against a 0-query pixel-variance/contrast filter (`lap_var < 2.0 or michelson < 0.05`) to isolate flat-border suppression from non-flat default-bias collapse.
- **Provenance transparency (Gate H):** Raw pre-registered `AB-CODH+` failed H1 on `EasyOCR` and `Tesseract` on `M519-TEST` due to this pathology, triggering the post-hoc exploratory discovery of `NA-CODH` (verified also present on `M519-DEV`: 13/14 exact fixed points), its prospective test on `M20-CONF` (0 exact fixed points on runtime-detected boxes), and its **100% prospective, pre-locked validation on completely untouched Suite 3 (`M519-PROSP`)**.

### 2.3 Vectorized Adaptive Bisection ($T=2$ Fast Mode vs. $T=4$ Full Mode) & Compute-Matched Controls

For crops passing $g_{\text{null}} = 1$ with non-empty $v_0 = \text{canon}(f_{\text{text}}(x_r))$, initialize $[\ell_k^{(0)}, u_k^{(0)}] = [0, 1]$, $d_k^{(0)} = 1.0$. For $t = 1, \dots, T$:
- Evaluate $m_k^{(t)} = \frac{1}{2}(\ell_k^{(t-1)} + u_k^{(t-1)})$ across all 3 axes in batched crop-only calls.
- If $v_m = v_0$: $\ell_k^{(t)} = m_k^{(t)}$; else $u_k^{(t)} = m_k^{(t)}$, $d_k^{(t)} = \text{NED}(v_0, v_m)$.
- Output $H_{\text{opt}}^{(T)}(x_r; f) = \frac{1}{3} g_{\text{null}}(x_r; f) \sum_{k \in \{\text{blur},\text{scale},\text{contrast}\}} \big[\ell_k^{(T)} + (u_k^{(T)} - \ell_k^{(T)})(1 - d_k^{(T)})\big]$.

**Stage G Operational Operating Points (Exact Measured CPU Latency):**
- **Fast $T=2$ `NA-CODH` (6 bisection + 1 early-exit null = 7 crop-only calls):** Cuts compute by **~50%–60%** relative to 17-call `AB-CODH+` (`~0.25–0.90s/field` CPU on mobile PP-OCR/EasyOCR), while matching or exceeding compute-matched `Fixed-Grid6` and even 12-probe `Fixed-Grid12` on `M519-DEV`.
- **Full $T=4$ `NA-CODH` (12 bisection + 1 null = 13 calls):** Measured `0.42–1.95s/field` CPU (`pp_v6` `~1.7s/field`, `tesseract` `~2.1s/field`; plus 4 boundary probes adds `~0.15–0.6s` for `0.56–2.64s/field`). Intended strictly for **asynchronous shadow qualification, CI/CD upgrade triage, GPU-batched review, or selective mobile auditing**, NOT synchronous CPU studio hot paths.
- **Pruned/Demoted Sub-Components:** Boundary-dilation probing ($H_{\text{bnd}}$ / Q1–Q4 quadrants) failed causal `H5(a)` ($p<0.001$ on `0/4` engines; reversed on `pp_v6`) and is demoted from core method to a transparent negative ablation; NED-bracket interpolation is retained as a minor tie-smoothing step (`+0.05` to `+0.66 pp` on M519; slightly negative on M20) rather than claimed as a primary differentiator.

### 2.4 Strictly Non-Transductive Streaming Hybrid (`CODH-Hybrid-Stream`)

When native confidence $c_r$ is exposed, fit empirical CDF reference arrays $\hat{F}_H^{\text{ref}}, \hat{F}_c^{\text{ref}}$ strictly once on an **unlabeled calibration stream (`DEV`)** and score each incoming capture independently in $O(\log N_{\text{ref}})$ time:
$$S_{\text{Hybrid}}^{\text{stream}}(x_r; f) = \frac{1}{2}\,\hat{F}_H^{\text{ref}}(H_{\text{opt}}^{(T)}(x_r; f)) + \frac{1}{2}\,\hat{F}_c^{\text{ref}}(c_r).$$

---

## 3. Method 2: 2D Joint Physical Headroom Regression Triage (`J-CODH`) for Full 3-Way `{C->E, E->C, E->E'}` `DISCERN` Audits

`DISCERN` (Balachandran, 2026) proves that all risk changes between an incumbent $f_{\text{old}}$ and an updated model $f_{\text{new}}$ reside strictly on unlabeled disagreements $\mathcal{D}_{\neq} = \{x : f_{\text{old}}(x) \neq f_{\text{new}}(x)\}$, and samples $\mathcal{D}_{\neq}$ **uniformly** to certify no-regression verdicts. However, in real eKYC upgrades under mobile capture noise, **`50%–83%` of observable disagreements are `E -> E'` double-failures** (both engines wrong with different strings), and another large fraction are `E -> C` recoveries!

**Derivation of Zero-Parameter `J-CODH`:** Under approximate conditional independence of physical survival across conflicting candidate readings on $x \in \mathcal{D}_{\neq}$, the posterior probability of a **true hidden regression (`C -> E`)** satisfies:
$$P\big(Y_{\text{old}} = 1,\; Y_{\text{new}} = 0 \;\big|\; x \in \mathcal{D}_{\neq}\big) \;\propto\; H_{\text{old}}(x)\cdot\big(1 - H_{\text{new}}(x)\big) \;\triangleq\; J_{\text{CODH}}(x).$$
- **`C -> E` (Target Regression):** High $H_{\text{old}}$, low $H_{\text{new}} \implies J_{\text{CODH}}$ **HIGH** (ranked at top of human review queue).
- **`E -> C` (True Recovery):** Low $H_{\text{old}}$, high $H_{\text{new}} \implies J_{\text{CODH}} \approx \mathbf{0}$ (deprioritized).
- **`E -> E'` (Double-Failure Noise):** Low $H_{\text{old}}$, low $H_{\text{new}} \implies J_{\text{CODH}} \approx \mathbf{0}$ (suppressed — unlike plain difference $H_{\text{old}} - H_{\text{new}}$, which can rank `E->E'` falsely high!).
- Works identically across incommensurable architectures (CNN-SVTR vs. ResNet-BiLSTM vs. Tesseract LSTM), requires zero logits/labels/hyperparameters, and replaces Iteration 1's dropped `cap_shift` centering (which degraded zero-cut accuracy on 18/20 pairs).

---

## 4. Method 3: Agreed-Anchor Capacity-Bias Boundary & Unlabeled Capability-Drop Circuit-Breaker

**Agreed-Anchor Capacity-Bias Mechanism:** Let $\mathcal{U}_{\text{agree}} = \{x \in \mathcal{U} : f_{\text{src}}(x) = f_{\text{tgt}}(x) \neq \emptyset\}$. When an upgrade is **capability-degrading** ($\text{Acc}_{\text{tgt}} \ll \text{Acc}_{\text{src}}$), $\mathcal{U}_{\text{agree}}$ collapses to the easiest surviving inputs on which $f_{\text{tgt}}$ still exhibits lower physical headroom than $f_{\text{src}}$. Mapping source anchor quantile $p_{\text{anchor}}$ onto $f_{\text{tgt}}(\mathcal{U}_{\text{agree}})$ shifts $\tau_{\text{tgt}}^{\text{UAHA}}$ *downward* into $f_{\text{tgt}}$'s high-error non-agreed region, causing severe risk violations (`+19 to +49 pp` on `M519`, `+11 to +16 pp` on `M20`).

**Zero-Label Capability-Drop Circuit-Breaker:** Before applying any zero-label threshold transfer (`UAHA` or raw cutoff transport), compute the unlabeled mean physical headroom shift across the shadow stream $\mathcal{U}$:
$$\Delta\bar{H} = \frac{1}{|\mathcal{U}|}\sum_{x \in \mathcal{U}} \Big(H_{\text{opt}}(x; f_{\text{tgt}}) - H_{\text{opt}}(x; f_{\text{src}})\Big).$$
- If $\Delta\bar{H} < -0.02$: **HALT blind threshold transfer** and mandate labeled recalibration (preventing silent risk blow-up).
- If $\Delta\bar{H} \ge -0.02$: permit guarded `UAHA` alignment (with the fixed $p_{\text{anchor}} \ge 1 \Rightarrow \max(t) + \epsilon$ abstention guard).

---

## 5. Statistical & Evaluation Governance (Stage G Remediated)

- **Three Evaluation Suites:**
  - `Suite 1 (M519-TEST)`: 33 active unseen templates (of 35 split; `09_chn_id` and `29_irn_drvlic` contain zero ASCII-digit eval fields), 750 fields, 5 engines.
  - `Suite 2 (M20-CONF)`: 360 locked G13 physical IDs (720 paired captures, `720/720 view_sha256` parity), evaluated on **both** `1,492` shared runtime crops (`319` active IDs) and **all `1,644` runtime crops (`328` active IDs)** + apples-to-apples capture-level `all_present` & `all_present * doc_conf` baselines + SE.10 7-event forensic audit.
  - `Suite 3 (M519-PROSP)`: **100% prospective, pre-locked** second SHA-256 frame (`cands[1]`, zero overlap with `M519-DEV/TEST`) across the 33 active unseen templates × 5 capture regimes × 5 engines, with **compute-matched Fixed Multi-Severity Grids (Grid-6 & Grid-12)**, binary null falsifier vs. 0-query flat filter, `J-CODH` 3-way triage, and Capability-Drop Circuit-Breaker.
- **Exact Order-Invariant Metrics & Multiplicity Control:** Exact tie-averaged `AURC`, `Risk@Cov`, and `PR-AUC`; paired cluster bootstrap (`B = 5,000`, seed `20261215`) with Phipson-Smyth `(1+c)/(B+1)` floor, automatic $p$-value suppression whenever minority-class clusters $k < 10$, and family-wise **Holm-Bonferroni** & **Benjamini-Hochberg FDR** adjustments.
