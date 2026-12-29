# Review materials

The supplement contains the original sealed reviewer_artifact_v12.zip, supplementary_results.pdf and the exploratory S29 analysis in doc45. The enclosed v12 archive covers S1–S28. Its SHA-256 is 009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5. Inspect SHA256SUMS before extraction. Use Python 3.12 with assertions enabled.

~~~sh
sha256sum -c SHA256SUMS
python -m zipfile -e reviewer_artifact_v12.zip .
python -m venv stats
. stats/bin/activate
python -m pip install -r reviewer_artifact_v12/requirements.lock psutil
python -B doc45/report.py
(cd reviewer_artifact_v12 && python -B verify.py)
~~~

The statistical checks can run offline once dependencies are present. On Windows activate the environment in Scripts. For an optional image replay, follow reviewer_artifact_v12/README.md with its separate CPU dependencies, verified model files and private DocXPand inputs. Then run the following in that CPU environment from the directory containing doc45. Use a private input directory without an existing doc45.jsonl.

~~~sh
python -B doc45/repeat.py PRIVATE_DIRECTORY
~~~

The control panel's second reader is the pinned RapidOCR v4 model. The candidate is the exact v5 used as incumbent in S24. Each call verifies its image and the candidate measurements against the released trace. The new JSONL file stays in the private directory. The supplied scores.json is its ordered array of deidentified results. Reuse is subject to the original notices in reviewer_artifact_v12, including the noncommercial, share-alike terms for DocXPand-derived data. No source image, OCR text, reference value or weight is included.

The screening directory records the original bounded search and eligibility decisions for S14. Access observations date to that screen. The later digital DocXPand study resolves access to a subset of images without supplying physically filmed IDs.
