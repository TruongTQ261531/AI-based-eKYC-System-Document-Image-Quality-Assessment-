# Baseline Comparison Report (3-Suite Confirmatory & Prospective Validation)

**Source Artifact:** `research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json`  
**SHA-256:** `4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a`  
**Methodology Lock:** `SCIENTIFIC_METHOD_SPECIFICATION.md` v2.0 (Stage G Remediated Final)  
**Statistical Engine:** Exact uniform-permutation tie-averaged AUROC / AURC / PR-AUC; 5,000 paired cluster-bootstrap draws (`seed=20261215`, Phipson-Smyth `(1+c)/(B+1)` floor `min p = 0.0004`, strict `k >= 10` minority-cluster suppression, 954/954 tests Holm-Bonferroni & BH-FDR adjusted).

---

## 1. Executive Summary & Regime Stratification

Across **3,144 held-out identity-document field crops** (`750` `M519-TEST`, `750` prospectively pre-locked `M519-PROSP`, `1,644` `M20-CONF` runtime crops including `1,492` shared detections) plus **720 full paired physical-ID captures**, evaluated on **5 heterogeneous OCR engines spanning 3 distinct architectures** (`PP-OCRv4`, `PP-OCRv5`, `PP-OCRv6` CTC/SVTR ONNX; `EasyOCR` ResNet+BiLSTM PyTorch; `Tesseract v5.5` LSTM C++), our comparative evaluation establishes a strict **Two-Regime Law** rather than universal superiority:

1. **Regime I — Degraded Mobile / Real-World Video Captures (`M519-TEST` & Prospective `M519-PROSP`, 33 active unseen templates of 35):**
   - **Strictly Non-Transductive `Streaming CODH-Hybrid` (DEV-fitted ECDF):** Beats `Native Conf` on **5/5 engines** on prospective `M519-PROSP` in **both AUROC ($p_H \le 0.0048$) and exact tie-averaged AURC ($p_H \le 0.0212$)** for both fast `T=2` and full `T=4` budgets. Beats in-version supervised `MSCE-GBDT` (`B4b`) on 4/5 engines (Holm-sig on `rapid_v5`, `pp_v6`, `tesseract_v5`, $p_H \le 0.0120$).
   - **Confidence-Free `NA-CODH` vs Compute-Matched Fixed Grids (`H6`, Prospective `M519-PROSP`):** Fast `T=2 NA-CODH` (`6+1` probes) beats equal-budget `Fixed-Grid6-Exact` on **5/5** engines (`3/5` Holm-sig: `EasyOCR +4.67 pp p_H=0.0020`, `Tesseract +1.74 pp p_H=0.0304`, `pp_v6 +1.38 pp p_H=0.0304`; `rapid_v5 +1.26 pp p=0.0308, p_H=0.0616`; `rapid_v4 +1.12 pp p_H=0.1652`) and beats `Fixed-Grid6-Sim` on **5/5** (`4/5` Holm-sig $p_H \le 0.0040$). Full `T=4 NA-CODH` (`12+1` probes) beats `Fixed-Grid12-Sim` on **5/5** (`5/5` Holm-sig $p_H \le 0.0164$) and beats `Fixed-Grid12-Exact` on **4/5** point estimates (`2/5` Holm-sig: `EasyOCR +2.01 pp p_H=0.0020`, `rapid_v5 +0.64 pp p_H=0.0144`; ties `rapid_v4 -0.02 pp` with $32\times$ lower max tie-mass `0.001 vs 0.032`; n.s. on `pp_v6 +0.37 pp` & `Tesseract +0.83 pp, p_H=0.2927`).
   - **Confidence-Free `NA-CODH` vs `NA-Fixed-TTA` & Classical DIQA:** Crushes whole-card `MobileNetV3` (`+40.8 to +50.4 pp`, $p_H=0.0020$) and field-level `Tenengrad` (`+10.0 to +14.8 pp`, $p_H=0.0020$) on 5/5 engines across both mobile suites; crushes `NA-Fixed-TTA` on CTC/SVTR (`+2.0 to +8.5 pp`, slashing max tie-mass from `49.2%–63.9%` to `0.1%`), while tying `NA-Fixed-TTA` on `EasyOCR` and `Tesseract` ($p_H \ge 0.80$).
2. **Regime II — Clean Studio Captures (`M20-CONF` Shared `1,492` & All `1,644`, 319–328 IDs):**
   - **Negative Reversal Transparently Confirmed:** On clean studio crops (`v5/v6` accuracy `98.7%–98.8%` shared, `97.0%–97.6%` all), **`NA-CODH` loses to `Native Conf`** on `rapid_v5` (`-15.6 pp` shared / `-5.9 pp` all), `pp_v6` (`-22.7 pp, p_H=0.0040` shared / `-11.2 pp, p_H=0.0020` all), and `tesseract_v5` (`-3.6 pp` shared / `-2.4 pp` all), and loses to `NA-Fixed-TTA` on 5/5 engines. Only on `EasyOCR` does `Streaming Hybrid T=4` beat `Native Conf` significantly (`+6.18 pp` shared, `+4.73 pp` all, $p_H=0.0020$).
   - **Capture-Level Control (`all_720`):** Once controlled for zero-probe required-field presence (`zero_probe_all_present`: `0.9682`/`0.9769`; `presence_x_doc_conf`: `0.9649`/`0.9795`), `cap_min_na_codh` (`0.9711`/`0.9774`) yields **no significant gain** ($p=0.285/0.766$).

---

## 2. Suite 3 (`M519-PROSP`, 100% Prospective Pre-Locked, $n=750$, 33 Active Templates)

### Table 2.1 — Field-Level Failure Prediction (AUROC ↑ / Exact Tie-Averaged AURC ↓)

| Reader (Acc) | `B0` MobileNet | `B1b` Tenengrad | `B2` Native Conf | `B3c` NA-TTA (tie) | `Grid6-Ex` | `Grid6-Sim` | `Grid12-Ex` (tie) | `Grid12-Sim` | `B4b` GBDT (in-ver) | `NA-CODH T2` | `NA-CODH T4` | `Hybrid-Str T2` | `Hybrid-Str T4` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `rapid_v4` (39.2%) | 0.4822 / .5743 | 0.8084 / .3889 | 0.8696 / .3677 | 0.8763 / .3666 (.497) | 0.9136 / .3141 | 0.9096 / .3105 | 0.9327 / .2964 (.032) | 0.9007 / .3207 | 0.9132 / .3076 | 0.9248 / .3164 | **0.9325 / .3013** | 0.9095 / .3339 | 0.9128 / .3217 |
| `rapid_v5` (48.0%) | 0.4903 / .4866 | 0.8307 / .3041 | 0.9565 / .1975 | 0.9481 / .2174 (.492) | 0.9532 / .1989 | 0.9406 / .2053 | 0.9616 / .1949 (.037) | 0.9440 / .2057 | 0.9510 / .2040 | 0.9658 / .1910 | 0.9680 / .1886 | **0.9707 / .1870** | 0.9703 / .1875 |
| `pp_v6` (55.1%) | 0.4675 / .4214 | 0.8443 / .2172 | 0.9411 / .1529 | 0.8820 / .2155 (.605) | 0.9411 / .1616 | 0.9347 / .1661 | 0.9554 / .1586 (.003) | 0.9330 / .1710 | 0.9349 / .1561 | 0.9549 / .1585 | 0.9591 / .1584 | 0.9635 / .1394 | **0.9639 / .1399** |
| `easyocr` (17.5%) | 0.4549 / .8071 | 0.8303 / .6849 | 0.9641 / .5528 | 0.9586 / .5687 (.104) | 0.9096 / .5964 | 0.9336 / .5924 | 0.9391 / .5848 (.004) | 0.9328 / .5972 | 0.9654 / .5525 | 0.9563 / .5761 | 0.9592 / .5744 | 0.9723 / .5438 | **0.9741 / .5423** |
| `tesseract` (23.1%) | 0.5411 / .7025 | 0.8110 / .6132 | 0.9363 / .4744 | 0.9580 / .4713 (.128) | 0.9264 / .4874 | 0.9022 / .5189 | 0.9505 / .4710 (.001) | 0.9081 / .5144 | 0.9506 / .4716 | 0.9438 / .4842 | 0.9587 / .4668 | 0.9596 / .4638 | **0.9635 / .4595** |

*Key Holm-Adjusted Prospective Contrasts (`M519-PROSP`, 33 clusters):*
- **`Hybrid-Str T4` vs `Native Conf`:** **5/5 Holm-sig in BOTH AUROC & AURC**: `v4 +4.32 pp / -0.0460 (p_H=0.0020/0.0020)`, `v5 +1.39 pp / -0.0100 (p_H=0.0020/0.0048)`, `v6 +2.28 pp / -0.0130 (p_H=0.0020/0.0212)`, `easyocr +1.00 pp / -0.0105 (p_H=0.0020/0.0020)`, `tesseract +2.72 pp / -0.0149 (p_H=0.0020/0.0020)`.
- **`NA-CODH T2` vs `Grid6-Ex` (`H6`):** `easyocr +4.67 pp (p_H=0.0020)`, `tesseract +1.74 pp (p_H=0.0304)`, `pp_v6 +1.38 pp (p_H=0.0304)`, `rapid_v5 +1.26 pp (p=0.0308, p_H=0.0616)`, `rapid_v4 +1.12 pp (p_H=0.1652)`.
- **`NA-CODH T4` vs `Grid12-Ex` (`H6`):** `easyocr +2.01 pp (p_H=0.0020, AURC -0.0104 p_H=0.0020)`, `rapid_v5 +0.64 pp (p_H=0.0144, AURC -0.0063 p_H=0.0048)`, `tesseract +0.83 pp (p_H=0.2927)`, `pp_v6 +0.37 pp (p_H=0.2927)`, `rapid_v4 -0.02 pp (p_H=0.9790)`.
- **`NA-CODH T4` vs `Grid12-Sim` (`H6`):** **5/5 Holm-sig**: `+2.39 to +5.06 pp` ($p_H \le 0.0164$).
- **High-Confidence Error Detection (`hc_na_t4_vs_conf`, `c >= 0.85`):** `rapid_v4 +15.26 pp (p_H=0.0016)`, `pp_v6 +5.86 pp (p_H=0.0348)`, `rapid_v5 +4.19 pp (p_H=0.1504)`, `tesseract -0.67 pp (p_H=0.9966)`, `easyocr` suppressed ($k=7<10$).

---

## 3. Suite 1 (`M519-TEST`, $n=750$, 33 Active Templates)

*(Governance disclosure: Raw `AB-CODH+` failed pre-registered H1 on `EasyOCR`/`Tesseract` on `M519-TEST` due to constant-canvas fixed points; binary `NA-CODH` was formulated post-diagnosis, confirmed on DEV, and prospectively locked before `M519-PROSP`.)*

| Reader (Acc) | `B0` MobileNet | `B1b` Tenengrad | `B2` Native Conf | `B3c` NA-TTA (tie) | `B4b` GBDT | `Raw AB-CODH` | `NA-CODH T2` | `NA-CODH T4` | `Hybrid-Str T2` | `Hybrid-Str T4` | `Hybrid-T4 vs Conf` ($p_H$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `rapid_v4` (38.3%) | 0.4963 / .5941 | 0.7863 / .4227 | 0.8544 / .3883 | 0.8405 / .4064 (.503) | 0.9003 / .3300 | 0.9250 / .3063 | 0.9152 / .3171 | **0.9250 / .3063** | 0.8992 / .3324 | 0.9028 / .3296 | +4.84 pp (0.0020) |
| `rapid_v5` (49.1%) | 0.5109 / .4672 | 0.8410 / .2805 | 0.9509 / .1952 | 0.9128 / .2380 (.523) | 0.9453 / .2006 | 0.9545 / .1973 | 0.9554 / .1907 | 0.9545 / .1973 | **0.9626 / .1838** | 0.9619 / .1848 | +1.09 pp (0.0712) |
| `pp_v6` (56.5%) | 0.4952 / .4027 | 0.8366 / .2181 | 0.9266 / .1516 | 0.8630 / .2188 (.639) | 0.9249 / .1517 | 0.9369 / .1459 | 0.9347 / .1453 | 0.9369 / .1459 | **0.9472 / .1377** | 0.9464 / .1389 | +1.98 pp (0.0204) |
| `easyocr` (16.0%) | 0.4766 / .8427 | 0.8179 / .7075 | 0.9549 / .5864 | 0.9504 / .5929 (.093) | 0.9556 / .5881 | 0.9053 / .6758 | 0.9477 / .5976 | 0.9481 / .5991 | 0.9633 / .5813 | **0.9640 / .5803** | +0.91 pp (0.0712) |
| `tesseract` (23.1%) | 0.5337 / .7317 | 0.8045 / .6162 | 0.9298 / .4800 | 0.9360 / .4950 (.125) | 0.9441 / .4762 | 0.8977 / .5746 | 0.9299 / .5059 | 0.9416 / .4961 | 0.9491 / .4716 | **0.9513 / .4686** | +2.14 pp (0.0020) |

---

## 4. Suite 2 (`M20-CONF`, Clean Studio Regime II — Shared `1,492` & All `1,644` Crops)

### Table 4.1 — Field-Level Studio Reversal (AUROC ↑ / AURC ↓)

| Reader | Partition (Acc, Clusters) | `B2` Native Conf | `B3c` NA-TTA | `B4b` GBDT | `NA-CODH T2` | `NA-CODH T4` | `Hybrid-Str T4` | `NA-T4 vs Conf` AUC ($p_H$) | `Hybrid-T4 vs Conf` AUC ($p_H$) |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `rapid_v4` | Shared (`90.9%`, 319) | 0.5567 / .0983 | 0.7046 / .0557 | **0.9721 / .0073** | 0.6841 / .0546 | 0.5932 / .0848 | 0.5440 / .1096 | +3.66 pp (0.1376) | -1.27 pp (0.5495) |
| `rapid_v4` | All-1644 (`89.2%`, 328) | 0.6247 / .0967 | 0.7385 / .0596 | **0.9725 / .0095** | 0.7294 / .0563 | 0.6503 / .0870 | 0.6150 / .1075 | +2.56 pp (0.4223) | -0.97 pp (1.0000) |
| `rapid_v5` | Shared (`98.7%`, 319) | **0.8824 / .0030** | 0.8420 / .0043 | 0.8519 / .0031 | 0.7351 / .0100 | 0.7267 / .0116 | 0.8220 / .0064 | -15.57 pp (0.0544) | -6.04 pp (0.2316) |
| `rapid_v5` | All-1644 (`97.0%`, 328) | **0.9399 / .0035** | 0.9041 / .0062 | 0.9216 / .0039 | 0.8849 / .0098 | 0.8808 / .0111 | 0.9230 / .0064 | -5.91 pp (0.1760) | -1.69 pp (1.0000) |
| `pp_v6` | Shared (`98.8%`, 319) | 0.8614 / .0030 | 0.7421 / .0062 | **0.9351 / .0010** | 0.5250 / .0147 | 0.6341 / .0112 | 0.7641 / .0067 | **-22.73 pp (0.0040)** | -9.72 pp (0.1264) |
| `pp_v6` | All-1644 (`97.6%`, 328) | 0.9266 / .0032 | 0.8556 / .0072 | **0.9565 / .0015** | 0.7604 / .0144 | 0.8149 / .0110 | 0.8848 / .0065 | **-11.17 pp (0.0020)** | -4.18 pp (0.1616) |
| `easyocr` | Shared (`77.7%`, 319) | 0.7277 / .1075 | 0.7842 / .1115 | **0.8933 / .0612** | 0.7106 / .1467 | 0.7612 / .1202 | 0.7895 / .0984 | +3.35 pp (0.1304) | **+6.18 pp (0.0020)** |
| `easyocr` | All-1644 (`75.0%`, 328) | 0.7597 / .1127 | 0.8148 / .1152 | **0.8933 / .0721** | 0.7241 / .1631 | 0.7691 / .1361 | 0.8071 / .1048 | +0.93 pp (0.5783) | **+4.73 pp (0.0020)** |
| `tesseract` | Shared (`85.3%`, 319) | 0.9231 / .0306 | 0.9196 / .0300 | 0.9135 / .0370 | 0.8651 / .0481 | 0.8869 / .0475 | **0.9239 / .0352** | -3.62 pp (0.0612) | +0.09 pp (0.8770) |
| `tesseract` | All-1644 (`83.8%`, 328) | 0.9275 / .0331 | 0.9287 / .0322 | 0.9227 / .0381 | 0.8848 / .0485 | 0.9040 / .0476 | **0.9335 / .0365** | -2.36 pp (0.2256) | +0.59 pp (1.0000) |

### Table 4.2 — M20 Capture-Level Apples-to-Apples Control (`all_720` Captures, 360 Physical IDs)

| Reader (Capture Acc) | `ungated_doc_conf` | `MobileNetV3` | `zero_probe_all_present` | `presence_x_doc_conf` | `cap_min_na_codh` | `cap_min_na_tta` | `cap_min_na_codh` vs `presence_x_doc_conf` |
|---|---:|---:|---:|---:|---:|---:|---|
| `pp-v6-medium` (`69.4%`) | 0.7476 / .2082 | 0.6157 | 0.9682 / .0717 | 0.9649 / .0743 | 0.9711 / .0705 | 0.9734 / .0686 | +0.62 pp ($p=0.285$, $p_H=0.569$) — **n.s.** |
| `rapid-v5` (`63.9%`) | 0.6934 / .2642 | 0.6222 | 0.9769 / .0916 | 0.9795 / .0866 | 0.9774 / .0991 | 0.9875 / .0840 | -0.21 pp ($p=0.766$, $p_H=0.766$) — **n.s.** |

*Within `common_plus_presence_subset`:* `pp-v6-medium` (`n=511`, 14 errors, $k=10$): `cap_min_na_codh` `0.5471` vs `doc_conf` `0.4483` ($p=0.2768$, n.s.); `rapid-v5` (`n=468`, 12 errors, $k=9$): suppressed under strict $k \ge 10$ rule (`0.5119` vs `0.5550`).

---

## 5. Full 3-Way Unsupervised Regression Triage (`H8`: `J-CODH` vs `DISCERN` & Single-Model Contrasts)

All observable disagreements (`pred_old != pred_new`) are evaluated **without ground-truth filtering**, preserving `50.4%–82.8%` mobile `E->E'` double-failures. Results stratify sharply by **upgrade regime**:

### Table 5.1 — Capability-Preserving Upgrades (`E->C >> C->E`, Passing Circuit-Breaker)

| Suite | Upgrade Pair | $n_{\text{dis}}$ (`CE`/`EC`/`EE'`) | `J-CODH T4` AP / R@20 | `J-CODH T2` AP / R@20 | `Old H_opt` AP | `Old Conf` AP | `J-Conf` AP / R@20 | `Diff-Conf` AP | `J4 vs J-Conf` ($p_H$) | `J4 vs Old-Conf` ($p_H$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| **M519-PROSP** | `rapid_v4->rapid_v5` | 406 (35/101/270) | **0.580** / .800 | 0.534 / .800 | 0.275 | 0.150 | 0.073 / .086 | 0.108 | **+50.7 pp (0.0028)** | **+43.0 pp (0.0028)** |
| **M519-PROSP** | `rapid_v5->pp_v6` ★ | 327 (12/65/250) | 0.240 / .750 | **0.255** / .667 | 0.216 | 0.171 | 0.028 / .000 | 0.078 | **+21.1 pp (0.0028)** | +6.9 pp (1.0000) |
| **M519-PROSP** | `rapid_v4->pp_v6` | 374 (9/128/237) | **0.264** / .889 | 0.230 / .778 | 0.081 | 0.050 | 0.029 / .111 | 0.062 | +23.5 pp ($k=7$ supp) | +21.3 pp ($k=7$ supp) |
| **M519-PROSP** | `easyocr->tesseract` | 643 (36/78/529) | 0.392 / .944 | 0.398 / .917 | 0.388 | **0.476** | 0.322 / .806 | 0.270 | +6.9 pp (0.2815) | -8.4 pp (1.0000) |
| **M519-TEST** | `rapid_v4->rapid_v5` | 414 (21/102/291) | **0.423** / .810 | 0.401 / .762 | 0.135 | 0.083 | 0.072 / .143 | 0.092 | **+35.1 pp (0.0048)** | **+34.0 pp (0.0024)** |
| **M519-TEST** | `rapid_v5->pp_v6` ★ | 320 (9/65/246) | 0.437 / .778 | **0.439** / .667 | 0.267 | 0.192 | 0.026 / .111 | 0.075 | +41.1 pp ($k=9$ supp) | +24.5 pp ($k=9$ supp) |
| **M519-TEST** | `easyocr->tesseract` | 647 (29/82/536) | 0.435 / .793 | 0.438 / .793 | 0.346 | **0.442** | 0.304 / .759 | 0.277 | +13.1 pp (0.2200) | -0.6 pp (1.0000) |
| **M20-ALL1644** | `rapid_v4->rapid_v5` | 165 (10/137/18) | **0.572** / 1.000 | 0.511 / .802 | 0.063 | 0.052 | 0.173 / .600 | 0.136 | **+39.9 pp (0.0024)** | **+52.0 pp (0.0024)** |
| **M20-SHARED** | `easyocr->tesseract` | 445 (124/238/83) | **0.695** / .524 | 0.661 / .500 | 0.532 | 0.601 | 0.615 / .444 | 0.616 | **+8.0 pp (0.0452)** | +9.4 pp (0.1544) |
| **M20-ALL1644** | `easyocr->tesseract` | 528 (130/274/124) | 0.565 / .538 | 0.541 / .508 | 0.488 | **0.593** | 0.558 / .454 | 0.559 | +0.7 pp (0.8150) | -2.8 pp (0.6551) |

*(★ Flagship upgrade. On degrading swaps such as `v5/v6 -> easyocr/tesseract`, `E->C` is nearly zero (`1–9` fields), so 3-way triage collapses to predicting $Y_{\text{old}}=1$: `J-CODH` still beats `J-Conf` and `Diff-Conf` by `+21.3 to +29.8 pp` ($p_H \le 0.0028$) on M519 and `+3.6 to +13.1 pp` ($p_H \le 0.0024$) on M20, whereas 0-probe `Old Conf` / single-model `Old H_opt` matches or edges `J-CODH` by `0.1–6.0 pp`—and such swaps are halted outright by the Capability-Drop Circuit-Breaker.)*

---

## 6. Circuit-Breaker & Guarded Threshold Transfer (`H3` / `H9`, $\alpha = 0.05$)

### Table 6.1 — Capability-Drop Circuit-Breaker (`30/30` Across All 3 Suites)
- **`NA-CODH T4` (`Delta mean(H_opt) < -0.02`):** `12/12` degrading swaps halted, `0/18` false halts (`30/30 = 100%`).
- **`NA-CODH T2`:** `12/12` degrading swaps halted, `0/18` false halts (`30/30 = 100%`).
- **Mandatory Honesty (`Native Conf` parity):** Zero-probe `Delta mean(native_conf) < -0.02` ALSO achieves `30/30 = 100%` (`12/12` detected, `0/18` false halts) on these 5 engines. Thus `NA-CODH`'s circuit-breaker advantage is **architectural (scale-invariant / confidence-free when engines lack compatible confidences)**, not an empirical CB accuracy advantage here.

### Table 6.2 — Guarded `UAHA` vs Raw Transfer & Unguarded `UAHA`/`UQMT` ($\alpha=0.05$, Post-`+inf` Fix)

| Suite | Pair Group | `NA-T4 Guarded-UAHA` (Viol / Max / SafeCov) | `NA-T2 Guarded-UAHA` (Viol / Max / SafeCov) | `NA-T4 Raw` (Viol / Max / SafeCov) | `NA-T4 Unguarded UAHA` (Viol / Max) | `Conf Guarded-UAHA` (Viol / Max / SafeCov) | `Conf Raw` (Viol / Max / SafeCov) |
|---|---|---:|---:|---:|---:|---:|---:|
| **M519-PROSP** | `same_family` (3) | **0.00% / 0.00% / 34.5%** | 0.10% / 0.31% / 31.6% | 0.02% / 0.06% / 41.6% | 0.00% / 0.00% | 0.34% / 1.02% / 16.4% | 2.03% / 2.72% / 10.6% |
| **M519-PROSP** | `all_pairs` (10) | **0.00% / 0.00% / 10.4%** | 0.03% / 0.31% / 12.3% | 18.20% / 95.0% / 12.7% | 6.72% / 26.2% | 0.10% / 1.02% / 4.9% | 0.61% / 2.72% / 3.6% |
| **M519-TEST** | `same_family` (3) | 1.12% / 2.63% / 24.0% | **0.15% / 0.44% / 31.8%** | 3.48% / 3.88% / 0.0% | 1.12% / 2.63% | 0.60% / 1.79% / 16.8% | 3.14% / 4.14% / 10.8% |
| **M519-TEST** | `all_pairs` (10) | 0.34% / 2.63% / 7.2% | **0.04% / 0.44% / 12.5%** | 6.83% / 25.0% / 0.0% | 11.69% / 38.2% | 0.18% / 1.79% / 5.0% | 0.94% / 4.14% / 3.8% |
| **M20-SHARED** | `all_pairs` (10) | **0.00% / 0.00% / 27.2%** | **0.00% / 0.00% / 22.5%** | 4.69% / 17.3% / 35.8% | 4.46% / 16.2% | 0.00% / 0.00% / 25.3% | 4.94% / 17.3% / 29.8% |
| **M20-ALL1644** | `all_pairs` (10) | **0.00% / 0.00% / 26.8%** | **0.00% / 0.00% / 22.2%** | 5.35% / 20.0% / 35.6% | 4.99% / 18.3% | 0.00% / 0.00% / 24.9% | 5.63% / 20.0% / 29.6% |

### Table 6.3 — Asymmetric Cross-Dataset Threshold Transfer ($\alpha = 0.05$)

| Direction | Reader | `NA-CODH T4` (Cov / Risk) | `NA-CODH T2` (Cov / Risk) | `Native Conf` (Cov / Risk) | `NA-Fixed-TTA` (Cov / Risk) |
|---|---|---:|---:|---:|---:|
| **`M519_DEV -> M20_CONF`** | `rapid_v4` | **89.3% / 5.9%** | **89.7% / 5.9%** | 42.4% / 10.1% | 0.0% / — (collapsed) |
| **`M519_DEV -> M20_CONF`** | `rapid_v5` | **95.6% / 0.6%** | 85.8% / 0.5% | 88.0% / 0.2% | 0.0% / — (collapsed) |
| **`M519_DEV -> M20_CONF`** | `pp_v6` | **95.2% / 0.8%** | 44.4% / 1.4% | 89.7% / 0.4% | 0.0% / — (collapsed) |
| **`M519_DEV -> M20_CONF`** | `easyocr` | 0.0% / — (safe abst.) | 0.0% / — (safe abst.) | 0.0% / — | 0.0% / — |
| **`M519_DEV -> M20_CONF`** | `tesseract` | 0.0% / — (safe abst.) | **58.2% / 3.5%** | 0.0% / — | 0.0% / — |
| **`M20_DEV -> M519_TEST`** | `rapid_v5 / pp_v6 / tess` | 30%–100% / **29.7%–50.9%** | 24%–100% / **29.0%–50.9%** | 35%–100% / **39.1%–50.9%** | 30%–100% / **33.6%–50.9%** |

*Scientific Law:* Calibration thresholds transfer safely from **degraded to clean** (`M519_DEV -> M20_CONF`) when score support is continuous (`NA-CODH` yields `89%–96%` coverage on PP-OCR and `58%` on Tesseract T2 while `Fixed-TTA` collapses to `0.0%` on 5/5 engines due to tie saturation), whereas **clean to degraded** (`M20_DEV -> M519_TEST`) fails catastrophically across all methods because studio DEV lacks optical failure support.

---

## 7. Measured CPU Runtime & Practical Deployment Profile

Measured single-threaded / fixed-thread ONNX/PyTorch/C++ CPU wall-clock time per field crop (`M519-PROSP`, $n=750$):

| Reader | Base OCR (ms) | Null Gate (ms) | `T=2 NA-CODH` Total (ms / s) | `T=4 NA-CODH` Total (ms / s) | Deployment Suitability |
|---|---:|---:|---:|---:|---|
| `rapid_v5` | 36.8 | 36.6 | 262.6 ms (0.26 s) | 451.8 ms (0.45 s) | Fast CI/CD shadow triage & selective mobile fallback |
| `rapid_v4` | 55.6 | 42.1 | 326.9 ms (0.33 s) | 556.0 ms (0.56 s) | Fast CI/CD shadow triage & selective mobile fallback |
| `easyocr_en_g2` | 70.4 | 67.1 | 512.4 ms (0.51 s) | 887.2 ms (0.89 s) | Offline CI/CD release gating & async audit |
| `pp_v6` | 155.3 | 146.1 | 1,062.6 ms (1.06 s) | 1,823.9 ms (1.82 s) | Offline CI/CD release gating & async audit |
| `tesseract_v5` | 250.4 | 220.8 | 1,419.7 ms (1.42 s) | 2,368.1 ms (2.37 s) | Offline CI/CD shadow regression triage only |

*Note:* Because `NA-CODH` is `7×–14×` base OCR cost on CPU, it is **not** a synchronous real-time mobile gate for every frame; it is engineered for **(a)** offline CI/CD shadow-queue regression triage (`J-CODH` runs only on the small `pred_old != pred_new` disagreement subset) and **(b)** selective mobile fallback on low-margin / high-stakes fields using fast `T=2` (`6+1` calls) or batched GPU inference.
