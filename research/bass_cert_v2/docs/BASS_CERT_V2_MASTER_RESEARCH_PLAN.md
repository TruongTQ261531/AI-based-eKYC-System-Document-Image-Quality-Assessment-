# BASS-Cert V2 — Master Research Plan (EASE 2027)

- **Campaign ID:** `bass_cert_v2.0`
- **Target Venue:** EASE 2027 (Hanoi, 15–18 June 2027; Full Research Paper Track; ACM `sigconf,review,anonymous`, $\le 10$ main pages $+ \le 2$ reference pages; ACM SIGSOFT Empirical Standards; ACM May 2026 GenAI authorship disclosure)
- **Hardware Profile:** `PRIMARY HIGH-NOVELTY CAMPAIGN` — NVIDIA GeForce RTX 3050 6GB Laptop GPU (`6,144 MiB` VRAM, CUDA 12.4 / `torch 2.6.0+cu124`), AMD Ryzen 5 7235HS (`4C/8T`), `15.69 GB` RAM, isolated GPU cache on `C:` (`150+ GB` free)
- **Isolation Invariant:** All Layer-0 prior evidence (`research/evidence_contract/`, G05.6, G06, G09, G10, G13, SE.03–SE.10, G14 commit `8e492aa`, `main`, `production_trust.json`) remains 100% read-only. All BASS-Cert V2 work is isolated under `research/bass_cert_v2/`.

---

## 1. Central Scientific Problem & Thesis

When engineering teams upgrade document-extraction models in electronic Know Your Customer (eKYC) pipelines—across engine versions (`T1`), model architectures (`T2`), OCR-to-VLM migrations (`T3`), or model compression/quantization (`T4`)—net accuracy often improves while **silent regressions** ($f(x) = y \neq g(x)$) corrupt critical identity fields (ID numbers, MRZ, dates, names) or downstream free-text fields. Evaluating an upgrade requires solving **two coupled empirical software engineering tasks under a scarce human-annotation budget**:

1. **Core 1 — Label-Free Asymmetric Regression Prioritization (`F-SD-VGS` + `C3` Adaptive Multi-Fidelity):** Given only unlabeled disagreeing crops ($f(x) \neq g(x)$), rank true silent regressions ($C\to E$) ahead of fixes ($E\to C$) and dominant double-errors ($E\to E'$, which empirically constitute `70%–75%` of real mobile OCR disagreements) **without using ground-truth labels, target-domain tuning, or checksums**.
2. **Core 2 — Anytime-Valid Contract-Pruned Upgrade Certification (`CP-AVU`):** Certify whether per-stratum net error degradation $\mathbb{E}[D_s] = \mathbb{E}[\mathbb{I}\{g(x)\neq y\} - \mathbb{I}\{f(x)\neq y\}]$ stays below a regulatory tolerance $\epsilon_s$ with finite-sample anytime-valid Type-I error $\le \delta$ (valid under continuous monitoring), strictly reducing human label cost over Stratified DISCERN (Sec. 5.4) via **exact deterministic zero-label pruning on $(0,0)$ contract-violating cells**—without Inverse-Probability Weighting (IPW) variance inflation—subject to explicit Dev-audited contract soundness ($\eta_{\text{GT}}$) and per-contract abstention gating.
3. **Auxiliary Rigor — Mode B Document-Level Exact PAC Selective Risk & Runtime DriftGuard:** Replace invalid field-IID selective risk bounds with exact document-clustered PAC bounds (controlling monotone Missed-Regression Rate `MRR` rather than non-monotone `FOR`) and dual-channel sequential drift suspension (`DriftGuard`).

---

## 2. Workstream Architecture & Atomic Freeze Discipline

| Workstream | Objective | Freeze / Leakage Discipline | Verification Gate(s) |
|---|---|---|---|
| **WS-0** | Hardware probe, CUDA 12.4 GPU venv, fail-closed PreToolUse guard, raw-JSONL verifier, 25/25 adversarial tests, math invariants | Layer-0 read-only lock | `G-B1`, `G-L1` |
| **WS-1** | Stage A eKYC Dev Pilot (`16` MIDV-500/2019 templates, `1,160` fields) + forensic root-cause audit + $\eta_{\text{GT}}$ audit | Dev split ONLY (`0` holdout access) | `G-C1` |
| **WS-2** | Live prior-art verification (`38` papers via Crossref/arXiv, incl. Nov–Dec 2026 scan) & Novelty Collision Matrix | 0 fabricated DOIs; 0 unresolved HIGH/DIRECT | `G-A1` |
| **WS-3** | Stage B Dev Optimization (`F-SD-VGS` + calibrated destructive band + `C3` adaptive probing) & **Stage C Atomic Freeze** (`freeze_manifest.json`, read-only locks) | All hyperparams, specs, splits & GT SHA-256 sealed BEFORE Stage D | `G-K1`, `G-O1` |
| **WS-4** | **Stage D One-Shot Confirmation Holdout** (`24` unseen templates, `2,370` fields; `T1`/`T1b`/`T2`/`T2b`; 11 baselines; `CP-AVU`; Mode B; `DriftGuard`; Factorial Latency) | Strict 1-shot evaluation; `verify_acceptance_gates_v2.py --mode full --strict` | `G-D1`, `G-D2`, `G-E1`, `G-F1`, `G-G1`, `G-I1`, `G-J1` |
| **WS-5** | **5-Axis Orthogonal Generalization (Strict Zero-Shot, 0 Target Tuning):** `MIDV-2020` (5 unseen passport countries), `CORD-v2` (CC-BY-4.0 receipts), `FUNSD` (forms), `XFUND-ZH` (Non-Latin Chinese), GPU `T2`/`T3` (PaddleOCR-VL 0.9B Apache-2.0)/`T4` (PARSeq-tiny & TrOCR-INT8) + Per-Contract $\eta_{\text{GT}}$-Gated `CP-AVU` | 100% frozen Stage-C parameters; zero target tuning; clean license boundary | `G-H1`, `G-H2`, `G-I1`, `G-J1` |
| **WS-6** | Strict end-to-end gate verification, **6-Role Independent Simulated Adversarial Review** (explicitly labeled simulated), fixed-rubric Novelty & Generalization Scorecards, final design decision | Conservative evidence-only scoring; 0 P0 objections unresolved | `G-M1`, `G-O1` |
| **WS-7** | Deterministic 1-command table replay (`replay_all_tables.py`), anonymous ACM EASE 2027 LaTeX manuscript ($\le 10$ main $+ \le 2$ ref pages), local Tectonic build, SIGSOFT checklist, claim-to-evidence matrix, GitHub sync | 0 anonymity leaks; 0 compile errors; 0 raw images/weights in Git | `G-N1`, `G-L1` |

---

## 3. Research Questions (Preserving & Extending eKYC Trajectory)

- **RQ1 (Asymmetric Regression Triage):** Under a strict label-free, zero-target-tuning protocol, does bounded two-factor visual-grounding scoring (`F-SD-VGS` and `C3` adaptive probing) outperform confidence-based (`Word T-Scaling`, `DeepGini`, `MaxP`, `Token Entropy`), perturbation-based (`J-CODH`, `V1 S_BP`), auxiliary-OCR, and Dev-supervised (`RiskBlend`) comparators on unseen eKYC templates and free-text fields?
- **RQ2 (Anytime-Valid Contract-Pruned Certification):** Under identical per-stratum safety targets $(\epsilon_s, \delta)$ and non-zero contract imperfection $\eta_{\text{GT}}$, does `CP-AVU` preserve finite-sample anytime-valid safety ($\le \delta$ False-SAFE) while strictly reducing human labeling cost vs Stratified DISCERN (Sec. 5.4) and avoiding IPW variance inflation—and what is its empirical boundary condition under cross-country schema shift?
- **RQ3 (Five-Axis Generalization & Deployment Economics):** Do `F-SD-VGS` and `CP-AVU` generalize strictly zero-shot across unseen document domains (`MIDV-2020`, `CORD-v2`, `FUNSD`), non-Latin scripts (`XFUND-ZH`), four model-upgrade transition classes (`T1–T4` incl. OCR-to-VLM and compression/quantization), physical capture degradations + runtime drift, and all three field-structure slices (`checksum_invariant`, `structured_no_checksum`, `free_text`), while achieving a favorable same-hardware latency/VRAM Pareto frontier?

---

## 4. Mandatory Non-Negotiable Scientific Integrity Guardrails

1. **Zero Holdout Re-Tuning:** Stage A (`SD-VGS-Ratio` failure) and Stage B (`F-SD-VGS` redesign) are executed and documented solely on the `16`-template Dev split prior to Stage C atomic freeze (`protocol/freeze_manifest.json`).
2. **Honest Reporting of All Negative & Boundary Findings:** Every negative or nuanced empirical result is retained and analyzed transparently—including Stage A `SD-VGS-Ratio` denominator inversion, CPU ONNX naive batching overhead (`0.68×`), Hait (2026)'s pooled-vs-stratified label gap against weaker Global-DISCERN, and `MIDV-2020` foreign-schema $\eta_{\text{GT}}$ contract-shift degradation without per-contract gating.
3. **Clean Licensing & Zero Redistribution of Restricted Data:** `SROIE`, `WildReceipt`, `MC-OCR 2021`, `BID`, and `Qwen2.5-VL-3B` (Qwen Research License) are strictly excluded. Public artifacts contain code, JSONL metadata/scores, aggregate summaries, and verification receipts only—never raw images or checkpoints.
