# BASS-Cert V2 Mathematical Specification (Single Source of Truth)

**Status:** Verified via `tests/test_math_invariants.py` (`7/7` mathematical invariant suites PASS; Gate `G-B1` PASS)  
**Implementation:** `research/bass_cert_v2/core/` (`contracts.py`, `sd_vgs.py`, `cp_avu.py`, `stats_eval.py`)

---

## 1. Formal Problem Setting & 5-State Disagreement Space

Consider a stream of document field instances $\{(x_t, y_t^*, k_t, d_t)\}_{t \ge 1}$ where $x_t$ is a field crop from document $d_t$, $y_t^*$ is the latent ground-truth string (observed only when a label is queried), and $k_t \in \{1, \dots, K\}$ is an observable field-severity stratum (e.g., $k=1$: critical identity fields such as passport/ID number, DOB, MRZ; $k=2$: auxiliary/free-text fields). Two black-box OCR/VLM systems $f$ (incumbent) and $g$ (candidate) produce normalized predictions $\hat{y}_{f,t} = \phi(f(x_t))$ and $\hat{y}_{g,t} = \phi(g(x_t))$ with downstream field bindings $(b_{f,t}, b_{g,t})$.

With exact unit loss $L(m; x_t, y_t^*) = \mathbb{1}[(\phi(m(x_t)), b_{m,t}) \neq (\phi(y_t^*), b_t^*)]$, the paired loss difference is:
$$D_t = L(g; x_t, y_t^*) - L(f; x_t, y_t^*) \in \{-1, 0, +1\}$$
and the zero-label observable disagreement indicator is $A_t = \mathbb{1}[(\hat{y}_{f,t}, b_{f,t}) \neq (\hat{y}_{g,t}, b_{g,t})]$. By the disagreement support identity, $A_t = 0 \implies D_t = 0$.

On the disagreement set ($A_t = 1$), the latent ground-truth & stability regime partitions into **five complete states**:
- **State 0 (Unstable Regression):** $f$ visually grounded & correct; $g$ unstable & wrong ($D_t = +1$).
- **State 1 (New-Model Stable Hallucination Regression):** $f$ visually grounded & correct; $g$ blindly invariant & wrong ($D_t = +1$, prevalent in CTC $\to$ Transformer/VLM upgrades; missed by V1 asymmetric $S_{\text{BP}}$).
- **State 2 (Normal Progression):** $f$ unstable & wrong; $g$ visually grounded & correct ($D_t = -1$).
- **State 3 (Old-Model Stable Hallucination Progression):** $f$ blindly invariant & wrong (Type 2); $g$ thin-margin correct (Type 1) ($D_t = -1$).
- **State 4 (Double Failure):** Both $f$ and $g$ wrong ($D_t = 0$).

---

## 2. Core Contribution 1: Black-Box Non-Identifiability & Symmetric `SD-VGS` with `ABSTAIN`

### Proposition 1 (Black-Box Optical Perturbation Non-Identifiability)
Let $\mathcal{O}_{\mathcal{T}}(x) = \{(\phi(f(T(x))), \phi(g(T(x)))) : T \in \mathcal{T}\}$ be the full black-box output distribution of $(f, g)$ across any optical perturbation family $\mathcal{T}$. There exist two worlds $W_1, W_2$ with identical observable distributions $P_{\text{obs}}^{(W_1)} = P_{\text{obs}}^{(W_2)}$ ($\mathrm{TV}(P_{\text{obs}}^{(W_1)}, P_{\text{obs}}^{(W_2)}) = 0$), yet $D_t = +1$ (true regression) under $W_1$ and $D_t = -1$ (true progression) under $W_2$. Consequently, any purely black-box perturbation ranker has a Bayes classification error floor of at least $0.5$ on that fiber.

*Constructive proof (unit-tested in `tests/test_math_invariants.py::test_proposition_1_black_box_non_identifiability_tv_zero`):* Consider a glyph smear making a character visually indistinguishable from `"8"` across legible perturbations $\Sigma_{\text{leg}}$ and collapsing under severe degradation $\Sigma_{\text{deg}}$, with $f$ outputting `"8841"` ($H_f^{\text{leg}} = 0.95, H_f^{\text{deg}} = 0.10$) and $g$ outputting `"B841"` ($H_g^{\text{leg}} = 0.40, H_g^{\text{deg}} = 0.10$). Under $W_1$, $y^* = \text{"8841"}$ ($D = +1$); under $W_2$, $y^* = \text{"B841"}$ ($D = -1$). Since $\mathcal{O}_{\mathcal{T}}$ is byte-identical across $W_1$ and $W_2$, $\mathrm{TV} = 0$.

### Proposition 2 (Contract-Restricted Fiber Narrowing)
Let $V_{\text{nec}}(\cdot, \text{field\_type}) \in \{0, 1\}$ be a deterministic necessary-condition validator classified under the 6-level Oracle Taxonomy with audited Dev ground-truth defect rate $\eta_{\text{GT}} \ge \mathbb{P}(V_{\text{nec}}(y^*) = 0)$. Defining contract cell $C_t = (V_{\text{nec}}(\hat{y}_{f,t}), V_{\text{nec}}(\hat{y}_{g,t})) \in \{(0,0), (0,1), (1,0), (1,1)\}$ (with free-text fields defaulting strictly to `UNKNOWN_ABSTAIN` $\to (1,1)$), on the event $\{V_{\text{nec}}(y_t^*) = 1\}$:
1. $C_t = (1,0) \implies L(g) = 1 \implies D_t \in [0, 1]$ (eliminates $W_2$ in Proposition 1 when `"B841"` violates `NUMERIC_ID`, while NEVER falsely confirming $D_t = +1$ without GT).
2. $C_t = (0,1) \implies L(f) = 1 \implies D_t \in [-1, 0]$ (eliminates regression $D_t = +1$).
3. $C_t = (0,0) \implies L(f) = L(g) = 1 \implies D_t = 0$ deterministically.

### Symmetric Differential Visual-Grounding Score (`SD-VGS` & Stage-B Double-Error-Aware `F-SD-VGS`)
Given crop-height-normalized effective character height $h_{\text{char}}(x)$ and two operational degradation bands $\Sigma_{\text{leg}}$ (legible: `blur_rel=0.05`, `downscale=0.72`, `contrast=0.65`) and $\Sigma_{\text{deg}}$ (Stage-B calibrated genuinely destructive band: `blur_rel=0.38`, `downscale=0.08`, `constant_canvas=0.0`), define band stability via Normalized Edit Distance:
$$H_m^{\text{band}}(x) = \frac{1}{|\Sigma_{\text{band}}|} \sum_{T \in \Sigma_{\text{band}}} \Big(1 - \mathrm{NED}\big(\phi(m(x)), \phi(m(T(x)))\big)\Big), \quad m \in \{f, g\}.$$

**Stage-A Empirical Discovery — Ratio Inversion & Double-Error Dominance:** Stage-A Dev auditing revealed two fundamental failure modes of purely differential ratio scores on real mobile eKYC upgrades:
1. *Low-legibility ratio inversion:* $(H^{\text{leg}} - H^{\text{deg}})/(H^{\text{leg}} + H^{\text{deg}} + \eta)$ inflates broken noise crops ($H^{\text{leg}}=0.25, H^{\text{deg}}=0 \implies 0.833$) above visually grounded text ($H^{\text{leg}}=0.95, H^{\text{deg}}=0.25 \implies 0.560$). Replacing the ratio with **Bounded Visual-Grounding Evidence** $G_m(x) = \max(0, H_m^{\text{leg}}(x) - H_m^{\text{deg}}(x)) \in [0, 1]$ eliminates ratio inversion while still collapsing blind stable hallucinations ($H^{\text{leg}} \approx H^{\text{deg}} \implies G_m \approx 0$).
2. *Double-Error Dominance (exact two-factor Bayesian identity):* On real mobile eKYC upgrades, `70%–75%` of observable disagreements are double-failures ($E \to E'$). By the chain rule on $\{A_t = 1\}$:
$$\mathbb{P}(C \to E \mid x, A_t=1) = \underbrace{\mathbb{P}(\{C\to E \cup E\to C\} \mid x, A_t=1)}_{\text{Factor 1: Single-fault readability (suppresses }E\to E'\text{)}} \cdot \underbrace{\mathbb{P}(f \text{ beats } g \mid x, \{C\to E \cup E\to C\})}_{\text{Factor 2: Symmetric grounding contrast}}.$$

Accordingly, **Factorized Symmetric Visual-Grounding (`F-SD-VGS`)** defines (0 training labels, 0 target-distribution leakage):
$$R_{\text{SD-VGS}}(x; f \to g) = \underbrace{G_f(x)\cdot\Big(1 - \lambda\,\mathrm{NED}\big(\phi(f(x)), \phi(g(x))\big)\Big)}_{\text{Factor 1: }f\text{-grounded readability}} \cdot \underbrace{\sigma\Big(\beta\big(G_f(x) - G_g(x)\big)\Big)}_{\text{Factor 2: Symmetric grounding preference}} \in [0, 1],$$
with frozen Dev-selected defaults $\lambda = 0.5, \beta = 3.0$, and its **strictly antisymmetric signed dual** for 3-way `{LIKELY_REG, LIKELY_PROG, ABSTAIN}` directionality:
$$S_{\text{SD-VGS}}(x; f \to g) = R_{\text{SD-VGS}}(x; f \to g) - R_{\text{SD-VGS}}(x; g \to f) \in [-1, 1], \qquad |S(x; f, g) + S(x; g, f)| < 10^{-9}.$$

The earlier Stage-A variants (`SD-VGS-Ratio` and source-standardized `SD-VGS-LogZ`) are preserved in `core/sd_vgs.py` for transparent Stage-A $\to$ Stage-B ablation reporting.

---

## 3. Core Contribution 2: Contract-Pruned Anytime-Valid Upgrade Certification (`CP-AVU`)

### Aligned Same-Estimand Comparison vs. Stratified DISCERN (Sec. 5.4)
Per-stratum safety targets $\mathbb{E}[D_t \mid k_t = k] \le \epsilon_k$ ($\sum_k \delta_k \le \delta$) map to the **exact same global weighted estimand** $\epsilon_{\text{glob}} = \sum_{k=1}^K p_k w_k \epsilon_k$. Plain per-stratum CS is explicitly attributed to Balachandran (DISCERN Sec. 5.4 / Prop. 13, `arXiv:2609.17560`), NOT claimed as novel.

### Proposition 3 (Zero-IPW $(0,0)$ Pruning, Imperfect-Contract Union-Split Soundness & Per-Contract Gating)
On stratum $k$ with audited upper GT defect bound $\hat{\eta}_{\text{GT}, k}^{1-\alpha_{\text{CP}}}$, define the zero-label residual regression-capable indicator $R_t = \mathbb{1}[A_t = 1 \wedge C_t \in \{(1,0), (1,1)\}]$ and contract-clamped surrogate $\tilde{D}_t$:
- $A_t = 0 \implies \tilde{D}_t = 0$ (0 labels).
- $A_t = 1, C_t = (0,0) \implies \tilde{D}_t = 0$ (**0 labels purchased; ZERO IPW $2/\pi_{\min}$ range inflation**; when $\eta_{\text{GT}}=0$, $\mathrm{TV}(\mathcal{L}(\tilde{D}_t), \mathcal{L}(D_t))=0$).
- $A_t = 1, C_t = (1,0) \implies \tilde{D}_t = \max(0, D_t) \in [0, 1]$ (1 label).
- $A_t = 1, C_t = (0,1) \implies \tilde{D}_t = \min(0, D_t) \in [-1, 0]$ (1 label; **never pruned at Tier-1** because $D_t = -1$ improvements accelerate SAFE certification).
- $A_t = 1, C_t = (1,1) \implies \tilde{D}_t = D_t \in [-1, 1]$ (1 label).

Since $D_t \le R_t + \mathbb{1}[V_{\text{nec}}(y_t^*) = 0]$ and $D_t \le \tilde{D}_t + \mathbb{1}[V_{\text{nec}}(y_t^*) = 0]$ pointwise (and symmetrically $D_t \ge \tilde{D}_t^{\text{raw}} - \mathbb{1}[V_{\text{nec}}(y_t^*) = 0]$ for the two-sided REGRESSION test shifted to $\epsilon_k + \hat{\eta}_{\text{GT}}$):
1. **Contract-Tightened Tier-0 (0 Labels):** Exact Bernoulli likelihood-ratio supermartingale on $R_t \in \{0,1\}$ testing $H_0: \rho_{\text{res}} \ge \epsilon_k - \hat{\eta}_{\text{GT}, k}$ with $q_t \in [\min(10^{-4}, 0.5 p_0), p_0]$. (Theoretical fast path for high-agreement clean streams; empirically activates at `0%–1.25%` on Stage-D mobile eKYC captures.)
2. **Tier-1 Pruned & Document-Clustered Betting CS (`DocumentClusteredCPAVUCertifier`):** Waudby-Smith & Ramdas (JRSS-B 2024) predictable betting test supermartingale on either field-level $\tilde{D}_t \in [-1, 1]$ or **independent per-document bounded averages $\bar{\tilde{D}}_d \in [-1, 1]$** (eliminating intra-document clustering violations under $\mathrm{deff} > 1$). Splitting the error budget $\alpha_{\text{CP}} + \delta_{\text{bet}} \le \delta_k$ (e.g., $0.025 + 0.025 = 0.05$) accounts explicitly for finite-sample Dev $\eta_{\text{GT}}$ estimation uncertainty.
3. **Dev-Audited Per-Contract $\eta_{\text{GT}}$ Abstention Gate:** Because betting sample complexity scales as $O((\epsilon_k - \eta_{\text{GT}})^{-2})$, activating any contract $c$ whose independent Dev/Val upper bound $\hat{\eta}_{\text{GT}}^{95}(c) > 0.25\,\epsilon_k$ risks catastrophic sample-size blow-up; abstaining $c \mapsto (1,1)$ guarantees $0\%$ worst-case regret against Stratified DISCERN (Sec. 5.4).

---

## 4. Auxiliary Rigor Layer (Mode B — Document-Level PAC & Anytime-Valid Dual-Channel DriftGuard)

Following Gurram (`arXiv:2608.14639`, 2026 — explicitly credited for diagnosing document clustering $\mathrm{deff}=1.84$--$2.45$ on CORD/FUNSD/XFUND and exact-binomial/Mondrian LTT validity ladders; NOT claimed as novel):
- **Monotone Unconditional MRR** $\mathbb{E}[\mathbb{1}[y_{\text{reg}}=1 \wedge S < \tau]]$ is separated from **Non-Monotone Conditional FOR** $\mathbb{P}(y_{\text{reg}}=1 \mid S < \tau)$ via a **strictly data-independent fixed grid** $\Lambda = \{0.05, 0.10, \dots, 0.95\}$ ($|\Lambda|=19$) with exact KL-Chernoff / Hoeffding (1963) p-values and effective accepted-sample scaling `n_acc / deff` for conditional FOR.
- **Anytime-Valid Dual-Channel DriftGuard:** Locks baseline reference means $(\hat{p}_{\text{ref}}, \hat{s}_{\text{ref}}) \pm \text{rad}_{\text{ref}}$ on an initial reference window and monitors both disagreement shift and `F-SD-VGS` score shift via four Waudby-Smith--Ramdas betting supermartingales (bounding stationary false-alarm rate $\le \alpha_{\text{drift}}$ across arbitrary stream lengths).
