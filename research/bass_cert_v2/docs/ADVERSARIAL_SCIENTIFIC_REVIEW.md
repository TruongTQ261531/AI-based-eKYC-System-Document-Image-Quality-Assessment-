# Adversarial Scientific Review & Multi-Round Remediation Archive — BASS-Cert V2

> **Disclosure:** All adversarial reviews below were conducted by independently scoped simulated reviewer subagents inspecting raw source code, JSON/JSONL artifacts, pytest outputs, and compiled PDFs directly. They are **not** independent human peer reviews.

---

## 1. Review Trajectory Summary (Uninflated Conservative Scores)

| Round | Scope | Conservative Novelty (Fixed 6-Dim) | Conservative Generalization (10-Crit Mean) | Active P0 Defects | EASE 2027 Verdict |
|---|---|---:|---:|---:|---|
| **Round 1** (Pre-Remediation) | 6 Roles (A–F, 3 independent subagents) | **5.82 / 10** | **6.00 / 10** | 12 | Reject |
| **Round 2** (Post-Iter-2 Remediation) | 6 Roles (A–F, 2 independent subagents) | **6.96 / 10** (A/B/C) / **7.23 / 10** (D/E/F) | **6.37 / 10** (A/B/C) / **6.80 / 10** (D/E/F) | 6 | Borderline / Weak Reject |
| **Round 3** (Post-Iter-3 Exogenous Core-2) | 6 Roles (A–F, 1 independent subagent) | **7.60 / 10** | **7.08 / 10** | 2 (CI ledger key + claim matrix/PDF receipt) | Borderline (Hold for hotfix) |
| **Post-Round-3 Hotfix** (Current HEAD) | All Round-3 mechanical/framing defects closed & verified | **~7.70 / 10** *(estimated ceiling; capped < 8.0 by intrinsic scientific/resource boundaries)* | **7.08 / 10** *(intrinsic empirical boundary)* | **0** | **Weak Accept** |

---

## 2. Round-1 P0/P1 Findings & Iteration-2 Closure (12/12 Closed)

1. **Eq. (3) degenerate Factor 2 ($\mathbb{P}(C{\to}E\mid A=1, C{\to}E)$):** Fixed to exact chain rule $\mathbb{P}(\mathcal{S}_1\mid x,A=1)\cdot\mathbb{P}(C{\to}E\mid x,\mathcal{S}_1)$; primary asymmetric $R_{\text{F-SD-VGS}}$ vs. strictly antisymmetric signed dual $S$ (`Old-SH FPR@20%` tradeoff) disclosed transparently (`paper/main.tex` Sec. 3.1, 5.1).
2. **Vacuous False-SAFE on forward-only Stage-D streams:** Resolved via non-vacuous real unsafe-upgrade ($H_0$) audit across reversed downgrades ($g\to f$, $\mathbb{E}[\bar{D}_d]>\epsilon=0.05$) and regressing `CORD-v2 T4 TrOCR-INT8`, achieving `0/560` (`0.000`) empirical False-SAFE (`results/ws6_remediation_audit_summary.json`).
3. **Field-IID `CP-AVU` ignoring document clustering & missing union-split $\delta$:** Built `DocumentClusteredCPAVUCertifier` in `core/cp_avu.py` running Waudby-Smith–Ramdas supermartingales on independent document averages $\bar{\tilde{D}}_d\in[-1,+1]$ with $\alpha_{\text{CP}}=0.025+\delta_{\text{bet}}=0.025=0.05$.
4. **Missing Holm-8 tests vs. `ECDF-Only` & `RawConfDiff`:** Executed full `B=2,000` document-clustered Holm-8 bootstrap (`ws6_remediation_audit_summary.json:audit2_stage_d_complete_holm8`).
5. **`BernoulliUpperTest` tiny-$p_0$ supermartingale bug & `tier1_reg` missing $+\eta_{\text{GT}}$:** Fixed `q_floor = min(1e-4, 0.5*p0)` and `m_null = -(epsilon + eta_gt)` in `core/cp_avu.py`, verified in `tests/test_math_invariants.py`.
6. **Mode B data-dependent quantile grid & conditional FOR `n_acc` scaling:** Enforced data-independent `fixed_grid` (`np.linspace(0.05, 0.95, 19)`) and exact `n_acc / deff_ratio` scaling; exposed true `Cal (87 docs) -> Conf` `0.0%` coverage power floor ($N_{\text{doc}}\ge 116$).
7. **Non-anytime-valid `DriftGuard` Z-test & unwired score channel:** Replaced with dual-channel Hoeffding + 4 WSR betting supermartingales (`0.000` stationary FA; honestly reporting `3.0%` shift detection power at $N_{\text{ref}}=100$).
8. **Overclaimed CPU `C3` latency & VLM framing:** Retracted "faster than 3-OCR on CPU" claim (`C3` = `313.8 ms` inc = `4.11×` marginal Tesseract Aux `76.4 ms` for `+0.370 StdAP`); framed `PaddleOCR-VL 0.9B` (`6.36–8.17 s` for 6p) strictly as offline CI.
9. **`.gitattributes` CRLF SHA-256 CI drift:** Added `research/bass_cert_v2/** -text` to `.gitattributes`.
10. **BibTeX author misattributions & placeholders:** Live-verified all 41 entries (`paper/references.bib`, `41/41` cited) against arXiv API & Crossref (fixing `Schumann et al. 2024`, sole-authored `Angelopoulos 2026`, `ECCV 2022` Slossberg, `GateAudit` exact title & `MODERATE` overlap, and citing `ralph2021empirical`).
11. **`CORD-v2` `total.*` taxonomy misclassification:** Fixed `core/contracts.py:classify_field_structure` to map only monetary keys to `structured_no_checksum` (`0` `checksum_invariant` fields on CORD-v2).
12. **Username path leaks:** Removed all personal paths across tracked V2 code, scripts, tests, docs, and workflows (`0` leaks verified by generic regex scanner in `scripts/verify_extended_audit_v2.py`).

---

## 3. Round-2 & Round-3 P0 Findings & Final Closure

| Finding | Source | Exact Fix & Verification |
|---|---|---|
| **MIDV-500 GT-peeking contract tautology** | R2 Role B/C P0 | Demoted Stage-D `MIDV-500/2019` Core 2 explicitly to an **Oracle-Schema Ceiling** (`field01..` anonymous slots, 140/150 Dev frames across 14 active cards). Added a **100% Exogenous-Key `MIDV-2020`** unseen-country transfer (`Dev+Cal` 5 countries $\to$ 5 unseen passport countries, zero GT peeking): exogenous `date` attains `0/1,080` unseen-country defects and saves `7.9%–20.2%` on 3/5 pairs at strictly independent **$N_{\text{phys}}=180$** (`-40.9%` on low-`(0,0)` `PARSeq->TrOCR`, `-58.5%` on tight-margin `T4`; capture-duplicated `N_cap=360` relegated strictly to caveat text), while locked `{date, alphanum_id}` exposes a real `code` (`"A599E"->"AZE"`, `28.0%`) cross-template semantic-shift counterexample. |
| **Prop. 3 field-IID Clopper–Pearson (`0/620`)** | R2 Role B P0 | Replaced with exact **document-level** Clopper–Pearson via stochastic dominance $0\le\bar{V}_d\le W_d=\mathbb{I}\{\bar{V}_d>0\}$ (`core/contracts.py:document_level_eta_gt_upper`, unit-tested under `ICC=1.0` in `tests/test_math_invariants.py`, `38/38` V2 pytest PASS). |
| **Hardcoded username in `verify_extended_audit_v2.py:74`** | R2 Role D/F P0 | Replaced with generic home/user-path regexes scanning `research/bass_cert_v2/`, `scripts/`, `tests/`, `.github/`; verified `0` leaks. |
| **Stale `experiments/replay_all_tables.py`** | R2 Role E P0 | Rewritten to ingest `ws6_remediation_audit_summary.json` and replay finalized Tables 1, 2A, 2B, 3, and Section 5.4 (`EXIT 0`, `max_diff=0.00e+00`). |
| **Odd-page PDF header collision & orphan Page 8** | R2/R3 Role D P0 | Added short running title `\title[BASS-Cert for eKYC Document Pipelines]`, `\clearpage` before `\bibliography`, tightened prose, and parsed UTF-8 `main.log` directly for `build_receipt.json`. |
| **`verify_acceptance_gates_v2.py` `KeyError: 'experiment_id'`** | R3 Role E/F P0 | Fixed ledger line 7 (`"experiment_id"` + `"summary_path"`) and `verify_extended_audit_v2.py:107`; verified `verify_acceptance_gates_v2.py --mode full --strict` exits `0` (`PASS`, `errors: []`). |
| **Broken `CLAIM_TO_EVIDENCE_MATRIX.csv` keys & `20.0%` vs `22.3%`** | R2/R3 Role F P0 | Fixed all 6 dead keys/column/test names in `CLAIM_TO_EVIDENCE_MATRIX.csv`, corrected `main.tex` to `466/2,088 = 22.3%`, removed stale `checksum_invariant: 335` from `ws5_generalization_5axis_summary.json`, and added `Sequence` import to `core/contracts.py:16`. |

---

## 4. Intrinsic Scientific & Resource Boundaries (Why Conservative Scores Remain < 8.0)

Even with **0 remaining P0 defects** and **Weak Accept** readiness for EASE 2027, conservative scores cannot honestly be raised to $\ge 8.0$ without genuinely new scientific work:
1. **Core-1 Regime-II & VLM Boundary:** Optical perturbation probing fails on crisp calibrated STR upgrades (`CRNN->PARSeq`), word-vs-line tokenizer mismatch (`CORD PARSeq->TrOCR`), and generative VLM contextual over-generation (`PaddleOCR-VL 0.9B`, `0/2` wins, `6.36–8.17 s`/crop on RTX 3050 6GB).
2. **Core-2 Finite-Sample & Exchangeability Boundary:** Independent physical-document Clopper–Pearson at $N_{\text{phys}}=180$ yields $\hat{\eta}=0.0203$ (exceeding $0.25\,\epsilon_s=0.0125$, which requires $N_{\text{phys}}\ge 294$), limiting savings to high-`(0,0)` regimes at a `+38%–245%` document-horizon cost; offline Dev gating cannot prevent silent cross-template key repurposing (`code='AZE'`), requiring hybrid `GateAudit`-style online hypergeometric spot-checks.
3. **Multilingual & Sample-Size Resource Ceiling:** Non-Latin validation rests on a single Chinese dataset (`XFUND-ZH T1`, `n_reg=14` after excluding 380 Cyrillic/Greek `MIDV-2020` crops), `TrOCR-INT8` has `n_docs=8` with `max_new_tokens=20`, Mode B has `N_cal=87 < 116`, and DriftGuard has `N_ref=100`.
