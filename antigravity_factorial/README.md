# EASE 2027 RENE — Controlled 2×2 Factorial & Paired Scene-Overlap Package

Integrated cleanly into `main` from verified baseline `e3a4b8388694749e092b71d23f5f62849924edd9` alongside the unified internal candidate manuscript (`manuscript_unified/`) and G4 single-session CPU timing records (`antigravity_delta/g4/`).  
The released `manuscript_v13/` reviewer artifact ZIP and Figshare URL remain strictly untouched: `https://figshare.com/s/b390ba15b1eb5ce78a17`.

## 1. Key Experimental Findings

### P0 — Controlled 2×2 Blur × Non-Clipping Crop Factorial (`M519-FACT`, `n = 198` paired fields, `33` disjoint evaluation physical IDs)
- **Resource disclosure:** Raw `DocXPand-25k` images reside in an uncached `18.34 GB` multi-part sequential archive (`fields/` precedes `documents/`; measured `0.69 MB/s`, ~7.3 h to stream). P0 therefore ran on local verified `MIDV-500/2019 Clean` smartphone photographs (`15` disjoint `M519-DEV` physical IDs for pilot locking → `33` disjoint evaluation IDs × `6` distinct clips = `198` paired fields; `0` overlapping frames with `M519-TEST`/`M519-REUSE`, `33` shared clips). MIDV and DocXPand remain separate statistical populations, and artificial blur/crop interventions do not establish deployment external validity.
- **Pilot-locked parameters (`data/p0_pilot_lock.json`):** `pad_frac = 0.25`, Gaussian blur `sigma = 0.13h` (`median lap_var: 96.1 → 4.4`), non-clipping shift `(0.20h, 0.20h)` (`100%` target containment across all 198 fields), `tau_T4 = 0.405` (Youden-J).
- **Models:** Pinned `PP-OCRv6 Small → Medium` (verified identical ordered `18,710`-class vocabulary) primary; `PP-OCRv5 Latin Mobile → Medium` secondary.

| Metric (Paired 33-ID cluster bootstrap, `B = 10,000`) | Blur Main Effect | Crop Main Effect | Blur × Crop Interaction |
|---|---:|---:|---:|
| Small Exact Accuracy (pp) | `-25.3 [-31.6, -18.9]` (`p=0.0002`) | `-7.6 [-11.1, -4.3]` (`p=0.0002`) | **`-13.1 [-21.7, -5.1]`** (`p=0.0020`) |
| Medium Exact Accuracy (pp) | `-19.9 [-27.3, -12.4]` (`p=0.0002`) | `-4.8 [-8.1, -1.3]` (`p=0.0096`) | **`-9.6 [-16.2, -3.0]`** (`p=0.0036`) |
| v5 Exact Accuracy (pp) | `-13.6 [-18.9, -8.6]` (`p=0.0002`) | `-6.1 [-10.4, -2.0]` (`p=0.0042`) | **`-10.1 [-17.7, -3.0]`** (`p=0.0024`) |
| Small → Medium Disagreements `Q` (pp) | `+26.3 [+19.2, +33.6]` (`p=0.0002`) | `+6.1 [+2.0, +10.4]` (`p=0.0038`) | **`+14.1 [+7.1, +21.2]`** (`p=0.0006`) |
| Small → Medium Regression Rate (pp) | `+2.02 [-2.02, +6.06]` (unresolved) | `-1.01 [-2.78, +0.76]` (unresolved) | `-2.02 [-7.07, +2.53]` (unresolved) |
| Small T4 Correctness AUROC (pp) | **`-5.8 [-10.9, -1.0]`** (`p=0.0180`) | `+3.4 [+0.2, +6.7]` (`p=0.0362`) | `+2.2 [-2.2, +7.0]` (`p=0.336`) |
| Medium T4 Correctness AUROC (pp) | `-1.1 [-4.1, +1.8]` (`p=0.409`) | `+0.0 [-2.6, +3.0]` (`p=0.988`) | `+3.0 [-2.2, +8.0]` (`p=0.251`) |

- **Stability–correctness gap & failure mechanisms:** `15%–35%` of Medium errors remain *wrong-but-stable* at `tau_T4 = 0.405` (`18/52` in `C00`, `17/52` in `C01`, `21/82` in `C10`, `15/101` in `C11`; continuous T4 gap `0.328–0.351`). Blur flips `11` `C00` correct-and-stable Medium fields directly into wrong-but-stable (`16/21 = 76.2%` same-length substitutions). Across all four conditions, **`16/40` (`40.0%`)** of `Small → Medium` regressions (`8/14 = 57.1%` in `C10`) exhibit no T4 drop (`T4_new >= T4_old`), and `25/40` (`62.5%`) are same-length substitutions with flat candidate confidence (`0.912 → 0.917` on `C10`). All three paired regression contrasts cross zero and do not establish that blur×crop increases OCR regressions.
- **Fixed-budget triage on `C00–C11`:** On sharp queues (`C00`, `C01`), zero-cost `LowEnt` (`7.0`/`6.0` hits) and `OldConf` (`6.0`/`4.0`) match or beat `Joint T4` (`6.0`/`6.0`). Under compounded blur+shift (`C11`, `Q=111, R=10, D=76`), `OldConf`/`LowEnt` drop to `AP 0.197/0.193` (`1.0`/`0.0` hits at `k=9`) as `OldConf` assigns `13/22` slots to recoveries, whereas `Joint T4` retains `7.0` (`20%`) / `5.0` (`k=9`, `AP 0.607`) at `2,766` extra OCR calls (descriptive only: `9` event IDs; `C10` `11` IDs gives `0.0 pp [-33.3, +40.0]` at 20% and `+21.4 pp [-12.5, +50.0]` at `k=9`).
- **Separate partial-clipping arm (`n = 33`, `shift_x = 0.42h`, mean containment `97.2%`):** Reported separately in Appendix `S37` (1–2 regressions; descriptive only).

### P1 — Paired Regression-Hit Overlap & Whole-Scene Cluster Bootstrap (`DocXPand-25k Small → Medium`, `n = 1,800`)
- Exact 1-to-1 reproduction of `antigravity_delta/data/impact.json`: `Small = 1,341`, `Medium = 1,335`, `Q = 338`, `R = 83`, `F = 77`, `D = 178`, `k = 68`, `OldConf = 48.0` (`AP 0.622`), `Joint T4 = 32.0` (`AP 0.437`), `LowEnt = 47.0` (`AP 0.651`), `ConfDrop = 21.0` (`AP 0.333`).
- **4-way overlap at `k = 68` (zero boundary tie splitting; identical under uniform-tie and deterministic tie breaks):** `Both = 23` (Jaccard `0.404`), `Conf-only = 25`, **`Joint-only = 9`**, `Both-miss = 26` (net `+16` hits, `+19.28 pp` recall).
- **Queue slot allocation (`k = 68`):** `OldConf` allocates `48` reg / `18` fix / **`2` double failures**; `Joint T4` diverts **`24/68` slots to double failures** (`17` on `ID_CARD_TD2_B`, `5` out-of-frame).
- **Whole-scene paired cluster bootstrap (`M = 1,568` intact scenes, `206` cross-layout scenes never split, `B = 10,000` valid draws):**
  - 20% equal budget: `OldConf − Joint T4` recall **`+19.28 pp`** (`95% CI [+7.69, +29.41] pp`, `p = 0.0012`); hits `+16 [+6, +24]`; AP gap `+18.41 pp [+7.12, +29.61] pp` (`p = 0.0016`).
  - Fixed `k = 68`: `OldConf − Joint T4` recall **`+19.28 pp`** (`95% CI [+7.45, +29.17] pp`, `p = 0.0016`).
  - Per-layout net hits: Confidence wins `7/9` layouts, ties `ID_CARD_TD1_A (0)`, trails only `ID_CARD_TD2_B (−2)`.
- **Scope note:** While Confidence outperforms Joint T4 in this comparison, Joint T4 still retrieves 9 distinct regressions missed by Confidence; this finding is specific to this cohort and does not generalize universally across all OCR engines or datasets.

### S33c Budget-Allocation Reversal & Reverse-Direction Control (`src/p1_budget_and_reverse.py`, Appendix `S39`)
- **S33c (`v5 → Medium`, `Q = 503`, `R = 49`):** One pooled queue retrieves **`31` (LowEnt) vs. `25` (Joint T4)** at both `k = 101` and `k = 99` (`OldConf = 26` / `24`). Pre-allocating 20% quotas across 9 layouts (summing to the exact same `k = 99` slots) reverses the winner to **`11` vs. `16`** (`OldConf = 10`, `Full fit = 16`, `Holdout fit = 17`) because `60/99` slots lock into `ID_CARD_TD2_B` (`39` slots, `1` regression) and `PP_TD3_C` (`21` slots, `3` regressions) while starving `PP_TD3_A` from `20` pooled LowEnt slots down to `9` local slots (`Joint T4 = 6` vs. `LowEnt = 1`). Because `Conf`, `LowEnt`, and `Joint T4` use zero validation rows, budget partitioning alone drives the reversal.
- **Reverse `Medium → Small` (net `+6` improvement, `Q = 338`, `R = 77`, `k = 68`, `0` tie splits):** `Medium Conf` retrieves **`27/77`** (`AP 0.3703`, `7/68` double-failure slots) vs. **`17/77`** (`AP 0.2679`, `46/68` double-failure slots) for reversed `Joint T4` (`7` both, `20` Conf-only, **`10` Joint-T4-only**, `40` missed; `+12.99 pp`). Whole-scene bootstrap (`1,568` intact scenes, `B = 10,000`, seed `20261231`): 95% CI **`[+1.45, +26.47] pp`** (`p = 0.0200`) at 20% and **`[+1.49, +26.76] pp`** (`p = 0.0182`) at fixed `k = 68`.

## 2. Directory Inventory
- `src/factorial_core.py` — 2×2 dimension-preserving crop/blur engine, CER, error taxonomy, exact tie-averaged queue evaluator, whole-cluster paired bootstrap.
- `src/p1_paired_hits.py` — Forward `Small → Medium` alignment verification, 4-way overlap, and whole-scene bootstrap (`B = 10,000`).
- `src/p1_budget_and_reverse.py` — Frozen-data reproduction of S33c pooled vs. per-layout `99`-slot reversal and reverse `Medium → Small` whole-scene bootstrap (`B = 10,000`), rendering `tab_s33c_reverse.tex` and `supp_s39_budget_and_reverse.tex`.
- `src/build_unified_reviewer_zip.py` — Builds and clean-room verifies the synchronized anonymous `manuscript_unified/artifact/reviewer_artifact_unified.zip` + `SHA256SUMS`.
- `src/p0_pilot_calibrate.py` — Disjoint 15-ID `M519-DEV` pilot calibration and parameter lock (dataset/model paths configured via `RENE_*` environment variables or CLI flags).
- `src/p0_factorial_run.py` — Resumable multiprocessing runner (`198` paired fields × `4` conditions × `3` models + separate `n=33` partial-clip arm).
- `src/p0_factorial_analyze.py` — Deterministic paired 33-ID bootstrap (`B = 10,000`), stability–correctness quadrants, failure mechanisms, and triage evaluator.
- `src/render_latex_assets.py` — Deterministic generator for `tab_factorial.tex`, `factorial_gap.tex`, and `supp_factorial_and_p1.tex`.
- `data/` — Numeric JSON/CSV/JSONL records (`0` raw images, `0` OCR text/PII, `0` model weights).
- `tests/test_factorial_and_p1.py` & `logs/pytest_run.log` — 18/18 unit, reproducibility, S33c/reverse, G4 status, and public-repo privacy tests passing.
- `latex/` — Rendered LaTeX assets mirrored byte-for-byte into `manuscript_unified/`.

## 3. Verification
Run from the repository root (offline, requires no raw ID images or OCR weights):

~~~sh
pytest -v antigravity_factorial/tests/test_factorial_and_p1.py
pytest -q antigravity_delta/tests/test_delta.py
python -B antigravity_delta/g4/test_report.py -v
~~~

Open/incomplete items tracked transparently (see `manuscript_unified/supplementary/supp_delta_and_g4.tex` A6):
- **G4 single-session CPU timing (`antigravity_delta/g4/`):** **INCOMPLETE (`6/10` same-session blocks in `events.txt`)**; validator `antigravity_delta/g4/report.py` intentionally remains unmodified and rejects incomplete 10-block runs.
- **Separate MIDV-2020 operator kit (`antigravity_delta/local/midv.py` → `midv_aggregates.json`):** **NOT RUN / BLOCKED** on operator access to private MIDV-2020 tarballs (distinct from the completed MIDV-500/2019 Clean factorial `M519-FACT`).
