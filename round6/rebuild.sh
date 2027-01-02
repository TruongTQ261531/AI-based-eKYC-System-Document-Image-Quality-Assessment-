#!/usr/bin/env bash
# Reconstruct both baselines using their exact Git trees.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out=$(realpath -m "${1:?Supply a new output ZIP outside Git}")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
mkdir "$scratch/base"
git archive 18f874f5e11683138f13a8c99cd8b39c89dad914 round4 round2 round3 manuscript_unified manuscript_v13/references.bib antigravity_delta antigravity_factorial revision13 reviewer_artifact_v12 research/evidence_contract/g13/confirmatory_lock.json research/evidence_contract/g13/extension/se_testing/se08r_aggregate.json research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip | tar -x -C "$scratch/base"
python -B "$scratch/base/antigravity_factorial/src/build_unified_reviewer_zip.py" "$scratch/r4.zip"
git archive 47d600ba1dc8022ab0a81b2325816f893dcadae1 round5 manuscript_unified round2/verify.py round3/render.py round3/verify.py | tar -x -C "$scratch/base"
python -B "$scratch/base/round5/package.py" "$scratch/r4.zip" "$scratch/r5.zip"
python -B round6/package.py "$scratch/r5.zip" "$out"
