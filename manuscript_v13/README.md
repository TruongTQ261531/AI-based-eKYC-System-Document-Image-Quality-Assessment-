# EASE RENE review copy

[Paper](Ekyc.pdf) · [Supplementary results S1–S36 and H1–H14](supplementary/supplementary_results_ekyc.pdf) · [Reviewer ZIP](../research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip) · [Verification limits](../revision13/RELEASE_BOUNDARY.md)

The author maintains the private Figshare record. The public repository contains identifying history and is not the review link. Keep all datasets, reference strings, individual human returns and private provenance files outside Git.

## Build

Use the pinned scientific environment in reviewer_artifact_v12/requirements.lock, Python 3.12, PyMuPDF, Poppler, TeX Live with acmart, latexmk and TikZ. Run from the checkout root.

~~~sh
python revision13/render.py
cd manuscript_v13
python update_tables.py
python figures/draw.py --build
(cd figures && pdflatex -interaction=batchmode -halt-on-error paired_headroom_figure.tex)
latexmk -g -pdf -interaction=nonstopmode -halt-on-error Ekyc.tex
(cd supplementary && latexmk -g -pdf -interaction=nonstopmode -halt-on-error supplementary_results_ekyc.tex)
python check_pdfs.py
~~~

The release workflow verifies the committed ZIP against both PDF files before rebuilding. Use a separate directory for testing a fresh build. A machine-dependent PDF digest can change with the TeX distribution.

## Outstanding human actions

Confirm the disclosure, submission rules and references against publisher records. S36 reports the [two independent readings](../audit_s21_human/README.md) for all 36 test identifiers shared by S21 and S23. Retain completed forms and their original order key privately. Only the author uploads the exact release to Figshare and verifies a fresh anonymous download. Use the [blind calibration kit](../audit_s21_human/calibration_12/README.md) for the separate pending set of 12. See the [private export guide](../tools/NUMERIC_EXPORT.md) for the optional historical evidence check.

### Check the anonymous download

After updating the existing private item, open the URL printed on page 10 in a signed-out session. Inspect the landing page for identifying metadata. Download the individual reviewer ZIP (not a site-generated ZIP of multiple files). From the checkout root, run the command below with the actual downloaded path.

~~~powershell
py -3.12 manuscript_v13/check_download.py "$HOME/Downloads/reviewer_artifact_v13.zip"
~~~

The check compares a separate copy against the release digest and tests ZIP integrity. It cannot attest which site served that copy or whether the landing page is anonymous. Never submit the identifying GitHub URL as the reviewer link.

### Source checks for the bibliography

See the [citation review by current PDF number](REFERENCE_CHECK.md) for sources, conflicts and remaining publisher checks.

* DocXPand-25k author order and title agree in the [July 30 index](https://github.com/JasmineAIGC/ArXiv_CV_Papers_Daily/blob/a9bf76c26f5977bbf14303f034b4e5f6bf7b0b03/data/2024-07/2024-07-30.md) and a [second index](https://github.com/TTXS123OK/CVPapers/blob/3ef8eb28d74bcc0326a2b71cf2fb22a25896c9d0/cs.CV/2024/07/20240730.md#L299-L306).
* The [accepted LOCUS manuscript](https://github.com/Shikhar2004-prog/LOCUS-OCR-Verification/tree/c0965b84048204a10807c712221c25f4fe1a1989/accepted_paper) supersedes the status in the root README. The authors confirm acceptance in Journal of Innovative Image Processing. For the final volume, issue, pages and DOI, the bibliography uses author-supplied publication metadata. The DOI resolver was unavailable.
* The [Read-Alike Test citation](https://github.com/Hajime-Institute/read-alike-test/blob/feaf8ffdc66ab8fd14e493847d47d754ece83381/README.md#L306-L312) reports submission to IJDAR and review in progress.
* The RiskBlend reference links the arXiv preprint once. Its [software repository](https://github.com/ST-Lab-Srinivasan/ML-Regression-Test-Prioritization) gives provisional proceedings metadata. Confirm the final CASCON record, including pagination, before submission.
