# When Optical Stability Fails to Reveal Regressions in Identity-Document OCR Upgrades

EASE 2027 · Reproducibility and Negative Results (RENE) · Author-review repository

> Author workspace. V9 is ready for internal review. Reference verification and anonymous delivery remain open. No conference submission has been made. Share only the separately verified anonymous reviewer artifact with reviewers.

## Current paper · v9

[Paper](manuscript_v9/main.pdf) · [Supplement](manuscript_v9/supplementary/supplementary_results.pdf) · [TikZ and build](manuscript_v9/README.md) · [Author audit](research/evidence_contract/rene_v9/FINAL_GATE_REPORT.md) · [Reviewer ZIP](research/evidence_contract/rene_v9/reproducibility/reviewer_artifact_v9.zip)

The [v9 analysis](research/evidence_contract/rene_v9/README.md) recovers the locked interval from sufficient statistics and tests warnings across twelve upgrades. It compares exhaustive and staged probing at matched budgets. The [reviewer package](reviewer_artifact_v9/README.md) supports an offline replay. The historical Figshare deposit is unchanged.

## Historical validation and timing

The [P0–P4 study protocol](research/evidence_contract/rene_followup/PROTOCOL.md) and [local execution guide](research/evidence_contract/rene_followup/README.md) are separate from the v6 evidence. The [planning results](research/evidence_contract/rene_followup/planning/) use frozen historical scores. Version 7 adds sample planning (S10), a retrospective guard analysis (S11) and single-field CPU timings on historical crops (S12). The new independent cohort, prospective blur experiment and mobile detector-to-text evaluation remain pending. Only aggregate timing results are included.

## Overview

Replacing an OCR engine can introduce regressions on previously correct fields even when aggregate accuracy improves. This study examines whether optical perturbation probes add useful information beyond inexpensive pixel checks and native confidence when qualifying an upgrade, transferring decision cutoffs, or prioritizing a limited regression-review budget.

The evaluation uses five conventional OCR engines across MIDV-500/2019 mobile crops and MIDV-2020 studio captures, including a historical follow-up on new frames from familiar sources. The legacy replacement experiment contains 1,944 eligible fields across 720 captures. The multi-engine study contains 3,144 field crops across mobile and studio collections; the shared studio population is nested in the full population, and the mobile cohorts share source videos and templates.

### Main findings

- The locked v5-to-v6 reader replacement recovered 78 fields and broke 13. On identical v6 outputs, reusing the incumbent cutoff admitted 30 extra errors and 34 extra correct captures. In the [post-hoc replay](research/evidence_contract/g13/extension/se_testing/SE08R_RESULTS.md), quality, schema and presence checks reduced the excess errors to one and retained the 34 extra correct admissions.
- Across readers, six of nine new errors passed both validation policies without a change of admission. Five of eight remained hidden when we added each reader's own cutoff. Four post-hoc score matches showed crop regressions. None of those four lost headroom. The capture key remains unavailable.
- A fixed pixel filter identifies 134 of 137 exact null-canvas fixed points; native confidence drop matches the optical-probe circuit breaker on all 30 original decisions across three populations. In the retrospective extension across four populations, the guards disagree on 7 of 40 additional decisions.
- Streaming hybrid scores improve error ranking on all five engines in the historical M519-PROSP panel. Standalone optical probing nevertheless loses 22.73 percentage points of AUROC on PP-OCRv6 Shared studio crops. The adjusted inference is method-sensitive.
- At a 20% review budget, dual-engine probing shows no strictly positive incremental confidence interval over incumbent-only probing on the 7 eligible prospective and 6 eligible diagnostic mobile pairs. These post-hoc intervals are unadjusted; absence of a separated interval is not evidence of equivalence.
- Audit cases and failed refinements expose limits of optical stability as a correctness proxy. The study does not establish a causal explanation for individual recognition failures or a universal deployment guarantee.

## Manuscript and replication package

| Material | Download / inspect |
| --- | --- |
| Current manuscript (v9) | [PDF](manuscript_v9/main.pdf) · [LaTeX](manuscript_v9/main.tex) · [Build](manuscript_v9/README.md) |
| Supplementary results (v9) | [PDF](manuscript_v9/supplementary/supplementary_results.pdf) · [Source analyses](research/evidence_contract/rene_v9/) |
| Preserved manuscript (v8) | [PDF](manuscript_v8/main.pdf) · [LaTeX](manuscript_v8/main.tex) · [Build](manuscript_v8/README.md) |
| Supplementary results (v8) | [PDF](manuscript_v8/supplementary/supplementary_results.pdf) · [CSV tables](manuscript_v8/supplementary/csv/) |
| Preserved manuscript (v7) | [PDF](manuscript_v7/main.pdf) · [LaTeX](manuscript_v7/main.tex) · [Build notes](manuscript_v7/README.md) |
| Supplementary results (v7) | [PDF](manuscript_v7/supplementary/supplementary_results.pdf) · [CSV tables](manuscript_v7/supplementary/csv/) |
| Preserved manuscript (v6) | [PDF](manuscript/main.pdf) · [LaTeX](manuscript/main.tex) |
| Supplementary results (v6) | [PDF](manuscript/supplementary/supplementary_results.pdf) · [CSV tables](manuscript/supplementary/csv/) |
| Historical author source package | [Original v5 ZIP](replication/EASE2027_RENE_v5_author_source.zip) |
| Anonymous reviewer package | [Original artifact v2 ZIP](replication/ease2027_rene_artifact_v2.zip) · [Clean-room receipt](replication/clean_room_receipt.json) |
| Evidence and audit | [Frozen aggregates](research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json) · [G13 lock](research/evidence_contract/g13/confirmatory_lock.json) · [Verification receipt](replication/ARTIFACT_VERIFICATION_20261225.json) · [v6 review receipt](manuscript/GATE_RECEIPT.json) |

The current PDFs were rebuilt from the manuscript sources in this repository. Both historical ZIPs are unchanged. The author ZIP is historical. The historical reviewer ZIP supports the original multi-engine analyses. It excludes the capture-level inputs to the threshold replay. [Table S1C](manuscript/supplementary/csv/S1c_validation_replay.csv) reports aggregate counts and paired bootstrap intervals. The [reference index](manuscript/audit/V6_REFERENCE_INDEX.csv) distinguishes published papers, preprints and software.

## Reproduce the historical v2 analysis

The original artifact was clean-room tested on CPython 3.11.4 (Windows 64-bit). It contains a pinned analysis environment, ten synthetic unit tests, an aggregate verifier and a field-level fixed-budget reanalysis script.

```sh
python -m zipfile -e replication/ease2027_rene_artifact_v2.zip reviewer_artifact
cd reviewer_artifact
python -m venv .venv
# Activate the environment: .venv/bin/activate (POSIX) or .venv\Scripts\activate (Windows)
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/reproduce_tables.py
python scripts/reproduce_fixed_budget_from_deidentified.py
```

The historical clean-room receipt reports 10/10 passing tests, 40,841 aggregate numeric cells and independent field-level reconstruction of all 40 directed pairs across four populations (5,000 clustered bootstrap draws, maximum discrepancy 0.0). The export has 15,720 field-reader rows and 12 columns; it does not contain images or OCR transcriptions.

The earlier G13 and SE.08-R aggregate arithmetic checks also run offline with Node.js 20+ and no additional packages:

```sh
cd research/evidence_contract/g13/extension/minimal_artifact/candidate_v2
node verify.cjs
node verify_se08r.cjs
```

These checks reproduce documented aggregate calculations, not original OCR inference or the recovery of private labels. Pre-null raw headroom, certain point-level diagnostics and legacy adapter modes are outside the standalone package. The frozen aggregate includes explicit non-finite sentinels for undefined or infeasible values.

### Author-side audit and manuscript build

Run the checks from the repository root. See the [v9 build notes](manuscript_v9/README.md).

```sh
python research/evidence_contract/rene_v9/verify.py
python research/evidence_contract/rene_v9/reproducibility/package.py
python research/evidence_contract/rene_acceptance_strengthening/verify_claims.py
python manuscript_v7/check_v7.py
python manuscript/tools/check_v6.py
```

The v6 command checks the locked multi-engine and replay aggregate hashes, reconstructs the transfer table, compares stop decisions, verifies Table 2 and S1C, checks cluster support and links citation keys to the bibliography. Add `--write` to regenerate the transfer table. The original v4 snapshots and v5 audit are historical. Run `audit_v5.py` only on [the v5 checkout](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/96b182feadbcf3ca41f9caa16290f16c57685150), where it checks for a byte-identical bibliography and frozen tables. In the frozen S5b CSV, a collapse flag of 1 means risk is undefined. The PDF shows a dash in place of the numeric placeholder. The supplement is a separate landscape PDF. Keep it separate from the conference submission PDF.

The v6 manuscript was built using Tectonic 0.17.0 and `acmart[sigconf,review,anonymous]`. To build copies with a compatible ACM bundle:

```sh
cd manuscript
tectonic --keep-logs --keep-intermediates main.tex
cd supplementary
tectonic --keep-logs --keep-intermediates supplementary_results.tex
```

The v8 figures use TikZ. The historical v6 figure-generation script uses Matplotlib and the locked aggregate/interval JSON, not OCR inference. Rebuilding is not required to inspect the finalized author-review files.

## Repository layout

```text
manuscript_v9/                     Current paper, TikZ sources and supplement
reviewer_artifact_v9/              Current offline reviewer package
manuscript_v8/                     Preserved v8 paper and supplement
reviewer_artifact_v8/              Reanalysis and offline verification
manuscript_v7/                     Preserved v7 paper and tables
manuscript/                        Preserved v6 paper, LaTeX, figures and supporting tables
  audit/reference_snapshot/        Frozen audit reference inputs (not another paper)
  supplementary/                   Supplementary PDF, source and CSV results
  tools/                           Author-side audit and figure rendering
replication/                       Original author/reviewer archives, export and receipts
research/evidence_contract/        RENE method, G13/SE evidence and historical source
ekyc/                              Quality/configuration source pinned by G13
```

The historic inference runners are retained as source evidence, not advertised as a runnable full OCR environment in this streamlined checkout. The full application, long-running experiments, dependency trees, preliminary papers, planning notes and failed alternative methods are intentionally outside the current tree. They remain reachable in the [complete pre-cleanup snapshot](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/566d802e9af4a440015ae030f2d5a6a148528537); nothing has been rewritten or erased from Git history. If full historical replay is required, use a detached worktree at that commit, obtain authorized data, model assets, dependencies and private checkpoints, and follow the original locked protocol.

The [G17 application research branch](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/research/application-algorithm-feasibility) is intentionally separate. Its exploratory work is not evidence for this RENE submission. All historical scientific records are retained byte-for-byte wherever included; their cross-references may refer to the complete snapshot.

## Data and availability

The study uses publicly documented mock identity-document benchmarks, not genuine personal identification records. MIDV-2020 provider license and acquisition evidence are preserved in the [archived rights audit](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/blob/566d802e9af4a440015ae030f2d5a6a148528537/research/evidence_contract/MIDV2020_LICENSE_AUDIT_VI.md) and [provenance record](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/blob/566d802e9af4a440015ae030f2d5a6a148528537/research/evidence_contract/MIDV2020_ACQUISITION_PROVENANCE_VI.md). The provider text records CC BY-SA 2.5 with additional third-party rights considerations; it does not resolve every individual acquisition or redistribution condition. The repository does not redistribute benchmark images or model weights. The repository's [MIT license](LICENSE) applies to project software, not third-party datasets or weights.

Historical v2 artifact integrity
```text
SHA-256  64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9
```

The Figshare link was confirmed accessible by the owner on 25 December 2026; an independent signed-out remote download and hash comparison has not been completed. Do not give reviewers the URL of this author-identified GitHub repository.

## Status

| Gate | Status |
| --- | --- |
| Locked research evidence | PASS |
| Original reviewer artifact clean-room reanalysis | PASS (historical receipt) |
| v9 verification | [Gate report](research/evidence_contract/rene_v9/FINAL_GATE_REPORT.md) |
| v8 review build and clean-room reanalysis | PASS · [receipt](research/evidence_contract/rene_acceptance_strengthening/artifact/artifact_verification_receipt.json) |
| v7 review build and table checks | PASS |
| v6 review build | PASS |
| Figshare link | OWNER_CONFIRMED |
| Final manuscript / bibliography / author sign-off | HOLD |
| Submission readiness | **HOLD** |

The v6 revision changes the paper, companion results and author-facing documentation. Frozen data, historical receipts and both archives retain their original versions. The [layout mapping](replication/REPOSITORY_LAYOUT_20261225.json) describes the preceding cleanup. The separate v7 follow-up uses historical score reanalysis and timing-only inference. Neither revision has been submitted.
