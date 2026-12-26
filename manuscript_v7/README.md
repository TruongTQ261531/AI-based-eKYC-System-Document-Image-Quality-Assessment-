# EASE 2027 RENE · Version 7 review build

[Paper](main.pdf) · [Separate supplement](supplementary/supplementary_results.pdf) · [Tables](supplementary/csv/) · [Build checks](GATE_RECEIPT.json) · [Preserved v6](../manuscript/)

## What changed

* **S10 / P1** uses M519-PROSP to plan an independent template-level study. The estimate of 304 templates (about 6,910 fields) assumes a 10 percentage point gain, 80% target power and pilot-like variability. The table gives 18 scenarios. Different frames share source material and physical-ID independence has not been established.
* **S11 / retrospective P2** adds 40 reverse directions to the original 40 guard decisions. Seven decisions disagree. Only three comparisons fall in the 4–7 percentage point loss band, all cross-family and above the five-point cutoff. These dependent comparisons leave the same-family boundary unresolved.
* **S12 / timing-only P4** reports 1,800 timed calls on 100 historical crops. The six rows summarize repeated measurements on one CPU host. They support descriptive latency comparisons only. The earlier five-reader batch experiment used different inputs and timing conventions. The private return archive, machine identifiers and per-field data are excluded.

Independent validation (P0), prospective degradation testing (P2) and detector-to-text evaluation (P3) remain blocked pending an eligible cohort with documented provenance. The original reviewer archive and Figshare deposit are unchanged. The timing study is outside that archive.

## Verify and build

From the repository root, use Python 3 with assertions enabled. The verifier reuses the v6 checks, compares the frozen tables and bibliography, verifies both figures, checks S10 and S11 against the [planning outputs](../research/evidence_contract/rene_followup/planning/) and checks S12 arithmetic against the aggregate export. It does not run OCR or reconstruct latency percentiles from individual calls.

```sh
python -B manuscript_v7/check_v7.py
cd manuscript_v7
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
cd supplementary
latexmk -pdf -interaction=nonstopmode -halt-on-error supplementary_results.tex
```

The build used pdfLaTeX, BibTeX, ACM-Reference-Format and acmart 2.12 with the ACM fonts and pbalance. Use a complete TeX Live installation with latexmk. PDF hashes identify the checked copies. Build timestamps and TeX versions may change the hashes on rebuild.

## Review status

The anonymous ACM sigconf review paper is checked against the archived project guidance of ten content pages plus two reference pages. The landscape tables are a separate companion. The [current RENE call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) was inaccessible during this check. Confirm the current format, anonymity and supplementary upload rules before submission. Citation checks cover the preserved bibliography and its use in the text. No fresh external metadata or Figshare availability check is claimed. The author repository identifies its owner and should stay out of the anonymous submission.
