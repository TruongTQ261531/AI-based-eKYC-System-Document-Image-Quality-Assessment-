# Unified Internal Candidate Manuscript (EASE 2027 RENE)

**[Unified Manuscript Candidate (12 pages: 10-page body + ~1.75-page references)](Ekyc.pdf) · [Unified Supplementary Results (57 pages: S1–S36, H1–H14, A1–A6, S37–S38)](supplementary/supplementary_results_ekyc.pdf)**

## Purpose and Release Boundary

This directory contains the **unified internal candidate manuscript** built directly from the verified research streams integrated on `main`:

1. **Sealed v13 baseline (`manuscript_v13/`):** All `S1–S36` and `H1–H14` evidence and codes preserved verbatim. `manuscript_v13/` and `research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip` remain **strictly untouched** so release SHA-256 verification and the anonymous Figshare archive (`https://figshare.com/s/b390ba15b1eb5ce78a17`) stay 100% consistent.
2. **Delta evidence (`antigravity_delta/` → Appendices `A1–A6`):** Model parameter/vocabulary inventory, DocXPand expansion of 1,559 images from 366 scenes not seen in validation (3,722 fields), matched-vocabulary and ASCII controls, 1,800-field ONNX/OpenCV/width (`320→480`) diagnostics, clipping vs. layout recall curves (`A4`), failure-mechanism control matrix (`A5`), and transparent **G4 single-session CPU timing (`INCOMPLETE: 6/10 same-session blocks`)** + open blockers (`A6`).
3. **Controlled P0 factorial & P1 paired overlap (`antigravity_factorial/` → Table 5, Figure 5, Appendices `S37–S38`):** `2×2` blur × non-clipping shift factorial on `198` paired MIDV-500/2019 fields across `33` disjoint evaluation IDs (`S37`), and exact 4-way regression-hit overlap + whole-scene cluster bootstrap (`1,568` intact scenes, `B = 10,000`) on DocXPand Small→Medium (`S38`).
4. **Expanded peer-reviewed bibliography (`delta_verified.bib`):** 19 verified citations (`12` from `antigravity_delta/docs/verified.bib` + `7` peer-reviewed additions covering aliased resizing, metamorphic testing, structured negative flips, and ONNX conversion reproducibility; `61` citations total).

> **Candidate notice:** Do not treat `manuscript_unified/Ekyc.pdf` as a replacement for the released Figshare `reviewer_artifact_v13.zip` without an explicit release packaging step and author sign-off.

## Rebuild Commands

From `manuscript_unified/` (tested with Tectonic 0.17.0; also compatible with TeX Live `latexmk`/`pdflatex` + `bibtex`):

~~~sh
(cd figures && tectonic factorial_gap.tex)
tectonic Ekyc.tex
(cd supplementary && tectonic supplementary_results_ekyc.tex)
~~~
