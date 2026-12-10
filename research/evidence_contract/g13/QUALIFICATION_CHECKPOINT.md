# G13.11-E–G replay and resume

Both development panels are complete. The modular qualification is at `b63cd0f`, the Vintern qualification at `d15b770` and the Cyrillic result at `ddb63df`. The 28 targeted G13 tests passed. Cached replay matched all four published JSON objects, including their runtime fields. [Modular](qualification_modular_aggregate.json) · [Vintern](qualification_vlm_aggregate.json) · [Cyrillic](qualification_cyrillic_aggregate.json) · [Lineage](qualification_lineage_aggregate.json)

The starting reviewed revision is `05b3d3b5241afdd1797747372af250db6532bac0`. The qualification policy is frozen at `6dbae24` and the initial runner at `9b2f93e`. The two fixed development manifests and all native outputs stay under `research/evidence_contract/local/g13`. Inference resumes from one atomic observation per indexed capture after checking its image SHA-256. Each run directory has a locked configuration record. The first CPU preflight exposed an incorrect Windows handle width in memory telemetry after reader output, and the corrected runner preserves that prior configuration in the ignored preflight-history directory.

Run from the research checkout. The cached Vintern inference uses the existing local CUDA overlay and the versioned task-adapted weights. The modular arm uses the model card and the two checksum-verified ONNX/dictionary assets in the ignored qualification assets directory.

```powershell
.\.venv\Scripts\python.exe -B -m unittest research.evidence_contract.g13.test_qualification -v
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.qualification_lineage
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.qualification infer pp-v6-medium
.\.venv\Scripts\python.exe -B -m research.vlm_setup run -- -B -m research.evidence_contract.g13.qualification infer partial-42
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.qualification_analysis rapid-v5 pp-v6-medium pp-v6-original-kie
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.qualification_analysis partial-42 partial-42-legacy-projection partial-42-projected --compare-modern
.\.venv\Scripts\python.exe -B -m research.evidence_contract.g13.qualification_cyrillic
```

The analysis prints disclosure-safe aggregate JSON after checking eligibility and same-input hashes across all arms. Compare replays on parsed JSON to avoid line-ending differences. The recorded inference receipts include timing, configuration hashes and input-manifest hashes. Use the original prior-arm cache for RapidOCR. The original qualifier commands never load the 778 candidate holdout images.

The approval system rejected the bundled multi-model download and a smaller standalone PaddleOCR-VL download. This records a resource acquisition blocker for those candidates. The local evaluation uses the downloaded 76.6 MB PP-OCRv6 recognizer and a pre-existing Vintern adapter. No paid runtime or external inference endpoint is part of these runs.
