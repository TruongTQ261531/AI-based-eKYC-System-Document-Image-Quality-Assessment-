# Repository readiness and reproducibility · 3 December 2026

Reviewed main at f36752a after fetching origin and fast-forwarding. Latest scientific handoff is [G05.7](../G05_7_RESEARCH_CONTRIBUTION_DECISION_20261203_VI.md). G05.6 is complete. The older dated “next” entries for integrating v3 and building v2 describe earlier snapshots. The new top entries in both project status files point here. No implementation changed.

## Repository checks

* Enumerated 2,380 tracked paths at baseline. No tracked path under a local/ directory. Verified ignore rules on organizer-local storage and the anonymous candidate. The production trust configuration is tracked and locally modified. Staging it would override the clean checkout assumption implicated in the historical 153-pass/1-failure run. Stage named paths only. Do not reset the overlay.
* Public history includes two checkpoint paths, four specimen JPEGs, four web/screenshot JPEGs, seven per-image compressed logs and four historical ZIPs. Checked the ZIP central directories (7, 19, 5 and 22 members). No member names with jpg/jpeg/png/pem/key/pfx/p12 extensions. Public aggregate reviewer-intake records and role codes are discoverable. A literal local project-root string occurs in 36 tracked text files. The development repository reveals organizer provenance and is unsuitable as an anonymous supplement. The provenance and permissions of the historical images/logs require owner review before wider redistribution. This audit did not inspect image pixels, survey contents, private keys or historical binary payload contents.
* Filename inventory for conventional private-key paths, environment files and credentials, plus tracked-text searches for PEM private-key headers, GitHub token and AWS access-key patterns found one matching test file with marker assertions. No live credential identified by those checks. This is a current-tree, pattern-limited assessment. Ignored-tree status reported Windows long-path warnings. No exhaustive historical or binary secret clearance is claimed.
* Root requirements use version ranges, with a separate environment lock and inference requirements. The G09 recipe uses the narrower CPU requirements (NumPy, OpenCV, Pillow, pytest and included cryptography pinned), named Python/Node versions and a clean Windows replay. Use the archive-specific verify/reproduce entry points in the [G09 instructions](../../replication/g09_20261129/README.md). Ubuntu checkout CI and Windows extracted-archive replay cover different environments. The clean replay is bounded to supported commands. The archive predates G05.6 and the manuscript.

## Priorities and evidence gaps

| Classification | Decision impact and next action |
|---|---|
| CRITICAL for submission decision | Author must decide what the bounded case contributes beyond established validation practice. Equal-information parity, 0/37 eligibility and no natural-fault truth constrain the claim. G05.7 gives a track decision and fallback; significance and independent author assessment remain open. |
| IMPORTANT | Confirm AI-use inventory and actual human responsibility. Resolve exact anonymous availability route or accurately explain limited access. Preserve mandatory MIT attribution. Owner release decision pending. Do not link the development repo or ZIP in the anonymous paper. |
| IMPORTANT | At the next approved manuscript revision, integrate bibliography and missingness edits, select the current official class, compile once and inspect the final PDF including disclosure and anonymous links. Current six-page hash identifies only v4. |
| IMPORTANT if symbolic findings are cited | G05.6 report says tool-runtime execution with a shared AI-authored specification. Keep that limitation visible and decide whether the new source/output need a versioned supplement. The existing G09 receipt covers its original scope only. |
| ALREADY_VERIFIED | [G10 independent audit](HANDOFF.md) records 144/144 state-grade comparisons, finite-frame enumeration, archived calibration recount and 0/37 compatibility. G09 manifest and standalone Windows replay verified. Repeating these checks would add no independent human or empirical evidence. |
| OPTIONAL | Additional platform replay if cross-platform reproducibility is claimed. Remaining nonessential publisher fields if reliable metadata becomes available. |
| OUT_OF_SCOPE | New annotations, production truth, OCR, training, external effectiveness studies, and release or deletion of legacy artifacts. These require separate scope or authority. |

GO_PREPARATORY_ONLY · NO_GO_SUPERIORITY · NOVELTY_NOT_ESTABLISHED · NOT_SUBMISSION_READY · P5B INFEASIBLE · G09 RELEASE_PENDING · TASK 6B/7B BLOCKED · G03.6/G07B blocked · C2 reference actions DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT.
