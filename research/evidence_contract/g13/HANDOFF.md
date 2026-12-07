# G13 execution checkpoint

**State · Development pilot complete. Scientific decision `NO_GO_INSUFFICIENT_SIGNAL` for confirmatory execution with the tested systems.** The interrupted execution left complete reader checkpoints. The resumed run verified 40 captures, regenerated paired scores and reprocessed one camera image for the oracle orientation sensitivity. Development used the 20 historical MIDV-2020 IDs. No confirmatory split was assigned. [Results](RESULTS.md) · [Contribution matrix](CONTRIBUTIONS.md)

| Milestones | State |
| --- | --- |
| G13.0–G13.1 | Core repository, data, provenance and runtime verified. Broader exposure and final sample availability remain open. |
| G13.2–G13.4 | Ground-truth-backed protocol, scorer and paired modular inference complete. Eight targeted unit tests passed. |
| G13.5–G13.6 | Local comparator and geometry arm executed. Common coverage is zero. The oracle corner-order sensitivity replayed one capture. |
| G13.7–G13.9 | Physical-ID uncertainty and design sensitivity reported. Novelty boundary and decision recorded. |

## Replay

Run from the research worktree root. The historical paired inference config is preserved in commit `44ae354`. The current runner requires the manifest `sha256` field on each capture. Fresh modular execution with the current runner uses a new signature directory. The named run below is the original complete evidence checkpoint. Its observations were preserved through the resumption.

```powershell
python -m research.g13_acquire
python -m unittest discover -s research/evidence_contract/g13 -p 'test_*.py' -v
$g13Run = 'research/evidence_contract/local/g13/modular_2079243aed8e'
# For the saved VLM checkpoints, rebuild and verify the private scorer input.
.\.venv\Scripts\python.exe -m research.vlm_setup run -- -m research.evidence_contract.g13.vlm score
$g13Order = python -m research.evidence_contract.g13.oracle_order $g13Run
python -m research.evidence_contract.g13.replay $g13Run --orientation $g13Order
python research/evidence_contract/g13/planning.py
```

The manifest replay is a local byte-level verification. When only source archival caches are missing, `python -m research.g13_acquire --fetch` populates the bounded upright scan subset using the existing author route and requires the historical camera/template cache and entitlement receipts. To regenerate model observations from verified inputs use `python -m research.evidence_contract.g13.run_modular` and the offline `vlm infer` invocation in the comparator protocol. Match the Python environment and assets recorded by the run signatures. The valid VLM checkpoints are hash-locked to inference and scoring inputs.

The manifest SHA-256 is `5d97d06079d9f1dae9d14ebc10b78cf1a98057da4c154c8f8cf59026bb89f349`. It, the images and raw logs reside in ignored local paths. The report contains numeric aggregates and whole-artifact hashes. A second scoring run yielded byte-identical aggregate UTF-8 output, SHA-256 `1349286c6ca6d341a5020cf3d93e118a14a3c1bd89db3f901f1a8731747ee05a`. The saved observations are evidence of real inference. The replay verifies reported metrics from those observations.

Resume a future development stage at the field binding problem. Preserve the original pilot as the reference arm and fix the new evaluation configuration before using it to measure development outcomes. Revisit the data, statistics and novelty gates using an independently eligible study design once development shows an interpretable operating point. [Decision gates](RESULTS.md#scientific-gates)
