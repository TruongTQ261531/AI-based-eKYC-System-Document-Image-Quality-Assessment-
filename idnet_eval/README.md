# Local IDNet evaluation

This optional protocol is outside the paper. Archive scale and access constraints ruled out a study run. Additional synthetic renderings cannot establish physical-document independence. No dataset or outcome is included. In the extracted reviewer archive the scripts are under optional/idnet_eval. The paths below refer to the author checkout. Obtain authorization under the source terms before downloading. This job can use hundreds of GB. Use Python 3.12, the CPU dependencies in reviewer_artifact_v12/image_check/requirements.lock and curl. From the repository root run

~~~sh
python -B idnet_eval/evaluate.py ../idnet-private
~~~

For Windows with Python 3.12 x64 and curl, the following command creates its own private environment, installs the locked CPU dependencies, runs the tests, checks release metadata and free space, downloads the sources, and executes the experiment.

~~~powershell
py -3.12 -B idnet_eval/run_local.py ../idnet-private
~~~

Append `--preflight` to check dependencies and Zenodo metadata only. The full command can download hundreds of GB. Choose a working directory outside the repository. On completion, return only `report.json` and its printed SHA-256 after review. Do not share the local manifest, actual identifiers, images or individual logs.

The downloader binds all 20 types to eight records from the September 2024 release and verifies each archive against the publisher checksum. The SRB and AZE archives come from record 13852263. IDs and the archive mapping were cross-checked against the [IDRR source table](https://github.com/facephi/icdar2027-idrr-challenge-api/blob/91b951b20bee27e7e1603f73dab841e5fb83244f/idnet_gt/fetch_images.py#L43-L69). It also records SHA-256 of every archive. Use a private directory outside version control. Before inference a local exclusive manifest binds all 20 archives, script, selected filenames, image and pixel hashes, field metadata, original model files and v4 digest. Keep the manifest private. The first 50 hash-ordered eligible originals per type are calibration only, followed by 200 test items. The codes denote ten US jurisdictions and ten country codes. No statistical independence is assumed between releases.

The parser requires a positive image directory and one original annotation mapping per archive. It accepts supported identifier aliases including list_4d, a value and either a four-corner polygon, explicit x/y/width/height or xyxy coordinates. Validate the schema and corner order against the publisher before interpreting results. Unsupported archives, missing fields, checksum failures, ambiguous sources or insufficient counts require checking the source locally. Live archive compatibility could not be verified. Changing the parser requires a new, empty working directory. No images or strings are exported. Share only report.json after review. Fixed-budget interval columns are recall at 10, 20 and 30 percent followed by AP. Resampling holds validation fits fixed and reranks the whole test queue. The primary comparisons use 5,000 paired draws and delete one type at a time.
