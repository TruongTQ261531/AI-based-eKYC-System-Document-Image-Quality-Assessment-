# Evidence-contract reproduction package candidate · G09

Requires Python 3.11, Node.js 22 and a CPU. Extract into a clean directory and run from its root. Put the virtual environment and execution receipt beside the extracted directory. The runner checks the complete extracted inventory, including unexpected files.

Windows PowerShell, with the new Python environment active:

```powershell
python -m venv ../g09-venv
../g09-venv/Scripts/Activate.ps1
python -m pip install --only-binary=:all: -r research/evidence_contract/cloud_g01_g03/g06_v2_ci_requirements.txt
node --version
python -B verify_artifacts.py
python -B reproduce.py --receipt ../g09-result.json
```

On Unix, activate the environment with `source ../g09-venv/bin/activate`. Dependency installation is separate from replay, which works without network access. Install Node separately and put it on PATH. The first verification uses only Python’s standard library. The commands use fixture runtimes and create temporary test data.

Expect 43 Node fixture checks, 17 Python unit tests, 9 selected legacy G06 checks, a differential across 128 panels and 2,688 metrics, 64 scoped fixture tests plus 4 subtests, and 29 G07A tests. The runner also checks saved D4 rows, P5B summaries and G04.5 counts. The JSON receipt records operation statuses, commands, exit codes and runtimes. A failed supported operation produces a nonzero exit code.

The package is designed to run in seconds after setup using one CPU worker. The clean-environment receipt records elapsed times and payload size. None of the commands require model files, image corpora, real submissions, a Git checkout or repository credentials. [Reproduction scope](REPRODUCTION_SCOPE.md)

The included MIT notice identifies the copyright holder. Use this archive as a local evaluation candidate pending anonymity and release review.
