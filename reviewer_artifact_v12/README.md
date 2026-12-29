# Reproducing the OCR replacement study

The two replays answer different questions. Use Python 3.12 with assertions enabled. Artifacts never need a machine identifier. Keep input assets outside Git. No software is fetched during score replay.

## Offline score verification

From the extracted reviewer_artifact_v12 directory, use a clean environment. Shell examples use POSIX activation. On Windows use Scripts instead of bin.

~~~sh
python -m venv ../stats
. ../stats/bin/activate
python -m pip install -r requirements.lock
python -B verify.py
~~~

This verifies the outer manifest and replays S23–S26 from score traces, followed by the full earlier evidence package contained in historical.zip. Use --new-only to omit the historical analysis. Use --build for the earlier figure build with LaTeX. The earlier archive must have SHA-256 baba0989c9a09a95df9529af4103a91027a376b83599dfe801659e11cb93afba. S1–S22 and H1–H14 retain their original scope. S27 and S28 audit the sequence of operator returns. The earlier archive retains its original observation dates and limitations.

## Raw-image inference

Install the OCR stack separately. A complete DocXPand run uses approximately 21 GB of local storage, in addition to Python, and needs network access for the acquisition step. The four model files and configuration come from checked downloads and the RapidOCR wheels. No mirror code is executed. The two G13 ONNX digests and the YAML digest are in inputs.py. If a mirror is unavailable, supply the same verified files as v5.onnx, med.onnx and med.yml. The v3/v4 checks also require the old wheel, which is never installed.

~~~sh
python -m venv ../cpu
. ../cpu/bin/activate
python -m pip install -r image_check/requirements.lock
python -m pip check
mkdir ../private
python -m pip download --no-deps rapidocr-onnxruntime==1.2.1 -d ../private
python -B inputs.py ../private --models
python -B test_live.py
~~~

### DocXPand-25k

Use only under the terms of the [QuickSign v1.0.0 dataset release](https://github.com/QuickSign/docxpand/releases/tag/v1.0.0), CC BY-NC-SA 4.0. The project repository's software license and the dataset terms are distinct. The study uses noncommercial research inputs, deriving field crops and aggregate statistics. No source artwork, portraits, transcriptions or model weights are included. The release is split into twelve parts totaling 18,342,075,661 bytes. The optional downloader uses curl with resumable file chunks and writes them into its working directory. If already downloaded, a valid cache can be reused. The compressed tar archive stores images under documents/. Only the numbered fronts and the recognition test annotations are unpacked. Decompression checks the archive CRC. Use the precomputed image list to verify every selected JPEG.

~~~sh
(cd ../private && python -B ../reviewer_artifact_v12/chunks.py)
python -B inputs.py ../private
python -B exposure.py ../private
python -B run.py ../private doc --workers 4
python -B check_wrapper.py ../private
python -B live.py ../private
python -B live.py ../private --all
python -B compare.py ../private doc
~~~

For a small repeat on another CPU use fewer workers. Do not change the roster. For every front we project the ordered four corners into a field rectangle with 14% height padding on each side and white fill. An independent detector control uses the same reference with a full field height of surrounding context per side. We select the highest-overlap v4 DB detection at IoU at least 0.25, then expand its sides by 8% of width and height. The reference identifies the region of interest. This does not measure unconstrained end-to-end field localization. Reader v3 and v4 have the same alphabet but do not convert v5 and v6 into matched-capacity treatments.

### MIDV image check

Use the authorized cache layout and 16 lines of scan transcription described in image_check/README.md. This is the same index roster and single corrected reference file used for S21. Do not upload images or labels. The new run uses the two historical G13 recognizers on these crops.

~~~sh
python -B run.py ../private midv --midv ../midv_cache --workers 4
python -B compare.py ../private midv
~~~

### Outputs and boundaries

* results/doc_scores.json contains one row per locked front in layout and hashed document-key order. The score payload represents primary, narrow, detector and other-reader comparisons. Missing boxes are null. The scene key is hashed. Scores remain linkable to the public synthetic benchmark. T4 is measured only within primary disagreements. Do not estimate standalone T4 AUROC over the full roster from this trace.
* results/midv_scores.json records 192 combinations of mock ID, modality and box rule. The two missing calibration detections have no score. The v6 confidence gate is refit separately within each cell. These are field thresholds, distinct from the unrecovered G13 development cutoffs.
* Scores include native confidence, minimum emitting posterior, mean normalized entropy, mean margin and mean token Gini impurity. The decoder output is used without probability renormalization. During the run a row sum of 1.0000204 on the 18,710-class model tripped the original numerical guard. We retained all observations, summed in float64 and set absolute validation tolerance to 0.0001. No outcome, rank, decision threshold or calibration rule was changed. The original first 600 rows were retained.
* The three hits in each ranking vector are incumbent certainty, candidate uncertainty and their product. A disagreement between two wrong readings is eligible. The maximum per-reader extra cost for a nonempty reading is 13 calls. The scheduler in live.py requests only the required prefix. Offline simulation reads prefix bounds from the trace. Counts exclude base readings. They are not timing estimates. tests.py checks equal boundary weights on ties and artificial inputs. The small live fixture uses one disagreement per layout. The --all check repeats base predictions for every disagreement from the verified images and runs the bounded scheduler on the two engines. Only the disagreement flags and indices define this queue. After selection the code checks every review weight against the complete product ranking. Both runs check implementation correctness on the same data. Neither is a new statistical sample.
* Results are descriptive for nine templates and repeated background scenes. The design commit preceded inference. This is not an independent registration. The case-folded endpoint is a sensitivity analysis. A failure of the 10 pp planning target cannot establish equivalence.

Do not use the author's hosting URL for anonymous review. See LICENSE.md for the prior code and data notice. No rights in external datasets, models or imagery are transferred.

## Private recovery audit (S27)

Run python -B audit_return.py to check the published aggregate against the earlier locked inputs. Only an authorized holder of the original operator ZIP can add its private path to check the exact input bytes. The operator used two hash-pinned development panels for each reader. The resulting thresholds match the archived cutoffs. The audit cannot reproduce that fit without the private checkpoints. It also checks metadata join counts, including missing positions. The first attempt stopped at a view hash mismatch. Its receipt is retained to document the failure. The filtered JSON omits environment details and private records. A digest confirms byte identity, not independent attestation.

Run python -B audit_geometry.py to verify the subsequent geometry-only receipt against the first freeze, refit, assignment counts and enrollment. With authorized access, pass the exact second return ZIP as the sole argument. Both scripts require the pinned archive and payload digests for private rechecks. For code inspection, operator_sources in the review ZIP contains the exact two reporting scripts. Their SHA-256 digests are checked by verify.py. The crosswalk implementation is in historical.zip under linkage. No private ZIP or machine identifier is included.

The second operator run authenticated each source image against the roster, compared each reconstructed full view with the checkpoint and both readers, and compared ordered roles and ownership for all 1,644 boxes. It used no fallback transforms. The two false linkage flags still refer to the key join. The separate geometry result provides no individual crop digest or public re-recognition of those crops. Cached outcomes remain conditional on their source. No new timing measurement was made.

## Call accounting

The two progressive rows in S26 use different arithmetic orders for upper bounds. The stored trace adds the common width to the lower mean. The online reader averages upper endpoints. Floating-point differences change the order in which some near-tied intervals are refined. The offline verifier reconstructs both counts and checks all review weights. Calls exclude initial predictions.

## Historical recognition replay (S28)

The first return records the unsuccessful geometry check. The second records the successful geometry-only run. A third return includes a separate OCR pass. The second and third inputs shared a filename on the operator machine. Keep them in separate directories. No raw return file is included.

Run `python -B audit_crop.py` to validate the third filtered receipt, compare its preflight, model pins, manifest and linkage to the earlier records, and reconstruct the archived transition and AUROC tables using the historical score export. An authorized operator can append the path of the third ZIP to validate its exact bytes, CRC, payload digest, internal checksum, reported versions and published projection. The exact third ZIP has SHA-256 `b708ca4a0e6829fd4f8c7e7dd124a87de6e65c00092b6547a36c653cde557d5d`. Run `python -B replay_table.py` to verify the S28 TeX table and TikZ plot.

* `results/crop_replay.json` preserves the operator aggregates. The reference check counts two readers on 1,644 boxes. T4 matches require absolute error below 1e-7. Agreement on a correctness flag need not imply a matching string. Strict scoring includes role-specific date parsing and identifier whitespace handling. Fold also uppercases canonical strings. Reader signals in the hit triples refer to incumbent certainty, candidate risk and their product. The v5 and v6 box panels on common support are paired. The runner reuses a prediction for identical padded rectangles. It reports no count of distinct alternatives.
* `results/crop_comparison.json` contains derived results. C and E indicate correct and erroneous readings with the incumbent first. With exactly one correctness flag changed, the transition counts distinguish the kind of change. They cannot reveal the changed field or how many linked cases had altered T4. The inference assumes that the frozen operator cache and archived export represent the same field records.
* The public check validates the aggregate comparison. Fresh private OCR values are not derivable from the public export. This was a repeat on the original images with stored geometry, tokens and field roles. The application, detector and original batch grouping were not rerun. The new descriptive estimates are separate from historical intervals and tests.
