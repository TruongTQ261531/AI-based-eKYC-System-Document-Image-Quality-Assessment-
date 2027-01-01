# Offline reviewer candidate

Use a fresh directory, Linux x86-64, CPython 3.12.14, Poppler (pdfinfo and pdftotext)
and libseccomp2. Check the external SHA-256 before extraction. Install the lock
into an empty virtual environment, then disconnect. From the extracted root run

    python -m pip install -r requirements.lock
    python -m pip check
    python -B offline.py verify_unified.py

The wrapper denies new sockets in all children. With network disabled externally,
python -B verify_unified.py also works. Keep the environment and logs outside
the extraction. The manifest covers every other file. Replays write to a temporary copy.

* manuscript_unified/Ekyc.pdf (12 pages, references 11–12) and
  manuscript_unified/supplementary/supplementary_results_ekyc.pdf (64 pages)
  accompany the LaTeX and tables. The checks compare frozen evidence, not PDF build bytes across TeX versions.
* reviewer_artifact_v12, doc45, revision13 and audit_s21_human cover S1–S36
  and H1–H14. The sealed historical ZIP is verified recursively. The optional
  catalog module is used only with test fixtures. No IDNet run.
* antigravity_delta and antigravity_factorial cover S37–S39 and appendices A1–A6.
  The original six-block event prefix is a regression fixture. The full G4
  completion gate must reject it. round2/partial.py authenticates eight of ten
  blocks (5–10, 1–2). No blocks from a separate boot are pooled. S35 remains primary.
* round2/verify.py regenerates S40 and checks A6. round3/test_validation.py and
  round3/verify.py regenerate five byte-pinned CSV inputs and check S41,
  including unsuccessful fusion attempts. Numeric tolerances differ from byte checks.
  Legacy machine labels M519-PROSP correspond to M519-REUSE in the paper.

## Frozen inputs

DERIVATION.json records the source v11 archive digest and a different projected ZIP
digest. At the path expected by the original loaders we store just the one
unchanged gzip member of deidentified field scores. Copy that member unchanged
into a ZIP with DEFLATE level 9, DOS epoch 2000-01-01 00:00, Unix regular file
mode 0644. Only that container digest changes between round2/SOURCE_SHA256SUMS
and round2/SHA256SUMS. The separate v12 historical.zip remains byte-pinned.
The legacy bibliography under manuscript_v13 is a test input.

No images, transcriptions, weights, annotation keys or independent physical cohort
are supplied. These checks cannot reproduce raw-image OCR, recover missing
checkpoints, 106 individual T4 distances, or the unreturned 12-item calibration
audit. Only the 36-item test agreement was verified. Recorded timing receipts
are audited, not remeasured. No upload or new prospective result is implied.
