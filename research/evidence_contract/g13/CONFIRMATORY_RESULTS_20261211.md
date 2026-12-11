# EASE 2027 Work Package 2 · Confirmatory gate requalification

On identical PP-OCRv6 predictions, the transferred RapidOCR confidence cutoff admitted **30 extra erroneous captures out of 720**, an excess of **4.17 percentage points** (prespecified 95% interval **2.89 to 5.45**). The lower bound exceeded the +2 pp practical margin. Requalifying the cutoff removed those 30 erroneous admissions and 34 correct admissions. [Aggregate evidence](confirmatory_aggregate.json)

## Prospective cohort and lock

The research branch published pre-inference lock `740859ce5169a1aca2c90781d5d03971d5349eb9` before either reader processed the prospective cohort. The lock covers 360 project-unexposed physical IDs, 36 per document type, 720 captures and 1,944 eligible critical-field observations per reader. It fixes the enrolled roster, ordered capture hash chain, model and environment pins, scorer, analysis code and confidence thresholds. [Pre-inference lock](confirmatory_lock.json) · [Prospective protocol](EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md)

The selection ranked the complete 778-ID eligible candidate frame with SHA-256 within each type after excluding the 192 historical exposures and 30 additional development IDs. An adjacent reproduction worktree’s 20 archived MIDV IDs had zero overlap with that candidate frame. Eight original candidates had an author quadrilateral outside the decoded EXIF frame and were replaced by their next eligible same-type reserve before the lock. The selected images occupied 1.831 GB. The author FTP range reads verified separate photo, upright-scan and template members using their TAR headers, sizes and annotation blocks. The historical portrait or field-patch checks corroborated 355/360 pairs as unique top matches within type. The other five retained their verified author archive and template joins. Data and license receipts stayed in the local research cache, with MIDV-2020 CC BY-SA 2.5 and Generated Photos attribution recorded. [Source and entitlement receipts](confirmatory_source_receipt.json) · [Development and resource preflight](confirmatory_preflight.json)

| Development confidence policy | Frozen cutoff | Development accepts |
| --- | ---: | ---: |
| RapidOCR Latin v5 | 0.8693748584397717 | 80/100 |
| PP-OCRv6 Medium | 0.9018063934947688 | 80/100 |

Both cutoffs use the frozen whole-tie quantile rule on the 100 development captures. The primary comparison applies both numeric cutoffs to the same PP-OCRv6 scores. The practical margin is +2 percentage points in excess admitted-error prevalence over all captures. The two-sided primary interval uses variance estimated within document type, with the physical ID as the cluster. The 10,000-draw paired stratified bootstrap is a sensitivity check. The secondary paired intervals are descriptive. All effects concern the synthetic MIDV-2020 benchmark, the two installed readers and the shared geometry and domain KIE.

## RQ1 · Reader replacement

| Unit | Correct → correct | Correct → error | Error → correct | Error → error | Correct before → after | Δ pp [descriptive 95%] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eligible field | 1,504 | 13 | 78 | 349 | 1,517/1,944 → 1,582/1,944 | +3.34 [2.47, 4.22] |
| Capture, all eligible fields | 452 | 8 | 48 | 212 | 460/720 → 500/720 | +5.56 [3.75, 7.36] |
| Physical ID, both captures | 197 | 5 | 25 | 133 | 202/360 → 222/360 | +5.56 [2.78, 8.33] |

The 13 field regressions comprised six missing outputs, six wrong values and one abstention. Across both readers the missing counts were 336 → 306, abstentions 73 → 37, wrong values 18 → 19 and malformed outputs 0 → 0. Among nine pairs with two wrong values, seven agreed on the wrong value and two differed. Ten regressions were on photos and three on scans. Photo accuracy rose from 724/972 to 750/972 and scan accuracy from 793/972 to 832/972. Within readers, the photo-minus-scan gaps were −7.10 pp [−9.16, −5.14] and −8.44 pp [−10.39, −6.58]. The Russian internal-passport stratum remained at 0/144 in both configurations. Albanian IDs supplied 31 recoveries with zero regressions. Spanish IDs supplied eight of the 13 regressions and 12 recoveries. [Field states and complete type and modality tables](confirmatory_aggregate.json)

## RQ2 · Primary threshold transfer

| Policy on PP-OCRv6 | Coverage | Correct admissions | Erroneous admissions | Accepted risk | Error-conditioned false pass |
| --- | ---: | ---: | ---: | ---: | ---: |
| Transferred RapidOCR cutoff | 644/720 (89.44%) | 499 | 145 | 145/644 (22.52%) | 145/220 (65.91%) |
| Requalified PP-OCRv6 cutoff | 580/720 (80.56%) | 465 | 115 | 115/580 (19.83%) | 115/220 (52.27%) |

Of 64 captures accepted only under transfer, 30 had an error and 34 were correct. The marginal error fraction was **46.88%** (paired bootstrap 95% interval **35.85% to 58.21%**). The requalified policy admitted zero captures exclusive to it. Transfer added 8.89 pp of coverage [6.94, 10.83] and 4.72 pp of correct admissions [3.33, 6.25]. The sensitivity interval for the primary estimate was **2.92 to 5.42 pp**. Thirty distinct physical IDs contributed one extra erroneous capture each. The other 330 IDs contributed zero. [Paired policy transitions and cluster distribution](confirmatory_aggregate.json)

| Capture modality | Extra admissions | Extra erroneous admissions | Excess admitted-error prevalence |
| --- | ---: | ---: | ---: |
| Photo | 42 | 17 | 17/360 (4.72%) |
| Scan | 22 | 13 | 13/360 (3.61%) |

The 30 extra errors came from Estonian IDs (14/72 captures), Russian internal passports (8/72), Finnish IDs (7/72) and Greek passports (1/72). The other six document types contributed zero extra errors. Leave-one-type-out point estimates ranged from 2.47 pp after removing Estonian IDs to 4.63 pp after removing any type with zero extra errors. Type-level counts are descriptive. The 4.17 pp estimate reflects the balanced type mixture, and the two policies differ in coverage by design. [Type and leave-one-type-out sensitivity](confirmatory_aggregate.json)

## RQ3 · Fixed gates, regression detection and matched workload

The table compares RapidOCR with PP-OCRv6 on matched captures. Harmful prevalence uses erroneous admissions over all eligible captures. Accepted risk divides the same numerator by accepted captures, and false pass divides it by all erroneous captures. TD3 scope is determined retrospectively from author metadata.

| Gate | Coverage before → after | Harmful prevalence before → after | Accepted risk before → after | False pass before → after | New / resolved / persistent harmful |
| --- | ---: | ---: | ---: | ---: | ---: |
| Image quality | 713/720 → 713/720 | 257/720 → 216/720 | 257/713 → 216/713 | 257/260 → 216/220 | 7 / 48 / 209 |
| Prediction-only schema | 562/720 → 601/720 | 102/720 → 101/720 | 102/562 → 101/601 | 102/260 → 101/220 | 14 / 15 / 87 |
| Quality and schema | 558/720 → 597/720 | 102/720 → 100/720 | 102/558 → 100/597 | 102/260 → 100/220 | 13 / 15 / 87 |
| Native TD3, retrospective | 39/288 → 220/288 | 0/288 → 1/288 | 0/39 → 1/220 | 0/12 → 1/11 | 1 / 0 / 0 |
| Archived raw confidence cutoff | 231/720 → 393/720 | 38/720 → 65/720 | 38/231 → 65/393 | 38/260 → 65/220 | 39 / 12 / 26 |

The common quality-and-schema gate had 675 stable decisions. Seven captures remained accepted and became erroneous, and 12 remained accepted and recovered. Of 45 admission changes, nine had stable correctness and 36 changed correctness too. Harmful prevalence moved by −0.28 pp [−1.81, +1.25], while false pass among remaining errors rose by +6.22 pp [+2.50, +10.05]. Eleven of the 13 field regressions and seven of the eight capture regressions passed this gate in both configurations. Schema alone passed 12 field and all eight capture regressions in both, and image quality passed 12 field and seven capture regressions in both. The retrospective TD3 scope included two field regressions, and the target TD3 gate rejected both. Of 100 target harmful common-gate passes, 81 had only non-value errors and 19 had a wrong value. [Joint gate matrices, eligibility and composition](confirmatory_aggregate.json)

| Exact acceptance budget | RapidOCR erroneous / accepted | PP-OCRv6 erroneous / accepted | Accepted risk Δ pp [descriptive 95%] |
| --- | ---: | ---: | ---: |
| 50% | 83/360 | 59/360 | −6.67 [−10.28, −3.33] |
| 70% | 141/504 | 92/504 | −9.72 [−13.10, −6.94] |
| 80% | 171/576 | 114/576 | −9.90 [−12.50, −7.12] |
| 90% | 209/648 | 148/648 | −9.41 [−11.42, −6.94] |

The equal-budget estimates compare two recognizers and their rankings. Each bootstrap draw re-ranked both readers at the specified budget. The observed cutoff scores were unique at each reader’s budget boundary, so uniform tie handling gave the same counts. Applying each reader’s frozen quantile cutoff produced 177/593 accepted errors on RapidOCR versus 115/580 on PP-OCRv6. Transporting RapidOCR’s quantile cutoff to PP-OCRv6 produced 145/644. [All fixed confidence policies and risk–coverage points](confirmatory_aggregate.json)

## Scientific handoff

- **Threshold portability.** The primary result supports an excess above the locked 2 pp margin in this cohort. Compare downstream error prevalence and correct admissions together when requalifying a raw threshold. The higher cutoff removed 30 errors alongside 34 correct captures, and the error benefit concentrated in four types.
- **Reader regression checks.** Keep paired tests for eligibility, field correctness and gate admission when replacing a recognizer. The common gate’s net decrease of two harmful admissions concealed 13 newly harmful admissions and 15 resolutions. Tests that report only aggregate accuracy or error totals miss those transitions.
- **Review workload.** Evaluate candidate readers at identical acceptance budgets before choosing an operating point. At 80% acceptance, PP-OCRv6 had 57 fewer erroneous admissions. The budget comparison concerns reader rankings and the target-only experiment concerns numeric cutoffs.

The locked cohort supports the prespecified empirical comparison. The type balance, eight pre-inference geometry replacements, 0/144 Russian internal-passport field accuracy, sparse wrong-value and TD3 endpoints, and unknown vendor pretraining exposure bound the scope. Extraction errors quantify downstream benchmark correctness. **Work Package 2 complete. `RESEARCH_SUBMISSION_HOLD` remains in effect pending independent scientific and manuscript review.**

## Reproduction

The same rectified pixel fingerprint was verified for both readers on all 720 captures. Both reader paths completed all 1,440 executions with zero recorded failures. Paired compute took 7,150.16 seconds, including 1,804.50 for the RapidOCR path and 4,839.62 for the PP-OCRv6 path. All 49 G13 tests passed before the lock. A synthetic full-shape check exercised all 10,000 resamples and the 576-admission budget. Two replays of the real checkpoints produced identical aggregate JSON with LF-normalized SHA-256 `b868c96cbf09c9e4373b512c21be1722fe7ccb8c964b2ad8645c5d5b54eb6838`. [Exact replay commands](CONFIRMATORY_REPLAY.md) · [Targeted tests](test_confirmatory.py)
