# G12-R3.1–R3.4 · Cross-layer discovery, exploratory checkpoint (2026-12-07)

Status: CONTINUE_RESEARCH_WITH_CHECKPOINT; no novelty gate passed. Baseline e5aab502f8e98f4343a5899bc9df693c74fd0012. ChatGPT read the tracked sanitized numeric artifacts and executed new aggregation and pairing calculations via the GitHub connector/JavaScript. No OCR inference, private images, new labels, production changes, or confirmatory experiments. R2 remains immutable. RAVEN C remains blocked; R3 is a distinct exploratory direction.

## Input provenance

Pinned Git blobs at the baseline under research/results/recovery_v4/:
- summary.csv: 0d8a7d778139c95c640256ca276f004d4f281bdd
- canonical_semantics.json: 90ca1fcf86e36051cc5349767aca19fabaf565a6
- layout_stress.json: 98a76013c2793e3f8486662fed0f7a9ff0812907
- layout_kie.json: 33b7db3feda4247875a6a1137cfba1739855ab9b

Read research/RECOVERY_RESULTS_VI.md, RESEARCH_V4_RELATED_WORK.md, V3_RESULTS_VI.md, STATUS.md, LAYOUT_KIE_PROTOCOL.md and recovery_analysis.py. Historical V4: 540 images / 150 mock IDs; 588 inference executions; 15,288 reported rows; 9,360 canonical semantics records. The V4 test and stress outcomes were previously inspected; all new calculations below are post hoc exploratory, not independent confirmation. Authored specimens and geometrical visibility proxies are not natural camera or human legibility truth.

## New descriptive reanalysis

Main authored test, 50 IDs, 150 images with eligible complete fields, 750 field instances per reader and method. Native methods only (raw, strict, completion, bbox, contour, text_deskew, lcnet), no duplicate selector variants. Joint counts reconstructed from summary field_exact times eligible_fields (rounded to integer), canonical_exact and transcription_correct_semantic_wrong summed over canonical rows; recovery_analysis.py defines the latter via correct OCR by key and nonexact semantics. This is agreement of two scoring endpoints, not causal fault attribution.

| Reader | Method | OCR correct | Canonical KIE correct | Both | OCR only | KIE only | Neither |
|---|---|---:|---:|---:|---:|---:|---:|
| rapid_v4 | raw | 487 | 417 | 397 | 90 | 20 | 243 |
| rapid_v4 | completion | 488 | 389 | 370 | 118 | 19 | 243 |
| rapid_latin_v5 | raw | 598 | 507 | 486 | 112 | 21 | 131 |
| rapid_latin_v5 | completion | 600 | 500 | 479 | 121 | 21 | 129 |

Of 21 unordered native-method comparisons per reader, strict opposite directions of OCR count and canonical KIE count occur in four per reader (8/42 reader-specific comparisons; dependent comparisons, not statistical samples). rapid_v4: raw/completion, raw/bbox, completion/lcnet, bbox/lcnet. rapid_latin_v5: raw/completion, raw/bbox, completion/bbox, contour/text_deskew. No magnitude threshold or inference; some OCR differences are only one or two fields.

Pair raw and completion by uid and field_key with reference_valid true. Frame equality checked. For rapid_v4, completion recovers 11 formerly incorrect fields and loses 39 formerly correct fields; 700 ties; ID net gain/loss/tie 6/22/22. For rapid_latin_v5, gains 7, losses 14, ties 729; IDs 4/6/40. Net KIE -28/750 (-3.73 pp) and -7/750 (-0.93 pp), respectively, while spatial OCR increases by 1 and 2 fields. Canonical normalization can yield correct KIE when literal OCR scoring fails; not an inferred causal mechanism.

Separate authored spatial stress, first pass, fixed_completion, ten two-column IDs and ten portrait IDs. Join OCR and semantic fields by field_key and require equal eligible key sets. Two-column: 170/170 OCR exact, 30/170 canonical KIE exact; 140 OCR-correct/KIE-wrong. All 40 images have eligible targets, all 40 have at least one KIE error despite all eligible OCR fields exact, all 40 review_recommended=false. Only 30 images have all schema fields geometrically visible; do not call 40 complete documents. Portrait: both 87, OCR only 2, KIE only 18, neither 43 (150 fields; 30/40 images with eligible targets).

**Strongest internal competing explanation tested:** ordinary spatial label-value assignment, historical layout_kie.json. Join first-pass completion by uid, check same OCR prediction SHA-256 and identical baseline semantic field decisions: 80/80 stress images match on both. No new OCR.

| Group | Fields | Baseline correct | Layout correct | Corrected | Newly incorrect | Ties |
|---|---:|---:|---:|---:|---:|---:|
| Main test | 750 | 500 | 572 | 89 | 17 | 644 |
| Two-column stress | 170 | 30 | 153 | 123 | 0 | 47 |
| Portrait stress | 150 | 105 | 102 | 0 | 3 | 147 |

Two-column all-eligible-field KIE exact: 0/40 -> 31/40, including 0/30 -> 21/30 among geometrically complete-schema images. Main test: 4/150 -> 59/150 complete-schema exact; portrait: 2/30 -> 2/30. The simple parser explains a major part of the original two-column failure; broad novelty of discovering OCR/KIE disagreement or using spatial assignment is rejected. Layout-specific tradeoffs and individual regressions survive as descriptive observations only. No claim of production eKYC acceptance, liveness, authentication or natural prevalence.

Recount specification: read summary.csv via CSV parser; filter role=test, source=authored_specimen, two readers, seven native methods. Sum eligible_fields, canonical_exact and transcription_correct_semantic_wrong in matching canonical_semantics rows. Let O=rounded field_exact*N, K=sum canonical_exact, X=sum transcription_correct_semantic_wrong; joint cells O-X,X,K-O+X,N-K-X. Count strict reversal iff (Oa-Ob)*(Ka-Kb)<0. For raw/completion, join uid and each reference_valid field_key; compare exact flags, group uid without final capture segment to compute ID net changes. For stress, filter repeat=1, method=fixed_completion; join score.fields and semantic_score.fields on key, require equal key sets; count joint flags, nonempty image all-exact and review_recommended. For layout_kie, join stress uid, compare prediction_sha256 with ocr_prediction_sha256 and per-field baseline flags; compare baseline/layout_assignment exact on valid keys. No raw text is needed. The JavaScript calculations were executed, but no independent clean-machine recount is claimed.

## Prior-art falsification (targeted, not systematic saturation)

- Krithika et al., Optical character recognition based document image quality assessment (2026), https://doi.org/10.3389/frsip.2026.1779355 : goal-oriented OCR accuracy prediction already exists.
- A Method of Image Quality Assessment for Text Recognition on Camera-Captured and Projectively Distorted Documents (2021), https://doi.org/10.3390/math9172155 : binary field-level geometric quality estimation on identity documents and MIDV. Reject broad task-aware/field-level novelty.
- ConfBench (2026 preprint), https://arxiv.org/abs/2608.01792 : 20 degradation pipelines, KIE confidence, routing/review budget. Reject broad degradation-aware confidence/routing novelty.
- Kim et al. (2026), https://doi.org/10.1007/s10032-026-00620-7 : hallucination-aware visible/full OCR and confidence-guided routing; also in V4 related work.
- RealDocBench (2026 preprint), https://arxiv.org/abs/2606.07401 : field-level and strict per-question scoring, cost/latency across 18 systems. Reject novelty of moving from OCR aggregate to field metrics alone.
- When Good OCR Is Not Enough (2026 preprint), https://arxiv.org/abs/2605.00911 : conventional OCR metrics can diverge from downstream RAG.
- From Pixels to Pairs (2026 preprint), https://arxiv.org/abs/2609.17538 : gold text versus PaddleOCR/EasyOCR/Tesseract on FUNSD, CORD, SROIE; overlap with OCR/KIE propagation and oracle OCR interventions. Closest challenge for R3; full-text and implementation audit required before any novel claim.
- Hemmer et al., Improved Information Extraction by Leveraging Multi-Hypothesis OCR at Inference Time (ICCV workshop 2025), https://openaccess.thecvf.com/content/ICCV2025W/VisionDocs/html/Hemmer_Improved_Information_Extraction_by_Leveraging_Multi-Hypothesis_OCR_at_Inference_Time_ICCVW_2025_paper.html : OCR alternatives and downstream validation, CORD/SROIE; compare where compatible.
- From diagnosis to repair (2026), https://doi.org/10.1007/s11334-026-00642-8 : ML pipeline diagnosis/intervention already studied. WhyFlow (author PDF https://huda-lab.github.io/papers/whyflow.pdf) is further data-flow error attribution precedent; not a reproduced baseline.
- Lim & Connie (2026), https://doi.org/10.3390/fi18090485 : identity-document OCR sensitivity and semantic/visual validation already explored; authenticity target differs from this study.

Evidence levels: abstracts/author-page text and selected article sections retrieved in targeted searches, not complete full-text review for all nearest works. Novelty remains unestablished; do not use absence of matching search results.

## Candidate decision and next gate

Reject broad cross-layer mismatch, field-aware DIQA, oracle-text intervention, confidence routing and spatial parser as novel by themselves. Keep a narrow empirical hypothesis: **component-level quality gates can approve changes that reduce schema/critical-field reliability, and paired intervention-aware regression tests can expose these missed regressions under a fixed test/review budget and independently defined evidence contracts**. Focus on software change evaluation, not OCR leaderboard or new acronym. Direct evidence above motivates it, but standard end-to-end KIE testing, ordinary paired regression testing and known pipeline diagnosis may already suffice. A strong alternative is to compare repair prioritization rather than merely report disagreement. No commitment to this candidate before falsification.

Next executable local stage: audit full text of From Pixels to Pairs, Hemmer, ConfBench and software testing/ML pipeline diagnosis nearest works; inventory V4 per-image cache for prediction text/boxes and rights, plus independently annotated external development corpus (MIDV, FUNSD/CORD/SROIE/DocILE etc only if aligned and permitted). In a separate exploratory workspace, pair raw/completion/bbox and original/layout parser with identical document IDs and fixed source contract; assess whether the full factorial can be reconstructed or requires new parser runs. Include whole-schema exact, critical fields predeclared without post-hoc weighting, false acceptance of incomplete/wrong outputs, test budget and latency; do not infer causality from stage metrics alone. Compare strongest trivial alternatives: end-to-end KIE-only gate, OCR-only gate, joint threshold, stratified random selection, simple worst-slice selection, and ordinary paired regression test. If no incremental utility beyond these, kill method claim. If surviving, lock a genuinely fresh, rights-cleared document-level held-out protocol, run real outputs with independent truth and cluster-aware analysis. No reopened C2-37 surveys or signatures. No new claim about natural user camera or independent human review.

Research submission remains HOLD, P5B INFEASIBLE, G09 RELEASE_PENDING. No manuscript revision warranted yet. This checkpoint adds exploratory evidence and a sharper falsifiable SE question, not proof of novelty. Source: EASE dates https://conf.researchr.org/dates/ease-2027 ; research track https://conf.researchr.org/track/ease-2027/ease-2027-papers.
