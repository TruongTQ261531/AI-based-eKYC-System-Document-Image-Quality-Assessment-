# SE.08-R — Final empirical robustness and reproducibility · 2026-12-14

**CLOUD_BOUND_COMPLETE / LOCAL_EXACT_REPLAY_REQUIRED / MATERIAL_NOVELTY_RISK_REMAINS.** User prioritizes actual project quality, not manuscript. Reviewed cbe577f86e342fa2e76237621fabcee60c985480. No raw individual records, new inference, model, data, training, human task, paper edit or release. Aggregate research/evidence_contract/g13/confirmatory_aggregate.json blob ae48ff25b78b60a4bd34d5129e28a102faa7c6f8; core executed twice identically; Node wrapper and Python replay not executed here. G13 primary unchanged.

## New empirical bound

Each of the seven hidden common-gate regressions had all eligible fields correct before and an error after. Failure of independent complete valid-value presence requires at least one correct-to-nonvalue transition. Survival requires at least one correct-to-wrong-value transition and no nonvalue transition. Therefore within a stratum with h hidden captures, w correct-to-wrong-value fields, n correct-to-nonvalue fields, the survivor count is bounded [max(0,h-n),min(h,w)]. Every old-side correct capture passes presence. Hence the bound holds for common AND complete presence on both readers, conditional on independently correct required-role applicability and normalized-value validity. No runtime classifier validated.

| Type with hidden events | Hidden captures | Wrong field regressions | Nonvalue field regressions | Complete hidden bound |
|---|---:|---:|---:|---:|
| aze_passport | 1 | 0 | 2 | 0–0 |
| esp_id | 5 | 5 | 3 | 2–5 |
| fin_id | 1 | 1 | 0 | 1–1 |
| All ten types | 7 | 6 | 7 | **3–6** (stratified) |

All ten types reconciled; modality bound 1–6; intersection 3–6. At least 3/7 (42.86%) and at most 6/7 (85.71%) of these hidden regressions survive conditional complete presence; all hidden events fall within earlier seven-type scope. Stronger than SE.05's 0–7 wrong-value-containing hidden bound. RQ2 same-target confidence threshold excess under full presence remains 0–3/720; this new finding is cross-reader correctness regression, not a threshold effect. These are deterministic posthoc bounds, not replay/CI/population estimates. Presence is not semantic correctness or full validation. No first-discovery or algorithm superiority claim. SE.04 development strong hidden endpoint was zero; confirmation is already exposed, cannot be used to design selector then claim independent validation. Independent update pairs remain absent; do not revive algorithm work.

## Local exact replay (protocol specified before replay)

New se08r_cached_replay.py is an unexecuted local candidate, using the original committed_lock/load, strict 720 checkpoint provenance/payload/roster/environment checks, original scorer. No new OCR or altered caches. Stop if pins or resources fail. Conditional metadata contract: three roles for alb/aze/esp/est/fin/srb/svk/lva; Greek identifier only; Russian internal passport identifier and DOB. Valid presence is union of correct/wrong_value normalized states, independent of actual reference value given fixed valid eligibility and scorer. Check every row against map. No date repair, fitting or classifier. Five masks: none, common quality/schema, presence, common+presence, common+seven-type presence. Evaluate gate-only, same-target transfer vs requalify, cross-reader fixed-source cutoff and reader-specific cutoffs; type/modality counts, paired exploratory cluster intervals for fixed policies. Matched budgets 50/70/80/90% of full 720, finite scores within masks, original salted tie ordering, point estimates only; infeasible when either arm lacks eligible captures, never refill. Reconcile original RQ1 and joint matrices; assert stacked extra errors 11–22, presence extra errors 0–3 and complete hidden events 3–6. Contradiction is a blocker, not a reason to change masks.

## Codex local execution handoff

From research worktree root, sync branch via normal fast-forward; do not discard unrelated edits. Existing pinned Python environment:
```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -B -m research.evidence_contract.g13.extension.se_testing.se08r_cached_replay --self-test
& $python -B -m research.evidence_contract.g13.extension.se_testing.se08r_cached_replay --replay
node research/evidence_contract/g13/extension/minimal_artifact/candidate/verify.cjs
```
Check module/API compatibility and synthetic tests first. If a defect in new candidate is found, fix only new code, document delta and re-run tests. Capture stdout in ignored local scratch; no individual output. Run original confirmatory_analysis once (cache only; NEVER confirmatory_run run); compare original aggregate with LF-normalized bytes/SHA-256, report exact mismatch, never overwrite original. Record runtime, pins, counts, tests, no inference, and actual Node CLI outcome. Repeat new replay if needed for determinism. Commit reviewed aggregate results, receipt and final quality decision only, never raw roster/checkpoints/images/tokens/private paths. Stop if local caches/pins missing, no acquisition/download/new inference. No paper, release, human tasks.

Final assessment after exact results: quantify residual under strong baseline, fixed-output cutoff attenuation, equal-workload feasibility, reproducibility. Keep both negative and positive results. No guaranteed novelty increase. If no distinct validated method or independent version-pair evidence, retain scoped empirical contribution and close expansion rather than create speculative SE.09.
