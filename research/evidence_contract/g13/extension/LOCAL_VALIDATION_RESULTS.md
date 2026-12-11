# G13 extension · Local development-cache validation

On 11 December 2026, the local replay reconciled all 50 exposed physical IDs, 100 captures and 268 eligible fields per reader. PP-OCRv6 omitted 52 fields. Its typed candidate sets contained the correct value for 36, including **26 with multiple candidates**. The ordinary singleton diagnostic found 10 correct values and three incorrect values. These are field-level checks. The supplied scripts generated no repaired predictions. [Local omission receipt](dev_omission_probe_local_receipt.json)

## Provenance and replay

The research worktree and GitHub branch both pointed to `4cbb7bcba29f59f080d165fe9f32f4d19e45343d` at preflight. The tracked G13 files matched that revision. Both development manifest hashes and all four archived reader checkpoint chains matched the G13 development provenance. The replay checked each cache entry's image fingerprint against the manifest and the PP-OCRv6 run's manifest fingerprint. The local production-trust edit stayed outside the extension. This run used the existing Python 3.11.4 environment and only the cached pilot20 and dev30 cohorts. [Frozen qualification protocol](../QUALIFICATION_PROTOCOL.md) · [Archived development provenance](../gate_transfer_aggregate.json)

From the pinned G13 worktree, with the ZIP entries unpacked to the ignored scratch directory:

```powershell
$repo = (Get-Location).Path
$python = '.\.venv\Scripts\python.exe'
$handoff = 'research/evidence_contract/local/g13/extension_handoff'
& $python -B "$handoff/contract_opportunity_audit.py" --repo $repo
& $python -B "$handoff/dev_omission_probe.py" --self-test
& $python -B "$handoff/dev_omission_probe.py" --repo $repo
```

The commands printed JSON. The two local receipts preserve the original stdout with LF line endings. Measured elapsed times were 0.80 s for the pinned contract audit, 0.23 s for the five-check self-test and 22.43 s for the cache probe. A separate recount on the same exposed caches verified the target status split and the capture-level overlap below. The omission probe requires the exact reviewed HEAD and unmodified tracked G13 source. Use that pin and its development caches for future replay. The committed extension stores the same ZIP entries and the local receipts alongside them.

| Artifact | SHA-256 |
| --- | --- |
| Input ZIP | `5c1a02d2097541ee23b842b786e60d71ae138632590746af913421342dac64bf` |
| `G13_EXTENSION_DECISION.md` | `8f21db6c5ff7988a8d8d22ac9eda378fd708aef55a3541f63bef974b5ddb95a8` |
| `contract_opportunity_audit.py` | `3bd39149c55526fd44da49add92991b1b26783680d8088021365d2cd9212c0c8` |
| `audit_result.json`, supplied reference | `55280df0c415c653ede0e087dfd0f1ed609a908846aab8723649354540825c71` |
| `dev_omission_probe.py` | `dd8a8da346533a7c03d6bb867d328ef49b1cb68fdc596d8f15352dc8733a5e3d` |
| `contract_opportunity_local_receipt.json` | `6fdc16ae18ff2e88081eb306fddc7accdb52d8f87fe4362d050f4caad87eef32` |
| `dev_omission_probe_local_receipt.json` | `fa6116f50efa1b2433a432fb3a3b881350fb096f4f00369add82eab0227b443e` |

## Pinned contract audit

All results matched the supplied reference receipt apart from the execution-mode field. The local run loaded the three gate functions and the historical development aggregates from the pinned Git commit. Across 250 synthetic states and 400 invalid-to-missing/abstained mutations, the prediction-dependent schema changed **24 rejects to accepts**. An independently fixed complete-field contract showed **zero** corresponding transitions. It also rejected all four single-date erasures from a valid complete record, which the original gate continued to admit. This is ordinary required-field validation applied to the stated scope. [Reference receipt](audit_result.json) · [Local contract receipt](contract_opportunity_local_receipt.json)

| Fixed acceptance budget | Target errors, primary / second split | Oracle minimum with frozen outputs | Headroom, primary / second split |
| ---: | ---: | ---: | ---: |
| 50 | 5 / 4 | 0 | 5 / 4 |
| 70 | 10 / 10 | 0 | 10 / 10 |
| 80 | 13 / 15 | 8 | 5 / 7 |
| 90 | 18 / 20 | 18 | 0 / 2 |

At most 73 target captures are complete over eligible fields. Accepting 80 therefore includes at least seven incomplete captures as well as at least eight erroneous captures. The minima describe what selection could achieve on fixed predictions under perfect knowledge. They give no estimate of repair performance. [Local contract receipt](contract_opportunity_local_receipt.json)

## Paired replay and completeness baseline

| Reader | Correct fields | Common gate accepted / erroneous / correct | With completeness overlay accepted / erroneous / correct | Accepted risk before → after |
| --- | ---: | ---: | ---: | ---: |
| RapidOCR Latin v5 | 209/268 | 79 / 13 / 66 | 67 / 1 / 66 | 13/79 → 1/67 |
| PP-OCRv6 Medium | 215/268 | 85 / 13 / 72 | 73 / 1 / 72 | 13/85 → 1/73 |

For each reader, the overlay rejected 12 harmful admissions and retained every correct admission. Coverage fell by 12 percentage points in each arm. The gate retained the original quality and schema checks and required all three roles in seven retrospectively verified document-type strata. That applicability rule does not validate a runtime type classifier. One wrong-value admission remained for each reader. [Local omission receipt](dev_omission_probe_local_receipt.json)

## Omission and candidate counts

The target had **48 missing and four abstained** fields plus one wrong value. Among the 52 omissions, the correct literal occurred in 36 target token sets and 37 incumbent token sets. There were 36 occurrences in both, one incumbent-only occurrence and 15 with the correct value absent in both. The incumbent prediction itself was correct in two target omissions, one date of birth and one expiry date.

| Candidate set on the 52 omissions | Nonempty | Multiple choices | Correct value present | Unique and correct | Unique but incorrect |
| --- | ---: | ---: | ---: | ---: | ---: |
| Incumbent literals | 50 | 38 | 37 | 10 | 2 |
| Target literals | 50 | 37 | 36 | 10 | 3 |
| Target typed | 39 | 26 | 36 | 10 | 3 |
| Shared typed intersection | 39 | 26 | 36 | 10 | 3 |

The shared intersection changed none of these omission counts. The ten correct typed singletons were birth dates on Russian internal passports. All these captures still had an omitted document number without target typed support. Correct singletons alone would have completed **zero** erroneous captures in this replay. Three singletons were incorrect, from a Spanish birth-date case and two Slovak date observations, one birth and one expiry. Candidate sets used OCR text and the frozen canonical formats, with the existing clean-document-number filter for typed identifiers. The scorer checked truth only after generation. [Local omission receipt](dev_omission_probe_local_receipt.json)

| Omission group | Omissions | Target typed truth available | Supported with multiple choices |
| --- | ---: | ---: | ---: |
| Document number | 15 | 4 | 4 |
| Date of birth | 24 | 21 | 11 |
| Expiry date | 13 | 11 | 11 |
| Pilot20 | 21 | 14 | 10 |
| Dev30 | 31 | 22 | 16 |
| Scan | 20 | 15 | 10 |
| Photo | 32 | 21 | 16 |

The 22 ambiguous supported dates came from Estonian IDs (18) and Albanian IDs (4). The four ambiguous supported document numbers came from Albanian IDs (three) and Spanish IDs (one). The local receipt provides availability and ambiguity by all ten document types, role within type, modality and panel. [Local omission receipt](dev_omission_probe_local_receipt.json)

All 12 target admissions rejected by the overlay had only omission errors. In **10/12** captures, every omitted field's correct value occurred in a multi-candidate target typed set. Nine were Estonian IDs and one was an Albanian ID. Every omitted field in those two strata had support and neither stratum contained a unique typed omission candidate. The rejected Serbian and Slovak captures contained omissions without correct target typed support. This cross-check measures simultaneous literal availability. It leaves role assignment and complete-capture recovery unverified. [Overlay and type-by-role counts](dev_omission_probe_local_receipt.json)

The replay incurred zero reader calls. A prospective shared-intersection policy would need an incumbent OCR pass whenever it tries cross-reader repair from a target-only pipeline. The archived developmental paths summed to 356.49 s for RapidOCR and 842.06 s for PP-OCRv6 across 100 captures each. Those timings describe the archived paths. Deployment cost would depend on how often both readers are invoked and whether work can be shared. [Archived runtime](../qualification_modular_aggregate.json)

Both local receipts passed the fixed baseline reconciliation and aggregate-only publication checks. No evidence or cache blocker was found. [Scientific handoff](SCIENTIFIC_HANDOFF.md)
