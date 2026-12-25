# G13 paired development pilot · 7 December 2026

**Decision · `NO_GO_INSUFFICIENT_SIGNAL` for a confirmatory run of the tested configurations.** The pilot verified the acquisition, pairing and evaluation workflow on real captures of mock documents. End-to-end modular accuracy was at floor, with zero capture discordances and zero combined-gate coverage. The one local VLM produced one correct field and offered zero shared schema coverage with the modular reader. These conditions prevent an informative confirmatory comparison. [Numeric evidence](pilot_aggregate.json) · [Run checkpoint](HANDOFF.md)

## Data and evidence inventory

| Component | Evidence status | Reuse and limits |
| --- | --- | --- |
| Repository and remote | VERIFIED | Started from `e08355751907d02906ca5969e13e3c9a36a7a7f2` on the G13 branch. Historical upstream baseline is `8974c544`. |
| G11 controlled benchmark | VERIFIED in the prior checkpoint | Reuse the pinned native TD3 parser. The independent recount covers 7,680 total rows, 5,760 paired rows, 1,920 missing outputs and 5,760/5,760 D4/native parity. D4 checked FAR 192/1,536 and sensitivity 1,344/4,224 refer to the legacy constructed endpoint. Native TD3, the attributed ExtractBench component and the single-segment LMDX reimplementation do not supply end-to-end capture results. [Independent receipt](../experiments/g11_20261206/independent.json) · [Scope](../experiments/g11_20261206/RESULTS.md) |
| Acquisition and entitlement | VERIFIED for this development panel | Author archive terms verified by hashes against the existing local license and README. MIDV-2020 is CC BY-SA 2.5 with Generated Photos portrait attribution. Reused 20 historical camera JPEGs totaling 77,412,400 bytes and 20 upright scanner JPEGs totaling 23,179,721 bytes. The scan retrieval used 23,200,256 bytes of validated TAR member blocks and a 1 MiB annotation prefix. Full archive digest was outside the bounded retrieval. [Author paper, §§1.1–1.3](https://arxiv.org/pdf/2107.00396) · [Historical run](../../results/external_midv2020/run.json) |
| Physical join and ground truth | VERIFIED | The publisher defines the type/filename key from the printed template through both acquisitions. Verified per-modality headers, byte counts, the original camera hashes, authored document quads and display-frame dimensions. The matched mock portrait patch had higher pixel correlation than the other same-type photo in 20/20 scans. This is a corroboration on the two-candidate pilot frame. Annotations come from the publisher and the crop references are projections of template boxes. [Input audit](verify_inputs.py) · [Counters and hashes](pilot_aggregate.json) |
| Confirmatory population and overlap | UNKNOWN | There are 1,000 scan/photo/template metadata keys, 100 per type. Prior acquisition and source manifests identify 136 overlapping IDs across the checked runs. The remaining 864 are candidates pending complete exposure, binary availability and endpoint audits. Historical model exposure outside the checked manifests and vendor training exposure are unknown. Confirmatory assignments are absent. |
| Modular OCR/KIE and quality | VERIFIED for G13 | Reuse RapidOCR 1.4.4 Latin v5, FastViT, the original quality checkpoint, the historical fixed-completion confidence point and printed-label KIE. Add a local prediction/validator adapter and a separate scorer. Document number, date of birth and expiry date remain different field roles. |
| VLM and hardware | VERIFIED execution | Original local Vintern-1B-v3_5 on RTX 3050 6 GB with BF16 CUDA. Median generation 26.52 s, total 1,135.76 s for 40 images, 2.08 GB peak GPU allocation, 1.67 GB maximum host process RSS and 3/40 outputs hit the generation cap. Modular reader plus geometry and gates had median 3.78 s and 170.30 s summed; oracle 2.75 s and 136.28 s before the one-capture orientation sensitivity. These timings differ in stage scope. [Comparator configuration](VLM_PROTOCOL.md) |
| G12 and manuscript | HISTORICAL_UNVERIFIED for any G13 outcome | Their claim boundaries remain the reference for prior work. G13 addresses a separate capture endpoint on author ground truth. [G12 closeout](../g12_r4/DOCLING_PILOT_RESULTS_20261207.md) · [Existing claim map](../paper/CLAIM_TO_EVIDENCE.md) |

The local host has an AMD Ryzen 5 7235HS with eight logical CPUs, 16.85 GB of addressable RAM and 26.87 GB free on the research volume at verification. Both model runs reused existing weights and local runtimes.

All 20 selected, previously exposed physical IDs contributed both acquisitions, with zero attrition. There were ten fixed document types, two IDs per type, and two camera conditions in the selected panel, tabletop and projective distortion, each with ten IDs. Of 60 potential field pairs, 54 were eligible. These cover 20 document numbers, 18 full-year birth dates and 16 full-year expiry dates. Four short-year date slots are excluded for the Greek passports and two expiry slots for Russian internal passports lack that field. Leading zeros and script distinctions are preserved. Typed dates require a valid full calendar date in ISO or the locked printed format for that document type. Eight IDs, or 16 captures, have the two annotated TD3 lines required for the MRZ stratum. Field and type strata appear in the aggregate. [Pilot field map](pilot.py)

## Paired accuracy and regression

| Configuration | Correct scan | Correct photo | Scan → photo regression | Photo → scan regression | Both wrong same value | Both wrong different values | Both wrong without two values |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Modular predicted geometry | 0/54 | 0/54 | 0/0 | 0/0 | 1/54 | 0/54 | 53/54 |
| Modular GT quad | 0/54 | 0/54 | 0/0 | 0/0 | 0/54 | 1/54 | 53/54 |
| Vintern base | 1/54 | 0/54 | 1/1 | 0/0 | 5/54 | 5/54 | 43/54 |

Regression denominators count fields initially correct in the stated modality. A zero denominator means undefined. The absolute discordant-pair counts are 0, 0 and 1, respectively, across 54 pairs per arm. All 40 captures had at least one critical-field failure for every arm. Modular output comprised 104 missing and four wrong-value slots across 108 fields. Vintern produced 64 malformed, 43 wrong-value and one correct slot. The photo-minus-scan effects were 0.00 percentage points for both modular arms and −1.85 points for Vintern. The stratified physical-ID bootstrap yielded [0.00, 0.00] for modular and [−3.70, 0.00] for Vintern. These are descriptive intervals on a selected panel at floor and collapse with zero or one discordance.

The post-pilot OCR-token audit found a correct standalone token for 50/54 scan and 48/54 photo fields in the predicted-geometry arm. The KIE output recovered 0/108 correctly. Standalone value presence ignores field binding, so it indicates information available to the parser. It also makes the all-zero KIE result a poor basis for estimating the effect of capture modality on OCR recognition. The existing parser relies on label and layout conventions that are a poor fit for these ten types. [Token audit](replay.py) · [Native printed-label parser](../../layout_kie.py)

## Gate decisions and valid operating points

In this table an erroneous capture is one with at least one incorrect eligible field, including missing or malformed outputs. Accepted risk is calculated among accepted captures. False pass is calculated among erroneous eligible captures. The field-level counterparts use their own denominators in the aggregate.

| Arm and gate | Coverage | Error-conditioned false pass | Accepted capture risk |
| --- | ---: | ---: | ---: |
| Modular quality | 40/40 | 40/40 | 40/40 |
| Modular historical OCR confidence | 16/40 | 16/40 | 16/16 |
| Modular schema | 0/40 | 0/40 | undefined |
| Modular native TD3, applicable only | 4/16 | 4/16 | 4/4 |
| Modular combined | 0/40 | 0/40 | undefined |
| GT quad combined | 1/40 | 1/40 | 1/1 |
| Vintern shared schema | 13/40 | 13/40 | 13/13 |

A TD3-pass decision measures native format/checksum validity of emitted MRZ lines. The evaluated critical-field output is produced by a separate KIE step. The MRZ-applicable subset has 40 field slots, of which 6/40 errors passed the predicted MRZ gate. Quality measures image suitability and reached a ceiling in this panel. At every nonzero confidence operating point in the modular run, every accepted capture contained a critical-field error.

The primary two-capture harmful-pass prevalence across physical IDs was 0/20 for modular combined, 1/20 for oracle combined and 10/20 for Vintern schema. The descriptive exact 95% intervals are [0%, 16.8%], [0.1%, 24.9%] and [27.2%, 72.8%], respectively, under the working independent common-risk binomial model. The modular zero is a consequence of sending every capture to review. The schema gate allows the same syntax in both readers. Its shared attainable matched coverage was 0/40, with undefined accepted risk. At the fixed 40/40 acceptance point both readers had 40/40 erroneous captures. The methods' observed native operating points offer different coverage and gate semantics.

## Oracle recoverability

GT-quad rectification on the same 40 inputs recovered 0/108 errors and added one harmful accepted capture, with zero net field-accuracy change. The saved standard rectifier starts at the corner nearest image top-left. The author audit found one camera capture for which that start differs by a quarter-turn from the published document orientation. A versioned sensitivity reran only that image with the authored corner order and kept the original OCR, KIE and gate settings. The recoverability and harmful-pass counts were identical. The intervention quantifies recoverability under this downstream pipeline. [Sensitivity](oracle_order.py) · [Transition counts](pilot_aggregate.json)

## Scientific gates

| Gate | Decision | Evidence |
| --- | --- | --- |
| GO_DATA | BLOCKED for confirmation | Rights, pairing and GT verified for the 20 development IDs. The eligible unexposed confirmation frame and sample requirement are unresolved. |
| GO_SIGNAL | FAIL for the tested endpoints | No modular correct-to-incorrect or reverse transitions and one Vintern discordance. A larger sample of the same floor-prone configuration risks measuring parser coverage. |
| GO_GATE | FAIL for the primary configuration | Zero combined coverage prevents interpretation of residual accepted risk. Individual-gate and Vintern schema results demonstrate diagnostic blind spots on this panel. |
| GO_COMPARATOR | PARTIAL | One fully offline reproducible comparator ran 40/40. Near-floor accuracy and zero matched schema coverage prevent a substantive reliability comparison. |
| GO_DIAGNOSTIC | PASS for feasibility | GT-quad comparison ran end to end, including orientation sensitivity. Zero fixes within this arm. |
| GO_STATISTICS | BLOCKED | Physical-ID pairing and estimators work. Observed event counts and usable coverage do not support sizing a meaningful comparison. At an assumed 1% ID prevalence, 250 and 384 independent IDs expect 2.50 and 3.84 affected IDs, with Wilson interval widths of 2.78 and 2.16 points. The assumption is a design sensitivity. [Sizing](PROTOCOL.md) |
| GO_NOVELTY | INCONCLUSIVE | A paired measurement gap remains, but the current pilot gives no publication-scale incremental result over prior OCR/selection work. [Contribution mapping](CONTRIBUTIONS.md) |

Before any submission based on G13, demonstrate on a separate development run that a domain-compatible field parser has usable correctness and acceptance coverage. Freeze the configuration before that run and record all eligible types. Use its event counts to choose a practically meaningful precision or paired effect target, verify exposure and funding-free availability at physical-ID level, and freeze one confirmatory endpoint and split before any holdout inference. The present endpoint and roster remain the archived development protocol.
