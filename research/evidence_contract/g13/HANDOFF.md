# G13 execution checkpoint

**Current state · G13.12 `NO_GO_METHOD_INCREMENT`.** The cached 50-ID validation tied Full EAC-MT with B9 on both readers. The measured role interactions had zero positive values and B6 conventional fusion retained the strongest observed primary recall. Use the G13.12 scientific result and replay commands as the current handoff. [Results and replay](EAC_MT_RESULTS.md)

**G13.11-E–G checkpoint · `GO_G13_12_NARROWED_SCOPE`.** The two selected modular configurations are PP-OCRv6 medium and RapidOCR Latin v5 using the frozen domain KIE. The trained Vintern configuration is a diagnostic end-to-end arm. [Baseline decision](SCIENTIFIC_READINESS.md) · [Baseline replay](QUALIFICATION_CHECKPOINT.md)

**Earlier checkpoint · G13.11-A–D independent audit, statistical correction, lineage audit, and MRZ ablations.** [G13.11 audit & ablations](G13_11_AUDIT_AND_ABLATIONS.md) · [G13.10 results](G13_10_RESULTS.md) · [Contribution matrix](CONTRIBUTIONS.md)

| Milestones | State |
| --- | --- |
| G13.0–G13.9 | Original pilot (`20` IDs / `40` captures) complete and preserved (`NO_GO_INSUFFICIENT_SIGNAL` for original parser). |
| G13.10-A–F | Cached binding diagnostic + recovery (`85/108 = 78.7%`) + frozen `30`-ID independent dev pilot (`124/160 = 77.5%`). |
| G13.11-A | Independent integrity/parity/permutation/error-anatomy audit complete (`100/100` images, `160/160` checkpoints, exact parity, `100/100` order invariance; `g13_11_audit_aggregate.json`). |
| G13.11-B | Statistical correction complete (`DEFF=1.69–1.76`, exact ID McNemar `p=0.0625`, Cochran ratio CI `[-13.33, -1.67] pp`, `AURC=0.187`, Bayesian sizing; `g13_11_stats_aggregate.json`). |
| G13.11-C | Exhaustive exposure/lineage audit complete across `314` artifacts & `1,000` MIDV-2020 templates (`192` exposed / `30` dev [`0` overlap] / `778` untouched; `g13_11_lineage_aggregate.json`). |
| G13.11-D | MRZ independence ablation complete (`viz_only` `73.1%` dev / `75.0%` cached; `viz_mrz_cross_check` raises combined dev cov `13.3% -> 23.3%`, `0/14` errors; `g13_11_mrz_ablation_aggregate.json`). |

## Replay

Run from the research worktree root (`d:\laptrinhcuatao\Ekyc\versions\research-document-recovery`).

```powershell
# 1. All G13 targeted unit tests (22 tests) + binding audit self-test
.\.venv\Scripts\python.exe -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py' -v
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.binding_audit --self-test

# 2. G13.11-A..D deterministic verification scripts (no new OCR/VLM calls)
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.audit_g13_11
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.stats_correction
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.lineage_audit
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.mrz_ablation
```

Original archived pilot replay (commit `44ae354` / `223f9c6`):
```powershell
python -m research.g13_acquire
$g13Run = 'research/evidence_contract/local/g13/modular_2079243aed8e'
$g13Order = python -m research.evidence_contract.g13.oracle_order $g13Run
python -m research.evidence_contract.g13.replay $g13Run --orientation $g13Order
```

## G13.11-D historical handoff before baseline qualification

1. **PI scope decision (`C3` & novelty)**: Decide whether to proceed `GO_CORE_ONLY` (dropping C3 on single-benchmark MIDV-2020 evidence) or add one domain-compatible second reader architecture on the same `30`-ID dev panel before locking G14.
2. **Operating-point lock**: Decide whether G14 retains the strict `combined` gate (`8/60 = 13.3%` coverage due to `mrz` `2/24` + `confidence` `19/60`) or evaluates `schema` (`40/60`) and `confidence`/relaxed-MRZ operating points separately.
3. **Confirmatory split & execution (`G14`)**: Only after (1)–(2), lock a `N >= 384` confirmatory split from the `778` untouched MIDV-2020 IDs prior to any holdout inference. Hold manuscript integration until G14 completes.
