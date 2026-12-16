# BASS-Cert V2 Acceptance Gate Specification (18 Gates, Groups A–O)

Every gate assumes strictly one of six valid states: `PASS`, `FAIL`, `BLOCKED`, `INCONCLUSIVE`, `NOT RUN`, or `NOT APPLICABLE — PREDECLARED` (never assigned post-hoc after observing `FAIL`).

| Gate | Group & Tier | Independent Verification Criterion |
|---|---|---|
| **G-A1** | A. Prior Art (Core) | `VERIFIED_PRIOR_ART_REGISTER.csv` & `prior_art_register.json` contain $\ge 18$ live-verified unique records, 0 unresolved HIGH/DIRECT collisions |
| **G-B1** | B. Mathematics (Core) | `tests/test_math_invariants.py` 100% PASS (Prop 1 $TV=0$, Prop 2 $V_{\text{nec}}$, antisymmetry $<10^{-9}$, CP-AVU null/Tier-0/pruning, Mode B FOR/deff) |
| **G-C1** | C. Oracle & Semantics (Integrity) | 6-level Oracle Taxonomy enforced; $\eta_{\text{GT}}$ audited on Dev; 0 pseudo-label/confidence/checksum used as independent GT |
| **G-D1** | D. Core 1 `SD-VGS` (Core) | Confirmation Holdout `SD-VGS` (Strict Zero-Shot) beats Naive Perturbation, V1 `S_BP`, DeepGini & Word T-Scaling on Prevalence-Std AP (`pi_ref=0.20`), catches new-model SH, and wins on `free_text` alone (Doc-clustered 95% CI > 0, $p_{\text{Holm}} < 0.05$) |
| **G-D2** | D. Core 2 `CP-AVU` (Core) | Same estimand vs Stratified DISCERN (Sec 5.4): empirical False-SAFE $\le 0.05$, strict label savings on `(0,0)` pruning without IPW inflation, Tier-0 unlock when $\rho_{\text{raw}} > \epsilon > \rho_{\text{res}} + \eta_{\text{GT}}$ |
| **G-E1** | E. Mechanism & Factorial (Core) | Real-data 5-level Factorial Probing Ablation (A–E) + `ABSTAIN` error reduction verified on same caches |
| **G-F1** | F. Fair Baselines (Core) | All 3 baseline groups evaluated on identical splits/GT/caches with raw predictions logged |
| **G-G1** | G. Document-PAC Rigor (Aux) | Separate Unconditional MRR vs Conditional FOR; Document-Level Exact PAC violation $\le \delta + 0.02$ with `ltt.neff` & `deff` co-reported |
| **G-H1** | H. Domain & Language Gen (Target) | Primary eKYC (`MIDV`) + $\ge 2$ clean external domains (`CORD-v2`, `FUNSD`/`XFUND` non-Latin) + 3 field structure slices (`free_text` positive) |
| **G-H2** | H. Arch & Transfer Gen (Target) | $\ge 4$ transitions covering `T1`–`T4`; Strict Zero-Shot Transfer Ratio $\ge 0.85$ (or AUROC Gap $\le 0.05$); worst-group beats DeepGini & Word T-Scaling |
| **G-I1** | I. Robustness & Failure Env (Core) | Real mobile captures (`MIDV-2019/2020`) + Failure Envelope vs $h_{\text{char}}$ + DriftGuard suspension verified |
| **G-J1** | J. Compute & Pareto (Core) | Same-hardware wall-clock GPU/CPU logs (warm-up, CUDA sync, pre/post-processing, peak VRAM) + Pareto frontier |
| **G-K1** | K. Data Leakage & License (Integrity) | `leakage_count == 0` on `doc_id`, `clip_id`, `template_id`, `vendor_id`; 0 unverified licenses in primary; 0 restricted raw assets in public bundle |
| **G-L1** | L. Reproducibility & Tests (Integrity) | Direct `pytest` execution exit 0 (incl. 25/25 adversarial verifier tests), replay matches raw predictions, `g06-public-replay.yml` untouched |
| **G-M1** | M. Adversarial Review (Core) | 6-role independent simulated adversarial review (A–F) on real Confirmation results; 0 open P0 defects |
| **G-N1** | N. EASE 2027 & SIGSOFT (Target) | ACM SIGSOFT Essential attributes 100%, `sigconf,review,anonymous` $\le 10+2$ pages, 0 anonymity leaks, ACM May 2026 AI disclosure |
| **G-O1** | O. Provenance & Integrity (Integrity) | `scripts/verify_acceptance_gates_v2.py --mode full --strict` PASS; 100% SHA-256 match with `protocol/freeze_manifest.json`; 0 holdout tuning |
