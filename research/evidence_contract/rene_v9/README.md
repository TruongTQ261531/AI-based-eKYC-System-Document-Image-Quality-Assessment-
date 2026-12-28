# Reanalysis for RENE v9

[Paper](../../../manuscript_v9/main.pdf) · [Supplement](../../../manuscript_v9/supplementary/supplementary_results.pdf) · [Status](FINAL_GATE_REPORT.md) · [Reviewer archive](reproducibility/reviewer_artifact_v9.zip)

Start with the [baseline](BASELINE_AUDIT.md) and [input recovery](INPUT_RECOVERY_REPORT.md). Study scope, design and inference appear in [the protocol index](PROTOCOL.md). Each analysis directory contains its report and computed outputs. The [claim ledger](claim_ledger.csv) extends the 35 historical entries with keyed comparisons and their evidence level. Some rows are projections of published counts. They do not recover private outcomes.

From the checkout root, install reviewer_artifact_v9/requirements.lock under Python 3.12. The author tests also use psutil. Run the following commands.

```sh
dir=research/evidence_contract/rene_v9
python -B "$dir/verify.py"
python -B "$dir/reproducibility/package.py"
python -B "$dir/external_validation/test_external_validation.py"
python -B "$dir/literature/audit_references.py"
(cd reviewer_artifact_v9 && python -B reproduce_all.py --build)
```

Use [the paper build](../../../manuscript_v9/README.md) for TeX requirements. The anonymous replay needs no external download after package installation. Author-side --refresh switches on verify.py and package.py regenerate checksums and the release copy. Use them only after checking evidence changes. The snapshot and all v6–v8 evidence stay frozen. Private cache checks are opt-in, separate and excluded from the default run.

## Anonymous delivery

Check the [receipt](reproducibility/clean_room_results.json) against the exact ZIP. After a rights and author review, use an approved anonymous attachment or anonymous hosting option and test a signed-out download against the hash. Inspect landing-page metadata and access restrictions. Update the anonymous paper availability statement only after that check. The author repository, review reports and private input instructions must stay outside the anonymous release. The owner-confirmed historical Figshare route concerns v2, with no independent download verification here. There was no upload or submission.
