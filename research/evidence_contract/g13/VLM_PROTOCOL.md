# G13 development comparator

Selected before G13 inference from the existing local cache on hardware feasibility and an existing document-extraction interface. The single comparator is the original 5CD-AI/Vintern-1B-v3_5 checkpoint at revision `b98f263eab246eb5269ade64edbdca8a887dc44d`. Its pinned local model card declares MIT. The loader verifies weights and model code against `research/results/vlm_lora_v1/assets.json`. Project adapters are excluded. Upstream pretraining and vendor fine-tuning exposure to individual MIDV subjects is unknown. Historical project model/prompt development may have involved related templates or subjects. These results are exploratory.

Use the same selected scan and photo for every pilot subject, the same eligible critical fields and the same date and identifier policies as the OCR run. V2 `raw2` uses EXIF-corrected original pixels fitted onto an 896×448 canvas and split into two tiles, with no reference geometry. Reuse the complete existing Vietnamese prompt at `research/v2_common.py:PROMPT`, the native chat template, seed 42, greedy generation and 384 new tokens. Invoke once per image offline. Record wall time, token count and allocated GPU memory. Resume completed observations only when the manifest and configuration hashes match. Omit model self-confidence.

Parse a single JSON object without repair. Duplicated keys or invalid JSON make all eligible predictions malformed. An omitted or empty string field is missing. Non-string eligible values are malformed. Score all eligible fields against GT. The common schema gate accepts only if every eligible value passes the pilot's deterministic syntax checks. Additional historically prompted keys do not enter this endpoint. This model does not emit MRZ lines or an independently calibrated confidence. Its combined decision therefore equals its schema decision. Compare the two configurations at the common schema gate and at the fixed 100% acceptance point, where all observed captures enter risk. Distinct natural operating coverages constrain comparisons. No post-hoc threshold fitting.

From the research repository root use its existing offline overlay.

```powershell
.\.venv\Scripts\python.exe -m research.vlm_setup run -- -m research.evidence_contract.g13.vlm infer
.\.venv\Scripts\python.exe -m research.vlm_setup run -- -m research.evidence_contract.g13.vlm score
```

Private predictions and generated text stay under the ignored `research/evidence_contract/local/g13/vlm_base_raw/`. Only aggregate evaluation output is eligible for publication.
