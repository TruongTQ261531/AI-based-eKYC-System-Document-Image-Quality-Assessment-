# Independent OCR · Scientific handoff

**PENDING** at local asset preflight. [Observed evidence](LOCAL_RESULTS.md) · [Aggregate](local_preflight_aggregate.json)

The [preflight source](tesseract_preflight.py) was already tracked at `cd833b4fdcf5d2671478faba3a0fddcba0a6308d`. Its SHA-256 matches the protocol, `231692d9acba8115860d2bd8d90b34790a9265c73422f186b915da7ddea4f054`. No further local reader implementation, inference checkpoints or scored recovery outputs were found for this task.

Keep the experiment paused. Any future authorized execution requires an available Tesseract CLI with both eng and rus traineddata. The first remaining checks are local asset hashes and version, then development manifest, checkpoint, image and geometry verification under the [fixed protocol](INDEPENDENT_OCR_RECOVERY_PROTOCOL.md). Historical comparisons cannot substitute for those checks. No inference, holdout access or manuscript work was performed during this audit. Frozen G13, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD remain unchanged.
