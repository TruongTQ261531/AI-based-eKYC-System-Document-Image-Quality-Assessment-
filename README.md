# Testing OCR Replacements on Identity Documents
**Admission Errors and Fixed-Budget Review** · EASE 2027 RENE author workspace

This study examines how changing an OCR engine affects admission errors and which fields to review when the review budget is fixed.

## Current release

**[Read the paper](manuscript_v12/main.pdf) · [Download the complete review supplement](research/evidence_contract/rene_v12/artifact/anonymous_supplement.zip)**

The supplement includes the original v12 archive, the 30-page companion, the 19-source screening records and the exploratory S29 replay. The original ZIP alone covers S1–S28.

On mobile v4 to v5, dual probing found 28 regressions versus 12 for confidence at 81 reviews. On synthetic identifiers, the ordering reversed. At 103 reviews, confidence found 44 regressions and dual probing found 26. The [S29 results](research/evidence_contract/rene_v12/doc45/summary.json) include all nine layout exclusions.

## Study files

| Material | Entry point |
| --- | --- |
| Current manuscript (v12) | [Paper](manuscript_v12/main.pdf) · [Supplement](manuscript_v12/supplementary/supplementary_results.pdf) · [Build guide](manuscript_v12/README.md) |
| Evidence and limitations | [Review record](research/evidence_contract/rene_v12/FINAL_V12_STATUS.md) · [Protocol](research/evidence_contract/rene_v12/PROTOCOL.md) |
| Reproduction | [Replay guide](reviewer_artifact_v12/README.md) · [S1–S28 ZIP](research/evidence_contract/rene_v12/artifact/reviewer_artifact_v12.zip) · [Extended supplement including exploratory S29](research/evidence_contract/rene_v12/artifact/anonymous_supplement.zip) |
| External study (v13) | [XFUND protocol](reviewer_artifact_v13/PROTOCOL.md) · [Simulation design](reviewer_artifact_v13/DESIGN_STRESS.md) |

The v12 DocXPand study uses synthetic documents. Independent physical-document validation remains open. V13 contains a prospective design and inference code. Keep XFUND and filmed-ID estimates separate.

## Verify the author checkout

Run from the repository root in an isolated Python 3.12 environment.

```sh
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil
python -B research/evidence_contract/rene_v12/verify.py
```

For anonymous review, use the verified supplement through an anonymous channel. This repository identifies the authors. Keep private images, model caches and operator logs outside Git.

## Branches and recovery

Use `main` for the paper, reproducibility code and research history. The application feasibility study remains on its own branch. The recovery index records previous branch tips, manuscript snapshots and archive checksums.

[Recovery index](ref/README.md) · [Historical replication files](replication/) · [Application feasibility branch](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/research/application-algorithm-feasibility)

Use the pinned checkout in the recovery index to rebuild older papers with their original workflows.
