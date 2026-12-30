# Optional private evidence check

Use an authorized historical checkout, not an extracted paper archive. Run this standalone Python 3.12 tool on the machine holding the private checkpoints. It needs only the standard library. Choose a new destination outside version control. No upload is performed.

~~~powershell
py -3.12 -B tools/export_private_numeric_only.py "$ROOT" "$HOME/rene-numeric.json"
~~~

The root must contain the pinned research/evidence_contract/g13/confirmatory_lock.json. For S27, the tool searches the checkout for ordered capture files beginning with 000_predicted.json and 000.json. It verifies the four complete hash chains and both historical cutoff fits. Only sorted means survive. For streaming hybrid it reads the DEV rows of research/evidence_contract/local/novelty_expansion/{m519,m20}, using the historical per-field schema. It requires complete panels and exports independently sorted confidence, binary-null T4 and binary-null T2 values. DEV provenance still needs author review.

If the original S28 operator retained a full numeric comparison cache, append `--t4 "$PRIVATE/paired_distances.json"`. The file must be a JSON list of exactly 3,288 normalized absolute differences, or pairs of archived and replayed binary-null T4 scores in matched order. The original predicate counted agreement strictly below 1e-7. Exactly 106 other observations must remain, including any equality at the tolerance. A fresh replay cannot reconstruct the original distances. Do not supply a later run or use aggregate counts as input.

The only possible output is a nested array of finite numbers in [0,1]. No strings, keys, filenames, image buffers, token arrays, row indices or predicted text are copied. Positions are fixed.

1. Two reader arrays, v5 and Medium, each containing DEV (60) and pilot (40) means.
2. Sorted T4 differences outside tolerance (106).
3. Two panel arrays, M519 then M20. Reader order is v4, v5, v6, EasyOCR, Tesseract. Each populated slot holds three sorted DEV arrays with 350 or 216 values per array.

Missing groups are empty arrays. Invalid or incomplete supplied data fail closed. Nothing is exported when all evidence is missing. Review the numeric output and provenance before any release. A valid shape or count alone does not authenticate historical origin.
