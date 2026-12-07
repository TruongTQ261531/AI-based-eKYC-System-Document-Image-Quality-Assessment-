# G13.10-D Frozen Independent Development Protocol · 7 December 2026

This protocol is locked **prior to** acquiring or observing any inference outcomes on the independent development panel.

## 1. Frozen code and configuration hashes

- `field_adapter.py`: `5b7f5293e14f9cfd582aa220ca14953282601e09e47f59225e82ef490eace7c6`
- `pilot.py`: `ae0f6793d3da60a29f3c7115114574d4c4c95e26ce723b5745ca19d8cdf37ba4`
- `score.py`: `1cd590342fc701b8cbbd2b8c74f8d2063ebd8b7ef8bd2fd64be7f317b956808c`
- `pilot_analysis.py`: `30b88a6659727fe7fc9d72bbf9fd80ae14366ad64c1de2d6b3eae40128cbb705`
- `run_modular.py`: `b32de5fe38efd535a9d1a592eca23dc8db8070a83a08c8022aeb822519c4c70d`
- `exposure_audit.py`: `9e6bb96c56464d00f12eb528666d7785b7e34d47848abd0efe69660e48fe6b44`

Reader and geometry models (identical to archived G13 modular run `2079243aed8e`):
- Localizer: `FastViT-SA24` (`fastvit_sa24.onnx`), `completion` policy (`three_parallelogram05`)
- OCR reader: `rapid_latin_v5` (`latin_PP-OCRv5_rec_mobile.onnx`, RapidOCR 1.4.4)
- Quality gate: `QualityAssessment(Settings().quality_model)` (`quality_original_transfer.pth`)
- Confidence threshold: `selector_models.json` `review_thresholds["rapid_latin_v5"]["fixed_completion"]`
- MRZ gate: `mrz` v5.0.2 (`TD3`, `autocorrect: false`)
- Oracle arm: author `doc_quad` rectified via `author_rectify` (upright corner order)

## 2. Sample selection and exposure boundary

- Population: 1,000 MIDV-2020 candidate IDs across 10 document types.
- Excluded exposure set: all **192** IDs detected across checked local inventories and cached JPGs (`midv2020`, `recovery_v4`, `vlm_lora_v2`, `vlm_lora_v2_r2`, `source_visibility_v3`, `hard_pairs_v1`, `fair_controls_v1`, `ocr_labels_v1`, `e2e_ocr_v1/v2`, `external_midv2020`).
- Target development sample: **30 physical IDs** (3 per type × 10 types; **60 paired captures**: 30 real upright scans from `scan_upright.tar` + 30 real camera photos from `photo.tar`).
- Deterministic selection rule: walk TAR entries sequentially starting past the locally indexed prefix (entries `12..26` per type in `photo.tar`), verify zero membership in the 192 exposed IDs and verified `templates.tar` pairing, and select the first 3 IDs per type ordered by `sha256("g13.10-d/20261207/" + physical_document_id)`.
- Remaining **778** unexposed candidate IDs stay completely untouched (reserved against confirmatory contamination; vendor pretraining exposure remains `UNKNOWN`).
- All 30 selected IDs are preserved; any failure to decode or join is reported as explicit attrition.

## 3. Frozen eligibility, normalization, gates, and primary arms

- Eligibility and date precision: `pilot.refs` (`id_number`, full-year `dob`, full-year `expiry_date` excluding `grc_passport` short-year dates and `rus_internalpassport` absent expiry).
- Normalization and scoring: `score.evaluate` (`split="development"`).
- Evaluated parser configurations on identical predicted-geometry OCR tokens:
  1. `original` (`research/layout_kie.py`)
  2. `combined_strict` (template-free labels + TD3 MRZ + expanded dates; abstains when unlabelled)
  3. `combined_domain` (primary recovered configuration: `combined_strict` + 3-date chronological invariant + unique non-PIN 7–10 char document-number fallback)
- Secondary oracle arm: `combined_domain` evaluated on `author_rectify` GT-quad OCR tokens.
- Standard gate baselines reported separately from two-capture cross-capture agreement diagnostic:
  - Single-capture: `quality`, `confidence`, `schema`, `mrz`, `combined`.
  - Two-capture diagnostic: both captures pass `combined` and agree on all eligible critical fields.

## 4. Meaningful operational criteria (pre-specified for G13.10-E/F)

On this independent 30-ID development panel, the recovered primary configuration (`combined_domain`) demonstrates sufficient signal to inform confirmatory planning only if ALL hold:
1. Overall critical-field accuracy escapes floor: `>= 50.0%` (`net_change_pp >= +40.0` over `original`).
2. Combined single-capture gate coverage is non-trivial: `>= 15.0%` (`>= 9/60` captures) with nonzero correct and erroneous observations across single gates (`confidence` / `schema` / `mrz`).
3. Diagnostic observability: nonzero paired transitions or gate blind-spot events exist to evaluate cross-capture reliability without parser-coverage collapse.
4. No post-outcome modification of `field_adapter.py` is permitted under this independent label; any subsequent parser edit would reclassify this panel as exposed development evidence.
