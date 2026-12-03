# Technical QA of the anonymous v4 candidate · 3 December 2026

Baseline f36752a includes completed G05.6 and G05.7. The object reviewed is the G05 v4 build at 26753f1. G05.7 recommends retaining that build until the author selects the claim and track.

## Typesetting and content

Fresh SHA-256 checks match all three inputs/outputs listed for TeX, BibTeX and PDF in [the build receipt](build.json). Fresh pdfinfo confirms six letter pages, empty author and acmart 1.83. Text extraction recovered all six table labels, zero unresolved “??” and no known organizer, assessor, project-path or development-label markers in the extracted text and document information. The previous page-by-page visual review, URI and metadata review, embedded-font check and resolved 21 keys therefore apply to these exact bytes. No new compilation or newly rendered pages. No standalone figures.

The class options and conference line match the [Research Papers CFP](https://conf.researchr.org/track/ease-2027/ease-2027-papers). Six pages fit the ten main plus two references-only allowance. The CFP specifies the options and points to ACM's primary template. We found no numeric release pin in the track instructions. The local class dates to 2022. CTAN reports 2.22 dated 25 November 2026. The final build should record the exact official template obtained and review the layout once. The direct ACM template page returned HTTP 403 in this audit. [CTAN package record](https://ctan.org/pkg/acmart) · [ACM template](https://www.acm.org/publications/proceedings-template)

§4.2 has the correct per-case denominator 6/72, coverage loss 8/72, class capacity bounds and NA conditions for zero truth-class denominators. Preserve the distinction between a missing paired output and an emitted abstention. The 94% and 98.12% quantities are correct, but “rose” still suggests a change over time. Proposed replacement for the next build: “Under the same hypothetical mixture, sensitivity among all faults is 94%, and sensitivity conditional on observed fault truth is 98.12%.” Also remove the duplicated “the the” in the simulation paragraph. No change to the estimates or frozen source. [Equations and reconstructed probabilities](MATH.md)

## Disposition of all 15 BibTeX warnings

| Key | Warnings in the baseline | Field action in the local QA bibliography |
|---|---|---|
| r4 | publisher, address, pages | Added Curran Associates, Inc. Official export leaves pages empty and supplies no address. [Proceedings BibTeX](https://proceedings.neurips.cc/paper_files/paper/2017/file/4a8423d5e91fda00bb7e46540e2b0cf1-Bibtex.bib) |
| r5 | address | Added Bangkok, Thailand exactly as exported. [ACL Anthology](https://aclanthology.org/2024.findings-acl.899.bib) |
| r7 | pages | Added 252–270 from the journal entry. [Computer Optics](https://www.computeroptics.ru/KO/Annot/KO46-2/460212.html) |
| r10 | publisher, address, pages | Added 80–81 from the proceedings pagination and next paper on p. 82. Venue location on the cover does not establish a publisher address. [ICAI volume](https://www.icai2025.ubi.pt/Proceedings_ICAI_2025.pdf#page=80) |
| r13, r14, r19 | address, one each | Retain existing DOI, venue, publisher and pagination. No verified per-record address used. Crossref BibTeX omitted address for r13/r14 and rate-limited r19. |
| r17 | publisher, address, pages | Official export omits publisher/address and leaves pages empty. [NeurIPS dataset track BibTeX](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/f2217062e9a397a1dca429e7d70bc6ca-Bibtex-round1.bib) |
| r20 | article number without page count | Retained article identifier 106966 and removed its duplicate entry as a page range. No verified page count. |

SHA-256 of the corrected 21-entry bibliography: `9bded4a5fd2ad5f838de8aa60c85bff7abfad97410b98a1c60f07691e626cff0`.

Local sibling file `references.qa.bib` contains the supported edits. The baseline `references.bib` still reproduces the reviewed PDF. Four logged warning fields addressed in source, eleven left open. The next compiler run will determine the actual warning count. The prior [21-entry review](BIBLIOGRAPHY.md) records access limits. See [remaining tasks](READINESS.md) and [AI disclosure](PROVENANCE.md).
