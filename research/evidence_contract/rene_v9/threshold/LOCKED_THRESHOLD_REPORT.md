# M20-CAP threshold reconstruction

The transfer arm applies the frozen v5 cutoff 0.8693748584397717 to v6 outputs. The refit arm applies 0.9018063934947688 to the same outputs. A finite score equal to the cutoff is admitted. The denominator is 720 captures. All machine-readable rates and interval endpoints are proportions. Percentage points (pp) below multiply differences by 100.

| Level | Status | Evidence |
|---|---|---|
| A · capture replay | BLOCKED_INPUT | Joint cells recover policy counts, coverage, risk and movement. No individual score, tie, abstention or roster replay here. |
| B · original cluster t | PASS | Recovered exact sufficient statistics and match to floating-point tolerance. |
| C · bootstrap distribution | PASS for distribution and percentiles | Exact empirical resampling law and a 10,000-draw replay. Original random draw sequence tied to private ID ordering remains unavailable. |
| D · analytical sensitivity | PASS | Continuous and sharp discrete checks in threshold_robustness_bound.md. |
| E · development calibration | BLOCKED_INPUT | Code and frozen cutoffs verified. Development tokens, eligibility and ties unavailable. |

## Reconstruction

The original evidence includes more than the two marginal acceptance rates. In the SE08R archive select policies, none, same_target_cutoff_transfer_vs_requalified. The joint table yields 465 correct and 115 erroneous admissions under both policies, plus 34 correct and 30 erroneous admissions under transfer alone. No opposite transitions occur. Transfer coverage is 644/720 and conditional accepted risk is 145/644. Refit has 580/720 and 115/580. Excess erroneous admissions per capture equal 30/720 = 4.166667 pp. This estimand differs from a difference of conditional risks.

The event_detail marginal_error entry reports 30 captures on 30 physical IDs. Thus each affected ID contributes exactly one positive capture. Within a type with h extra errors, h IDs have D = 1/2, the remaining 36 − h have D = 0. The four positive counts are 14 (est_id), 7 (fin_id), 1 (grc_passport) and 8 (rus_internalpassport). The variance uses sum D = h/2 and sum D² = h/4, without assuming any identity assignment. We check this against the archived G13 signed histogram (330 zeros and 30 halves), type-specific totals and the by-type joint cells. The sources share a cache and lock, so these checks do not establish independent replication.

For type j with n_j IDs use the sample variance s_j² and total N. The estimator is sum_j (n_j/N) mean(D_j) and its variance is sum_j n_j s_j²/N². The t interval with N−10 = 350 df has SE 0.651447 pp and endpoints [2.885424, 5.447909] pp. The same calculation for the additional validation masks in the CSV is retrospective and descriptive. Very sparse masked groups give unstable t approximations, including possible negative lower endpoints.

## Bootstrap

Each type resamples 36 IDs as intact pairs. The number of sampled positive IDs is Binomial(36, h/36). Convolving these laws and dividing the count by 720 yields the full conditional bootstrap law. Its inverse-CDF percentiles are [2.916667, 5.416667] pp. NumPy default_rng (PCG64, seed 20261211) multinomial weights in alphabetical type order with zero IDs before halves reproduce those endpoints using 10,000 valid draws with zero omissions. The archived program orders IDs by identifier. The canonical frequency expansion preserves the law while leaving draw-by-draw equality unverified. The SE08R after-minus-before bootstrap values are sign-reversed and endpoint-swapped for comparison.

## Reproducibility and missing inputs

Run `python -B threshold/reproduce_locked_threshold.py --artifact . --output replay` from the reviewer root. The fixed input locked_inputs.json is a projection of G13 confirmatory_lock.json and confirmatory_aggregate.json. The author utility extract_inputs.py prints the projection from those archived files. Held-out reference estimates enter only after reconstruction. The original algorithm is in G13 confirmatory_analysis.primary and gate_transfer.Bootstrap. The companion SE08R aggregate supplies joint counts and event frequencies. Tests run with `python -B threshold/threshold_unit_tests.py`.

For A, an authorized operator needs the original G13 confirmatory roster and observations, or the pre-existing capture table with ID pseudonym, type, scan/photo, unique capture, full-precision target score, correctness, quality/schema/presence and policy decisions. Original within-type ID rank is necessary for draw-order checks. Historical cache access suffices. No OCR rerun is required.

For E, confirmatory_acquire.calibrate averages token confidences (empty list gives zero). gate_transfer.select_threshold compares whole-tie sets at distinct scores, minimizes absolute distance from 80% coverage, then prefers the smaller admitted set. The lock records 80/100 for each reader using 40 pilot20 and 60 dev30 captures. The selection plan excludes prior exposure, verifying pilot exclusion and removing 30 development IDs before type-balanced enrollment. Re-establishing these conditions requires the original manifests and raw token checkpoint chains plus the exposure inventory. The t interval is conditional on frozen thresholds and excludes calibration uncertainty.

## Optional private recovery

Only after freezing any pending linkage exercise, an authorized operator with the repository can run `python -B research/evidence_contract/rene_v9/threshold/private_cache_replay.py research/evidence_contract/local/g13 --level A` and repeat with `--level E`. The optional utility is read-only, emits aggregate counters and requires the pinned historical G13 source. It was checked against the public lock and synthetic tie cases, with no execution on unavailable private inputs.

* A uses confirmatory/roster.json and confirmatory/observations/000.json through 719.json. The roster contains physical_document_id, document_type, capture_modality, fields and sha256. Checkpoints include provenance and observation.readers with confidence, combined gates, and field predictions. The archived checkpoint chain binds these bytes. No images are needed. The script recovers sorted within-type ID order, capture ties, missing observations and abstentions. Compare to threshold_replay.csv and threshold_bootstrap_results.json.
* E uses the roster, captures.jsonl, dev_panel/dev_captures.jsonl, modular_2079243aed8e/NNN_predicted.json, dev_panel/dev_modular_15a73ae74a63/NNN_predicted.json and qualification/pp-v6-medium/{pilot20,dev30}/NNN.json. It verifies panel and token-chain hashes, image alignment, ID non-overlap and whole-tie selection. Rechecking every earlier exposure additionally requires the original historical exclusion ledger.
