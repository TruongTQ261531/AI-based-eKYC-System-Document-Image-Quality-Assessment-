# Testing OCR replacements on identity documents

Read Ekyc.pdf and supplementary_results_ekyc.pdf together. RELEASE_BOUNDARY.md distinguishes recomputed results from operator returns and unobserved quantities.

## Verify the released evidence offline

From a fresh extraction and a Python 3.12 environment, install the dependencies and run the verifier. No accounts or images are needed for the score replay.

~~~sh
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil PyMuPDF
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

The commands above reproduce the earlier, concurrent measurements. The schedule.jsonl file is retained for historical checks only. Use the separate serial protocol below for the S35 timing table. Do not expect the same times or pilot ratios. Use fresh log directories for a new run. Only resume the same interrupted job with identical inputs. For the comparison of newly generated observations, use a separate working copy. Replace the eight JSON files in revision13 of that copy with the collected files. Under the statistics environment run baselines.py and diagnostics.py with --write, in that order, from revision13. Use the extended replay steps below before rendering the new tables. Compare the regenerated values with the frozen files. This working copy no longer matches the original archive manifest.

The paired DocXPand interventions use the first 32 hash-ordered test fields per layout, permuted in nine blocks. The independent second run checks the ordinary batch contrast. For MIDV, use the 96 fixed windows from the limited S21 roster. The geometry diagnostic in revision13/view_probe.py takes the MIDV cache, a Python executable with NumPy 2.4.6 and OpenCV 4.11.0.86, and another with the same NumPy and OpenCV 5.0.0.93. Its expected result is warp.json. No local filenames or OCR text are needed in a report. See audit_s21_human/agreement.json for the S21/S23 local aggregate and audit_s21_human/README.md for the private and public checks. The historical guide predates these returns. The optional folder isolates a protocol outside the study. It contributes no results.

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
python -B revision13/sensitivity.py --write
python -B revision13/render.py --write
~~~

The script verifies all 49 original combinations per reader and field to absolute tolerance 1e-12 before reporting the new test results. It clips probabilities to [1e-7, 1-1e-7] for log loss and resolves exact minima in ascending grid order. It fits on validation alone. Differences between grids include both finer resolution and a higher upper bound.

## Reference history

The offline window_check.py reads the archived initial and corrected S21 flags and the S23 flags. To verify the single test-reference change with authorized private inputs, run `python -B revision13/window_check.py PRIVATE_CACHE` where the original and corrected files are named labels.initial and labels. The first-file digest comes from the legacy image guide. The human-to-initial comparison follows from this difference and both local matches to the corrected sequence. Neither the private strings nor their original order are distributed.

## Sequential reproduction of S32, S34 and S35

Use the private DocXPand test directory prepared above with the pinned v5, Small and Medium binaries. Finish all other inference first. In a Linux image environment, set CORE to one allowed logical CPU. Start each command only after the preceding command has succeeded. Use new destinations outside the release.

~~~sh
taskset -c "$CORE" python -B revision13/sequential.py "$PRIVATE" "$PRIVATE/serial"
taskset -c "$CORE" python -B revision13/small_t2.py "$PRIVATE" "$PRIVATE/depth.jsonl"
python -B revision13/collect_live.py "$PRIVATE/serial" "$PRIVATE/depth.jsonl" "$PRIVATE/new_serial"
~~~

The S35 queue contains 503 v5/Medium disagreements. The recorded order follows three permutations with seed 13035. Each policy starts with fresh streams after eight warm-ups and 24 pilot reads per reader. Measurements use perf_counter and process_time in seconds. The logs in serial_runs.json contain the actual order, per-call pilot means (wall, CPU), timed seconds, v5 and Medium calls and every review weight. Only the cost-aware rule uses the observed ratio. Selection weights must match exactly. A new host can change the pilot ratio, calls and times. The medians and ranges in serial_summary.json are ordered median, minimum, maximum. serial_host.json excludes machine identifiers.

The 476 v5/Small disagreements are a separate queue. small_depth.json records the additional T2 times and scores for each side. depth_summary.json reports their sums and the overlap with the archived v5 traces. The three-pair table uses the original common T2 prefix times contained in test.json, not these separately timed reads.

In a scratch copy replace the three numeric observations in revision13 with the files in new_serial. Use the scientific environment. The following order assumes that the stored validation and temperature inputs already match the copy.

~~~sh
python -B revision13/temperature.py --write
python -B revision13/sensitivity.py --write
python -B revision13/live_checks.py --write
python -B revision13/render.py --write
~~~

The sensitivity file includes retained and omitted-layout results, validation-only loss values, fixed and tuned fits, and a comparison of old block AP with expected AP for the historical S32 and S34 cells. Test-only omission keeps all nine-layout decisions frozen. The second omission refits using eight layouts and recomputes the test anchors. Scores and inference are retrospective.

The release verifier checks regenerated LaTeX against the frozen files and compares rows and linked paragraphs against both supplied PDFs with PyMuPDF. Fresh readings do not regenerate the archived PDFs. For a new build use the anonymous review sources below.

## Reproduce the additional release checks

Run the root verifier first. It checks the numeric input hashes, refits both 80% thresholds, regenerates the hybrid ranks, verifies the fixed-budget and disjoint controls and checks the new PDF tables. The inner archive predates the numeric return. Its earlier comments on unavailable development arrays are superseded by S27 and S36a.

| Input in revision13 | Computation |
| --- | --- |
| numeric_only.json | Two sorted capture panels per reader, an empty distance list and ten sets of development CDF inputs. tools/NUMERIC_EXPORT.md specifies every position. refit.py regenerates midv_ranks.csv and the delete-one-cluster inference. Ordinals follow the filtered score file within each panel and reader. |
| scene_groups.json | Two lists in valid and test order. Each integer represents a scene equality class. release_stats.py excludes every shared test scene and the held-out layout, then refits the fusion models and calibration rules. |
| dev.json and probes.json | Validation confidence, T2/T4, call totals and durations for v5 and Medium. For test, per-reader base confidence, null indicator, edit distances and transformed-view confidence. probe_analysis.py reconstructs bisection from fixed grids and writes field_ranks.csv. The validation and test indices in each CSV row refer to separate rosters. |
| passport.json | Pairs of visible-window and MRZ results in image and reader order. Columns are view index, reader index, exact, normalized, usable line, valid digit, visible agreement under the gate, and agreement with corrected reference under the gate. |

Optional recognition uses the same two private caches as the earlier runs. Work in a scratch copy and a fresh output directory. Both split loaders validate archive and image digests. The MIDV cache must contain the pinned reference file. The view rows start with 72 alternating photo/scan windows and continue with all 1,800 test fields. The two readers are v5 then Medium. The first 16 samples per axis increase by 1/16. Two further samples give severities 1/3 and 2/3. For both five-view controls each pair contains normalized edit distance and confidence. Durations are acquisition diagnostics under shared load and are excluded from the policy benchmark.

~~~sh
mkdir "$PRIVATE/controls"
python -B revision13/passport_run.py "$PRIVATE" "$MIDV" "$PRIVATE/controls/passport.json"
python -B revision13/development_run.py "$PRIVATE" "$PRIVATE/controls"
python -B revision13/probe_run.py "$PRIVATE" "$MIDV" "$PRIVATE/controls/probes.jsonl"
~~~

In the statistics environment of the scratch copy, regeneration will replace its frozen numeric traces. Ingestion checks the new scene grouping and passport outcome bits against the archive. Never put the private cache, filled forms, labels or images into a release.

~~~sh
python -B revision13/probe_analysis.py --ingest "$PRIVATE/controls" --write
python -B revision13/release_stats.py --write
python -B revision13/refit.py --write
python -B revision13/release_tables.py --write
~~~

## Compile both PDFs from the anonymous sources

These sources include the generated tables and TikZ coordinates. Compilation alone checks typesetting. Use verify.py for numeric replay. TeX Live needs acmart, latexmk, the TeX fonts and TikZ. Work from the root of the extracted artifact. The reference build used pdfTeX 1.40.26, LaTeX2e 2024-11-01 patch 2 and acmart 2.12. The fixed build timestamp below makes both PDF checksums reproducible on that toolchain. Other TeX distributions may change the PDF bytes.

~~~sh
export SOURCE_DATE_EPOCH=1798243200 FORCE_SOURCE_DATE=1
cd paper
for name in workflow ranking forest yield paired_headroom_figure; do
  (cd figures && pdflatex -interaction=batchmode -halt-on-error "$name.tex") || exit 1
done
latexmk -pdf -interaction=nonstopmode -halt-on-error Ekyc.tex
(cd supplementary && latexmk -pdf -interaction=nonstopmode -halt-on-error supplementary_results_ekyc.tex)
cmp Ekyc.pdf ../Ekyc.pdf
cmp supplementary/supplementary_results_ekyc.pdf ../supplementary_results_ekyc.pdf
~~~

## Optional private checks

See audit_s21_human/calibration_12/README.md for the separate calibration protocol and tools/NUMERIC_EXPORT.md for historical score recovery. Filled forms, keys, caches and source documents must stay private. Neither activity is required by the offline verifier.
