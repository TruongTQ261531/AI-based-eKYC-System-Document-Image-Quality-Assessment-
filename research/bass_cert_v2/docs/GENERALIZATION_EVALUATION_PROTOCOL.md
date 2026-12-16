# Five-Axis Orthogonal Generalization Evaluation Protocol (BASS-Cert V2)

## 1. Five Orthogonal Axes (Clean-License Verified)
1. **Axis 1 — Document Domain (Primary + External Transfer):**
   - *Primary eKYC IDs:* `MIDV-500` (CC-BY/PD) + `MIDV-2019` (CC-BY/PD) + `MIDV-2020` (CC-BY-SA-2.5, local only).
   - *External Transfer 1 (Receipts):* `CORD-v2` (`naver-clova-ix/cord-v2`, **CC-BY-4.0**, 30-field JSON + additive total invariants).
   - *External Transfer 2 (Forms):* `FUNSD` (`nielsr/funsd`, Non-Commercial Research local only) + `XFUND` (`doc-analysis/XFUND`, CC-BY-NC-SA-4.0 local only).
   - *Strictly HOLD:* `SROIE`, `WildReceipt`, `MC-OCR 2021`, `BID`.
2. **Axis 2 — Languages & Scripts:** Multi-country Latin (`MIDV`, `CORD-v2`, `FUNSD`) + Cyrillic (`MIDV-2020` RUS/SRB) + Non-Latin CJK (`XFUND` ZH/JA) evaluated strictly with language-compatible model pairs.
3. **Axis 3 — Four Upgrade Transition Classes (`T1`–`T4`):**
   - `T1` (Version Upgrade): `PP-OCRv4 -> PP-OCRv5`, `PP-OCRv5 -> PP-OCRv6`.
   - `T2` (Cross-Architecture): `CRNN -> PARSeq` (`baudm/parseq`, Apache-2.0), `PP-OCRv5 -> TrOCR-base-printed` (MIT), `EasyOCR -> PP-OCRv5`.
   - `T3` (Paradigm Shift OCR $\to$ VLM): `PP-OCRv5 -> PaddleOCR-VL 0.9B` (Apache-2.0; replacing non-Apache `Qwen2.5-VL-3B`).
   - `T4` (Compression / Quantization): `PARSeq -> PARSeq-tiny` (Apache-2.0), `TrOCR-base FP16 -> Dynamic INT8`.
4. **Axis 4 — Real Physical Degradation & Non-Stationary Drift:** Real mobile `MIDV-2019` (`Blur`, `Dark`, `Distorted`, `Cropped`) & `MIDV-2020` captures + quantitative Failure Envelope vs $h_{\text{char}}$ + streaming drift stress test (`DriftGuardController`: Detect $\to$ Suspend $\to$ Abstain $\to$ Recalibrate).
5. **Axis 5 — Field Structure Slices:** Mandatory stratified reporting across (a) `checksum_invariant` (MRZ, receipt totals), (b) `structured_no_checksum` (dates, numeric/alphanum IDs), and (c) **`free_text`** (names, places, menu items — where $V_{\text{nec}}$ abstains and `SD-VGS` must win purely on visual grounding).

## 2. Three Separated Transfer Regimes
1. **Strict Zero-Shot (Source-Only):** 100% parameters & normalization stats frozen on eKYC Source Dev (`SD-VGS-Ratio` 0-param, `SD-VGS-LogZ` source-standardized).
2. **Unsupervised Target Adaptation:** Causal/online target-stream standardization without labels.
3. **Few-Label Recalibration:** Applied strictly to Mode B Document-Level PAC calibration when target calibration labels exist.
