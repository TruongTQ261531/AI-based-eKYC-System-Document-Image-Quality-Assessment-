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

Confirm the disclosure, submission rules and references against publisher records. Two independent readers must complete the S21 and S23 forms before any claim of human agreement. Only the author uploads the exact release to Figshare and verifies a fresh anonymous download. The IDNet runner is optional and has been tested on synthetic fixtures only.
