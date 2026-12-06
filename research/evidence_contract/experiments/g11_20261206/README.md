# G11 reproducible controlled benchmark

Study definitions and limits are in [protocol](PROTOCOL.md), pinned dependencies and masks in [configuration](config.json), and method selection in [prior-art audit](SELECTION.md). This is a CPU-only benchmark of pointwise decisions on synthetic logical data. Buffers contain fictitious text, hashes of logical records and injected output strings. No OCR, image pixel processing, inference, training, production trust reads, or access to external datasets was needed for this endpoint. All methods use the same observable inputs. Obtain packages once and run the experiment offline.

Windows PowerShell, from repo root, with Python 3.11.4 and Node 26.13.1 available. Use a fresh named run directory each time.

```powershell
$g11 = 'research/evidence_contract/local/g11_20261206'
New-Item -Path $g11 -ItemType Directory -Force | Out-Null
git -c core.autocrlf=false clone https://github.com/run-llama/ExtractBench.git "$g11/ExtractBench"
git -C "$g11/ExtractBench" checkout b774f42a251a0496c564c7bbcfad0d991ef5514e
npm install --prefix $g11 --save-exact --ignore-scripts --no-audit --no-fund mrz@5.0.2
python -m pip install --target "$g11/site" cryptography==50.0.2 pytest==9.0.2 python-dateutil==2.9.0.post0 rapidfuzz==3.14.3 numpy==2.4.6 scipy==1.17.1 Pillow==12.0.0
$env:PYTHONPATH = (Resolve-Path "$g11/site").Path
python -B -m research.evidence_contract.experiments.g11_20261206.run dev "$g11/dev_reproduction"
node research/evidence_contract/experiments/g11_20261206/verify.mjs "$g11/dev_reproduction"
python -B -m research.evidence_contract.experiments.g11_20261206.run final "$g11/final_reproduction"
node research/evidence_contract/experiments/g11_20261206/verify.mjs "$g11/final_reproduction" "$g11/dev_reproduction"
```

The final runner requires a clean tracked protocol and code at the executing checkout. The raw outputs are `observations.json`, `truth.json`, and `predictions.json`, plus `aggregate.json` and `receipt.json` in each gitignored run directory. Record failures in local logs and never overwrite a previous run. The runner validates the official module bytes and npm lock pin. The Node verifier reads the recorded raw files, checks inputs/truth/prediction bindings, adverse twin pairs and counters, then independently derives the paired differences and bounds. Passing these checks establishes fidelity to the constructed experiment. It does not establish natural case validity.

`mrz` is MIT and the pinned upstream ExtractBench module is Apache-2.0. Fetch them in the local environment under their original notices. LMDX's single-segment lookup is implemented here from the paper's procedure, without model weights or copied source. The repository's public development files are separate from any anonymous supplementary release.
