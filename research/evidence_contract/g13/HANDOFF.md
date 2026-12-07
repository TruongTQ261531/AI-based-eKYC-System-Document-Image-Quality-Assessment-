# G13 execution checkpoint

**State · G13.10 recovery & independent validation complete. Scientific decision `CONDITIONAL_GO` (`GO_CORE_ONLY` path; hold manuscript integration).** Original G13 pilot (`RESULTS.md`, `pilot_aggregate.json`, `modular_2079243aed8e`) and G13.10-A (`binding_audit_aggregate.json`) are preserved unchanged. G13.10-B/C recovered binding on cached OCR (`0/108 -> 85/108 = 78.7%`). G13.10-D froze `field_adapter.py` (`5b7f5293e14f9cfd582aa220ca14953282601e09e47f59225e82ef490eace7c6`) prior to acquiring `30` unexposed MIDV-2020 IDs (`60` captures, `0` overlap with `192` exposed IDs; `778` untouched candidates remain) and generalized to `124/160 (77.5%)` vs `1/160 (0.6%)` original, with `6/65 (9.2%)` scan→photo regressions and bidirectional oracle recoverability (`+2 / -5`). [G13.10 results](G13_10_RESULTS.md) · [Original pilot](RESULTS.md) · [Contribution matrix](CONTRIBUTIONS.md)

| Milestones | State |
| --- | --- |
| G13.0–G13.9 | Original pilot (`20` IDs / `40` captures) complete and preserved (`NO_GO_INSUFFICIENT_SIGNAL` for original parser). |
| G13.10-A | Read-only binding diagnostic complete (`98/108` exact standalone tokens present; `binding_audit_aggregate.json`). |
| G13.10-B/C | Isolated `field_adapter.py` (`16` unit tests pass) + cached ablation re-evaluation complete (`85/108 = 78.7%`, `0` wrong values; `cached_recovery_aggregate.json`). |
| G13.10-D | Frozen protocol (`G13_10_D_PROTOCOL.md`), exposure audit (`192` exposed / `808` unexposed), bounded `30`-ID (`60`-capture) acquisition, real OCR + oracle execution (`dev_modular_15a73ae74a63`, `dev_recovery_aggregate.json`). |
| G13.10-E/F | Baseline, risk–coverage (`AURC = 0.187`), sizing (`N >= 384` of `778` untouched IDs), contribution update, and `CONDITIONAL_GO` decision recorded (`dev_signal_analysis.json`). |

## Replay

Run from the research worktree root (`d:\laptrinhcuatao\Ekyc\versions\research-document-recovery`).

```powershell
# 1. Targeted G13 unit tests (16 tests, including 8 adapter tests) + binding audit self-test
.\.venv\Scripts\python.exe -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py' -v
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.binding_audit --self-test

# 2. Cached G13.10-C re-evaluation on preserved 20-ID modular run (no OCR rerun)
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.eval_cached_recovery

# 3. G13.10-D exposure audit & independent 30-ID checkpoint scoring (no OCR rerun)
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.exposure_audit --select-per-type 3
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.run_dev_pilot --score-only --run-dir research/evidence_contract/local/g13/dev_panel/dev_modular_15a73ae74a63
.\.venv\Scripts\python.exe -m research.evidence_contract.g13.analyze_dev_signals
```

Original archived pilot replay (commit `44ae354` / `223f9c6`):
```powershell
python -m research.g13_acquire
$g13Run = 'research/evidence_contract/local/g13/modular_2079243aed8e'
$g13Order = python -m research.evidence_contract.g13.oracle_order $g13Run
python -m research.evidence_contract.g13.replay $g13Run --orientation $g13Order
```

## Exact remaining tasks before G14 / EASE 2027 integration

1. **PI scope decision (`C3` & novelty)**: Decide whether to proceed `GO_CORE_ONLY` (dropping C3 on single-benchmark MIDV-2020 evidence) or add one domain-compatible second reader architecture on the same `30`-ID dev panel before locking G14.
2. **Operating-point lock**: Decide whether G14 retains the strict `combined` gate (`8/60 = 13.3%` coverage due to `mrz` `2/24` + `confidence` `19/60`) or evaluates `schema` (`40/60`) and `confidence`/relaxed-MRZ operating points separately.
3. **Confirmatory split & execution (`G14`)**: Only after (1)–(2), lock a `N >= 384` confirmatory split from the `778` untouched MIDV-2020 IDs prior to any holdout inference. Hold manuscript integration until G14 completes.
