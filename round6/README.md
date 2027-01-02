# S43 external validation

[Report](EXTERNAL_VALIDATION_REPORT.md) · [Results](RESULT_BY_DATASET.csv) · [Source decisions](SOURCE_ELIGIBILITY.csv) · [Input hashes](DATASET_MANIFEST.json)

## Numeric replay

Run from the repository or reviewer archive root with Python 3.12, Poppler, libseccomp2 and the analysis packages in reviewer_artifact_v12/requirements.lock. Use offline.py in the extracted archive in place of round4/offline.py.

~~~sh
sha256sum -c round6/SHA256SUMS
python -B round4/offline.py round6/verify.py
~~~

No OCR or network access is needed. The suite regenerates both output files in memory, checks the earlier S42 rows, compares ranking against explicit row expansion and tests both PDFs. Each scores.jsonl row contains document ordinal, broad group, disagreement, old correct, new correct, old confidence, old T4, new T4, old and new probe counts, base wall and CPU seconds, probe wall and CPU seconds. Missing probe scores mean agreement. No external document keys are included. The aggregate lock hash commits to ordered crops, group assignments and original labels. It cannot by itself verify the original images.

## Optional separate acquisition and measurement

Use only with authorized data and models in a private directory outside the checkout. For fresh OCR use Python 3.12.14, reviewer_artifact_v12/image_check/requirements.lock and pyarrow 20.0.0. The model directory needs inference.onnx (Small), med.onnx (Medium) and keys.txt, as documented by revision13 and reviewer_artifact_v12. All three hashes and the ordered dictionary are checked before scoring. The pinned protocols are PROTOCOL.md, ID_PROTOCOL.md and EST_PROTOCOL.md. The IDNet screen requires the IDSpace preview for overlap checks.

~~~sh
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for c in cord idspace idnet; do python -B round6/fetch.py "$PRIVATE" "$c" || exit 1; done
mkdir "$PRIVATE/cordrun" "$PRIVATE/idrun" "$PRIVATE/estrun"
for stage in lock measure; do
  python -B round6/execute.py "$stage" cord "$PRIVATE/test.parquet" "$MODELS" "$PRIVATE/cordrun" || exit 1
  python -B round6/execute.py "$stage" identity "$PRIVATE/ids" "$MODELS" "$PRIVATE/idrun" || exit 1
  python -B round6/est.py "$stage" "$PRIVATE/EST.tar.gz" "$PRIVATE/ids" "$MODELS" "$PRIVATE/estrun" || exit 1
done
~~~

Each run reconstructs the roster before opening the output exclusively. Compare lock.json to the released lock and the first ten score columns before interpreting differences. Times vary. Never overwrite the measured logs with replay times. The optional network code is excluded from offline execution.
