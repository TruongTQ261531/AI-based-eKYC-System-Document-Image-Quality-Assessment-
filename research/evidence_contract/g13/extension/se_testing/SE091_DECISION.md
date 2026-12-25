# SE.09.1 · Independent replication local preflight · 14 December 2026

**HOLD independent replication. The specified EasyOCR comparison cannot run locally.** No enrollment, threshold fit, lock or confirmation. This is a feasibility result. It supplies no new evidence for or against semantic regressions on another generation pair.

[Preflight design](SE09_INDEPENDENT_REPLICATION_FEASIBILITY_20261214.md) · [Aggregate receipt](se091_receipt.json) · [Read-only inventory](se091_preflight.py)

## Runtime and provenance

The installed EasyOCR 1.7.2 config and reader match the [pinned registry](https://github.com/JaidedAI/EasyOCR/blob/c4f3cd7225efd4f85451bd8b4a7646ae9a092420/easyocr/config.py) and [reader](https://github.com/JaidedAI/EasyOCR/blob/c4f3cd7225efd4f85451bd8b4a7646ae9a092420/easyocr/easyocr.py) Git blobs. Python 3.11.4, Torch 2.14.1+cpu and torchvision 0.29.1+cpu imported. CPU tensor arithmetic passed.

* Both calls to the installed `Reader.setLanguageList` using the exact planned list failed on `fi_char.txt`. Finnish `fi` is absent from the registry. This check uses the actual character-file loader with a temporary namespace and each explicit model configuration. It does not construct a reader or deserialize weights. Providing weights alone would leave the language failure.
* The configured/default cache and application model directories lack `latin.pth` and `latin_g2.pth`. A supplemental filename search across accessible C: and D: paths found neither model nor the corresponding ZIPs. Local hashes are undefined for missing files. The application's English Gen2 checkpoint cannot stand in for Latin Gen2.
* CRAFT (83,152,330 bytes) matches the registered MD5 and the legacy V4 source URL and SHA-256. The receipt records the three registry URLs and MD5s and the measured CRAFT hashes. Registry MD5 verifies consistency with the distribution. It does not independently authenticate a model.
* [EasyOCR source](https://github.com/JaidedAI/EasyOCR/blob/master/LICENSE) carries Apache-2.0 and [CRAFT implementation](https://github.com/clovaai/CRAFT-pytorch#license) carries MIT. The [model hub](https://www.jaided.ai/easyocr/modelhub/) lists both Latin generations. Separate terms covering the distributed weights were not established in the checked materials. No inference or redistribution.

## Exposure and paired capacity

The archived lock, private plan, development manifests, roster and replacement log reconcile with the original pins. The three annotation frames join on 1,000 keys. Historical exposure covers 192 IDs including the 20 pilot cases. A further 30 development IDs leave 778 ranked candidates. The 360 selected IDs and eight additional inspected pairs are excluded. The replacement log, ranked prefixes and both on-disk modality directories agree. Mere membership in a ranked list or TAR header index gives no evidence of model use.

The two E2E English EasyOCR manifests share the same 20 MIDV-2020 identities. The V4 legacy panel adds 12 distinct IDs. All 32 are among the 192 in both historical exposure tables. Neither the checked experiment files nor a Git history search for explicit Latin checkpoint names in Python identified a prior Latin Gen1 versus Gen2 study. Exposure from vendor pretraining, deleted logs and unlinked copies remains unknown.

Two inventory passes agreed on 594 distinct keys across ten types. They scanned 44,913 text files and 12,094 image paths. Of the 594, 590 are accounted for by the historical, development, selected and replacement sets. The other four appear in figure captions in the archived D10 publisher article text. Three fall in the nine-type scope. Exclude these conservatively without assuming OCR was run. The receipt's 52 EasyOCR inventory hits measure file-level co-occurrence with the English engine name, including broad P6 membership and lineage files. Only 32 distinct IDs are directly linked to the English experiments above.

| Type | Old ceiling | Replaced | Caption only | Metadata candidates | Without cached payload |
|---|---:|---:|---:|---:|---:|
| alb_id | 42 | 0 | 1 | 41 | 41 |
| aze_passport | 43 | 0 | 0 | 43 | 43 |
| esp_id | 42 | 2 | 0 | 40 | 40 |
| est_id | 43 | 0 | 1 | 42 | 42 |
| fin_id | 42 | 0 | 0 | 42 | 42 |
| grc_passport | 41 | 2 | 0 | 39 | 39 |
| lva_passport | 40 | 1 | 1 | 38 | 2 |
| srb_passport | 42 | 2 | 0 | 40 | 40 |
| svk_id | 42 | 0 | 0 | 42 | 42 |
| **Nine types** | **377** | **7** | **3** | **367** | **331** |

All 367 metadata candidates meet the frozen role map and have convex four-corner annotations in both modalities. The 45 calibration IDs remain disjoint. The weakest stratum has 38 metadata candidates before accounting for archive bytes. **324 genuinely unexposed pairs are unverified.**

The 109,563,904-byte local upright-scan TAR prefix contains complete scan payload ranges for 37 of the 39 Latvian candidates left after replacement exclusions. One also occurs in the caption inventory. That leaves 36 cached scans among 38. Raw cache residence alone cannot establish human inspection or recognizer use. Under the conservative exclusion of cached images, Latvia supplies only two IDs. The capped total is **290/324**, short by 34 even if all other strata fill. Excluding complete members alone yields the same result. This is a sensitivity to the exposure definition. An inspection-only definition has enough candidates on metadata, yet does not establish access to valid pairs. No evidence justifies silently relaxing the exclusion or reallocating the shortfall.

The [existing MIDV entitlement record](../../../MIDV2020_LICENSE_AUDIT_VI.md) and pinned publisher license and README support this internal inventory. FTP control commands verified the three archive sizes and REST support with zero payload bytes. All 3,000 cached index entries were reconciled against annotation sizes and offsets. Only headers present in local TAR segments were rehashed. Metadata and TAR keys alone cannot verify identity, image integrity or quad alignment after EXIF orientation. No prospective pair has been content-verified here. No new archive member was retrieved.

## Decision and reproduction

Retain the original effect and its concentration limitations. No estimate of cross-generation generality or novelty follows from this preflight. Synthetic and exposed-development OCR smoke, shared pixel and box checks, token adaptation, gate coverage, inference timing, memory and cost remain unmeasured. Do not infer throughput from CPU tensor arithmetic. No alternative language, reader, type or reserve was substituted. Any future reconsideration would require a prospective language specification compatible with both readers, authorized weight provenance and hashes, evidence resolving exposure for every stratum, verified pairs, and a passing common-input smoke before locking. G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain unchanged.

From the research root at base `541c2761` with the preflight files and original private caches, use the existing environment in read-only mode. The extra inventory roots cover the parent application and companion project checkouts. Substitute their local paths. The optional FTP flag only requests control metadata.

```powershell
$module = "research.evidence_contract.g13.extension.se_testing"
$roots = @("../../data","../../outputs","../../ekyc","../mentor-ekyc-v3.2.0","../g09-reproduction-20261129/research","../../../Ekyc-g06-repo/research","$HOME/.codex/worktrees/g14-paired-upgrade-qualification/Ekyc/research")
& .venv/Scripts/python.exe -B -m unittest -v "$module.test_se091_preflight"
& .venv/Scripts/python.exe -B -m "$module.se091_preflight" --models ../../models/easyocr --inventory @roots --ftp-control
```

Three synthetic tests passed. They check table status, path and structured aliases, byte-range boundaries and the per-type quota. The inventory searches structured manifests, textual identity references and image paths including ignored caches. File counts, free disk and live FTP availability can change. The exposure decision is conditional on the inspectable evidence.
