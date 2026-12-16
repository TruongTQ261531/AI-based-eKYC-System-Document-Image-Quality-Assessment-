# Candidate Method Selection Report (BASS-Cert V2)

## 1. Seven Candidate Research Directions Evaluated

| Candidate | Core Mechanism | Closest Prior Art | Label / Access Need | Residual Overlap | Decision |
|---|---|---|---|---|---|
| **C1. `SD-VGS` (Symmetric Differential Visual-Grounding with Abstention)** | Crop-height-normalized two-band contrast (`Sigma_leg` vs `Sigma_deg`), exact antisymmetry, zero-target-leakage, Prop 1–2 + 3-way `ABSTAIN` | VCD (CVPR 2024), CaL-VCD (Dec 2026), LOCUS (JIIP 2026), Consistent Yet Wrong (Jun 2026) | 0 new labels, pure black-box | LOW-MODERATE | **SELECTED (Core 1)** |
| **C2. `CP-AVU` (Contract-Pruned Anytime-Valid Upgrade Certification)** | $V_{\text{nec}}$ 4-cell partition + Contract-Tightened Tier-0 + zero-label `(0,0)` pruning without IPW $2/\pi_{\min}$ inflation + half-range bounds under same estimand | DISCERN Sec 5.4 (2026), Hait (2026), Pair-Freeze-Correct (2026), GateAudit (Nov 2026) | Stream GT replay + Dev $\eta_{\text{GT}}$ audit | MODERATE (distinct mechanism beyond DISCERN) | **SELECTED (Core 2)** |
| **C3. Budget-Adaptive Multi-Fidelity Optical Probing** | 2-probe fast screen (`1 leg + 1 deg`) $\to$ expand to full 6-probe band grid only when $|S^{(2)}| < \tau_{\text{expand}}$ | AdaStop (2026), Active Design | 0 new labels, pure black-box | LOW-MODERATE | **SELECTED (Factorial Level E / Stretch)** |
| **C4. Counterfactual String-Graph Differential Verifier** | Extending LOCUS synthetic font-rendered string graphs to $(f, g)$ | LOCUS (JIIP 2026) | 2 extra OCR engines + font renderer | HIGH | **REJECTED** |
| **C5. White-Box Gradient/Logit Cross-Version Margin** | Extending RAT to sequence decoder logits of $(f, g)$ | RAT (2025), VCD (2024) | White-box logits/gradients | MODERATE-HIGH | **REJECTED (breaks eKYC black-box)** |
| **C6. Field-Stratified CRC + LTT-PAC Hybrid** | Field-level CRC/LTT on CORD/FUNSD/MIDV | Gurram (2026), CaliDoc (Dec 2026) | Large document calibration set | **HIGH / DIRECT** | **DEMOTED (Mode B Auxiliary Rigor ONLY)** |
| **C7. Supervised Meta-Ranker for OCR Negative Flips** | Supervised classifier trained on Dev regression labels | RiskBlend (CASCON 2026) | Regression labels per upgrade pair | HIGH | **REJECTED (kept as tagged supervised baseline)** |

## 2. Architectural Plan Selection (Plan A vs Plan B vs Plan C)
- **Plan A (Local V1 Patches):** Rejected due to unresolved overlap with DISCERN Sec 5.4 and Gurram 2026 plus 4 sprawling pillars unsuitable for the 10-page EASE 2027 limit.
- **Plan B (Selected — BASS-Cert V2 = `SD-VGS` + `CP-AVU` + Auxiliary Rigor + C3 Ablation):** Concentrates scientific originality on two tightly coupled black-box + contract mechanisms with clean prior-art separation across all 38 live-verified papers.
- **Plan C (Retraining / External VLM Oracle):** Rejected as departing from unlabeled black-box SE regression auditing and introducing prohibitive compute/licensing barriers.
