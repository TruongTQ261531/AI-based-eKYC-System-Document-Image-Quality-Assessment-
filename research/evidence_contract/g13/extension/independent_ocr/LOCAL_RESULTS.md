# Independent OCR and document-number recovery · Local evidence

**BLOCKED_LOCAL_OCR_ASSETS · Scientific decision PENDING**

The original local preflight passed 12 of 12 geometry checks. The Windows search found Tesseract.js/WASM components but could locate neither a Tesseract executable nor the required English and Russian traineddata files. The [protocol](INDEPENDENT_OCR_RECOVERY_PROTOCOL.md) stops here. The cloud smoke test used synthetic panels only.

The [aggregate](local_preflight_aggregate.json) records the earlier local observations. This audit did not rerun the experiment. Zero G13 captures were evaluated and zero local OCR or oracle calls were made. Null outcomes mean unmeasured. There is no estimate of number recovery, Russian passport accuracy, admission impact, or inference latency.

## Historical comparison only

The [previous development evaluation](../role_assignment/ROLE_ASSIGNMENT_RESULTS.md) covered 100 captures on 50 exposed IDs.

| Existing policy | Correct fields | Correct admissions | Harmful admissions | Coverage |
|---|---:|---:|---:|---:|
| PP-OCRv6 with completeness | 215/268 | 72 | 1 | 73% |
| With chronological date recovery | 237/268 | 82 | 1 | 83% |

The 22 added correct fields were dates. The 15 unresolved document-number omissions remain the historical target. Neither the three-ID capability screen nor the five-ID role-assignment screen can be evaluated. No conclusion about the failure mechanism or algorithmic novelty follows.
