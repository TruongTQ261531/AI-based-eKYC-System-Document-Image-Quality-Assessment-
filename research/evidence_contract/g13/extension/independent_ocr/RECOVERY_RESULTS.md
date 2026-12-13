# Independent OCR and document-number recovery · 13 December 2026

**NO_GO for the tested Tesseract fallback. Neither development screen passed.** Across 15 unresolved captures on ten physical IDs, every tested runtime overlay recovered zero exact numbers, zero complete captures and zero additional correct admissions. Some line-based fills admitted new errors. Keep the stronger conventional baseline unchanged. [Aggregate](recovery_aggregate.json) · [Software and frozen comparison](WINDOWS_RUNTIME.md) · [Protocol](INDEPENDENT_OCR_RECOVERY_PROTOCOL.md)

## Comparison on exposed development data

The 50 IDs contributed 100 captures and 268 eligible fields. Both manifests, all original image hashes, four archived modular checkpoint chains, geometry modes, paired coverage and prior Cyrillic checkpoints reconciled. Native development rectified-pixel hashes were unavailable. Tesseract received the displayed original frames, while the modular systems used predicted rectification. The contrast includes geometry, segmentation, recognition and binding. Quality was shared. The historical presence contract requires all three roles for seven externally supplied types. For other types, including Russian internal passports, the common schema can admit a number despite a missing date.

The original PP-OCRv6 output had 52 eligible omissions including 15 numbers. The historical Cyrillic fallback added 15 calls (9 dev30 and 6 pilot20, 47.756 s total), filled no fields and left the predictions unchanged. The existing chronological rule added 22 correct dates. The new experiment preserved these values and did not revisit the date rule.

| System | Correct fields | Complete captures | Correct admissions | Harmful admissions | Coverage |
|---|---:|---:|---:|---:|---:|
| Frozen PP-OCRv6 with completeness | 215/268 | 72 | 72 | 1 | 73% |
| Same outputs with chronological extrema | 237/268 | 82 | 82 | 1 | 83% |
| Independent PSM 6, words | 26/268 | 3 | 3 | 8 | 11% |
| Independent PSM 6, lines | 3/268 | 0 | 0 | 3 | 3% |
| Independent PSM 11, words | 16/268 | 0 | 0 | 8 | 8% |
| Independent PSM 11, lines | 23/268 | 0 | 0 | 10 | 10% |

Standalone arms used the input orientation on every capture. Both segmentation modes used eng+rus and the same frozen role adapter. Low standalone accuracy limits the evidence for an independent competitive reader.

### Triggered overlays

The next table reports the stronger parent plus each fallback. Only missing or abstained roles were eligible. All rows retain 237/268 correct fields (88.43%), 82 fully correct captures on 45 IDs and 37 IDs with both captures correct. All retained 82 correct admissions. Against the frozen parent the same fill and new-harm counts applied, leaving 215/268 correct fields and 72 correct admissions.

| PSM and unit | Orientation | Correct / wrong number fills | Still omitted | Newly harmful IDs | Harmful / accepted |
|---|---|---:|---:|---:|---:|
| 6 words | upright | 0 / 0 | 15 | 0 | 1/83 |
| 6 words | selected | 0 / 0 | 15 | 0 | 1/83 |
| 6 lines | upright | 0 / 1 | 14 | 1 | 2/84 |
| 6 lines | selected | 0 / 1 | 14 | 1 | 2/84 |
| 11 words | upright | 0 / 0 | 15 | 0 | 1/83 |
| 11 words | selected | 0 / 0 | 15 | 0 | 1/83 |
| 11 lines | upright | 0 / 0 | 15 | 0 | 1/83 |
| 11 lines | selected | 0 / 2 | 13 | 2 | 3/85 |

The PSM 6 line error was on an Albanian photo. Selected PSM 11 lines added two wrong numbers on Russian scans, one per panel. The higher coverage came entirely from erroneous admissions. Accepted risk rose from 1.20% to 2.38% or 3.53% in these arms. No fallback improved correct fields or complete captures in any stratum.

## Recognition and binding

Each cell counts triggered captures containing an official exact standalone or contiguous same-line span. Dates use the frozen date parser. Number spans preserve spaces. Selected views maximize mean line confidence separately by PSM. The last row is a retrospective union, unavailable as a runtime selector.

| View | Number / 15 | Birth / 15 | Expiry / 5 | Relaxed number / 15 |
|---|---:|---:|---:|---:|
| 6 upright | 2 | 6 | 2 | 2 |
| 6 at 90° | 0 | 0 | 0 | 1 |
| 6 at 270° | 0 | 0 | 0 | 0 |
| 6 selected | 1 | 5 | 1 | 1 |
| 11 upright | 1 | 9 | 2 | 1 |
| 11 at 90° | 0 | 0 | 0 | 1 |
| 11 at 270° | 0 | 0 | 0 | 0 |
| 11 selected | 1 | 6 | 2 | 2 |
| Any tested full frame | 2 | 9 | 3 | 4 |

Both exact numbers occurred as standalone words on Albanian photos, one ID per panel. No exact number appeared solely by joining words or rotating the frame. Neither word nor line binding recovered a correct number in any individual view. These two IDs support a binding limitation, below the five-ID screen. The other 13 triggered captures lacked an exact number span under the observed conditions. The two timed-out views below leave some uncertainty.

### Separately scored author-geometry diagnostic

All 15 projected number quadrilaterals matched local author geometry. On template axes, PSM 7 returned 3/15 exact lines, all three Albanian IDs. This includes one additional literal beyond full-frame OCR. Spanish and Finnish crops yielded no exact number. No crop influenced the gate.

For the ten Russian captures on five IDs, the author field angle was −90°. Neither template-axis crops nor the ten corrected crops reached one official exact match. Full frames supported six birth dates in the any-view union, yet Russian critical-field accuracy remained **0/20** on every runtime configuration. No Russian view timed out.

A [post-result spacing audit](spacing_aggregate.json) isolated the relaxed matches. All ten Russian references contained spaces. Ignoring whitespace alone matched two full-frame spans and six complete orientation-corrected crop lines on five IDs. Both full-frame matches were among the six crop matches. All six crop matches spanned multiple words. Case alone explained zero. This supports a formatting and token grouping problem on a subset. Four corrected crops still lacked a whitespace-equivalent span. Cropping, resizing and orientation change jointly, and the diagnostic uses privileged geometry. It cannot establish causal attribution, runtime recovery or safety of reformatting identifiers.

## Panel and type sensitivity

Values below are correct fields. The [receipt](recovery_aggregate.json) also reports admissions, fills and distinct-ID support for every arm by panel, type and modality. The same ID can appear in both modalities.

| Group | Eligible | Extrema | 6 words | 6 lines | 11 words | 11 lines |
|---|---:|---:|---:|---:|---:|---:|
| dev30 | 160 | 142 | 14 | 3 | 10 | 12 |
| pilot20 | 108 | 95 | 12 | 0 | 6 | 11 |
| Scan | 134 | 124 | 3 | 0 | 2 | 2 |
| Photo | 134 | 113 | 23 | 3 | 14 | 21 |
| alb_id | 30 | 27 | 5 | 0 | 2 | 2 |
| aze_passport | 30 | 30 | 9 | 0 | 4 | 4 |
| esp_id | 30 | 28 | 0 | 0 | 0 | 1 |
| est_id | 30 | 30 | 0 | 0 | 0 | 0 |
| fin_id | 30 | 28 | 0 | 0 | 1 | 2 |
| grc_passport | 10 | 10 | 0 | 0 | 0 | 0 |
| lva_passport | 28 | 28 | 4 | 2 | 5 | 8 |
| rus_internalpassport | 20 | 0 | 0 | 0 | 0 | 0 |
| srb_passport | 30 | 28 | 7 | 1 | 2 | 4 |
| svk_id | 30 | 28 | 1 | 0 | 2 | 2 |

## Measured cost and decision

The 260 full-frame calls totaled 1,905.139369 subprocess seconds (median 4.102280). Two PSM 11 rotations on the same dev30 Finnish photo timed out at 90 seconds. Both remained empty and charged. Two other PSM 11 upright calls returned no words. The 25 oracle calls added 6.818186 seconds with zero process failures. Times sum overlapping calls, excluding encoding, binding and scoring. The 24 synthetic preflight calls are separate.

| Configuration | Calls | Summed seconds |
|---|---:|---:|
| PSM 6 all upright | 100 | 596.902914 |
| PSM 11 all upright | 100 | 589.210187 |
| PSM 6 trigger only upright | 15 | 116.190053 |
| PSM 6 trigger all angles | 45 | 422.090557 |
| PSM 11 trigger only upright | 15 | 123.716652 |
| PSM 11 trigger all angles | 45 | 536.842416 |

Rows share calls. Word and line versions reuse the same TSV. The three-ID recovery criterion failed at zero. The five-ID exact-literal binding criterion failed at two. The five IDs with relaxed oracle support do not qualify. No algorithmic claim or expansion to fresh data follows. The remaining engineering question is whether a runtime-visible vertical number region can preserve exact grouping under this contract. Current evidence is insufficient to fund a new method on this signal. Historical G13 confirmation and release holds remain unchanged.
