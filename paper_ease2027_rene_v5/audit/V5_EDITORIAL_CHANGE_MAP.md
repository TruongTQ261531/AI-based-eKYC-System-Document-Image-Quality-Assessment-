# RENE v5 author review — change and evidence map

## Scope
V5 is an editorial revision of the author-supplied v4 (original PDF SHA-256
024de1eed974c66a10c8dd93cbce54663088d4d298135cb7b7f3adf1c45700e8).
The repository revision is `212c08ca916447f588f987e12e641baa5a22a681`.
No OCR inference, new dataset, model, bootstrap draw, or experiment is introduced.
The original v4 provenance CSVs are retained with their scope explicitly marked;
their old section/line locators are not presented as v5 locators.

| V5 location | Editorial change | Evidence source / constraint |
|---|---|---|
| Abstract and Introduction | Shorter problem-first narrative; integrated expectation and RQ framing rather than 2 repetitive lists; exact title retained | v4 abstract / intro; generated/numbers.tex; v2 CI export; old/new cost and scope unchanged |
| Related Work | Claim-specific, short citation groups; preserved all 30 cited sources | references.bib byte-identical; V4_REFERENCE_PROVENANCE.csv; no new citations or unsupported novelty priority |
| §3.1 and Table 1 | Clear population counts and clustering units; explicit overlap and nested studio cohorts | v4 Table 1, v4 method and threats; 750+750+1,644 unique crop rows × 5 readers; nested Shared not extra unique observations |
| §3.2–3.4 | Separate probe, score, decisions, controls; expanded comparator meanings | codh_core.py j_codh_triage_score (clipped product), analyze_confirmatory.py lines 563–575 (diff_conf, j_conf, old_conf, old_h_opt); v4 probe and threshold equations |
| §3.5 | Finite-resampling formula moved into a readable display; same tail estimator, cluster units, Holm families and floor | v4 method, Phipson–Smyth, Holm, locked bootstrap JSON; no recomputation |
| §4.1 | Avoid causal reading of post-hoc aggregate bounds; retain 134/137, 3/137 and 30/30 sample results | G13 and SE05 locked JSON from GitHub; supplementary S1–S2; v4 numeric macros unchanged |
| §4.2, Figure 1, Table 2 | Regime plot horizontal; table separates coverage, collapse and max excess. No zero-violation safety claim | aggregate h1_h2_field_prediction_shared and m519_prosp h1_h2_field_prediction; S3–S5a/b; exact input hashes; max vs mean explicitly defined |
| §4.3, Figure 2 | All 23 supported pairs, separate A1/A3 panels, group headings, explicit degrading symbol; no pooled row | fixed_budget_bootstrap_results_v2.json; 23×3 contrasts×3 budgets =207 S7a rows; 621 CI/estimate cell checks; all 17 suppressed pairs retained |
| §4.4 | Forensic marginal case remains separate; no paired v5 box; no causality claim | SE10 locked JSON and S8; no new interpretation |
| §5, Table 3 | Explicit batch-amortized T4 total; no isolated T2 timer; no hardware estimate; conditional interpretation | S9_latency_breakdown.csv; v4 latency measurements preserved; source runner semantics; not SLA |
| §6–8 | Concise limitations, conclusion and availability; remove operational proxy issue from public-facing text | prior threat and artifact constraints retained; link unchanged; G4 remains HOLD pending signed-out exact ZIP download |
| Supplement | Increase tabular type size and simplify captions; preserve 12 table blocks, 11 CSVs and all values | exact comparison of all tabular text except missing-value marker on marginal case, n/a; 0.455 (not an observed decrease) |

The receipt records the checks actually executed. It is not a new OCR
reproduction, an independent bootstrap rerun, or a claim of acceptance.
