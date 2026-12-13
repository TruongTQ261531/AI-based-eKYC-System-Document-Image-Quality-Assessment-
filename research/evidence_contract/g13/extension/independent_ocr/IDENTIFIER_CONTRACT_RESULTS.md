# Identifier contract replay · 13 December 2026

**HOLD_RU_ID_V1 / NO_GO_LOCAL_RECOVERY / NOVELTY_UNESTABLISHED.** The approved grammar covers none of the ten Russian references. Keep the correction out of the production and confirmatory paths. Close this development comparison. [Audit](IDENTIFIER_CONTRACT_AUDIT_20261213.md) · [Numeric evidence](identifier_contract_aggregate.json)

## What changed

All 100 captures had identical predictions and admission decisions under B0, B1, B2 and B3. Relative to B1, B2 and B3 each added **zero correct fields, zero complete captures, zero correct admissions and zero harmful admissions**. No new wrong values, regressions or affected physical IDs occurred. This follows directly from prediction and gate equality, even where the proposed reference grammar failed. There were no Russian number or DOB emissions in any arm, and all 15 historical number omissions remain.

| Development panel | IDs | Captures | Literal correct fields | Fully correct captures | Correct admissions (IDs) | Harmful admissions (IDs) | Both captures correct, IDs |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev30 | 30 | 60 | 142/160 | 49 | 49 (27) | 1 (1) | 22 |
| pilot20 | 20 | 40 | 95/108 | 33 | 33 (18) | 0 (0) | 15 |
| Combined exposed cohort | 50 | 100 | 237/268 | 82 | 82 (45) | 1 (1) | 37 |

Original literal accuracy was 88.43%, coverage 83%, and accepted risk 1/83. The existing wrong Finnish admission persisted. Outside Russian scope, all nine types (90 captures, 45 IDs, 248 fields) had identical prediction objects and gate flags in all arms. The receipt includes each type, panel × type and modality. These are exposed physical IDs, with paired observations and no new independent validation.

## Applicability failure

RU-ID-v1 admits ten ASCII digits as a compact string, in groups of 4 and 6 separated by one ASCII space, or in groups of 2, 2 and 6 separated by one ASCII space each. It preserves leading zeros. The [supplied audit](identifier_contract_audit.cjs) passed its six blob checks, enumerated 512 patterns, found 511 legacy conflicts, allowed three forms and rejected 11 invalid examples.

| Reference format | dev30 | pilot20 |
|---|---:|---:|
| Compact | 0 | 0 |
| 4 + 6 with one space | 0 | 0 |
| 2 + 2 + 6 with single spaces | 0 | 0 |
| Outside v1, 2 + 2 + 6 with four ASCII spaces at each boundary | 6 | 4 |

The final row describes a post-lock observation. It was never added to the parser. The source [numbering description, section 3](https://www.consultant.ru/document/cons_doc_LAW_466454/51d3a2d43a726e22847dd3be33f75c45c756b8a7/) supports a series and number structure but cannot establish the annotation whitespace convention. The type was externally supplied.

**Full-cohort canonical accuracy is undefined.** All ten Russian number references failed v1, so none can establish a canonical hit or miss. All 258 other eligible fields remain comparable, with 237 correct on each of B1–B3. Removing ten unscorable fields does not recover anything. No unsupported reference was admitted. All 83 admissions are fully scorable. In the typed receipt, counts use only evaluable fields and fully evaluable captures as appropriate. Null full-cohort metrics and zero comparable Russian number references flag this boundary.

## What was observable in the ten Russian captures

| Reader | Captures with valid number syntax | Distinct IDs | Exact number literals | Matching date candidates | Bound numbers / DOBs |
|---|---:|---:|---:|---:|---:|
| PP-OCRv6 | 0 | 0 | 0 | 10 | 0 / 0 |
| Historical Cyrillic | 0 | 0 | 0 | 10 | 0 / 0 |
| Tesseract, all cached full-frame views | 5 | 4 | 0 | 4 | 0 / 0 |

Tesseract supplied four syntactically admissible candidates on three dev30 IDs and one on one pilot20 ID. Four other number-like segments failed the parser, all on dev30. This rejection counter covers explicit number-labelled bodies and long numeric-looking segments with at least nine digits. It is a count of observations, not of incorrect identifiers. The date column counts a matching parsed date in a whole observation or labelled body. The earlier any-span diagnostic searched more broadly. Matching date content alone supplied no usable DOB anchor. No privileged crop, author position or annotation-derived role entered a decision.

## Method and handoff

* B0 uses sealed PP-OCRv6 plus chronological extrema and the historical type-conditional completeness overlay. The original scorer and gates remain unchanged. All arms also have a separate literal and legacy-gate replay.
* B1 preserves B0 predictions. The conditional gate requires quality, valid number syntax and a valid DOB for this type. Expiry is unnecessary. The typed comparison uses the same RU-ID-v1 parser on both sides and delegates equality to the existing scorer. B1 is the reference for all typed changes.
* B2 can retain a unique observed PP spelling of a number already emitted with the same digits. There was no such emitted Russian number.
* B3 uses complete modular observations or contiguous digit groups in one sealed TSV line. It retains the source, line, literal and semantic representation privately. A printed label inline or compatible geometry in that same observation is required. The existing right/below geometry and cost limit are reused. No unlabelled format-only assignment, concatenation across lines, imputation or conflict resolution by truth. The precise [label set](identifier_contract.py) is conservative. A lack of recognized anchors under this policy cannot establish that the document lacks a label.

The [loader](identifier_cache.py) checks pinned source compatibility, both development manifests, 100 image hashes, paired IDs, four historical OCR chains, the Tesseract seal and all 260 full-frame checkpoints. It verifies 15 historical Cyrillic joins, configuration and timing. The additional Cyrillic chains and seal-file fingerprint are intake hashes. Runtime decisions were saved privately before the [scorer](identifier_evaluate.py) accessed any references. The hold applies to the real contract. Synthetic tests demonstrate behavior only under the allowed forms.

From the research root in the existing environment, with authorized private caches, run

```powershell
node research/evidence_contract/g13/extension/independent_ocr/identifier_contract_audit.cjs
$m = 'research.evidence_contract.g13.extension.independent_ocr'
$py = '.venv/Scripts/python.exe'
& $py -B -m unittest -v "$m.test_identifier_contract"
& $py -B -m "$m.identifier_cache"
& $py -B -m "$m.identifier_evaluate"
```

Ten Python tests passed. Repeated replay checks existing bytes. Receipt SHA-256 is `df8048b1bf6b4ecb912e996e939662d4a678dd005c3190490f4aa6ee4b644f0a`. Zero OCR calls, new assets or holdout accesses. G13 confirmation, the tested OCR fallback NO-GO, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain in force.
