# The Stability–Correctness Gap

**Empirical Limits of Optical Probing in Identity-Document OCR Upgrades**

EASE 2027 · Reproducibility and Negative Results (RENE) · Author-review repository

> Private research workspace. The v5 manuscript has not received final author approval. No paper submission or public release is authorized. Share only the separately verified anonymous reviewer artifact with reviewers.

## Overview

Replacing an OCR engine can introduce regressions on previously correct fields even when aggregate accuracy improves. This study examines whether optical perturbation probes add useful information beyond inexpensive pixel checks and native confidence when qualifying an upgrade, transferring decision cutoffs, or prioritizing a limited regression-review budget.

The evaluation uses five conventional OCR engines across MIDV-500/2019 mobile crops and MIDV-2020 studio captures, with a pre-locked prospective mobile cohort. The legacy replacement experiment contains 1,944 eligible fields across 720 captures. The multi-engine study contains 3,144 field crops across mobile and studio collections; the shared studio population is nested in the full population, and the mobile cohorts share source videos and templates.

### Main findings

- A fixed pixel filter identifies 134 of 137 exact null-canvas fixed points; native confidence drop matches the optical-probe circuit breaker on all 30 evaluated decisions.
- Streaming hybrid scores improve error ranking on all five engines in the pre-locked mobile cohort. Standalone optical probing nevertheless loses 22.73 percentage points of AUROC on PP-OCRv6 studio crops.
- At a 20% review budget, dual-engine probing shows no strictly positive incremental confidence interval over incumbent-only probing on the 7 eligible prospective and 6 eligible diagnostic mobile pairs. These post-hoc intervals are unadjusted; absence of a separated interval is not evidence of equivalence.
- Audit cases and failed refinements expose limits of optical stability as a correctness proxy. The study does not establish a causal explanation for individual recognition failures or a universal deployment guarantee.

## Manuscript and replication package

| Material | Download / inspect |
| --- | --- |
| Current manuscript | [PDF](manuscript/main.pdf) · [LaTeX](manuscript/main.tex) |
| Supplementary results | [PDF](manuscript/supplementary/supplementary_results.pdf) · [CSV tables](manuscript/supplementary/csv/) |
| Author source package | [Original v5 ZIP](replication/EASE2027_RENE_v5_author_source.zip) |
| Anonymous reviewer package | [Original artifact v2 ZIP](replication/ease2027_rene_artifact_v2.zip) · [Clean-room receipt](replication/clean_room_receipt.json) |
| Evidence and audit | [Frozen aggregates](research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json) · [G13 lock](research/evidence_contract/g13/confirmatory_lock.json) · [Verification receipt](replication/ARTIFACT_VERIFICATION_20261225.json) · [v5 gate receipt](manuscript/GATE_RECEIPT.json) |

The v5 PDF and replication ZIP are the original byte-locked files, not new builds. The author source ZIP retains the original editorial audit and build records. The reviewer ZIP is separate from this private repository and contains no author-side records.

## Reproduce the supported analysis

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

From the repository root, verify locked inputs and exported numbers with Python (standard library only):

```sh
python manuscript/tools/audit_v5.py
```

This audit checks 9 locked inputs, 621 fixed-budget CSV cells, 11 unchanged companion CSVs and 12 supplementary table blocks. It writes its own receipt; run it in a disposable checkout if preserving every working-tree byte. The `manuscript/audit/reference_snapshot/` directory contains only the 14 frozen inputs from the previous review revision used to demonstrate that companion tables, numeric macros, and bibliography were preserved. It is not a second manuscript. The current full paper is `manuscript/main.pdf`.

The manuscript was built using Tectonic 0.17.0 and `acmart[sigconf,review,anonymous]`. To build copies with a compatible ACM bundle:

```sh
cd manuscript
tectonic --keep-logs --keep-intermediates main.tex
cd supplementary
tectonic --keep-logs --keep-intermediates supplementary_results.tex
```

Existing figures are supplied as vector PDFs. The optional figure-generation script uses Matplotlib and the locked aggregate/interval JSON, not OCR inference. Rebuilding is not required to inspect the finalized author-review files.

## Repository layout

```text
manuscript/                        Current paper, LaTeX, figures and supporting tables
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

Artifact integrity:
```text
SHA-256  64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9
```

The Figshare link was confirmed accessible by the owner on 25 December 2026; an independent signed-out remote download and hash comparison has not been completed. Do not give reviewers the URL of this author-identified GitHub repository.

## Status

| Gate | Status |
| --- | --- |
| Locked research evidence | PASS |
| Original reviewer artifact clean-room reanalysis | PASS (historical receipt) |
| v5 review build | PASS |
| Figshare link | OWNER_CONFIRMED |
| Final manuscript / bibliography / author sign-off | HOLD |
| Submission readiness | **HOLD** |

Repository cleanup and directory refactoring are organizational only. The original manuscript PDFs, LaTeX, frozen data and reviewer/author archives remain byte-identical. Historical receipts and archived ZIPs may refer to their original paths and revision labels; the layout mapping is recorded in [REPOSITORY_LAYOUT_20261225.json](replication/REPOSITORY_LAYOUT_20261225.json). No new OCR inference, bootstrap, manuscript change or submission was performed.
