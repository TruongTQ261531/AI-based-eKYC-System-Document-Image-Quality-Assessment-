# Resource & Critical-Path Execution Plan (WS-0 Hardware-Verified)

## 1. Measured Local Hardware (2026-12-16)
- **GPU:** NVIDIA GeForce RTX 3050 Laptop GPU (`6,144 MiB` total VRAM, `~4,714–4,894 MiB` free, Driver `591.66`, `CUDA 13.1`).
- **CPU / RAM:** AMD Ryzen 5 7235HS (`4` cores / `8` threads), `15.69 GB` RAM.
- **Disk:** `D:` `21.59 GB` free; `C:` `151.76 GB` free (all HuggingFace/PyTorch caches and isolated CUDA 12.4 venv routed to `$BASS_CERT_CACHE_DIR\`).
- **Measured Local ONNX/CPU Throughput (Stage A Pilot, 1,160 real Dev crops):** `rapid_v4` `50.1 ms/crop`, `rapid_v5` `32.8 ms/crop`, `easyocr_en_g2` `26.3 ms/crop`, `tesseract_v5` `82.7 ms/crop`.

## 2. Selected Campaign Tier & Shared-Cache Economics
- **Selected Tier:** **`PRIMARY HIGH-NOVELTY CAMPAIGN`** (MIDV-500/2019/2020 + CORD-v2 + FUNSD + XFUND ZH/JA; T1–T4 transitions including `PARSeq`/`CRNN`/`PARSeq-tiny`, `TrOCR-base-printed` FP16/INT8, and `PaddleOCR-VL 0.9B` Apache-2.0; 5-level Factorial Probing with C3 Adaptive Early-Exit; same-hardware Pareto benchmark).
- **Shared Cache Architecture:** Every unique checkpoint runs base inference ONCE per split; multi-band degradation probing runs ONCE per unique checkpoint on the union of disagreeing fields across pairs, cutting compute by `5x–15x`.

## 3. Eight-Workstream Critical Path & EASE 2027 Track Guard
- `WS-0` (Preflight & Infra: **COMPLETE** — 36/36 tests PASS, 59/59 frozen tests PASS)
- `WS-2` (Prior-Art Lock: **COMPLETE** — 38 live-verified papers, 0 unresolved collisions, `G-A1 = PASS`)
- `WS-1` (Stage A eKYC Dev Pilot: **RUNNING**)
- `WS-3` (Stage B Dev Optimization $\to$ Stage C Atomic Freeze `protocol/freeze_manifest.json`)
- `WS-4` (Stage D One-Shot Confirmation Holdout + Iso-Compute Pareto + 5-Level Factorial Ablation)
- `WS-5` (Five-Axis Generalization: `MIDV-2020`, `CORD-v2`, `FUNSD`, `XFUND` ZH/JA, `T1`–`T4`, Drift Stress Test)
- `WS-6` (`verify_acceptance_gates_v2.py --mode full --strict` + 6-Role Simulated Adversarial Review + Fixed Rubric Scorecard)
- `WS-7` (EASE 2027 Artifact & Anonymous 10+2-Page ACM LaTeX Manuscript — started strictly AFTER WS-4/WS-6 stabilize; fallback RENE/Short/Industry deadline `22 Feb / 1 Mar 2027` respected if any timeline risk arises).
