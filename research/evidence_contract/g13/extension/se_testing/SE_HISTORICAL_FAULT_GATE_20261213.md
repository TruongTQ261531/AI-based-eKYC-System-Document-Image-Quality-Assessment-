# Historical fault and external evidence gate · 2026-12-13

Decision: **GO_BOUNDED_EMPIRICAL_SE / HOLD_ALGORITHMIC_NOVELTY / NO_GO_GENERIC_CONTRACT_METHOD**. Reviewed d7219b9e944fc2b884f7648dc17dfd69aa71eaed. No new OCR, private data, holdout, production edits, manuscript or presentation.

## Historical inventory (not five independent executable bug pairs)
| Mechanism | Source | Evidence and limitation |
|---|---|---|
| Exception propagation | eKYC be7388750a784b71fd51f12b586a2975ec61aca5 vs 5a099dab823d7bdb06e8c245dd88207bca593ea3 | Existing runner replay shows quality, geometry and parser exceptions handled by one patch, not three independent fixes. Patch also changes reserve-order validation and failure accounting; not independently replayed here. |
| Identifier representation | IDENTIFIER_CONTRACT_AUDIT_20261213.md and identifier results | Proven adapter/schema/scorer incompatibility, not a successful fixed pair; RU-ID-v1 remains HOLD. |
| Crop/page coordinate mismatch | https://github.com/docling-project/docling/issues/3030 | Reporter describes missing offsets. No verified merged before/fixed pair here. |
| Recognized text lost at export | https://github.com/docling-project/docling/issues/3839 and https://github.com/docling-project/docling/pull/3999 | Merged upstream regression test (merge df0e1e1fb4571e012c2271ed8bf9c356060fbdc9), includes xfail. Not proof of fixed behavior. Full model-dependent replay not performed. |
| Render resolution metadata | https://github.com/docling-project/docling/pull/5031 | Merged real patch, source-slice execution below. |

PR 4709 (merge 5e72863feb2a1664b3aade48f64ba8b49da6ad35) adds optional RapidOCR orientation detection; it resolves #4708, not proof that #3839 is fixed. Avoid treating it as an independent fix for export loss.

## New executed external source-slice test
PR 5031 base 2eaca3af55af653689f34e71274bb3fe36e58750, source blob 2ea2c78137168b08318df51d21667cda6d8791b9; merged 481883301e364d021e589ddeaef7927532dafb9a, source blob f1eaafc5aac92df0835e7ff525fd9d7b7a2d2466, both at docling/models/stages/ocr/tesseract_ocr_cli_model.py. Verified exact save statements and DPI assignment using connector. Executed docling_dpi_slice_probe.py with Pillow 12.3.0 on 60x30 blank synthetic PNG. Two versions x scales 3/4 x orientations 0/90 = 8 configurations. No full Docling import or OCR. No model/credential use.

| Check | Before | Fixed |
|---|---:|---:|
| PNG verifies | 4/4 | 4/4 |
| DPI present and positive at both save observations | 0/4 | 4/4 |
| DPI agrees with 72*scale (absolute tolerance .02) | 0/4 | 4/4 |

Fixed metadata: 216.0016 and 288.0106 DPI, both axes, preserved through rotation. Before: absent. At orientation zero, first/final inspect same save; not independent. Ordinary presence check detects all four buggy configurations; relational check adds zero detection. Upstream PR itself already includes conventional scale/orientation regression tests. No claim of novel algorithm, end-to-end OCR impact, independent fault multiplicity, or external validation of G13. Executed source SHA256 3245f007cdc090e3bac7b434d31f49d5df31daf910b6d4cc3e8a4148af4ddf92; raw stdout SHA256 42bbb6da9b5c5900b22cbf09df70e9c038aff8666ae7c6e6abc02df4023e0138. Reproduce with python docling_dpi_slice_probe.py.

## External corpus screen
AIFaultBench preprint https://arxiv.org/abs/2610.41094 and https://github.com/mehilshah/AIFaultBench describe 770 faults / 652 reproducible and CC BY 4.0 packaging. Actual pinned index at 416fa39d589a4c90dad66b494dda9d8d1e1c8852 (index.csv blob bb8f2660d6536392f30b63387203bceec79758ce) parsed with quote-aware CSV parser: 771 unique IDs, 653 marked reproducible, 84 marked has_fix=True, 83 both. README/index count discrepancy not resolved; flags are author metadata, not independently executed. Zero library/repository names matching OCR, Docling, Paddle, Tesseract or document (case-insensitive); not a content-level screen. Generic corpus potentially useful for broader SE, but no qualified document-pipeline subset from this screen. Do not download/install or expand scope now.

## Scientific decision
SmartGear/Keeper, conventional contract testing, regression testing and fault localization remain direct competitors. Prior local checkpoint baseline catches 19/19 constructed faults, and new upstream DPI mechanism is caught by ordinary contract validation. No demonstrated residual for a novel method. An empirical contribution does not require a new algorithm: locked G13 already supplies controlled evidence of gate-transfer risk under component replacement (720 captures/360 IDs; 30 extra erroneous and 34 correct admissions; +4.17 pp, 95% interval 2.89–5.45 pp under specified protocol). Stronger development baselines reduce observed signal to 1 pp in each exposed split, so do not claim generalized superiority or transfer effect under stronger controls. No reopen holdout. Proposed next gate is a bounded SE research-gap check on qualification of decision policies when ML components change, rather than generic fault injection; compare calibration, threshold transfer, validation and release testing prior art; use frozen evidence and clearly separate empirical from algorithmic contribution. A new method only if independently specified residual, executable change pairs and fair baselines exist. No Codex task now. G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD unchanged.
