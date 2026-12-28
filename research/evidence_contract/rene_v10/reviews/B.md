# Reviewer B — OCR and machine learning

Independent simulated review of the v10 draft before author response. **Score +1 on the −3 to +3 scale (weak accept). Confidence 4/5.**

I read the manuscript, supplement including the historical tables and artifact README. I checked the recognition wrappers, crop construction, confidence aggregation, score functions and selective probing implementation. I used the released field scores to calculate discrimination and retrieval independently. The export supports these calculations. It cannot verify the installed model bytes, pixels, decoder outputs, historical calibration or capture-to-crop identities.

## Findings that hold up

Using the fraction of correct–incorrect pairs ordered correctly with half credit for ties, I obtained v6 confidence and T4 AUROCs of 0.94115 and 0.95907 on M519-PROSP, and 0.86137 and 0.63408 on Shared. Using disagreement groups alone for eligibility and uniform tie averaging, I obtained the following expected regression counts.

| PROSP change | Reviews | Old confidence | Old T2 | Joint T2 | Old T4 | Joint T4 |
|---|---:|---:|---:|---:|---:|---:|
| v4 to v5 | 81 | 12 | 23.5 | 28 | 24.33 | 28 |
| v5 to v6 | 65 | 10 | 9 | 8 | 8 | 9 |

The matched incumbent control changes the interpretation of the apparent 16-hit gain. At depth two, adding the candidate accounts for 4.5 expected hits on the first queue and loses one on the second. S19b appropriately leaves the incremental effect uncertain. Both queues include double failures. The null test, midpoint schedule, interpolation sentinel and maximum calls agree with the code. A nonmonotone decoder can regain a transcription after a mismatch, so this statistic measures sampled stability and cannot certify a physical tolerance.

## Objections and requested revisions

1. **B1 — Studio selection and failure attribution (major).** In `novelty_expansion/run_m20_confirmatory.py`, studio development uses only boxes recovered from v6 outputs. Evaluation calls `locate_emitted_field_boxes` for both readers. A role needs an emitted value and a matching token. A missing v5 crop in the marginal case therefore does not establish a detection failure. Use “no matched v5 crop” throughout. Report the development selection and the distinct padding rules of 8% of box height in studio and 14% on mobile. Selection affects the fitted score distribution as well as the error set. The comparison cannot isolate acquisition quality or decoder version.

2. **B2 — Confidence definition and model replacement (moderate).** S2 describes the Tesseract average but leaves the central capture score underspecified. In `g13/confirmatory_run.py`, the document score averages all returned token confidences, with zero for an empty list and missing for reader failure. This can dilute a weak identifier score. Isolated crops use the native RapidOCR recognition scalar or EasyOCR greedy decoder score, with nonfinite values mapped to zero. Explain this distinction alongside the package changes and historical digest mismatch. Cross-reader differences and products use uncalibrated scores. Treat the common −0.02 threshold as a heuristic.

3. **B3 — Replay and preprocessing (moderate).** The upper-bound stopping rule in `cost_analysis/decision_utility_analysis.py` preserves the selected scores and ties for fixed inputs. A deployed subset can change batch composition. For example, `run_m519_confirmatory.py` sorts EasyOCR crops by width and passes the maximum width of each group of up to 32 to the decoder. Verify invariance under rebatching before claiming live equivalence. The release supports simulated query counts only. The PP-OCR timing sample does not test this property.

4. **B4 — Numerical sensitivity (minor).** One of the 82 PROSP v5 to v6 warnings compares 0.053703703703703705 with 0.0537037037037037. Both readings were wrong. Requiring a drop greater than 1e−12 leaves 81 warnings and six hits, consistent with `headroom/paired_headroom_sensitivity.csv`. I still obtain 11 hits by incumbent confidence at 81 reviews. S15 should mention this sensitivity so the strict inequality has no implied physical precision.

5. **B5 — Reporting (minor).** H11 calls every additional direction a reversal. Both directions involving v6 and EasyOCR or Tesseract already occur in the original set. The extension also adds previously absent pairings with v4. S16 should cite the four-decimal S8 CSV because H8 displays headroom to three decimals.

## Grounds for rejection

A claim of general superiority over confidence, a causal optical explanation for the studio result, or a claim that probing found or missed the six original application errors would exceed the evidence. Model and language changes, conditioning on successful field extraction, missing independent linkage and only 18 v6 Shared errors limit those interpretations. I support the narrower negative result about these specific rankings and review budgets, subject to the measurement clarifications above.
