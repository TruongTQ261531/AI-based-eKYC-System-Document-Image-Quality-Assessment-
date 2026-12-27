# Inexpensive controls and optical probing

**POST_HOC_REANALYSIS** of the frozen reviewer export. No new images, model fitting, OCR, thresholds, or timing. Aggregate-only rows retain historical estimates for context. The analysis reuses fields, and the 1,492 shared studio crops are included in the 1,644 studio crops.

## Replay

Run in this directory with Python and NumPy, setting `D` to the extracted historical reviewer data directory. The input hashes below are for the original v2 files. A strict JSON version with the same finite cells and keys works too.

```sh
D=../../../../reviewer_artifact/data
python -m unittest -v test_cheap_baselines
python cheap_baselines.py --scores "$D/deidentified_field_scores_v2.jsonl.gz" --aggregate "$D/confirmatory_novelty_aggregate.json" --out reproduced
```

| File | SHA-256 |
| --- | --- |
| deidentified_field_scores_v2.jsonl.gz | e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc |
| confirmatory_novelty_aggregate.json | 4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a |

## What can be reconstructed?

The historical implementation in `novelty_expansion/analyze_confirmatory.py` sets one flag per crop before looping over readers. The frozen DEV rule is Laplacian variance below 2.0 **or** Michelson contrast below 0.05. The score file omits both features. We recover the consequences of that shared decision using the following identities, before examining correctness.

1. For raw T4 headroom H, the pixel-gated export is zero on flat crops and H otherwise. Any positive value across the five readers proves a crop is non-flat.
2. Null-gated T4 equals H except at exact null fixed points. Positive null-gated T4 with zero pixel-gated T4 proves flatness. The script checks the converse consistency constraints across readers and equality when both channels pass. We use unrounded binary floating-point values and no tolerance for zero. A zero by itself gives no information.
3. For every reader and population, definite non-flat crops already account for the entire frozen count of non-flat fixed points. Every remaining crop with a fixed point must be flat. The aggregate is essential to this reconstruction. It contains counts of agreement with the null image, independent of ground truth.
4. Two TEST and one PROSP crops remain unidentified. Every reader returned zero confidence on these crops. The script enumerates all binary assignments in field-ID order (1 means flat), aborting if any unresolved score could affect gated confidence. The assignment leaves B2 invariant. This identification relies on the shared flag and historical counts, without remeasuring pixel features. Deployment needs only the pixel rule and the corresponding reader's confidence.

## Reading the outputs

The local identifiers differ from historical signal names. The results CSV records historical keys.

| ID | Higher implies more reliable | Maximum extra OCR calls per crop |
| --- | --- | ---: |
| B0 | Native confidence | 0 |
| B1 | Binary non-flat indicator | 0 |
| B2 | Zero if flat, native confidence otherwise | 0 |
| B3 | Card MobileNet, Laplacian variance, Tenengrad, height, Michelson | 0 |
| B4 | Raw adaptive T4 | 12 |
| B5 | Pixel-gated T4 | 12 |
| B6 | Null-gated T4 | 13 |
| B7 | Streaming hybrid with DEV reference distributions | 13 |
| B8 | In-version supervised MSCE-inspired boosted stumps fitted on DEV | 0 |

All maxima exclude base OCR. Computation for image features and learned controls still has a cost. The historical implementation applied gates after probing eligible crops. The pixel gate saves a null query on B5, while B5 retains bisection. `query_accounting.csv` records theoretical maxima. The export lacks per-crop execution logs and canonical base non-emptiness. Measured counts are unavailable.

`cheap_baselines_results.csv` contains correctness AUROC with half credit for ties, area under the selective risk–coverage curve (AURC), selective risk at round(0.8 n) accepted, and error AP ranking the least reliable first. At tied scores, we take exact expectations under uniform permutations, including fractional acceptance in expectation at the boundary. This convention matters for binary scores. Both AURC and risk favor lower values. Error AP depends strongly on prevalence. Confidence and both gated headrooms reproduce historical AUROC, AURC and matched risk to absolute tolerance 1e-11, as does raw T4 where there were no fixed points. B3, B7, B8 and the remaining B4 rows are aggregate-only. Their paired point differences use identical populations, with no new AP or intervals. A full replay needs the missing scores or the private caches described in the interpretation notes, including DEV scores and the fitted-model inputs.

`cheap_baselines_contrasts.csv` uses the first score minus the second, in proportions. For replayable scores, we resampled whole templates (mobile) or physical IDs (studio) in matched pairs for 5,000 draws with NumPy seed 20261215. Each draw uses cluster multiplicities and keeps all repeated fields. One-class draws are discarded. Percentile intervals require at least ten clusters supporting each class and at least 95% valid draws. These post-hoc 95% intervals are unadjusted and exploratory. We make no family-wide significance or equivalence claims. For the binary gate, each scenario's interval conditions on its assigned flags. Scenario rows are alternatives, never additional samples.

`pixel_gate_confusion_matrix.csv` treats the fixed point as the target and flatness as the alarm. False positives therefore include ordinary OCR errors without fixed points. We separately report the rejection rate among correct crops, recall among errors, retained coverage and retained risk. Empty denominators stay blank.

## Findings

Across all assignments the filter rejected 31–33 of 750 TEST crops and 41–42 of 750 PROSP crops per reader, zero correctly read crops and no studio crop. It flagged 53/54 and 81/83 fixed-point events respectively. Binary ranking alone was weak (PROSP AUROC 0.533–0.562). B2 changed AUROC relative to B0 only on Tesseract (+0.038 pp TEST and +0.080 pp PROSP). The hybrid's PROSP gains over B2 were 1.00–4.32 pp by point estimate.

| M519-PROSP, 33 templates | B6 minus B2 AUROC, pp | 95% paired interval, pp |
| --- | ---: | ---: |
| PP-OCRv4 | +6.29 | +3.32 to +9.53 |
| PP-OCRv5 | +1.15 | −0.24 to +2.54 |
| PP-OCRv6 | +1.79 | −0.25 to +3.88 |
| EasyOCR | −0.49 | −2.07 to +1.05 |
| Tesseract | +2.16 | +0.47 to +3.95 |

The intervals for v5, v6 and EasyOCR leave both directions plausible. On studio v6, B6 lost 22.73 pp relative to B2 on Shared (−40.61 to −6.24) and 11.17 pp on All (−20.79 to −3.43). The direction depends on the reader and evaluation setting.
