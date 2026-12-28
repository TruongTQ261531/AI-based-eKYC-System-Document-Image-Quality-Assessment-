# Isolated reproduction

A fresh Python 3.12 virtual environment with requirements.lock ran in a new directory extracted from reviewer_artifact_v10.zip, outside the checkout. No image, transcription, engine weights or account was supplied. This is an analysis replay with local TeX and installed packages, without an OS-level network isolation claim.

1. Compared extracted files with MANIFEST.sha256 and checked all 162 members for integrity and agreement with the source tree using package.py.
2. Ran python -B reproduce_all.py --build. All 47 tests passed (22 + 5 + 6 + 14). The historical queue replay checked 5,276 keys including 2,640 numeric cells with zero maximum absolute discrepancy. The runner compared 38 historical outputs and 25 new results including H5c, S6 and 480 guard labels. See replay.txt.
3. Ran reproduce_figures.py --exact. All four plotted PDFs match the recorded digests. A separate git archive build from 194a821d9b6a6f8cfc78cb253873b3ff7a3d6391 with the published PDFs and main.bbl removed regenerated identical main and companion PDFs. See manuscript_v10/build_logs and reports/author_tests.txt for 19 additional tests. Byte equality depends on the specified TeX stack.
4. The unauthenticated raw GitHub download returned 200 and matched SHA-256 5195eb63fff9d4ffb135efb875bd8c15d7f3f301da872a046861c84d5033356d. Its source URL identifies the authors. G10 remains open for double-anonymous delivery. No service receipt or new Figshare deposit exists. Do not send an author GitHub link to reviewers. A separately authorized anonymous host or submission attachment must provide these same bytes. The historical Figshare link was not substituted.

The anonymous copy carries a review-use notice and identifies the project software license. Attribution in the original repository is withheld during review. Confirm redistribution terms with the rights holder before a separate public deposit.
