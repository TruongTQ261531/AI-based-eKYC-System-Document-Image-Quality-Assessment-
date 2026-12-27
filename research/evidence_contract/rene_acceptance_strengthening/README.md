# RENE version 8

Start with the [author handoff](FINAL_HANDOFF.md), [intake audit](BASELINE_AUDIT.md), [source inventory](evidence_inventory.json), [analysis registry](hypothesis_registry.csv), [open inputs](cohort/independent_cohort_feasibility.md) and [release instructions](artifact/reproducibility_report.md).

Run from the repository root with Python 3.12 and the reviewer package requirements, using a fresh output directory. The reviewer scripts read the same de-identified export as the author pipeline. They use strict projections of the historical JSON.

```sh
D=research/evidence_contract/rene_acceptance_strengthening
python "$D/verify_claims.py"
python "$D/analysis/test_analysis.py"
python "$D/analysis/queue.py" --data reviewer_artifact_v8/data --out /tmp/rene-results
python "$D/analysis/sensitivity.py" --out /tmp/rene-results
python "$D/cohort/plot.py"
(cd reviewer_artifact_v8 && python smoke_test.py && python reproduce_statistics.py)
```

Only the sealed ZIP is the anonymous candidate. The reports here identify the study history. Rebuilding the author release requires a new clean check if any input changes.
