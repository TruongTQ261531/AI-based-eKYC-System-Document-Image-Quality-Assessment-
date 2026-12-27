# Reviewer artifact v8

The new ZIP and its author-side verification files are in this directory. The extracted package is also tracked under reviewer_artifact_v8 at the repository root. Only the ZIP is a candidate for anonymous sharing. This is an analysis artifact. No fresh OCR inference, retrospective measurement of latency, approval of reuse rights or external publication is implied.

## Delta from v2

The original ZIP contains eleven members, including a de-identified export, the historical study aggregate, fixed-budget estimates, synthetic tests, code and metadata. It supports 40 fixed-budget comparisons. It omits the later validation replay and v7 follow-up runners, single-field timings and v8 analyses. The new ZIP reuses its score export and fixed-budget reference byte for byte. It adds aggregate admission transitions, manuscript reference tables, all four vector figure generators, planning, guard, control and cost analyses. The original two unsupported adapter modes are original and date_compat.

The absence of capture-wise gate inputs is consequential. The 6/9 and 5/8 counts can be derived from joint transition cells. Rebuilding the validation decisions and their paired intervals requires per-capture records and development data. Raw pre-null field scores cannot be recovered from gated scores. Neither OCR error mechanisms nor elapsed times can be independently adjudicated from the de-identified export. S1 and S12 are aggregate inputs for arithmetic checks. The coverage matrix separates claim-level access from figure and table generation.

## Run and inspect

Run these commands in this directory. The last command checks the extracted author copy and the actual ZIP together. The clean run requires Python 3.12, pip access or a local wheel cache, and a complete pdfLaTeX installation with the listed fonts. A TeX version change can preserve all numeric outputs and change PDF bytes. The stricter clean runner requires the original PDF hashes. The reviewer README explains how to use a different installation.

```sh
python build.py
python clean.py
python audit.py
```

The builder checks the historical ZIP digest, assembles named sources, normalizes non-finite JSON cells and writes SHA-256 entries. The clean runner extracts into a temporary directory, installs exact pins into a fresh venv, disables pip index access after installation and runs tests, figure compilation and statistical reanalysis. It shares the system TeX installation. This is process and filesystem separation, without a network sandbox. The receipt and clean-room results bind this run to the ZIP hash. Rebuild and rerun after changing inputs.

The design fixes numerical tolerances at 1e-12 absolute for v2 floats, 1e-10 absolute and relative for additional CSV comparisons, exact integer and key parity, exact rounded paper strings, and exact figure value files. The legacy aggregate contains 1,449 suppressed values, 103 undefined values, 103 nonfinite thresholds and five source nulls in the strict projection. Replay includes 88 source nulls. Sidecar files preserve reasons and source hashes. Frozen S5b and S6 reference placeholders remain unchanged. Reconstructed risk and inference cells are blank where undefined.

## Historical deposit access

A signed-out HTTPS GET of the v7 private Figshare URL failed during proxy CONNECT with HTTP 403 (Envoy). The environment blocked the tunnel before a response from Figshare. This establishes a local access restriction only. Link validity, expiry, sharing configuration, content hash and public accessibility remain unknown. No external deposit was created or changed. The historical URL cannot be represented as a verified v8 download.

## Additional release checks

The sealed archive has 75 members, including its manifest. A second build reproduced the same ZIP bytes. The author-side audit checks receipt and archive consistency, exact manuscript CSV, figure, generated table and derived-analysis reference parity. The human-readable S13 and S14 LaTeX rows are independently linked through manuscript_v8/update_tables.py.

The S8 cross-check joins only the four rounded scores already present in the public-facing inputs. Six unique signatures link to the shared studio sample. Four show a crop regression, one a wrong agreement and one a correct agreement. None has lower measured headroom. The separate crop read and the locked capture outcome are distinct endpoints. This matching cannot establish a causal mechanism, OCR string identity or that detection was correct.
