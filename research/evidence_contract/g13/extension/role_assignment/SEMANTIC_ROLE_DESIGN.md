# G13 Extension — Semantic Role Disambiguation & Algorithmic Design

Date: 2026-12-11. Scope: exposed development only. Decision: `BASELINE_CHALLENGE_READY / HOLD_NEW_METHOD / NOVELTY_UNESTABLISHED`.

## Evidence and scope

Repository `TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-`, branch `research/g13-cross-capture-feasibility`. Frozen reader/scorer source pin `4cbb7bcba29f59f080d165fe9f32f4d19e45343d`. Reviewed branch files: `research/evidence_contract/g13/extension/LOCAL_VALIDATION_RESULTS.md` (blob 9c4cd6d0e72c510772e5753bfca45c37563caed4), `SCIENTIFIC_HANDOFF.md` (blob e0d252ba6ea20a782da1e32e137863c217da6351), `dev_omission_probe.py` (blob 299f3e2c386f332f3871ee2d0f1711d5d6b29e3d), `field_adapter.py` (blob 24c94b9e0b2753fc71c31c3713847d3523710820). The previous local run establishes 50 IDs, 100 captures, 268 eligible fields, PP-OCRv6 215 correct, 52 omissions (48 missing, 4 abstained), 36 typed truth available, 26 ambiguous with truth. Twenty-two of the 26 are date roles: 18 Estonian and four Albanian. The 18 Estonian date omissions are nine DOB and nine expiry observations; both are missing in the nine relevant overlay-rejected captures according to the report. The 10 recoverable-in-principle overlay rejects (nine Estonian, one Albanian) cover six physical IDs, inferred from two captures per ID and nine Estonian captures. Confirm the count with the replay; not 10 independent observations. Shared typed candidate intersection changes none of the aggregate omission counts; no new incumbent inference is justified. Ten correct singleton dates are Russian DOBs, with no typed number support: no complete capture recovery. Three unique candidates are wrong. Baseline common gate 85/13/72 accepted/harmful/correct, type-conditional completeness 73/1/72. All data are already exposed. No fresh cohort or confirmatory outcome data accessed.

## Static audit of frozen code

* `field_adapter.py:202–215`: TD3 date binding needs a unique full-year visual candidate matching YYMMDD; ambiguous matches cause abstention. It does not infer a century.
* `:219–297`: one label role is selected via exact/fuzzy matching, then inline-tail parsing. Ambiguous multi-role headers may be rejected. Fuzzy matching uses a score and margin. Label splitting and tails could lose valid anchors; no cache evidence yet establishes this as the observed cause.
* `:344–`: standalone typed candidates and label nodes are collected separately. Label geometry uses right/below eligibility and a 6.0 null/cost threshold; Hungarian matching operates on token/label occurrences, then aggregates to roles. Duplicate anchors or distractors may compete for a value. A role already supplied by inline/MRZ can still participate in assignment before the output is retained. These are plausible mechanisms, not verified causes of the 22 omissions.
* Domain fallback only attempts chronological extrema for at least three distinct parsed dates with a >=14*365-day spread; excludes assigned issue dates and does not override abstention. Two-date cases or previously claimed extrema can remain unresolved. No evidence yet establishes their prevalence on the real cohort.
* Ordinary schema completeness fixes omission admissions by rejecting, but is not repair. Keep output correctness, admission and recovery separate. Type supplied independently as a conditional benchmark input; no runtime document-type classifier claim.

## Prior-art boundary

- Tata et al., Glean (PVLDB 2021, 14(6), 997–1005), https://research.google/pubs/glean-structured-extractions-from-templatic-documents/ ; Google authors' technical description https://research.google/blog/extracting-structured-data-from-templatic-documents/ explicitly describes typed candidate generation, scoring using context and assignment with chronological constraints. The paper's indexed assigner excerpt https://jameswendt.com/publications/2021_VLDB_Tata.pdf#page=2 includes null candidates and chronological constraints. A date-constrained repair solver is not novel by itself.
- One-shot KIE with Deep Partial Graph Matching, https://arxiv.org/abs/2109.13967 ; later robust framework https://pubmed.ncbi.nlm.nih.gov/38285573/ ; one-to-at-most-one global matching is known. Only abstract/indexed technical descriptions verified here; PubMed full page challenged access.
- Blueprint declarative extraction https://github.com/instabase/blueprint-oss ; rule-driven field extraction is established. Not a full software reproduction.
- Williams, Gomes, Selman, Backdoors to Typical Case Complexity (IJCAI 2003), https://ijcai.org/proceedings/2003/167 ; agreement over all feasible assignments is the established CSP backbone concept. Agreement among optimal assignments is a related restricted solution-space projection, not a statistical guarantee. Do not claim novel solver for computing it.

The remaining gap is empirical: whether an AI component replacement leaves source-supported omissions that ordinary date chronology and role-specific constraints cannot resolve, and whether additional observable evidence can resolve them safely. No distinctive mechanism has been established. If standard methods solve the errors, close the method claim rather than rename the baseline.

## Conventional baseline challenge (implemented)

`role_assignment_replay.py` runs four fixed policies over the existing PP-OCRv6 tokens only, with existing archived image-quality decisions (read source checkpoint for quality, not source inference). All original value outputs frozen, no fills outside missing/abstained date roles. Same candidate universe as the probe: unique full-year standalone normalized dates. No new aliases, template-specific rules, training, time-of-day or current-date heuristics. The original complete-field overlay is retained for all policies. Conditional type-level contract is the same across policies, never per-record truth.

- frozen: original domain extraction + completeness overlay.
- singleton: insert the sole typed date for each omitted role; deliberately naive, unsafe benchmark comparator.
- extrema: if both roles required and at least two dates, choose earliest and latest, only if existing predictions agree. Deliberately tests the ordinary chronological shortcut, not a validity guarantee.
- anchored_joint: ordinary role-grouped cost minimization over DOB, issue date (if anchor exists), expiry; same original directional geometry and cost cutoff, inline label support, null option at cost 6, chronology, distinct date values, fixed existing date values. Fill only if all equal-optimum assignments agree, otherwise abstain. This is a deliberately conservative conventional solver; it may reject same-day roles and may miss role evidence in merged/multilingual headers. No claim that the best assignment is true. No additional training or optimization after replay. Existing values are not verified merely because they are frozen.

Two-date ambiguity counterexample: the observed literals 1990-01-01 and 2020-01-01 can denote birth and issue, or birth and expiry. Without a role anchor or guaranteed complete candidate set, chronology cannot distinguish the worlds. Even a unique minimum-cost assignment can be wrong if candidates/constraints miss true evidence.

Synthetic test executed in ChatGPT container: 11 assertion groups and 729 exhaustive cost matrices compared to independently enumerated two-role reference; PASS. No G13 cache or frozen Python module executed here; self-test checks solver and geometry primitives, not production parser or real-data replay. Python syntax compiled. The real cache replay is pending.

## Local execution (single bounded task)

Use existing G13 research worktree and venv. Copy script to scratch or extension directory. Do not reset branch. It accepts descendant commits with original G13 source and selected dependencies unchanged (extension additions excluded). If source guard fails, preserve edits and use safe pinned worktree/cache access or stop. It checks manifest and capture hashes, expected cohort and aggregate reconciliation. Before run, verify archived checkpoint chain hashes using the previous validation procedure; the new script checks per-image/manifest fingerprints but does not independently hash every full cache chain. Do not scan outside pilot20/dev30.

```powershell
$repo = (Get-Location).Path
$python = '.\.venv\Scripts\python.exe'
& $python -B PATH_TO_SCRIPT\role_assignment_replay.py --self-test
& $python -B PATH_TO_SCRIPT\role_assignment_replay.py --repo $repo
```

Save stdout as `role_assignment_dev_receipt.json`. No raw tokens, values, IDs or private manifests in published output. Expected frozen baseline: 268 eligible fields, 215 correct, 72 all-correct captures, 73 accepted, one harmful, 72 correct admissions; original gate 85 accepted and 13 harmful. Reconcile 22 ambiguous supported dates and 10 overlay rejects whose errors are all ambiguous supported dates. Report by type, panel, modality, distinct ID counts, pool sizes and recognized anchors. Compare filled dates, correct/incorrect fills, unscored fills, complete-capture recovery, new correct admissions, new harmful admissions, coverage. Never choose candidate or change rules using GT; scorer sees references after all proposals and admissions fixed. Note cross-reader inference is zero; old cached quality gate read only. Label/geometry baseline here is not the entire space of conventional methods (type-conditioned layout priors, richer labels and learned rankers remain possible). No positive method claim just because these four comparators leave errors.

## Decision after replay

1. `NO_GO_METHOD_CONVENTIONAL_SUFFICIENT` if ordinary extrema/anchored assignment recovers the targeted captures without new harmful admissions (or leaves no meaningful residual).
2. `HOLD_NO_DISTINCT_SIGNAL` if remaining omissions have missing/unreliable role anchors or no verified differentiating runtime information. Do not simply increase solver complexity.
3. `GO_NARROW_HYPOTHESIS_REVIEW` only if residual is supported by specific observable evidence inaccessible to the tested ordinary policies and a concrete distinction to stronger conventional baselines can be justified; this is not permission for fresh inference or a novelty claim.
4. `HOLD_CACHE_OR_RECONCILIATION` if the pin, hashes or counts fail. No tuning to make counts match.

Always preserve G13 confirmatory fallback, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD. No holdout opening, external downloads, new surveys, manual annotations, adjudication, permissions, training, or speculative branches. Do not edit frozen G13 files. Report actual negative results too. No GitHub writes performed by ChatGPT for this package.
