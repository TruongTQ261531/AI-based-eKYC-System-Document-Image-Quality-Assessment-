# Round 7. Comparing the same methods and isolating two build changes

## Offline replay

Run from the repository root with the numeric environment in reviewer_artifact_v12/requirements.lock and Poppler. The archive provides offline.py at its root.

~~~sh
sha256sum -c round7/SHA256SUMS
python -B round4/offline.py round7/verify.py
~~~

The verifier reconstructs S40A from field scores and the mechanism diagnostics from numeric observations. It checks the earlier queue IDs, counts and score alignment, every paired width-flip flag, the emitted S40 text and the updated PDFs. It needs no images, model weights or network.

## S40A scope

The earlier ledger faithfully transcribed a selected set of requested comparisons. It reported 13 lower, 4 equal and 17 higher results. Its final column counted lower **or equal**. It sampled methods unevenly, repeated one queue at two other allocations and gave eight perturbation cells 16 entries. This ledger remains available for provenance. It is no longer the basis for the main comparison.

The retrospective replacement uses each pre-existing REUSE or DocXPand direction once at round(Q/5), and ranks both readers' joint T4 product against incumbent confidence alone. The seven directions have six distinct change sets because S to M and M to S reverse the labels on the same 338 changes. Hit totals are sums of occurrences. We make no independent-trial inference. CORD, IDSpace and IDNet remain separate transfer diagnostics in S43.

* Joint T4 loses in 6/7 directions with 142 vs 174 summed hits. The sole gain is REUSE 4 to 5.
* In the five queues with both depths, incumbent and joint scores lose 16/20 comparisons. All eight previously omitted incumbent comparisons in this panel lose. Adding all three five-view GRC comparisons gives 19/23 losses (82.61%). This denominator mixes depth and view policies. It is not a rate across all possible methods.
* Including the two available depth-four scores in each of the two other directions gives 20/24 losses for depth methods. The two screens have their own columns. The 99-slot allocation variants remain sensitivity checks. In FACT, Joint T4 loses once, ties twice and gains five times. All eight cells reuse the same 33 IDs.

Method sources are the earlier mobile score archive, antigravity_delta/data/width.jsonl, revision13/test.json, revision13/small_depth.json, doc45/scores.json and reviewer_artifact_v12/results/doc_scores.json. Curves and paired calls from the prior rounds were not refit. A missing cell in matrix.csv is unavailable, never zero.

## A3 controls on the same 1,800 DocXPand fronts

These are retrospective mechanism checks. Observations follow the frozen test ordinal. The released rows omit images, readings and labels.

* **warp.jsonl** records interior channel count, changed count, grid matches against old and new, continuous matches against old and new, and joint explanation among changed values. Every 37th raster coordinate starting at zero was sampled before checking differences. The interior guard allows neighboring pixels after rounding. Both independent bilinear predictions match the corresponding builds on 202,187/203,013 changed channels (99.59%). These channel observations are correlated.
* **snap.jsonl** records mismatches for old vs new warp, old vs float remap, old vs snapped remap, new vs float remap, new vs snapped remap and total channels. Within OpenCV 5 only the coordinate maps change. Snapping to the nearest 1/32 pixel lowers mismatches against OpenCV 4.11 from 7,513,914 to 642,420 across 90,171,972 channels. Every crop improves. Residuals include possible coordinate precision and rounding effects. We did not test affine warps or assign each OCR change to interpolation.
* **attention.jsonl** records normalized string differences for base vs wide, base vs masked wide, wide vs masked wide, base vs wide prefix, wide prefix vs wide and base vs masked prefix. At 320 and 480, a zero-bias graph reproduces all recorded Medium change flags and confidences to within 0.000002. The input prefix is byte-identical with a normalized zero tail. Both pre-CTC softmax layers have eight heads and square 40 or 60 token axes. We block keys 41 through 60 in both layers by additive logit bias. This changes 52 wide outputs, restoring 12, introducing 23 and changing 17 to yet another reading. Masking leaves 151 changes. Decoding just the first 40 time steps of the unmasked wide sequence changes none of its strings. This intervenes on key visibility, not convolution, normalization or the effects of upstream receptive fields. It cannot attribute the 946 T4 shifts to attention.

Source cross-checks for [OpenCV 4.11.0](https://github.com/opencv/opencv/blob/4.11.0/modules/imgproc/src/imgwarp.cpp#L3332-L3363) and [OpenCV 5.0.0](https://github.com/opencv/opencv/blob/5.0.0/modules/imgproc/src/imgwarp.cpp#L3054-L3060) distinguish table-index construction from generic dispatch. The latter still includes fallback paths. The conclusion is specific to the tested wheels and inverse perspective warp. The attention intervention targets Softmax.0 and Softmax.1 in the pinned Medium export. No claim depends on a training-time module name.

## Optional raw verification

Use private storage outside the repository. DOC holds the licensed fronts and Medium files as in revision13, CACHE the paired build outputs from antigravity_delta/src/warp.py. The two warp directories are 4.11.0 and 5.0.0, both with NumPy 2.4.6. For the optional attention run add onnx 1.18.0 to the reviewer_artifact_v12/image_check environment with ONNX Runtime 1.22.1. Use new output paths. Do not run these alongside timing measurements.

~~~sh
"$CV411" round7/interpolation.py "$DOC" "$CACHE" "$OUT/warp.jsonl"
"$CV500" round7/snap.py "$DOC" "$CACHE" "$OUT/snap.jsonl"
"$OCR" round7/attention.py "$DOC" "$OUT/attention.jsonl"
for n in warp snap attention; do cmp "$OUT/$n.jsonl" "round7/$n.jsonl" || exit 1; done
~~~

## Incomplete inputs

The separate MIDV-2020 preflight did not find the locked 720-capture roster. Neither forms matching the blank calibration template nor a statement of completion supply an IAA aggregate. The pinned S28 return contains aggregate agreement, and the distance slot of revision13/numeric_only.json is empty. The complement of the strict match criterion includes values exactly at the threshold. We cannot reconstruct the 106 distances from their count. See optional_inputs.json. No inference is made from missing results.
