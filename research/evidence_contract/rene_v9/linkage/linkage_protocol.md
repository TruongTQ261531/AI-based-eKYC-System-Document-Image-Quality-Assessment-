# Capture-to-crop verification protocol

The historical S8 cases are known. This is a retrospective verification plan. Freeze the linkage before reading outcomes for the new comparison. Never infer provenance from agreement on outcome, confidence or headroom.

## Public route

From the reviewer root run `python -B linkage/verify_independent_linkage.py --artifact . --output replay` and `python -B linkage/linkage_unit_tests.py`. Inputs are reference/S8_forensic_6_plus_1.csv and data/deidentified_field_scores_v2.jsonl.gz. Outputs contain no crosswalk. The public route can only return PROXY_ONLY.

## Authorized local route

Keep a private operator directory outside Git, the reviewer copy, and any shared folders. Stage these original files without changing bytes.

| Name | Source relative to research/evidence_contract | Required projection |
|---|---|---|
| confirmatory_lock.json | g13/confirmatory_lock.json | Original SHA-256, enrollment, thresholds |
| roster.json | local/g13/confirmatory/roster.json | Locked capture order, physical_document_id, document_type, capture_modality |
| m20_metadata.json | local/novelty_expansion/m20/m20_metadata.json | sha_matches, capture_meta with split, capture_idx, physical_id, modality, document_type, eligible_roles, field_records with split, capture_idx, physical_id, modality, document_type, fidx, role, box_owner |
| reader_rapid_v5.json and reader_pp_v6.json | local/novelty_expansion/m20/ | Reader name, field count, per_field rows with fidx. Only after the freeze use correctness, prediction equivalence, calibrated headroom, and application states from metadata. |

Before starting, verify the original generation receipts and reader-to-metadata lineage locally. File hashes taken today cannot prove origin. The supplied code verifies the pre-existing roster hash and fixes all other input hashes for change detection. It does not authenticate the M20 cache. A missing trusted generation record prevents full provenance sign-off.

1. Run `python -B linkage/build_private_crosswalk.py PRIVATE_DIR`. The key projection covers the entire confirmatory roster, both readers and all eligible roles. Only metadata keys enter the join. The script hashes the input bytes, uses no score or outcome for matching, and refuses to overwrite private_manifest.json. Save the printed receipt independently before opening outcomes.
2. Audit the private status totals and all conflicts. MISSING includes absent eligible crops. DUPLICATE indices and CONFLICT in physical or capture metadata stop the build. AMBIGUOUS means multiple compatible owner entries and yields no selected crop. Two owner-specific boxes with different owners are kept separate. A shared box supplies both readers. Never take the first candidate.
3. Run `python -B linkage/verify_independent_linkage.py --private PRIVATE_DIR --receipt RECEIPT`. It checks the prior digest and source hashes, rebuilds keys, validates both positional reader arrays, and then classifies hidden and separate marginal cases. The latter uses both crop readers on the candidate box when present. This is different from observing an incumbent application detection. Compare aggregate counts with linkage_comparison.csv. Investigate discrepancies before relying on either route. Do not transfer the manifest or cache.
4. An independent geometry audit additionally needs paired detector rectangles, token indices, rectified image dimensions and the original padded crop records. The original implementation uses IoU ≥ 0.55 (the nearby code comment says 0.5), preferring the v6 rectangle when shared. Otherwise each owner retains its own rectangle if present. Padding uses 8% of box height with clipping and minimum width 8, height 6. The standard field_records store owner and field index, without the full rectangles. The projected metadata check leaves detection_id unavailable and cannot reverify pixels or IoU. Recover the archived observations and detector outputs before making a geometric claim.

The local route is optional, unexecuted on historical inputs in Cloud and separate from public numerical replay. Avoid rerunning OCR just to join existing caches. Return only privacy-reviewed aggregates, discrepancy descriptions and a verification receipt. Never publish the crosswalk, original IDs, prediction text or image data.
