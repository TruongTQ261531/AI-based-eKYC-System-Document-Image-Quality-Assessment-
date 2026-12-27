# EASE 2027 RENE · version 8

[Review paper](main.pdf) · [Companion tables S1–S14](supplementary/supplementary_results.pdf) · [CSV](supplementary/csv/) · [Audit and open issues](../research/evidence_contract/rene_acceptance_strengthening/FINAL_HANDOFF.md)

Version 8 uses the historical scores. No new OCR measurement or independent cohort is claimed. The [anonymous companion ZIP](../research/evidence_contract/rene_acceptance_strengthening/artifact/reviewer_artifact_v8.zip) is separate from the historical Figshare deposit. Do not send this author repository to anonymous reviewers.

## Editable figures

| Figure | Vector PDF | TikZ | Evidence |
| --- | --- | --- | --- |
| 1 | [Admission replay](figures/workflow.pdf) | [workflow.tex](figures/workflow.tex) | Gate-only transition cells from the paired capture replay |
| 2 | [AUROC contrasts](figures/ranking.pdf) | [ranking.tex](figures/ranking.tex) | 20 intervals and original adjusted tests from the multi-engine aggregate |
| 3 | [Fixed-budget intervals](figures/forest.pdf) | [forest.tex](figures/forest.tex) | S6 degradation labels and the 46 A1 and A3 intervals at 20% from S7a |
| 4 | [Review yield](figures/yield.pdf) | [yield.tex](figures/yield.tex) | S13 yield and theoretical query ceilings for two M519-PROSP replacements |

[Shared drawing styles](figures/style.tex) use Libertine with distinct shapes and direct labels. The [generator](figures/draw.py) checks source hashes and writes the numeric TeX fragments before compiling the four standalone PDFs. For an isolated figure run pdflatex from figures/ on its named TeX file. Use the generator after edits to refresh all four and the manifest.

## Author checks and clean build

From the repository root with Python 3.12, PyMuPDF, Poppler, latexmk and TeX Live including acmart, Libertine, newtx, standalone, TikZ, pdfLaTeX and BibTeX:

```sh
python -B research/evidence_contract/rene_acceptance_strengthening/verify_claims.py
cd manuscript_v8
python figures/draw.py --build
python update_tables.py
latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex
(cd supplementary && latexmk -pdf -halt-on-error -interaction=nonstopmode supplementary_results.tex)
python check_pdfs.py
```

The first check validates the archived PDFs before rebuilding. A different TeX environment can change PDF hashes. Use a clean worktree. Run update_tables.py with --write only to regenerate S13 and S14 from reanalyzed values. The original S1–S12 CSVs are preserved. The S1 legacy pointer to S8 is clarified in the PDF. See the [receipt](GATE_RECEIPT.json) for the checked build. The paper uses acmart sigconf, review and anonymous. The [RENE call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) allows ten content pages and two additional pages of references. The landscape supplement stays separate.
