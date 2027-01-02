# Round 5 reproducibility

See [statistical findings](STATISTICAL_REPORT.md), [source decisions](SOURCE_ELIGIBILITY.csv), [pre-OCR conditions](PILOT_PROTOCOL.md), [design status](CONFIRMATORY_DESIGN.md) and [limitations](LIMITATIONS.md).

The new measurements are retrospective. No source met the external pilot gate. PILOT_RESULTS.csv and POWER_ANALYSIS.csv are intentionally absent. PROVENANCE_AUDIT.json records the blocked probe and the hashes of the metadata consulted. Do not retry denied sources. The six source fixtures use in-memory test archives. No network is used by the verification commands.

## Local verification

From the repository root with Linux, CPython 3.12, Poppler, libseccomp2 and a fresh environment outside the repository:

~~~sh
python -m pip install -r round4/requirements.lock
sha256sum -c round5/SHA256SUMS
python -B round4/offline.py round5/verify.py
python -B round4/offline.py round5/independent.py
~~~

The driver verifies the original R2 score pins and queue counts, reproduces CLUSTER_DEPENDENCE.json and checks both PDFs. The independent check expands repeated rows and computes the cutoff without the weighted ranking implementation. All grouping vectors in the JSON use the same sorted cluster order within each axis. No row names are exported.

## Reviewer ZIP

Use a new output directory. The original R4 allowlist is bound to the old PDFs. The following rebuild uses the baseline Git tree locally, verifies the R4 candidate digest and replaces only the listed paper, checks and analysis files. No branch switch or network operation is required.

~~~sh
out=$(mktemp -d)
bash round5/rebuild.sh "$out/candidate.zip"
unzip -q "$out/candidate.zip" -d "$out/clean"
(cd "$out/clean" && python -B offline.py verify_unified.py)
~~~

The earlier approved ZIPs stay in place. Keep the new candidate outside Git and external hosting pending approval.

## Private ingestion boundary

The adapter in gate.py is intentionally separate from source/access.py and source/annotations.py. Those utilities only inspect permitted archive metadata. The provider schema and orientation are not available here. A trusted custodian must map official annotations to a private JSON manifest, freeze its digest independently and verify the receipts before calling ingest. No auto-approval or prediction is possible from counts.

The manifest keys are receipts (SHA-256 per evidence type from gate.RECEIPTS), prior_layout and prior_doc (nonempty canonical integer exposure sets), and fields (one pre-adjudicated candidate per capture). Each field carries private integer layout, document, copy, device and capture ordinals, document_number role, reference value, template size and frame dimensions in width-height order, ordered clockwise corners starting at top left, pixel-edge box left/top/right/bottom, and the explicit safety flags tested in test_stats.py. Freeze cross-source ordinal mappings, exclusions and coordinate conventions first. Keep references and provenance files local. The adapter returns only layout, document and capture counts and cannot prove the supplied attestations. A direct raw-provider adapter and blinded physical confirmation remain blocked.
