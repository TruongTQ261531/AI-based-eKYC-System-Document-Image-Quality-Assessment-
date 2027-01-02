#!/usr/bin/env bash
# Requires local history, the pinned Python environment and Poppler.
set -euo pipefail
root=$(git rev-parse --show-toplevel)
cd "$root"
out=$(realpath -m "${1:?Provide a new candidate ZIP path outside the checkout}")
test ! -e "$out"
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
base=18f874f5e11683138f13a8c99cd8b39c89dad914
# Restore the original R4 tree inputs without touching any local branch.
mkdir "$d/baseline"
git archive "$base" round4 round2 round3 manuscript_unified manuscript_v13/references.bib antigravity_delta antigravity_factorial revision13 reviewer_artifact_v12 research/evidence_contract/g13/confirmatory_lock.json research/evidence_contract/g13/extension/se_testing/se08r_aggregate.json research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip | tar -x -C "$d/baseline"
python -B "$d/baseline/antigravity_factorial/src/build_unified_reviewer_zip.py" "$d/r4.zip"
python -B round5/package.py "$d/r4.zip" "$out"
