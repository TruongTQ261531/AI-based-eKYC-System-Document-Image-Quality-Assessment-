# G13.10 — Scientific Signal Recovery & Contribution Validation · 7 December 2026

**Disposition · `CONDITIONAL_GO` (`GO_CORE_ONLY` technical path; `NO_MANUSCRIPT_INTEGRATION_YET`).** On an independent, unexposed 30-ID / 60-capture MIDV-2020 development panel, the isolated domain-compatible binding adapter (`field_adapter.py`) raised critical-field accuracy from `1/160 (0.6%)` to `124/160 (77.5%)` (`+76.875 pp`), closely matching cached 20-ID re-evaluation (`0/108 -> 85/108 = 78.7%`). The pipeline escapes the floor effect and exposes genuine scan-to-photo regressions (`6/65 = 9.2%`), gate blind spots (`quality` `20/59 = 33.9%` risk; `confidence` `2/19 = 10.5%` risk; `schema` `1/40 = 2.5%` risk), and bidirectional GT-quad oracle recoverability (`+2 / -5`, `1` newly harmful `combined` pass). However, `predicted combined` coverage (`8/60 = 13.3%`) fell slightly short of the pre-registered `15.0%` (`9/60`) threshold due to strict `mrz` (`2/24`) + `confidence` (`19/60`) intersection, `same_wrong` agreement was `0/80`, and the Vintern comparator remains unviable (`1/108`, core-only fallback). Confirmatory execution (`G14`) is conditional on PI acceptance of core-only single-benchmark scope (without C3) or addition of a second viable reader architecture.

## 1. G13.10-B/C — Cached 20-ID / 40-capture ablations (`modular_2079243aed8e`)

All configurations ran deterministically on the exact same frozen OCR tokens (`98/108` exact standalone tokens present), confidences, predicted geometry, and scoring rules (`cached_recovery_aggregate.json`).

| Configuration | Scan | Photo | Overall | Binding / 98 tokens | Schema cov (risk) | Combined cov (risk) | Role conf / wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `original` (`layout_kie`) | 0/54 | 0/54 | 0/108 (0.0%) | 0/98 (0.0%) | 0/40 (undef) | 0/40 (undef) | 0 / 4 |
| `date_compat` (dates only) | 0/54 | 0/54 | 0/108 (0.0%) | 0/98 (0.0%) | 0/40 (undef) | 0/40 (undef) | 0 / 4 |
| `role_binding` (labels+MRZ+2D, legacy dates) | 20/54 | 13/54 | 33/108 (30.6%) | 33/98 (33.7%) | 10/40 (0/10) | 4/40 (0/4) | 0 / 0 |
| `combined_strict` (B+C, abstains if unlabelled) | 30/54 | 23/54 | 53/108 (49.1%) | 53/98 (54.1%) | 17/40 (0/17) | 6/40 (0/6) | 0 / 0 |
| `combined_domain` (+ 3-date & unique non-PIN ID) | 45/54 | 40/54 | 85/108 (78.7%) | 85/98 (86.7%) | 27/40 (0/27) | 10/40 (0/10) | 0 / 0 |

Key mechanistic findings from G13.10-B/C:
- Fixing date formats alone (`date_compat`) yields `0/108` because `layout_kie.known_prefix()` used start-of-string `re.match()` (missing bilingual `/`-separated headers) and lacked multilingual aliases.
- OCR bounding-box vertical bleed (`3–7 px` overlap between label and value boxes below) caused cross-column date swapping until resolved by center-ordering (`cy_v > cy_l + 0.25*lh`) in one bounded correction cycle prior to freezing G13.10-D.
- On `combined_domain`, photo-minus-scan delta is `-9.26 pp`, `scan -> photo` regressions are `5/45 (11.1%)`, `confidence` gate (`16/40`) passes `4/16 (25.0%)` erroneous captures vs `16/16 (100%)` for `original`, and `two_capture_agreement` accepts `3/20 (15%)` IDs (`0/3` harmful).

## 2. G13.10-D — Independent 30-ID / 60-capture panel (`dev_modular_15a73ae74a63`)

- **Exposure & data audit** ([exposure_audit.py](exposure_audit.py), [exposure_audit.json](exposure_audit.json)): `192` of `1,000` MIDV-2020 IDs were previously exposed across checked local manifests and JPG caches (`808` unexposed). `acquire_dev_panel.py` selected `30` unexposed IDs (`3` per type × `10` types, `0` overlap with the `192` exposed IDs), leaving `778` untouched candidates. Physical joins passed `30/30` TAR headers/sizes and `29/30` portrait patch correlations (`1` `srb_passport` photo had specular `highlight` glare).
- **Publisher defect & attrition**: `0` IDs dropped (`30/30` preserved). One `lva_passport` template in `templates.tar` (`1/1,000` across MIDV-2020) lacks a `number` region annotation; `dob` and `expiry_date` remained eligible, giving `80` eligible field pairs (`160` field observations) across `30` IDs / `60` captures.
- **Frozen protocol** ([G13_10_D_PROTOCOL.md](G13_10_D_PROTOCOL.md)): `field_adapter.py` (`5b7f5293e14f9cfd582aa220ca14953282601e09e47f59225e82ef490eace7c6`), `pilot.py`, `score.py`, and `pilot_analysis.py` were locked prior to acquisition and inference and never altered after viewing outcomes.

### Paired accuracy, regressions, and oracle recoverability (`dev_recovery_aggregate.json`)

| Arm (same 60 captures) | Scan | Photo | Overall | Photo−Scan (95% CI) | S→P reg | P→S reg | Same wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `predicted_original` | 1/80 (1.2%) | 0/80 (0.0%) | 1/160 (0.6%) | −1.25 pp [−3.75, 0.00] | 1/1 | 0/0 | 0/80 |
| `predicted_combined_strict` | 42/80 (52.5%) | 40/80 (50.0%) | 82/160 (51.2%) | −2.50 pp [−6.33, +1.28] | 4/42 | 2/40 | 0/80 |
| `predicted_combined_domain` | 65/80 (81.2%) | 59/80 (73.8%) | 124/160 (77.5%) | −7.50 pp [−12.50, −3.70] | 6/65 (9.2%) | 0/59 | 0/80 |
| `oracle_combined_domain` | 65/80 (81.2%) | 56/80 (70.0%) | 121/160 (75.6%) | −11.25 pp [−20.00, −3.75] | 10/65 (15.4%) | 1/56 (1.8%) | 0/80 |

- Standalone exact OCR tokens available: `72/80` scan + `67/80` photo (`139/160 = 86.9%`); `combined_domain` bound `124/139 (89.2%)`.
- `combined_domain` vs `original`: `123/159 (77.4%)` error-to-correct fixes, `0/1` regressions (`+76.875 pp`).
- `oracle` vs `predicted` (`combined_domain`): bidirectional transitions of `2/36 (5.6%)` fixes and `5/124 (4.0%)` regressions (net `-1.875 pp`), plus `1` newly harmful `combined`-gate capture (`fin_id` scan `id_number` `wrong_value` passing all gates).
- Document-level paired error counts (`scan_err, photo_err`): `17` `(False, False)`, `5` `(False, True)` (`16.7%` scan-ok/photo-err discordance), `0` `(True, False)`, `8` `(True, True)`. All `5` photo regressions passed `quality`, `1/5` passed `confidence`, and `1/5` passed `schema`.

### Standard gate baselines and two-capture diagnostic (`predicted_combined_domain` vs `oracle`)

| Gate / policy | Coverage | Error-cond false pass | Accepted capture risk | ID-level harmful pass |
| --- | ---: | ---: | ---: | ---: |
| Single: `quality` (`predicted`) | 59/60 (98.3%) | 20/21 (95.2%) | 20/59 (33.9%) | — |
| Single: `confidence` (`predicted`) | 19/60 (31.7%) | 2/21 (9.5%) | 2/19 (10.5%) | — |
| Single: `schema` (`predicted`) | 40/60 (66.7%) | 1/21 (4.8%) | 1/40 (2.5%) | — |
| Single: `mrz` (`predicted`, TD3 only) | 2/24 (8.3%) | 0/1 (0.0%) | 0/2 (0.0%) | — |
| Single: `combined` (`predicted`) | 8/60 (13.3%) | 0/21 (0.0%) | 0/8 (0.0%) | 0/30 (0.0%) |
| Single: `combined` (`oracle`) | 12/60 (20.0%) | 1/21 (4.8%) | 1/12 (8.3%) | 1/30 (3.3%) |
| Two-capture: `combined + agreement` (`predicted`) | 2/30 IDs (6.7%) | — | 0/2 IDs (0.0%) | 0/30 IDs (0.0%) |

- Matched `confidence` budget (`19/60 = 31.7%` coverage): `original` `19/19 (100%)` risk vs `combined_domain` `2/19 (10.5%)` risk.
- Risk–coverage curve (`predicted_combined_domain`, `AURC = 0.187`): risk rises monotonically from `1/12 (8.3%)` at `20%` coverage to `2/20 (10.0%)` at `33%`, `7/30 (23.3%)` at `50%`, `10/40 (25.0%)` at `67%`, and `21/60 (35.0%)` at `100%` (`oracle` `AURC = 0.222`).

## 3. G13.10-E/F — Statistical sizing, novelty boundary, and scientific gates

- **Sizing on remaining `778` untouched MIDV-2020 IDs** ([dev_signal_analysis.json](dev_signal_analysis.json)):
  - At the observed `16.7%` vs `0.0%` ID-level scan/photo discordance, `N = 200` already yields `>99.9%` exact McNemar power.
  - At the observed `1.7%` (`1/60`) schema harmful-pass prevalence, `N = 384` gives `2.68 pp` expected 95% Wilson CI width (`1.84 pp` at `N = 778`).
- **Scientific gates**:
  - `GO_DATA`: **CONDITIONAL** (`30` independent IDs verified, `778` untouched; vendor exposure `UNKNOWN`, 10 synthetic templates, 1 missing author `number` annotation).
  - `GO_SIGNAL`: **PASS** (`77.5%` accuracy, `-7.50 pp` paired delta, `9.2%` field regression, `16.7%` ID discordance).
  - `GO_GATE`: **PARTIAL** (Single-gate blind spots & `AURC = 0.187` observed; `predicted combined` coverage `8/60 = 13.3%` missed the `15.0%` target with `0/8` errors due to strict `mrz`/`confidence`).
  - `GO_COMPARATOR`: **FAIL** (Core-only fallback; Vintern unviable at `1/108`).
  - `GO_DIAGNOSTIC`: **PASS** (Bidirectional oracle transitions `+2 / -5` and `1` newly harmful `combined` pass).
  - `GO_STATISTICS`: **PASS for RQ1 & single-gate RQ2; CONDITIONAL for rare `combined`/`same_wrong` events**.
  - `GO_NOVELTY`: **PARTIAL_AT_RISK** (Core-only single-benchmark empirical evidence without `C3` or `same_wrong` silent failures).
- **Decision**: **`CONDITIONAL_GO`** (`GO_CORE_ONLY` technical path ready for `N >= 384` confirmatory evaluation ONLY if the PI approves core-only scope without `C3` or integrates one domain-compatible second reader architecture before `G14`). Do not integrate into the manuscript until `G14` scope is approved.
