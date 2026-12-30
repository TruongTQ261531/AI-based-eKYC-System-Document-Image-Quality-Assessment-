# Testing OCR Replacements on Identity Documents

How often does an OCR upgrade change a correct value while the application still accepts the document? Which changed fields should a team inspect when its review budget is fixed?

**[Paper](manuscript_v13/Ekyc.pdf) · [Supplementary results](manuscript_v13/supplementary/supplementary_results_ekyc.pdf) · [Reviewer artifact](research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip) · [SHA-256](research/evidence_contract/rene_v13/artifact/SHA256SUMS)**

## Study

The study compares OCR readers on MIDV-500/2019, MIDV-2020 and DocXPand-25k. It examines admission thresholds, regression detection and the cost of reviewing changed predictions.

* **Check values even when the decision stays the same.** Six previously correct values became incorrect while the application continued to accept the capture.
* **Compare rankings on the intended workload.** At a 20% review budget, joint optical probing found 28 of 35 regressions on the mobile v4 to v5 queue. Confidence found 12. On the synthetic queue the order reversed, with 26 versus 44 of 84. [Layout sensitivity](revision13/layouts.json)
* **Measure cost by reader.** On 503 synthetic disagreements, cost-aware scheduling preserved all review weights and reduced median elapsed time by 19.2% relative to incumbent-first across three sequential rounds. [Timings](revision13/serial_summary.json)

The mobile panels share templates and clips. The synthetic layouts provide a separate sensitivity check. Independent validation on unseen physical documents remains open.

## Verify the release

Run from the repository root with Python 3.12 in a virtual environment. The offline replay uses released scores and traces. It needs no source images, OCR weights or accounts.

~~~sh
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil PyMuPDF
python -B revision13/package.py --check
release=research/evidence_contract/rene_v13/artifact
(cd "$release" && sha256sum -c SHA256SUMS)
review=$(mktemp -d)
unzip -q "$release/reviewer_artifact_v13.zip" -d "$review"
(cd "$review" && python -B verify.py)
~~~

[Reproduction guide](revision13/README.md) · [Evidence limits](revision13/RELEASE_BOUNDARY.md) · [Build the paper](manuscript_v13/README.md) · [Recovery index](ref/README.md)

For anonymous review, distribute the verified ZIP through the anonymous channel. This GitHub repository identifies the authors.
