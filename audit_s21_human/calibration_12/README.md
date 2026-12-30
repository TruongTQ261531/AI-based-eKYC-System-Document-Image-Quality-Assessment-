# Twelve calibration identifiers for S21 and S23

Only the 36 test returns have been received. These empty forms cover the first four document indices of each of three templates. They are a separate, retrospective check. Do not copy answers between readers or reuse the test order.

From the extracted release or repository root, use an authorized private MIDV cache and the image environment specified in reviewer_artifact_v12/image_check/README.md. Use a new output directory outside version control.

~~~powershell
py -3.12 -B audit_s21_human/grid.py "$CACHE" "$CAL" --calibration
~~~

The generator checks the image digests and produces two pages of six rows, two empty CSVs and a private permutation. Give each human both pages and only their own CSV. Each person independently reads each photo and scan together and enters one string per row, preserving case, separators and leading zeros. Import the transcription column as text. Record unreadable items as blank for follow-up. Never provide prior labels, AI readings, predictions, the permutation or the other person's answers. Keep the original first returns frozen. Save complete returns as UTF-8 CSV under their original names in the private calibration folder. Do not fill in the distributed templates in Git.

Set TEST to the private directory with both original test CSVs and their original private_order.json. The next command requires no labels file. It scores each panel and the combined 48, then compares each complete sequence in archive order against the pre-existing 48-reference digest.

~~~powershell
py -3.12 -B audit_s21_human/compute_iaa.py "$TEST" --calibration "$CAL"
~~~

If the complete private reference cache is available, add "$CACHE" after "$TEST" to obtain panel-specific reference comparisons. Without a reference file, a digest mismatch cannot identify individual differences. Preserve all disagreements. Request independent adjudication before correcting labels. Return only the aggregate JSON after checking it. Never upload sheets, order keys or completed forms. A completed panel need not yield perfect agreement.
