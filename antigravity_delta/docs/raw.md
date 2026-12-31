# Optional replay from licensed source material

The offline command in the main README uses the supplied numeric observations. This procedure additionally runs the new OCR experiments. Use a private Linux working directory. For the anonymous ZIP, extract frozen.zip beside antigravity_delta first. Use absolute directory arguments. Do not put caches or screenshots in the release.

## Inputs

* DOC is a private DocXPand-25k directory in the format used by reviewer_artifact_v12/inputs.py. Keep the archive parts in contiguous 64 MiB chunks named by part number and byte offset, as specified in chunks.py and inputs.Stream. Use inputs.py to populate test.json and front from the original pinned test split. The additional split filter reads all four classification and recognition JSON files directly from that archive. The locked validation scores are in revision13/valid.json.
* In DOC supply v5.onnx, med.onnx, med.yml, the v6 Small inference.onnx and inference.yml and the rapidocr_onnxruntime-1.2.1-py3-none-any.whl wheel used only to extract the v3 file required by the frozen controls. The installed 1.4.4 wheel supplies v4. The digests in data/models.json and the frozen inputs.py, image_check/replay.py and common.py are mandatory. Prepare writes two derived UTF-8 character files.
* MID is the private cache for reviewer_artifact_v12/image_check/replay.py. It includes both views, annotations and the 48 ordered references in labels. The script checks the canonical reference digest. No answer file is included here. This cache is distinct from the operator-only corpus in local/README.md.
* AUX is a fresh private output directory containing tiny.onnx and medium.onnx from the RapidAI registry builds, and english_g2.pth from EasyOCR. Sources are [Tiny](https://github.com/1003129155/jietuba-models/releases/download/ppocr-v6-tiny/PP-OCRv6_rec_tiny.onnx), [Medium](https://github.com/1003129155/jietuba-models/releases/download/ppocr-v6-medium/PP-OCRv6_rec_medium.onnx) and [English Gen2](https://github.com/JaidedAI/EasyOCR/releases/download/v1.3/english_g2.zip). TESS is the English fast eng.traineddata actually selected by the system Tesseract 5.5.0 C API. Supply combine_tessdata from the same installation.
* Use Python 3.12 in three environments. OCR is the executable with ocr.lock, installed using --no-deps with the two +cpu Torch packages from the PyTorch CPU index. EasyOCR uses the one pinned OpenCV implementation. CV4 and CV5 both use numpy 2.4.6. CV4 uses opencv-python 4.11.0.86, CV5 uses requirements.lock including opencv-python-headless 5.0.0.93. Use a writable private volume with space for the archive and at least 30 GB of working files. CPU is a single logical CPU allowed by the host affinity mask.
* Check the license of each source before use. The archive contains no OCR weights or benchmark images.

## Commands from antigravity_delta

~~~sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export TESSDATA_PREFIX="$(dirname "$TESS")"
"$OCR" src/preflight.py "$DOC" "$MID" "$AUX" "$TESS"
"$OCR" src/extend.py extract "$DOC" "$AUX/purge"
cmp data/purge.json "$AUX/purge/purge.json"
"$OCR" src/extend.py evaluate "$DOC" "$AUX/purge"
"$OCR" src/english.py "$DOC" "$MID" "$AUX"
"$OCR" src/width.py "$DOC" "$MID" "$AUX/width.jsonl" 2 "$AUX/medium.onnx"
"$OCR" src/warp.py "$DOC" "$MID" "$AUX/warp" "$CV4" "$CV5"
taskset -c "$CPU" "$OCR" src/bench.py "$DOC" "$AUX/bench"
taskset -c "$CPU" "$OCR" src/extra_time.py "$DOC" "$AUX" "$AUX/bench"
cmp data/extended.jsonl "$AUX/purge/scores.jsonl"
cmp data/en.jsonl "$AUX/en.jsonl"
cmp data/width.jsonl "$AUX/width.jsonl"
cmp data/warp.jsonl "$AUX/warp/warp.jsonl"
~~~

The four comparisons are byte-level diagnostics for a matching build. Inspect numerical differences on other platforms. Keep new measurements in a separate working copy. There, run the following commands with the CV5 environment. These replace only the working copy of timing data and generated timing text.

~~~sh
"$CV5" src/timing.py "$AUX/bench"
"$CV5" src/results.py
~~~

The scheduler checks each recomputed weight against the locked 503-change queue. Times are machine-dependent. Do not substitute one partial process block for another. After an interruption archive the incomplete block outside the timing directory and start it again. The observed run retained two complete blocks before an interruption and started block three afresh. All blocks passed the same host configuration check. This does not certify reservation of physical CPU cores. Private raw enrollment and the remaining MIDV-2020 width comparison have their own instructions in local/README.md.
