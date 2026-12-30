# Testing OCR Replacements on Identity Documents
**Admission Errors and Fixed-Budget Review** · EASE 2027 RENE author workspace

This study examines how changing an OCR engine affects admission errors and which fields to review when the review budget is fixed.

## Current release

**[Read the paper](manuscript_v13/Ekyc.pdf) · [Companion tables](manuscript_v13/supplementary/supplementary_results_ekyc.pdf) · [Reviewer ZIP](research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip)**

The v13 review package combines S1–S36, the historical tables and the 19-source screening records. It contains the score replay, source acquisition instructions and an explicit [list of verification limits](revision13/RELEASE_BOUNDARY.md).

On mobile v4 to v5, dual probing found 28 regressions versus 12 for confidence at 81 reviews. On synthetic identifiers it found 26 versus 44 at 103 reviews. Excluding one layout reduced the budget to 66 and the gap to four hits. For v5 to Medium on the remaining eight layouts, joint T4 found 23 regressions, confidence 15 and low entropy 18. All layout jackknife intervals for these contrasts include zero. The [layout analysis](revision13/layouts.json) shows the effect of reordering the smaller queue.

On the expanded S33 grid, both global and two-temperature fits exceeded the 5% error target for both v6 readers. For Medium they admitted 1,035 and 776 fields with 96 and 54 errors respectively. See the [validation losses](revision13/S33_loss.csv), [admission decisions](revision13/S33_decisions.csv), [width contrasts](revision13/S31_width.csv) and [geometric scores](revision13/S34_geometry.csv).

## Study files

| Material | Entry point |
| --- | --- |
| Current manuscript | [Build guide](manuscript_v13/README.md) · [PDF checks](manuscript_v13/GATE_RECEIPT.json) |
| Reproduction | [Replay guide](revision13/README.md) · [Release checksum](research/evidence_contract/rene_v13/artifact/SHA256SUMS) |
| S21/S23 reference check | [36/36 matches](audit_s21_human/agreement.json) · [Protocol and verification](audit_s21_human/README.md) |
| Human calibration panel | [Blind kit for the remaining 12](audit_s21_human/calibration_12/README.md) |
| Historical numeric evidence | [Private export guide](tools/NUMERIC_EXPORT.md) |
| Sensitivity checks | [Layout, AP and feature analyses](revision13/sensitivity.json) · [T2 scores](revision13/depth_summary.json) |
| Sequential timing | [Three-round comparison](revision13/serial_summary.json) · [Recorded passes](revision13/serial_runs.json) |
| Earlier v12 evidence | [Sealed release record](research/evidence_contract/rene_v12/FINAL_V12_STATUS.md) · [Protocol](research/evidence_contract/rene_v12/PROTOCOL.md) |
| Separate external study | [XFUND protocol](reviewer_artifact_v13/PROTOCOL.md) · [Simulation design](reviewer_artifact_v13/DESIGN_STRESS.md) |

The DocXPand study uses synthetic documents. Independent physical-document validation remains open. The XFUND design is separate from the v13 paper and carries no results into the review package.

## Verify the author checkout

Run from the repository root in an isolated Python 3.12 environment.

```sh
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil PyMuPDF
python -B revision13/package.py --check
review=$(mktemp -d)
unzip -q research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip -d "$review"
(cd "$review" && python -B verify.py)
```

For anonymous review, use the verified supplement through an anonymous channel. This repository identifies the authors. Keep private images, model caches and operator logs outside Git.

## Branches and recovery

Use `main` for the paper, reproducibility code and research history. The application feasibility study remains on its own branch. The recovery index records previous branch tips, manuscript snapshots and archive checksums.

[Recovery index](ref/README.md) · [Historical replication files](replication/) · [Application feasibility branch](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/research/application-algorithm-feasibility)

Use the pinned checkout in the recovery index to rebuild older papers with their original workflows.
