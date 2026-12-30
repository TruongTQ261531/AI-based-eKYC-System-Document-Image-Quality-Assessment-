# Human check of S21 and S23

The [local aggregate](agreement.json) records two complete forms. They agree on 36 of 36 normalized strings, with whole-string Cohen’s kappa 1.0 and character error rate 0.0. Both restored sequences matched the test digest. These are the same 36 test identifiers in both experiments, each shown as a photo and a scan. The check excludes the first 12 calibration identifiers. It measures agreement on the corrected references, not recognition accuracy. The release contains no filled forms, order key or individual labels.

## Recheck the recorded comparison

Run at the extracted root. The first command checks the published summary only. The second requires authorized access to the historical labels. The third reproduces the local calculation with the two original completed CSV files and their matching private_order.json. The two private checks can run separately.

~~~sh
python -B audit_s21_human/check_agreement.py
python -B audit_s21_human/check_agreement.py --cache PRIVATE_CACHE
python -B audit_s21_human/check_agreement.py --forms PRIVATE_FOLDER
~~~

The full reference digest uses the 48 fields in 16 rows of three as in the image replay. The test digest uses zero-based positions 12 through 47 in archive order. Each string ends in one LF, including the last. Hash the UTF-8 bytes with SHA-256. To score the returns, normalize each CSV entry to NFC, trim and collapse whitespace, preserve case and punctuation, and invert the grid permutation. Each full-sequence match is a single Boolean. A failed digest alone cannot locate a disagreement. The study team confirmed that two different people each read the paired views and finalized their answers independently before seeing the other person’s responses, OCR predictions or historical references. This procedural confirmation is separate from the numeric checks.

## Protocol for a new reading

An authorized coordinator uses the CPU environment and the hash-pinned MIDV-2020 cache described in the image replay guide. Run from the extracted root.

~~~sh
python -B audit_s21_human/grid.py PRIVATE_CACHE NEW_PRIVATE_FOLDER
~~~

Give each reader the four blind sheets and only their own empty CSV. Keep the random order key, OCR output, references and each reader's answers separate. Each row shows the same mock identifier in two views. Enter the identifier once, preserving case, separators and internal spaces. Do not infer unreadable symbols from other records. Leave unreadable rows empty for independent follow-up. Freeze both first readings before comparing. Preserve them separately from adjudications. Only the coordinator runs the next step after both sets are complete. The cache must include the historical reference file matching the published digest.

~~~sh
python -B audit_s21_human/compute_iaa.py NEW_PRIVATE_FOLDER PRIVATE_CACHE
~~~

The script reports normalized exact agreement, whole-string Cohen's kappa and edit distance divided by total reference length in each direction. Kappa is undefined for perfect chance agreement and may add little information for unique identifiers. Disagreement flags stay local. Never upload the grid, order key or human strings. This full-cache workflow is also available for follow-up of any discrepancies.

For the outstanding calibration identifiers, see [the 12-item blind protocol](calibration_12/README.md). The combined audit uses both independent order keys and the original full reference digest. The published 36-item result remains separate.
