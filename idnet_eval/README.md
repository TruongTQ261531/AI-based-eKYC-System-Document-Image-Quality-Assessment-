# Local IDNet evaluation

Cloud access to https://zenodo.org/api/records/13852757 returned curl 56, CONNECT tunnel failed, response 403. No IDNet outcomes or combined population estimates are reported. Obtain authorization under the source terms before downloading. This job can use hundreds of GB. Use Python 3.12, the CPU dependencies in reviewer_artifact_v12/image_check/requirements.lock and curl. From the repository or extracted root run

~~~sh
python -B idnet_eval/evaluate.py ../idnet-private
~~~

The downloader looks up published records, searches the public catalog for missing codes and verifies each archive against the publisher checksum. It also records SHA-256 of every archive. Use a private directory outside version control. Before inference a local exclusive manifest binds all 20 archives, script, selected filenames, image and pixel hashes, field metadata, original model files and v4 digest. Keep the manifest private. The first 50 hash-ordered eligible originals per type are calibration only, followed by 200 test items. The codes denote ten US jurisdictions and ten country codes. No statistical independence is assumed between releases.

The parser requires a positive image directory and one original annotation mapping per archive. It accepts supported identifier aliases including list_4d, a value and either a four-corner polygon, explicit x/y/width/height or xyxy coordinates. Validate the schema and corner order against the publisher before interpreting results. Unsupported archives, missing fields, checksum failures, ambiguous sources or insufficient counts require checking the source locally. Live archive compatibility could not be verified. Changing the parser requires a new, empty working directory. No images or strings are exported. Share only report.json after review. Fixed-budget interval columns are recall at 10, 20 and 30 percent followed by AP. Resampling holds validation fits fixed and reranks the whole test queue. The primary comparisons use 5,000 paired draws and delete one type at a time.
