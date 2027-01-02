See [Round 5](../round5/README.md) for the current S42 addendum and candidate build. The supplement now spans 65 pages.

# Unified Internal Candidate Manuscript (EASE 2027 RENE)

**[Unified Manuscript Candidate (12 pages: 10-page body + 2-page references only)](Ekyc.pdf) · [Unified Supplementary Results (65 pages, S1–S42, H1–H14, A1–A6)](supplementary/supplementary_results_ekyc.pdf) · [Earlier archive (fb5a212)](artifact/reviewer_artifact_unified.zip) · [SHA-256](artifact/SHA256SUMS)**

## Purpose and Release Boundary

This directory contains the **unified internal candidate manuscript** and a preserved archive of the previous snapshot:

1. **Sealed v13 baseline (`manuscript_v13/`):** All `S1–S36` and `H1–H14` evidence and codes are preserved verbatim. `manuscript_v13/` and `research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip` remain **strictly untouched** so v13 release verification and the anonymous Figshare URL (`https://figshare.com/s/b390ba15b1eb5ce78a17`) stay 100% consistent.
2. **Delta & RQ3 evidence (`antigravity_delta/` → Table 7, Appendices `A1–A6`):** Model parameter/vocabulary inventory, DocXPand expansion of 1,559 images from 366 validation-unseen scenes (3,722 fields), matched-vocabulary and ASCII controls, 1,800-field ONNX/OpenCV/width (`320→480`) diagnostics (`Table 7`, `A3`), clipping vs. layout recall curves (`A4`), failure-mechanism control matrix (`A5`), and primary completed 3-round CPU timing (`S35`) alongside the preliminary 8-of-10 same-session single-lane CPU series (`A6`; 4 earlier-epoch blocks excluded).
3. **Controlled P0 factorial, P1 overlap, S33c budget reversal, and reverse direction (`antigravity_factorial/` → Tables 5–6, Figure 5, Appendices `S37–S39`):**
   - `2×2` blur × non-clipping shift factorial on `198` paired MIDV-500/2019 fields across `33` disjoint evaluation IDs (`Table 6`, `Figure 5`, `S37`).
   - Exact 4-way regression-hit overlap + intact whole-scene cluster bootstrap (`1,568` scenes, `B = 10,000`) on forward `Small→Medium` (`S38`) and reverse net-improving `Medium→Small` (`+6` fields, `27` vs. `17/77`, `+12.99 pp`, 95% CI `[+1.49, +26.76] pp` at fixed `k = 68`; `Table 5`, `S39`).
   - Frozen-data verification of the **S33c budget-allocation reversal** on identical `v5→Medium` (`Q = 503`, `R = 49`): one pooled queue retrieves `31` (LowEnt) vs. `25` (Joint T4) at both `k = 101` and `k = 99`, whereas per-layout 20% quotas summing to `k = 99` reverse the winner to `11` vs. `16` without using validation labels (`Table 5`, `S39`).
4. **Expanded peer-reviewed bibliography (`references.bib`, `delta_verified.bib`):** 61 verified citations including the published ICDAR 2026 record for Archibald, Morse & Martinez (`10.1007/978-3-032-36023-6_11`) and 19 verified extension entries (`delta_verified.bib`).

5. [Round 2 checks](../round2/README.md) cover the additional screen, cluster bootstrap, field composition, width support, ROC sensitivity and two recovered same-session timing blocks.

6. [Round 3 checks](../round3/README.md) add S41 on validation-scene exclusion, layout deletion, budget allocation, failed combinations and simulated planning power. The new figure is generated from the comparison records.

## Release boundary

The archive and SHA-256 here belong to the earlier six-block build at `fb5a212`. They predate S40, S41 and the revised A6. The [anonymous record](https://figshare.com/s/b390ba15b1eb5ce78a17) has not been updated in this revision. Do not use the earlier ZIP as a synchronized copy of these PDFs.

## Build the papers

With TeX Live, acmart and latexmk installed, run from the repository root.

~~~sh
(cd manuscript_unified && latexmk -pdf -halt-on-error Ekyc.tex)
(cd manuscript_unified/supplementary && latexmk -pdf -halt-on-error supplementary_results_ekyc.tex)
~~~
