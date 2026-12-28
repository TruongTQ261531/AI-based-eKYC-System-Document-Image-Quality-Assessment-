This file documents the legacy S21 image and reference layout. Use the root README and run.py for the new v5 and v6 replay. The historical score files for these instructions are inside historical.zip.

# Optional image replay for S21 and S22

This protocol uses different weights from the historical study. Both inference modes work without the historical data, counters or predictions. Use Python 3.12 on CPU. The public score replay uses a different NumPy/SciPy environment. Keep these installations separate.

From the extracted reviewer root, choose a fresh private cache outside repositories. On Windows use the virtual environment's Scripts/python.exe. Model redistribution is unnecessary.

~~~sh
python -m venv ../ocr-env
. ../ocr-env/bin/activate
python -m pip install -r image_check/requirements.lock
mkdir ../private
python -m pip download --no-deps rapidocr-onnxruntime==1.2.1 -d ../private
python -B image_check/replay.py ../private render
python -B image_check/score.py ../private render
~~~

The older wheel is only a source for one hash-pinned model. Never install it into this environment. The installed 1.4.4 CPU package provides the other recognizer and the common detector. replay.py checks three model digests and alphabet equality. Emission posteriors are checked against the wrapper's decoded string and confidence. Generated images have deterministic truth. Numeric differences between platforms can affect ties and thresholds. score.py compares reported quantities exactly and stops on a mismatch. Use its analyze function to inspect differences and preserve the original references.

## MIDV-2020 arm

Use only if authorized under the applicable benchmark and third-party terms. Credit the MIDV-2020 creators (Bulatov et al., MIDV-2020, 2022). The optional download reads the photo and scan_upright mirrors maintained by chloe-dynamsoft, pinned at the commits in REFS. The mirror is a transport source. It gives no additional license. No credentials are needed. Use an existing authorized copy with the paths in pins.json to avoid the network. Omit --download in that case. Input checks include the six pilot images at index 00. About 265 MiB of JPEGs and VIA annotations are required.

~~~sh
python -B image_check/replay.py ../private sheet --download
~~~

Independently transcribe the 16 rows of private.png, left to right (AZE, LVA, SRB), as 16 lines with three space-separated strings into ../private/labels in UTF-8. Preserve leading zeros. The whole-file digest after space and LF normalization must match pins.json. Keep all images and labels private.

~~~sh
python -B image_check/replay.py ../private paired
python -B image_check/score.py ../private paired
~~~

One reference in the initial scan transcription (row 9, column 2) was corrected after checking a discrepancy at higher magnification. The first transcription SHA-256 was d6458c53dfba0d2c1d5c19bcec6e3c687fd53101e9d0289097f404234726a4c2. The initial trace remains for sensitivity. No second annotator confirmed the labels. Unit IDs are zero-based within each experiment. The paired rows follow sheet order, with photo and scan, then template window and detector within modality. Missing detections have no scores. The traces omit text. They should be treated as linkable to the mock benchmark.

For each reader the two nanosecond durations at a row are the base recognition and the extra null plus probe work. They exclude the additional CTC extraction pass. No timing agreement is required. The operating system and concurrent work affect durations. The three hits in each summary vector are old certainty, new uncertainty and their product, with expected values at ties. Empty queues have no ordering. Where regressions are absent, hit counts cannot be converted to recall.
