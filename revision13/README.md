# Testing OCR replacements on identity documents

Read Ekyc.pdf and supplementary_results_ekyc.pdf together. RELEASE_BOUNDARY.md distinguishes recomputed results from operator returns and unobserved quantities.

## Verify the released evidence offline

From a fresh extraction and a Python 3.12 environment, install the dependencies and run the verifier. No accounts or images are needed for the score replay.

~~~sh
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil
python -B verify.py
~~~

The verifier checks SHA256SUMS, verifies all ten S29 panels, reconstructs the S30 layout deletions, checks S31 padding interventions, refits S32–S34 models using validation rows only, reruns the S35 schedules against stored traces at the logged pilot ratios and regenerates the new tables. It then runs the full earlier verifier, including the nested archive. Rounded summary values are checked to seven decimal places. The unrounded observations and solver inputs remain available. The timed records are checked against the call counts and selection weights. Clock times cannot be inferred from the scores. The older guides in each subdirectory describe only their own experiments.

## Optional raw replay

Use a second Python 3.12 environment with reviewer_artifact_v12/image_check/requirements.lock. Read the dataset and model terms and the CPU instructions in reviewer_artifact_v12/README.md. Prepare the external private directory with the old wheel, model downloads, DocXPand chunks, selected test JPEGs and annotations through the inputs.py step. Use the checked release of QuickSign DocXPand v1.0.0. For the MIDV controls follow image_check/README.md. Keep all private files, including both human forms after completion, outside the extracted artifact. The Small conversion is Apache-2.0 according to its distributor. Its ONNX and vocabulary are checked separately by common.py. The shell example starts at the extracted root, with PRIVATE and MIDV set to those external directories.

~~~sh
url=https://raw.githubusercontent.com/oaustegard/PP-OCRv6_small_rec_onnx/b8bf7284a7ae271ce31cec691ba9343d7ca3dbb8
for ext in onnx yml; do curl -qfsSL "$url/inference.$ext" -o "$PRIVATE/inference.$ext"; done
python -B revision13/valid.py "$PRIVATE"
mkdir "$PRIVATE/logs"
python -B revision13/measure.py "$PRIVATE" "$PRIVATE/logs" test batch valid
python -B revision13/padding.py "$PRIVATE" "$MIDV" "$PRIVATE/logs"
python -B revision13/widths.py "$PRIVATE" "$MIDV" > "$PRIVATE/logs/widths.json"
python -B revision13/forced_width.py "$PRIVATE" "$MIDV" > "$PRIVATE/logs/forced.jsonl"
python -B revision13/schedule.py "$PRIVATE" > "$PRIVATE/logs/schedule.jsonl"
python -B revision13/ingest.py "$PRIVATE/logs" "$PRIVATE/new"
~~~

The measurement commands measure different quantities and can run concurrently after preparation. The original clock measurements shared a CPU quota with other jobs. Do not expect the same times or pilot ratios. Use fresh log directories for a new run. Only resume the same interrupted job with identical inputs. For the comparison of newly generated observations, use a separate working copy. Replace the eight JSON files in revision13 of that copy with the collected files. Under the statistics environment run baselines.py, diagnostics.py and render.py with --write, in that order, from revision13. Compare the regenerated values with the frozen files. This working copy no longer matches the original archive manifest.

The paired DocXPand interventions use the first 32 hash-ordered test fields per layout, permuted in nine blocks. The independent second run checks the ordinary batch contrast. For MIDV, use the 96 fixed windows from the limited S21 roster. The geometry diagnostic in revision13/view_probe.py takes the MIDV cache, a Python executable with NumPy 2.4.6 and OpenCV 4.11.0.86, and another with the same NumPy and OpenCV 5.0.0.93. Its expected result is warp.json. No local filenames or OCR text are needed in a report. See audit_s21_human/agreement.json for the S21/S23 local aggregate and audit_s21_human/README.md for the private and public checks. The historical guide predates these returns. IDNet is an optional unexecuted protocol.

## Numeric appendices for S31, S33 and S34

Files are in revision13. The offline verifier regenerates the following CSVs and checks the underlying summaries. No identifier strings are included.

| File | Row definition |
| --- | --- |
| S31_width.csv | Corpus, B/C width, shuffled block, within-block slot, reader and comparison. A is the 320-pixel singleton. Absolute T4 changes are unrounded. The 480 intervention reuses block zero. |
| S33_loss.csv | One validation log loss for every reader and early/late temperature pair. Global fits use the diagonal. |
| S33_decisions.csv | One test field per candidate with a correctness bit and all eleven admission bits. Empty selection gives undefined conditional risk. |
| S34_geometry.csv | One disagreement per replacement with old and new five-view agreement fractions, their joint score, the regression flag and measured times. This is a GRC-style control. |

The original seven-temperature analysis stays fixed. The expanded grid is a retrospective sensitivity analysis. To regenerate the two s33 numeric inputs from the same hash-checked images and engines, use the image environment after setting up the private cache above. Run each split in a fresh process because the roster loader sets a split-specific digest.

~~~sh
python -B revision13/temperature_run.py "$PRIVATE" "$PRIVATE/temperature" valid
python -B revision13/temperature_run.py "$PRIVATE" "$PRIVATE/temperature" test
python -B revision13/temperature_import.py "$PRIVATE/temperature" "$PRIVATE/parts"
~~~

Each row has a field index and entries for v5, Small and Medium. An entry contains the denominator and 39 pairs of summed maxima over the first four emitted tokens and the rest. An empty output has a null entry and zero score. Temperature is 0.50 plus 0.25 times the zero-based index. Use the two files from parts in a scratch copy and run the following in the statistics environment.

~~~sh
python -B revision13/temperature.py --write
python -B revision13/render.py --write
~~~

The script verifies all 49 original combinations per reader and field to absolute tolerance 1e-12 before reporting the new test results. It clips probabilities to [1e-7, 1-1e-7] for log loss and resolves exact minima in ascending grid order. It fits on validation alone. Differences between grids include both finer resolution and a higher upper bound.

## Reference history

The offline window_check.py reads the archived initial and corrected S21 flags and the S23 flags. To verify the single test-reference change with authorized private inputs, run `python -B revision13/window_check.py PRIVATE_CACHE` where the original and corrected files are named labels.initial and labels. The first-file digest comes from the legacy image guide. The human-to-initial comparison follows from this difference and both local matches to the corrected sequence. Neither the private strings nor their original order are distributed.
