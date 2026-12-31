# G4 CPU measurement on the Cloud runner

This branch is limited to timing verification. The measurement source is commit `e3a4b8388694749e092b71d23f5f62849924edd9`. No paper, release archive or hosting changes are required.

## Checkpoint audit

The old working volume survived the Cloud restart. It contained four complete seven-condition blocks and the first two slots of block 5. An earlier interruption also left three slots of the first attempt at block 3. Both partial attempts are excluded. The previous log recorded the same CPU model and configuration across restarts but lacked a host continuity check. `prior.json` retains the four complete observations by block, the configuration and separate metadata for both interruptions. `prior.csv` lists each old policy pass. Blocks 1–2 and 3–4 are separate execution periods. Their values do not enter a pooled timing statistic.

The new series starts by rerunning block 5 in full. It executes 5 through 10 and then independently measures 1 through 4. Each block keeps its seeded seven-policy permutation from the original protocol. A private kernel boot marker, a single supervisor and fresh subprocesses bind these measurements to one uninterrupted guest session. The guard refuses an existing run directory, a changed boot, a changed configuration or changed source bytes. The marker stays in private scratch space. The physical host and neighboring workloads are outside guest control.

## What the times measure

* Four schedules allocate 101 slots across the same 503 cached v5 versus Medium disagreements. Exact agreement means identical values at **all** 503 positions including ties. This is an ordering check. It does not measure recognition accuracy.
* Every block starts a new process. Seed 271031 plus the original block number determines order. Before each condition and for each model the runner warms up eight reads and times a 24-field pilot. Setup, pilot and base readings are outside the paired schedule timers. The pilot elapsed ratio directs cost-aware scheduling. The timers use Python perf_counter and process_time.
* Base, T2 and T4 are separate depth controls on the same 36 fields, four per layout. They include the first read. Their times are per field. The extra v4, EasyOCR and Tesseract runs use their own subprocesses after the main measurements. Never compare those single-field times as if they were 503-change schedule totals.
* The pinned logical CPU uses one ORT intra-op thread, one inter-op thread and one OpenCV thread. BLAS threads are limited to one. Exact host settings are in the report. Quartiles use linear interpolation over ten process starts. Pairwise percentages compare measurements inside the same block.

## Reproduction

For numeric verification from this directory use Python 3.12 with the analysis dependencies in the parent requirements.lock.

~~~sh
python -B test_report.py
python -B report.py
~~~

The second command requires ten complete blocks. It verifies the measurements against the frozen queue and byte-compares the derived tables. The prior-only tests can be run independently. For fresh timing, use the licensed input layout and OCR dependencies in ../docs/raw.md. DOC holds the pinned models and fronts. AUX provides english_g2.pth. WORK must be an external private directory. HOST is the prior host.json, recoverable from prior.json. LIBS is an optional directory of pinned extra OCR packages, or a single dot when already installed.

~~~sh
python -c "import json,sys; json.dump(json.load(open('prior.json'))['host'],open(sys.argv[1],'w'))" "$HOST"
taskset -c "$CPU" "$OCR" -B run.py "$DOC" "$AUX" "$WORK" "$HOST" "$LIBS"
"$ANALYSIS" -B report.py --collect "$WORK"
~~~

Use a separate working copy when collecting a new measurement. The public evidence omits guest identifiers, private paths, document strings and image data.
