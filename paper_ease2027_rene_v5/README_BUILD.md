# RENE v5 — author review package

**Main reviewer manuscript:** `main.pdf`
**Separate reviewer companion:** `supplementary/supplementary_results.pdf`, supplemented by the 11 CSV tables in that folder.

## Build
The final manuscript uses `acmart[sigconf,review,anonymous]` and was built
with Tectonic 0.17.0, acmart 1.83. Recompile in the paper directory:
```sh
tectonic --keep-logs --keep-intermediates main.tex
cd supplementary
tectonic --keep-logs --keep-intermediates supplementary_results.tex
```
The build uses existing figures, generated macros and table sources; it
does not require images, OCR models, the reviewer ZIP or generation of new
measurements. The optional `tools/render_figures_v5.py` expects the exact
locked aggregate and bootstrap JSON in their original repository-relative
locations. The optional `tools/audit_v5.py` also expects the v4 source
directory and `rene_upgrade_out` as sibling directories, as well as the
pinned G13 and SE05/SE10 JSON files; it does not rerun inference or bootstrap.

## Review-only status
- Keep `macros_pending.tex` at SubmissionReadyfalse. This is an author-review
  package, not a submission or a public release.
- G4: Confirm signed-out download of the original reviewer archive from
  https://figshare.com/s/b390ba15b1eb5ce78a17 and exact SHA-256
  64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9.
- G5: Author approval of manuscript, supplement, factual and AI-use wording,
  final title, and concurrent-submission compliance.
- Do not include audit maps or internal build logs in the anonymous reviewer
  archive. They are provided for author-side traceability only. The original
  reviewer artifact is not modified by this package.
