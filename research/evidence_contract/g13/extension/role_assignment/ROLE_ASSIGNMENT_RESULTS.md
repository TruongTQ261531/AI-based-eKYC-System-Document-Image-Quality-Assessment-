# G13 extension · Conventional role assignment results

11 December 2026 · **NO_GO_METHOD_CONVENTIONAL_SUFFICIENT**

The frozen chronological extrema rule correctly filled all **22 targeted dates**, with zero incorrect fills. It recovered and admitted all **10** target captures on **six physical IDs** with zero newly harmful admissions. On this exposed cohort, the tested conventional rule resolved the supported date omissions that motivated the new-method proposal. [Aggregate replay](role_assignment_dev_receipt.json)

## Inputs and checks

The actual start commit `0ff87f149de43d555c33d450d13b9356ce3695ed` was a descendant of the reader/scorer pin `4cbb7bcba29f59f080d165fe9f32f4d19e45343d`. Frozen G13 source and the named dependencies matched that pin. The four reviewed handoff/source blobs matched the design. Both development manifest hashes and all four archived reader checkpoint chains matched the published development provenance. The script reconciled each checkpoint's image fingerprint to the manifest and the PP-OCRv6 run's manifest fingerprint. The worktree's existing local production-trust edit remained outside the evaluation and commit. [Design](SEMANTIC_ROLE_DESIGN.md) · [Prior validation](../LOCAL_VALIDATION_RESULTS.md) · [Development provenance](../../gate_transfer_aggregate.json)

The synthetic self-test matched its supplied receipt with 11 assertion groups, 729 exhaustive cost tables and two chronologically indistinguishable worlds. The real replay used the existing Python 3.11.4 environment, frozen parser, cached target tokens and cached quality decisions. It touched 50 exposed IDs and 100 captures, with zero reader calls. It reconciled 215/268 correct target fields, 85 original common-gate admissions with 13 harmful, 73 completeness admissions with one harmful, 22 ambiguous supported dates and 10 potentially recoverable captures. Proposals and admissions were fixed before scoring. The shared type contract is a retrospective applicability assumption. [Synthetic receipt](synthetic_receipt.json) · [Aggregate replay](role_assignment_dev_receipt.json)

## Results for all four policies

| Policy | Correct fields | Correct / incorrect / unscored fills | Fully correct captures | Accepted / harmful / correct | Recovered captures | Newly correct admissions | Newly harmful admissions | Ambiguous supported dates still unfilled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen completeness | 215/268 | 0 / 0 / 0 | 72 | 73 / 1 / 72 | 0 | 0 | 0 | 22 |
| Singleton | 225/268 | 10 / 3 / 0 | 72 | 74 / 2 / 72 | 0 | 0 | 1 | 22 |
| Chronological extrema | 237/268 | 22 / 0 / 0 | 82 | 83 / 1 / 82 | 10 | 10 | 0 | 0 |
| Anchored joint | 215/268 | 0 / 0 / 0 | 72 | 73 / 1 / 72 | 0 | 0 | 0 | 22 |

Coverage is accepted captures per 100. The accepted risks were 1/73, 2/74, 1/83 and 1/73 respectively. All policies retained the pre-existing harmful admission. None turned a fully correct capture into an erroneous one. Singleton's ten correct fills were Russian internal-passport birth dates. The same captures still lacked document numbers. Singleton filled three incorrect dates and newly admitted an erroneous Slovak photo. [Aggregate replay](role_assignment_dev_receipt.json)

## Document type, modality, panel and physical IDs

Each cell gives **correct/incorrect fills · accepted/harmful captures**. Anchored joint matched frozen completeness throughout. Each type has ten captures, the pilot and dev panels have 40 and 60, and each modality has 50.

| Stratum | Frozen and anchored joint | Singleton | Extrema |
| --- | ---: | ---: | ---: |
| Albanian ID | 0/0 · 6/0 | 0/0 · 6/0 | 4/0 · 7/0 |
| Azerbaijani passport | 0/0 · 10/0 | 0/0 · 10/0 | 0/0 · 10/0 |
| Spanish ID | 0/0 · 9/0 | 0/1 · 9/0 | 0/0 · 9/0 |
| Estonian ID | 0/0 · 1/0 | 0/0 · 1/0 | 18/0 · 10/0 |
| Finnish ID | 0/0 · 9/1 | 0/0 · 9/1 | 0/0 · 9/1 |
| Greek passport | 0/0 · 10/0 | 0/0 · 10/0 | 0/0 · 10/0 |
| Latvian passport | 0/0 · 10/0 | 0/0 · 10/0 | 0/0 · 10/0 |
| Russian internal passport | 0/0 · 0/0 | 10/0 · 0/0 | 0/0 · 0/0 |
| Serbian passport | 0/0 · 9/0 | 0/0 · 9/0 | 0/0 · 9/0 |
| Slovak ID | 0/0 · 9/0 | 0/2 · 10/1 | 0/0 · 9/0 |
| Scan | 0/0 · 40/0 | 5/0 · 40/0 | 10/0 · 45/0 |
| Photo | 0/0 · 33/1 | 5/3 · 34/2 | 12/0 · 38/1 |
| Pilot20 | 0/0 · 29/0 | 4/3 · 30/1 | 8/0 · 33/0 |
| Dev30 | 0/0 · 44/1 | 6/0 · 44/1 | 14/0 · 50/1 |

Extrema's ten complete-capture recoveries were nine Estonian captures on five IDs and one Albanian capture on one ID. Recovery included five scans and five photos, each from five distinct IDs within its modality. Pilot20 supplied four recoveries on two IDs and dev30 supplied six on four IDs. The 22 supported ambiguous dates came from 11 captures on those same six IDs. The additional Albanian capture got two correct date fills and still lacked a correct document number. The receipt contains the full policy and diagnostic breakdown. [Aggregate replay](role_assignment_dev_receipt.json)

## Role anchors, candidate availability and remaining errors

Among 24 captures with an omitted date allowed by the type contract, one had no normalized standalone full-year candidate, 12 had one, and 11 had two. The 11 two-date captures account for all 22 ambiguous supported dates. The frozen label parser recognized a DOB anchor in one of the 24 captures, an expiry anchor in one and an issue anchor in one. Both DOB and expiry anchors were recognized on the same Spanish photo. The issue anchor was on an Albanian scan. No recognized DOB or expiry anchor was available in **any of the 11 two-date captures**.

The joint solver therefore received empty role-specific edge sets for the omitted DOB and expiry roles in these 11 captures. Its null option could win uniquely even when the token pool contained both values. All 24 omission captures had a unique optimum under the joint policy and it inserted zero dates. The observed limitation is missing recognized role anchors for the targeted cases. The result does not determine why the frozen parser missed them. [Aggregate replay](role_assignment_dev_receipt.json)

Extrema left zero of the 22 targeted dates unresolved. Of 37 original date omissions, 15 remained. Ten were Russian birth dates with singleton support, outside the two-required-date condition of extrema. The other five had no correct typed date in the target pool. Together with 15 omitted identifiers and one pre-existing wrong value, this accounts for the 31 remaining eligible field errors after extrema. Chronology can still confuse issue and expiry dates in other cohorts, as the synthetic counterexample shows. [Prior omission receipt](../dev_omission_probe_local_receipt.json) · [Synthetic receipt](synthetic_receipt.json)

## Replay and receipts

From the G13 research worktree with its development caches:

```powershell
$repo = (Get-Location).Path
$python = '.\.venv\Scripts\python.exe'
$dir = 'research/evidence_contract/g13/extension/role_assignment'
& $python -B "$dir/role_assignment_replay.py" --self-test
& $python -B "$dir/role_assignment_replay.py" --repo $repo
```

The local commands used the byte-identical script staged under the ignored local handoff directory. Self-test took 0.24 seconds and the real replay 15.14 seconds. The real replay stdout is stored with LF line endings. Both scopes, the archived chains, the subset counts and the aggregate-only publication were verified.

| Artifact | SHA-256 |
| --- | --- |
| Input ZIP | `40c4cfa5ba075f3a99621c32f63ef074a1729b39c33ff61d66241131b180125e` |
| `SEMANTIC_ROLE_DESIGN.md` | `5cf4a8e475a5d11db802b71f9995064e84c3ad61f211efccbaa49ed156103415` |
| `role_assignment_replay.py` | `292f55458924bc25b1f71a6567f08f4281520034dc3a65599bb8c6bd6c929902` |
| `synthetic_receipt.json` | `a0dab848922988639a94556f3af678b74072a092aa0d08f6380bc0d792f20f3b` |
| `role_assignment_dev_receipt.json` | `431bfa76c2ae54916365523d208ce54ac8247dcef1da7bca6a524c76fe209c81` |

[Scientific handoff](SCIENTIFIC_HANDOFF.md)
