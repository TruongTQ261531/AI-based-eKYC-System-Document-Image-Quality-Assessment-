# External cohort outcome

**NO_ELIGIBLE_DATASET_IDENTIFIED · independent empirical replication BLOCKED_INPUT.** Thirteen [sources or groups](dataset_eligibility_matrix.csv) were screened, with no eligible enrollment and zero new observations. The repository contains a prior rights audit, aggregate historical outcomes and preparatory software. The runner has no authorized new cohort, complete exposure index or matching inference assets on this host. No external accuracy, pilot or synthetic effects were measured.

The closest lead is [MIDV-Holo](https://github.com/SmartEngines/midv-holo), with artificial documents and real video. Its official markup description covers document outlines and types. It does not establish field quadrangles, transcripts, copy separation or absence of prior exposure. SIDTD explicitly derives from MIDV-2020. DocXPand generates synthetic images. Receipts and forms would address a separate domain. See the [search log](dataset_search_log.md), [rights](dataset_license_audit.md) and [independence checks](independence_audit.md).

## Feasibility

Pilot prevalence is 12/750 across fields and 12/327 among disagreements. Ten of 33 pilot templates supported regressions. Extrapolating that mix to twenty independent templates gives 7.27 expected events across 6.06 supporting templates. Even if all Holo blanks represented independent clusters, pilot-like yield could fall below the ten-template support screen. The approximate full 95% width is 54.46 points, with 11.1% normal-design power for a ten-point gain and a 38.93-point minimum effect at 80% power. The analogous 304-template scenario gives a 13.97-point width and 80.1% power. Increasing the assumed SE by 25% or 50% raises the historical design target to 474 or 682 templates. These are extrapolations under pilot-like sampling, without adjustment for verification selection or a guarantee about bootstrap coverage. Rerun plan_precision.py to reproduce 21 [planning scenarios](power_scenarios.csv). Counts cannot establish statistical adequacy or validate an actual dataset.

## Private execution if the prerequisites are met

Use the [existing requirements, source schema and prepare commands](../../rene_followup/README.md) for a new, outside-Git directory. Supply study.json with new_templates and documented rights and history. Prepare history.jsonl, frames.jsonl and provenance.md. Verify prior_crops.sha256 per the [independence audit](independence_audit.md). The private independence.json contains true for each of new_mobile_mock_source, license_reviewed, ledger_complete, crop_history_complete, no_reference_reuse, sampling_audited, near_duplicates_reviewed, script_compatible and no_model_selection_exposure **only after documented review**. Supply the pinned three recognition assets under assets. Use the parent Python 3.12 environment. The commands below continue from the parent guide with the same variable names and a fresh work directory.

```powershell
$Runner = 'research/evidence_contract/rene_v9/external_validation/external_validation_runner.py'
& $Py $Runner verify
& $Py $Runner audit --input $InputDir
& $Py $Runner lock --input $InputDir --assets $Assets --work $Work
# Save the printed digest in an independent record before inference.
$Receipt = '<previously recorded 64-character digest>'
& $Py $Runner run --input $InputDir --assets $Assets --work $Work --receipt $Receipt
```

Check every exit status before proceeding. The local lock covers input hashes, attestations, protocol, software and models. It refuses historical scope and repeated starts. Only the reference-crop study runs here. The CSV contains aggregate prioritization outcomes and the JSON also records drop counts, sample sizes and versions. Check COMPLETE.json and review outputs for disclosure before any release. No machine timing or repeated historical OCR is required.
