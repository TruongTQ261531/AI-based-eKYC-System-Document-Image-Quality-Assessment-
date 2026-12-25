# G13.11 — Independent Audit, Statistical Correction, Lineage & MRZ Ablation · 8 December 2026

**Scope · G13.11-A through G13.11-D verification for independent review.** Zero new OCR/VLM runs, zero model downloads, and zero modifications to frozen `field_adapter.py`, `pilot.py`, `score.py`, `pilot_analysis.py`, or archived G13/G11/G12 evidence.

## 1. G13.11-A — Independent empirical audit ([audit_g13_11.py](audit_g13_11.py) · [g13_11_audit_aggregate.json](g13_11_audit_aggregate.json))

- **Cryptographic & parity checks**: All four frozen G13.10-D hashes match `G13_10_D_PROTOCOL.md`; `40/40` cached pilot images/checkpoints (`modular_2079243aed8e`) and `60/60` independent dev images + `120/120` checkpoints (`dev_modular_15a73ae74a63`) pass SHA-256 verification. Independent recomputation matches committed `cached_recovery_aggregate.json` and `dev_recovery_aggregate.json` exactly.
- **Leakage & determinism**: `field_adapter.extract_fields` takes `(tokens, mode)` only (`0` GT/type/ID inputs) and achieves `100/100` token-order permutation invariance across all cached + dev captures.
- **Condition diversity & error anatomy**: Unlike the 20-ID pilot (`projective_distortions: 10, table: 10`), the 30-ID dev panel spans 5 camera conditions (`low_lighting: 10, projective_distortions: 9, cloth: 6, table: 3, highlight: 2`), with `upright_turns == 0` across all `60/60` quads. All `3/3` `wrong_value` events (`1` predicted photo, `1` oracle photo, `1` oracle scan — the latter passing `combined`) occurred on `fin_id` `id_number` where `combined_strict` returned `"missing"` and `combined_domain`'s unique-7–10-char fallback selected an OCR-corrupted token (`same_type_token_exact_present = false`). Tight `author_rectify` cropping vs `FastViT` `completion` padding caused `5` oracle regressions (`2` fixes) on `fin_id`/`est_id`/`alb_id`.

## 2. G13.11-B — Statistical methodology correction ([stats_correction.py](stats_correction.py) · [g13_11_stats_aggregate.json](g13_11_stats_aggregate.json))

- **Within-ID clustering (`M = 60` captures across `N = 30` IDs)**: Naive `M = 60` binomial CIs understate variance due to intra-ID correlation (`ICC`):
  - `capture_any_field_error` (`21/60 = 35.0%`): `DEFF = 1.69`, `ICC = 0.69`, `N_eff = 35.5`, cluster $t$-CI `[18.6%, 51.4%]` (vs naive Wilson `[24.2%, 47.6%]`).
  - `schema_accepted` (`40/60 = 66.7%`): `DEFF = 1.76`, `ICC = 0.76`, `N_eff = 34.1`, cluster $t$-CI `[50.2%, 83.2%]`.
  - `combined_accepted` (`8/60 = 13.3%`): `DEFF = 1.47`, `ICC = 0.47`, `N_eff = 40.8`, cluster $t$-CI `[2.4%, 24.2%]`.
- **Independent ID-level inference (`N = 30`)**:
  - `scan` doc-level all-correct: `22/30` (`73.3%`, exact 95% `[54.1%, 87.7%]`); `photo`: `17/30` (`56.7%`, `[37.4%, 74.5%]`).
  - ID-level capture discordance (`n01=5, n10=0`): difference `+16.7%`, Newcombe paired 95% CI `[+3.3%, +29.3%]`, exact two-sided McNemar **`p = 0.0625`** (`> 0.05` at `N = 30`).
  - `oracle` vs `predicted` ID-level transitions: `0` improved IDs vs `0` degraded IDs (`p = 1.0`).
- **Stratified cluster ratio CI (correcting discrete `n_h = 3` percentile bootstrap)**:
  - `predicted_combined_domain`: `-7.50 pp`, Cochran stratified `SE = 2.80 pp` (`df = 20`) → `95%` $t$-CI **`[-13.33, -1.67] pp`** (vs G13.10 discrete bootstrap `[-12.50, -3.70]`).
  - `oracle_combined_domain`: `-11.25 pp`, `SE = 5.00 pp` (`df = 20`) → `95%` $t$-CI **`[-21.68, -0.82] pp`**.
- **Selective risk (`AURC`)**: `predicted` `AURC = 0.187` (cluster 95% `[0.134, 0.242]`), `optimal = 0.073`, `E-AURC = 0.114`, `random = 0.350`, `random - AURC = +0.163` (`95%` `[0.107, 0.215]`, `p_beats_random = 1.000`). `oracle - predicted AURC = +0.035` (`[-0.031, +0.114]`).
- **Corrected confirmatory sizing (`max 778` untouched IDs)**: Clamped `mcnemar_power` and Bayesian predictive assurance over the `(5, 0)/30` pilot posterior give `96.3%` power at `N = 384` even under a conservative `(0.08, 0.02)` reverse-discordance scenario (`97.7%` assurance at `N = 500`); ID-level schema harmful-pass (`1/30 = 3.3%`) Wilson width is `3.66 pp` at `N = 384` (`2.91 pp` at `N = 600`).

## 3. G13.11-C — Exposure & dataset lineage audit ([lineage_audit.py](lineage_audit.py) · [g13_11_lineage_aggregate.json](g13_11_lineage_aggregate.json))

- Exhaustive scan of `314` JSON/JSONL/CSV artifacts across `research/data`, `research/results`, and `research/evidence_contract` (plus `192` local cached JPGs) independently matches the historical `master_01/lineage.json` inventory: **`192` exposed IDs**, **`30` G13.10-D dev IDs (`0/30` overlap with all `192` exposed IDs and `0/30` with `recovery_v4` threshold calibration)**, and **`778` untouched MIDV-2020 IDs** (`76–79` per type, preserving all `8` camera conditions).
- Full `1,000`-template/scan/photo metadata check confirms `2,699/2,700` eligible field pairs, `1,000/1,000` scan & photo `doc_quad`s, `0` date errors, and `missing_number:lva_passport = 1` as the sole archive defect. Upstream pretraining exposure of `FastViT-SA24` and `RapidOCR` remains `UNKNOWN`.

## 4. G13.11-D — MRZ extraction & verification independence ablation ([mrz_ablation.py](mrz_ablation.py) · [g13_11_mrz_ablation_aggregate.json](g13_11_mrz_ablation_aggregate.json))

| Panel & extraction mode | Overall acc | S→P reg | `schema` cov (harm) | `mrz_strict_2line` | `mrz_line2_cd` | `viz_mrz_cross` | `combined` | `combined_cross_zone` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Cached 20-ID** `viz_only` | 81/108 (75.0%) | 5/43 | 23/40 (0/23) | 4/16 (3/4) | 14/16 (4/14) | 10/16 (0/10) | 7/40 (0/7) | 9/40 (0/9) |
| **Cached 20-ID** `mrz_assisted` | 85/108 (78.7%) | 5/45 | 27/40 (0/27) | 4/16 (0/4) | 14/16 (0/14) | 10/16 (0/10) | 10/40 (0/10) | 9/40 (0/9) |
| **Cached 20-ID** `mrz_only` | 34/108 (31.5%) | 6/20 | 14/40 (0/14) | 4/16 (0/4) | 14/16 (0/14) | 10/16 (0/10) | 4/40 (0/4) | 3/40 (0/3) |
| **Dev 30-ID** `viz_only` | 117/160 (73.1%) | 7/62 | 33/60 (1/33) | 2/24 (1/2) | 22/24 (7/22) | 15/24 (0/15) | 8/60 (0/8) | 14/60 (0/14) |
| **Dev 30-ID** `mrz_assisted` | 124/160 (77.5%) | 6/65 | 40/60 (1/40) | 2/24 (0/2) | 22/24 (0/22) | 15/24 (0/15) | 8/60 (0/8) | 14/60 (0/14) |
| **Dev 30-ID** `mrz_only` | 52/160 (32.5%) | 6/29 | 22/60 (0/22) | 2/24 (0/2) | 22/24 (0/22) | 15/24 (0/15) | 1/60 (0/1) | 7/60 (0/7) |

Key findings:
1. **`viz_only` escapes floor independently of MRZ**: `75.0%` cached (`-9.26 pp`), `73.1%` independent dev (`-8.75 pp`, `7/62 = 11.3%` S→P regressions), vs `31.5%`/`32.5%` for `mrz_only`.
2. **Line-1 coupling caused the `13.3%` `combined` coverage bottleneck**: `mrz_strict_2line` rejected `20/24` dev TD3 passports (`8.3%` cov) purely on Line-1 name OCR noise even though `mrz_line2_cd` passed `22/24` (`91.7%`).
3. **`viz_mrz_cross_check` restores independent verification**: Checking `viz_only` agreement against valid TD3 Line 2 raises combined dev coverage from `8/60 (13.3%)` to **`14/60 (23.3%)`** (`0/14` errors; `0/15` TD3 errors vs `7/22` false passes for `mrz_line2_cd` alone under `viz_only`).

## 5. Remaining blockers (for independent review before G14)

1. **Single-architecture comparator gap (`C3 = UNSUPPORTED`)**: Core-only pipeline only; no second domain-compatible reader architecture yet evaluated.
2. **Sparse silent-value errors (`same_wrong = 0/80`)**: Strict abstention converts most capture degradation into `missing`/`abstained` rather than shared wrong values, limiting metamorphic-consistency contrast unless another reader or operating point is qualified.
3. **Confirmatory operating-point choice**: Lock whether G14 evaluates `viz_only + viz_mrz_cross_check` (strict extraction/verification independence, `23.3%` combined dev coverage) or `mrz_assisted` (`combined_line2_mrz` `28.3%` cov), and finalize `N >= 384` allocation from the `778` untouched MIDV-2020 IDs.
