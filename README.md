# Testing OCR Replacements on Identity Documents

How often does an OCR upgrade change a correct value while the application still accepts the document? Which changed fields should a team inspect when its review budget is fixed?

**[Released Paper (v13)](manuscript_v13/Ekyc.pdf) · [Released Supplement (v13)](manuscript_v13/supplementary/supplementary_results_ekyc.pdf) · [Reviewer artifact](research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip) · [SHA-256](research/evidence_contract/rene_v13/artifact/SHA256SUMS)**  
**[Unified Internal Candidate Paper](manuscript_unified/Ekyc.pdf) · [Unified Candidate Supplement](manuscript_unified/supplementary/supplementary_results_ekyc.pdf) · [Previous candidate ZIP (fb5a212)](manuscript_unified/artifact/reviewer_artifact_unified.zip) · [Previous ZIP checksum](manuscript_unified/artifact/SHA256SUMS) · [Factorial, S33c & Reverse Controls](antigravity_factorial/README.md)**

## Round 7 methodological checks

[Revised S40A](round7/matrix.csv) · [Mechanism checks](round7/mechanisms.json) · [Replay and limitations](round7/README.md)

At one pooled budget per direction, Joint T4 retrieves fewer regressions than incumbent confidence on six of seven overlapping directions. The updated A3 tests subpixel precision and attention masking directly.

## Round 6 candidate

[Reproduce S43](round6/README.md) · [External results](round6/EXTERNAL_VALIDATION_REPORT.md) · [Measured costs](round6/RESULT_BY_DATASET.csv) · [Eligibility](round6/SOURCE_ELIGIBILITY.csv)

At 20% review, OldConf and Joint T4 each found three of six CORD regressions. On IDSpace the counts were zero and one of seven. The IDNet Estonia sample had no disagreements. Receipts and synthetic originals extend the evaluation, while independent physical ID capture remains unverified. The hosted record and earlier archives are unchanged.

## Round 5 candidate

[Reproduce S42](round5/README.md) · [Cluster results](round5/STATISTICAL_REPORT.md) · [Source eligibility](round5/SOURCE_ELIGIBILITY.csv)

Under pooled 20% review, the Small to Medium recall gap varies with the resampling unit. Drawing both layouts and scenes gives a range spanning zero. The mobile comparison has regressions on just seven physical IDs. The independent physical pilot remains on hold. Neither result establishes equivalence.

## Round 3 candidate

[Reproduce the sensitivity analyses](round3/README.md) · [Verified results](round3/reproducibility/round3_results.json) · [Fusion candidates](round3/reproducibility/round3_cycle2_candidates.json)

S41 separates observed changes from bootstrap means and simulated power. After excluding validation scenes, the Medium to Small recall difference spans zero. Deleting ID TD2 B reverses the ranking at proportional review but preserves the confidence lead at fixed volume. No tested fusion improves the descriptive total over confidence or entropy. The two candidate PDFs are current. The earlier archive and hosted record are unchanged.

## Round 2 evidence

[Round 2 checks and limits](round2/README.md) · [17 budget settings](round2/out/ledger.csv) · [34 extra-query comparisons](round2/out/paid.csv) · [Paired bootstrap](round2/out/bootstrap.csv)

Round 2 added S40 and updated A6 to eight of ten same-session blocks. S35 remains the completed timing study. The linked candidate ZIP predates these additions. Both archives and the hosted record are unchanged.

## Study

The study compares OCR readers on MIDV-500/2019, MIDV-2020 and DocXPand-25k. It examines admission thresholds, regression detection and the cost of reviewing changed predictions.

* **Check values even when the decision stays the same.** Four new errors on accepted captures remained after excluding two case-only differences.
* **Compare rankings on the intended workload.** At a 20% review budget, joint optical probing found 28 of 35 regressions on the mobile v4 to v5 queue. Confidence found 12. On the synthetic queue the order reversed, with 26 versus 44 of 84. [Layout sensitivity](revision13/layouts.json)
* **Measure cost by reader.** On 503 synthetic disagreements, cost-aware scheduling preserved all review weights and reduced median elapsed time by 19.2% relative to incumbent-first across three sequential rounds. [Timings](revision13/serial_summary.json)
* **Hold review counts fixed.** On v5 to Medium, joint T4 and confidence found 25 and 26 regressions at 101 inspections with or without the influential layout. [Matched budgets and disjoint fits](revision13/release_stats.json)
* **Refit both cutoffs.** The [numeric return](revision13/numeric_only.json) includes 200 confidence values and ten development distribution sets. [Replay](revision13/refit.py) reconstructs both cutoffs and all 20 hybrid AUROC contrasts. The 106 individual replay differences remain unavailable.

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
