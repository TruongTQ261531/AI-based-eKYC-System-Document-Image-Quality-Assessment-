# Round 4 release record

Based on d208a9ab76880ba4d167e88ec2509db779ccdc73. Local candidate only.
The previous unified ZIP is a required input. Neither it nor sealed v13, the
manuscript, Round 2/3 evidence, external hosting or protected branch was changed.

## Rebuild from the patched checkout

Use Linux x86-64, CPython 3.12.14, Poppler 25.03.0 and libseccomp2. Install
round4/requirements.lock in a fresh virtual environment outside the repository.
With that environment active, run these commands from the repository root.

~~~sh
set -eu
dest=$(mktemp -d)
python -m pip check
python -B antigravity_factorial/src/build_unified_reviewer_zip.py "$dest/reviewer_artifact_round4_candidate.zip"
python -B round4/check_release.py "$dest/reviewer_artifact_round4_candidate.zip"
(cd "$dest" && sha256sum -c "$OLDPWD/round4/receipts/reviewer_artifact_round4_candidate.zip.sha256")
unzip -q "$dest/reviewer_artifact_round4_candidate.zip" -d "$dest/clean"
(cd "$dest/clean" && python -B offline.py verify_unified.py)
python -B round4/offline.py round4/test_round4.py
python -B round4/offline.py round4/power_check.py
sha256sum -c round4/PILOT.sha256
python -B round4/offline.py round4/pilot.py || test "$?" = 2
~~~

The release gate refuses to overwrite existing files. The allowlist pins 206
checkout entries and 131 legacy entries by name and hash. Extra documents and
wrappers are explicitly enumerated. DERIVATION.json records the reduced v11 ZIP
and its single, byte-unchanged score member. The original Round 2 manifest is
retained alongside a one-digest substitution for the new container. The v12
historical ZIP is independently pinned. See REVIEW.md for the archive map.

## Receipts

* Two builds matched byte for byte. External checks inspected 345 members,
  179 nested members, eight PDFs and two gzip streams. The PDFs match the
  baseline bytes. References [1]–[61] occupy pages 11 and 12. This checks
  presentation and provenance, not the truth of every bibliographic claim.
* The clean extraction passed 197 reported test cases plus the numeric replay
  checks. The release wrapper checked all 344 manifest entries before and after
  running the scripts in a disposable copy with new sockets denied. The five
  regenerated CSV digests and 2,899 Round 3 leaves matched. These are frozen
  replays only. No new fusion search, cohort, benchmark or OCR run.
* The old ZIP passed its 18 factorial regression cases separately. The current
  suite retains the six-block prefix test and checks the eight-block paper
  markers, S40 and S41. The S37 renderer now matches the current disclosure.
  The first staging attempt also revealed a missing numeric-export dependency.
  It is explicitly included. Twelve Round 4 fixture tests passed separately.
* The private operator software self-test passed in a separate Python 3.12.14
  environment with antigravity_delta/local/requirements.lock. This was an
  import and fixture check only, not the original authorized Python 3.11 run.
* G4 remains incomplete at eight primary blocks. No authenticated same-boot
  receipts for 3 and 4 were recovered. S35 is primary. MIDV remains blocked
  without the authorized G13 checkout, pinned plan, roster, metadata, 720
  observations, photo/scan/template archives and reader assets together.
  No midv_aggregates.json was found. The 106 historical distances, original
  capture checkpoints and 12 calibration aggregate remain unavailable.
  The verified test audit covers 36 items.

## Prospective work

The supplied CSV reproduced exactly. An independent binomial CDF calculation
checked the 20 rounded rows. The 10 pp effect reaches 80% power at 336 and 321
independent regression events for the two assumed discordance rates. The maximum
null rates over R = 1–450 are 4.218% and 4.185%. These are not document counts,
the earlier S41 cluster simulations or evidence of physical generalization.

See sources.csv and source_notes.md for the S14 addendum, PILOT.md for the
pre-OCR lock and receipts/eligibility.log for missing evidence. Exit 2 denotes
a deliberate HOLD. The gate cannot unlock from arbitrary local files. A future
rights and provenance review must explicitly approve and pin the evidence
before using the draw and scoring functions. Fixture results do not validate a cohort.
