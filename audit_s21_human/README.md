# Independent human check of S21 and S23

An authorized coordinator uses the CPU environment and the hash-pinned MIDV-2020 cache described in the image replay guide. Run from the extracted root.

~~~sh
python -B audit_s21_human/grid.py PRIVATE_CACHE NEW_PRIVATE_FOLDER
~~~

Give each reader the four blind sheets and only their own empty CSV. Keep the random order key, OCR output, references and each reader's answers separate. Each row shows the same mock identifier in two views. Enter the identifier once, preserving case, separators and internal spaces. Do not infer unreadable symbols from other records. Leave unreadable rows empty for independent follow-up. Freeze both first readings before comparing. Preserve them separately from adjudications. Only the coordinator runs the next step after both sets are complete. The cache must include the historical reference file matching the published digest.

~~~sh
python -B audit_s21_human/compute_iaa.py NEW_PRIVATE_FOLDER PRIVATE_CACHE
~~~

The script reports normalized exact agreement, whole-string Cohen's kappa and edit distance divided by total reference length in each direction. Kappa is undefined for perfect chance agreement and may add little information for unique identifiers. Disagreement flags stay local. Never upload the grid, order key or human strings. With no completed human returns the audit remains open.
