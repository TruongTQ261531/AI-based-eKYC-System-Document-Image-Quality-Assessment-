# EASE 2027 Work Package 1 · Paired gate requalification

RapidOCR Latin v5 → PP-OCRv6 Medium improved critical-field accuracy from **209/268 to 215/268** on the frozen development cohort. The common quality-and-schema gate accepted **79 → 85** captures and passed **13 erroneous captures in each configuration**. The paired replay found two newly harmful passes and two resolved harmful passes. Using the same raw OCR-confidence cutoff on both readers also changed coverage materially. Reader-specific confidence ranking reduced accepted errors at the same budget on this cohort. [Paired evidence](gate_transfer_aggregate.json)

## RQ1 · Component replacement

The replay joined 50 physical IDs, 100 byte-verified captures and 268 eligible critical-field observations per reader. All ten document types contributed five IDs each. Checkpoint chains, predicted geometry modes, input rosters and archived scorer counts reconciled. The shared completion geometry is based on the archived runtime path and recorded modes. The two previously exposed panels form one exploratory cohort. Intervals below are descriptive 95% paired bootstrap intervals from 6,000 draws stratified by document type and clustered by physical ID. [Frozen analysis protocol](GATE_TRANSFER_PROTOCOL_20261211.md)

| Unit | Correct → correct | Correct → error | Error → correct | Error → error | Correct before → after | Δ pp [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Field | 207 | 2 | 8 | 51 | 209/268 → 215/268 | +2.24 [+0.37, +4.10] |
| Capture, all eligible fields | 66 | 0 | 6 | 28 | 66/100 → 72/100 | +6.0 [+1.0, +11.0] |
| Physical ID, both captures | 29 | 0 | 3 | 18 | 29/50 → 32/50 | +6.0 [0.0, +12.0] |

The two regressions were photo dates, one date of birth and one expiry date. Both became missing. Each date role also recovered one observation. ID numbers recovered six and regressed zero. Five of eight recoveries occurred on Albanian IDs. Estonia contributed two recoveries and one regression, Finland one recovery and Spain one regression. The other six types had no discordant fields. The Russian internal-passport stratum stayed at 0/20 in both arms, and the Azerbaijani and Greek passport strata stayed at 30/30 and 10/10. Counts include every eligible field. [Stratified transitions](gate_transfer_aggregate.json)

| Field outcome | RapidOCR | PP-OCRv6 |
| --- | ---: | ---: |
| Correct | 209 | 215 |
| Missing | 48 | 48 |
| Abstained | 10 | 4 |
| Malformed | 0 | 0 |
| Wrong value | 1 | 1 |

The same observation had a wrong value under both readers, with different values. Same-wrong value agreement was 0/268, with one pair of comparable wrong values. Scans improved from 110/134 to 114/134 and photos from 99/134 to 101/134. Within physical IDs, scan-correct → photo-error counts were 11/110 and 13/114, respectively, with zero reverse transitions for either reader. The photo-minus-scan accuracy differences were −8.21 pp [−12.88, −3.73] and −9.70 pp [−15.67, −4.44]. These are separate within-reader estimates. [Field and capture tables](gate_transfer_aggregate.json)

### Secondary interventions

| Archived intervention | Scope | Field correct before → after | Recovered / regressed | Δ pp [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| Strict → domain KIE, same RapidOCR tokens and predicted geometry | 50 IDs | 135/268 → 209/268 | 74 / 0 | +27.61 [+23.88, +31.20] |
| Predicted → author quadrilateral, domain KIE | 30 IDs | 124/160 → 121/160 | 2 / 5 | −1.88 [−4.32, +0.62] |

With strict → domain KIE, 45 → 66 captures had every eligible field correct. Historical strict combined-gate coverage moved from 12/100 to 18/100 with zero harmful passes. The geometry diagnostic left 39/60 captures fully correct, with two recoveries and two regressions. Coverage under that historical gate went from 8/60 to 12/60, with one newly harmful pass. This bounds recoverability under the cached geometry intervention. The older legacy KIE scored 0/108 and 1/160 across the panels and serves as a floor diagnostic. [Secondary joint tables](gate_transfer_aggregate.json) · [Legacy receipt](G13_10_RESULTS.md)

## RQ2 · Gate reliability and transfer

Harmful means an accepted capture with at least one eligible critical-field error. Coverage and harmful prevalence use the common eligible captures as the denominator. Accepted risk uses accepted captures. False pass uses erroneous captures. Eligibility and scoring use the frozen contract. Gate decisions use reader outputs, image quality or both, with retrospective author TD3 scope used for evaluation. [Gate evidence](gate_transfer_aggregate.json)

| Gate | Coverage | Harmful prevalence | Accepted risk | False pass | New / resolved / persistent harmful |
| --- | ---: | ---: | ---: | ---: | ---: |
| Image quality | 99/100 → 99/100 | 33/100 → 27/100 | 33/99 → 27/99 | 33/34 → 27/28 | 0 / 6 / 27 |
| Prediction-only schema | 79/100 → 85/100 | 13/100 → 13/100 | 13/79 → 13/85 | 13/34 → 13/28 | 2 / 2 / 11 |
| Quality and schema | 79/100 → 85/100 | 13/100 → 13/100 | 13/79 → 13/85 | 13/34 → 13/28 | 2 / 2 / 11 |
| Native TD3, retrospective common scope | 6/40 → 29/40 | 0/40 → 0/40 | 0/6 → 0/29 | 0/1 → 0/1 | 0 / 0 / 0 |
| Archived native-confidence cutoff | 35/100 → 54/100 | 6/100 → 5/100 | 6/35 → 5/54 | 6/34 → 5/28 | 2 / 3 / 3 |

The exact common-gate transitions explain the equal harmful totals. Of 94 captures with stable admission, two accepted captures recovered and 11 stayed accepted with errors. Six previously rejected captures passed. Four became fully correct and two stayed erroneous, one scan and one photo. There were zero new rejections. Accepted risk moved by −1.16 pp [−5.54, +3.18], error-conditioned false pass by +8.19 pp [−1.79, +17.97], coverage by +6.0 pp [+2.0, +10.0] and harmful prevalence by 0.0 pp [−4.0, +4.0]. Twelve of 13 harmful passes in each arm contained only non-value errors, with one wrong-value capture in each arm. [Exact joint matrices and error composition](gate_transfer_aggregate.json)

Quality admission stayed fixed on all 100 captures. The retrospective TD3 verdict was available on all 40 author-applicable captures for both readers, with 60 outside scope. Admission changed on 25, and correctness stayed fixed in all 25. Each reader made an error on the same one eligible capture and both gates rejected it. These counts give little resolution on TD3 false-pass risk. TD3 applicability in this comparison uses author metadata. [Gate applicability and strata](gate_transfer_aggregate.json)

### Confidence requalification

Median native confidence rose from 0.9231 to 0.9456. The archived RapidOCR cutoff of 0.941013 increased coverage by 19 pp [10, 28] when applied unchanged. For each development fold, thresholds were selected on frozen scores from 40 IDs and applied to the other ten, with both modalities together. The confidence intervals condition on these realized decisions. [Thresholds, folds and score distributions](gate_transfer_aggregate.json)

| Policy, primary split unless specified | RapidOCR harmful / accepted | PP-OCRv6 with RapidOCR threshold | PP-OCRv6 with its own threshold or budget |
| --- | ---: | ---: | ---: |
| 80% calibration quantile | 22/80 | 20/92 | 14/78 |
| 80% calibration quantile, second split | 21/77 | 19/89 | 14/78 |
| ≤10% empirical calibration risk | 3/8 | 1/14 | 6/47 |
| ≤10% empirical calibration risk, second split | 5/14 | 4/16 | 9/63 |
| Exact 50% acceptance | 8/50 | — | 5/50 |
| Exact 70% acceptance | 16/70 | — | 10/70 |
| Exact 80% acceptance | 22/80 | — | 13/80 |
| Exact 90% acceptance | 26/90 | — | 18/90 |

On PP-OCRv6, recalibrating the quantile policy reduced coverage from 92 to 78 and harmful passes from 20 to 14 on the primary split. Accepted risk changed by −3.79 pp [−8.12, −0.06] and false pass fell from 20/28 to 14/28. At exactly 80 accepts per reader, accepted risk fell by 11.25 pp [−19.23, −3.41] and false pass moved from 22/34 to 13/28. At the same budget on the second split, harmful passes were 23 → 15 and accepted risk fell by 10.0 pp [−16.6, −3.3]. The label-based 10% calibration candidate had variable coverage across splits and exceeded 10% held-out risk after target requalification in both. [Paired operating-point evidence](gate_transfer_aggregate.json)

B6 uses the archived scan/photo **pair-review** endpoint. At 15 reviews per 50 IDs, B6 caught 15/21 error pairs on RapidOCR and 15/18 on PP-OCRv6, versus 13/21 and 12/18 for the best archived fixed controls B0–B5. Remaining accepted pair risk was 6/35 and 3/35. B6 caught zero wrong-value pairs in either arm. Capture-level coverage, harm and transfer comparisons use the capture policies above. [Archived conventional controls](eac_mt_method_aggregate.json)

## RQ3 · Engineering consequences

- Overall accuracy and unchanged harmful-pass totals leave two newly harmful admissions and two field regressions unreported. Retain GT-backed paired transition tests during reader upgrades. Check both per-field outcomes and admission on previously erroneous captures. The new harmful admissions came from an admission change on persistent errors, and zero previously correct captures became erroneous.
- Both photo field regressions passed the image-quality gate before and after replacement. One passed schema and the common gate before and after. Both passed the exact 80%-acceptance confidence policies on the primary split. Both were outside the retrospectively applicable TD3 subset. The quality gate’s 99% coverage and the single TD3-applicable error constrain what the respective gate comparisons can establish.
- Requalify numeric confidence thresholds when swapping readers, and compare rankings at identical acceptance budgets. On this cohort, transferring the source 80% quantile raised acceptance on the new reader by 12 captures on both splits. On PP-OCRv6, requalification removed five to six harmful passes while accepting 11 to 14 fewer captures. The exact-budget comparison gives a separate estimate of the achievable change at equal workload.

The measured endpoints concern critical-field extraction and gate admission in two reader configurations of one modular pipeline on the exposed synthetic MIDV-2020 benchmark. Wrong-value and same-wrong counts support case-level description only. [Empirical evidence](gate_transfer_aggregate.json)

## Feasibility and scientific handoff

The machine had 25.51 GB free at inventory. All 100 development images (260.10 MB) and both readers’ capture caches were present. Six required cached assets matched their pins, and the local license and README matched the entitlement receipts. The exposure ledger leaves 778 prospective IDs after excluding 192 previously exposed IDs and the 30 newly exposed development IDs. The checked cache roots contained metadata prefixes and zero complete TARs. The author FTP server returned the pinned sizes for photo, scan and template archives, accepted `REST 0` and transferred zero archive payload bytes. Indexed acquisition can reuse the existing scripts and local metadata prefixes after approval of a prospective protocol. Per-ID prospective image availability remains unverified. [Resource receipt](gate_transfer_feasibility.json) · [Work split](EASE_EMPIRICAL_GATE_WORK_SPLIT_20261211.md)

**Work Package 1 complete. `RESEARCH_SUBMISSION_HOLD` and `CONFIRMATORY_HOLD` remain in effect.** ChatGPT can review the admission churn, threshold portability and matched-budget results for scientific significance and differentiation. The confirmatory endpoint, precision target and prospective roster await that review. All observed effects come from exposed development data.

## Replay

From the research worktree with the existing environment and ignored caches:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py'
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.gate_transfer
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.gate_transfer_resources
# Optional author FTP control-channel verification
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.gate_transfer_resources --probe-ftp
```

The evaluation prints aggregate JSON. All 43 G13 tests passed and two executions produced identical JSON, with SHA-256 `eded60b55406b0f55171ceb4cb15664e56baad55d5b40efe6825deab0c2278b6` after normalizing line endings to LF. Replay requires the pinned development caches. Resource snapshots can vary with disk space and source availability. [Evaluation](gate_transfer.py) · [Targeted tests](test_gate_transfer.py) · [Inventory](gate_transfer_resources.py)
