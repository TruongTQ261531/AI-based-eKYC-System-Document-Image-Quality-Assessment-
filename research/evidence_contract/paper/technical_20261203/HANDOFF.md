# Paper B · Technical handoff · 3 December 2026

Baseline `2726e4826f3b3ab4ef2b562f96d4345e8adaad2e`. The source manuscript is G05 v2. Its internal evidence map remains in the development copy. Artifact letters below resolve to exact repository paths and SHA-256 hashes in [evidence.json](evidence.json).

## G04.6 · Implementation review

| Decision path | Asserted | Checked | Equal-information flat predicate |
|---|---|---|---|
| Input/output binding, mutation validity, structure, authority, profile and tier | Shared | Shared | Shared |
| Reachable supported MRZ source | Canonical declaration at supported field/kind | TD3 parser accepts literal and extracted value equals canonical declaration | Uses the same checked resolver |
| Source unresolved or conflicting | Resolve to UNKNOWN | Same aggregation, possibly more unresolved sources | Same state and grade |
| Supported field, emitted value | Typed comparison with resolved value | Same comparison | Boolean presence and canonical equality |
| Exhaustively removed field | Presence raises alarm | Same | Absence satisfies predicate |
| Reasons and cost | Metadata path and instrumentation | Literal validation work | Binary reason string differs; no runtime advantage measured |

In A, `_engine` clones the same evaluate code and replaces the argument of a single resolver call in the asserted arm. In P, `resolve` handles removal before MRZ validation, checks every active source, rejects ambiguity, and retains source IDs and grade. `evaluate` then applies the C1 inventory condition and tier gate. `flat=True` changes the field classifier after resolution. A flat implementation operating on raw strings alone lacks this information.

For the pinned policy, shared immutable payload, reader outputs, approval set, contract, endpoint and tier 1 or 2, a binary checked verdict requires all active checks to have passed or exhaustive removal to have been established. Surviving sources have identical canonical values, grade and IDs in asserted. Dropping an invalid source while continuing with a surviving body value would break this argument. Checked instead propagates unresolved status. Both classifiers give the same binary answer on each supported/removed branch. This establishes state equivalence at pointwise resolution, without identifying diagnostic strings or timing.

Outside the assumptions, consider a resolver that substitutes a disagreeing valid literal B for declaration A. With reader output A, asserted accepts and the modified comparator alarms. A naive post-hoc checksum gate would also reject a bad literal on a removed source, even though the frozen resolver exits that branch before parsing. For common-mode error, if literal and declaration agree on the wrong subject, both arms can accept the same incorrect output. The published controls include correlated wrong-reference examples. Coverage of individual branches and finite fixtures cannot determine prevalence, comparative utility, reader accuracy or novelty.

Fresh development evaluator comparison over all 72 cases at each tier found **144/144** checked/flat pointwise state and grade matches. Diagnostic reasons differed on 28 tier-1 and 10 tier-2 pairs. Existing tests include flat controls, source permutations, full-date rejection and pinned AST checks. The initial D4/P5B regression had 153 passes and one failure because a test explicitly assumes empty production trust and the local overlay rejects the malformed candidate earlier. A repeat using only a temporary copy of the **tracked** trust configuration for that process passed 224 tests across test_d4_comparator, test_p5b and test_oracle_reliability. No evaluator or trust file was edited.

## G05 v2 · Claim verification matrix

| ID / manuscript section | Evidence / implementation | Verification and actual result | Status / required wording |
|---|---|---|---|
| 1 · Abstract, §§1,3–4.1 | A,P,D | Code inspection and saved-row recount. Same 72 controls twice. Tier 1 rows F/N/U/I = (23,0,6,0), (0,5,2,0), (0,0,31,0), (0,0,0,5). Tier 2 = (8,0,6,0), (0,2,2,0), (0,0,49,0), (0,0,0,5). | PASS. Repeated tiers share controls. |
| 2 · §§4.1,8 | D,A,P | Six alarm and two non-alarm withdrawals per tier. Binary coverage 36→28 and 18→10 per 72, loss 8/72. No reversal. | PASS. Truth of withdrawn alarms is unmeasured. |
| 3 · §§3,4.1,5 | A,P,T,M | Branch argument above plus direct 144 comparisons. Invalid-test guards common. Binary reasons differ. | PASS for pointwise states. Specify shared resolver and endpoint. |
| 4 · §§3,4.2 | M,P,R | On a complete paired frame with shared truth, only withdrawn alarms on labeled nonfaults contribute H/N. On labeled faults sensitivity decreases K/F. H+K ≤ checked UNKNOWN ≤ D(1−C). Missing outputs cannot enter the proved frame as abstentions. | PASS for positive denominators. Report NA for N=0 or F=0 respectively. Coverage needs D>0. Selective risk needs binary decisions with truth. |
| 5 · §4.2 | M,P | Active rejected post-mutation source on every otherwise admissible case forces zero coverage; zero sensitivity additionally needs at least one labeled fault. Mixed distributions can differ. | PARTIAL. Add F>0 explicitly to extreme example. |
| 6 · §4.2, abstract | S,H | 23 feasible of 24 design entries; rejected impossible mixture has no draws. 23×(800+1600)=55,200. Independence unit in budget is document ID. | PASS within simulated designs, ≤200 ID. |
| 7 · §4.2 table | H,S | Archived arithmetic: joint passes 1553/1544/0 of 1600; false passes at sensitivity null 147/148/0 of 1600; conditional sensitivity-bound coverage 1381/1599, 1366/1599, 1600/1600. All three methods INFEASIBLE in both phases. | PASS. Preserve 80% power, 5% type-I error and 95% one-sided coverage targets. No fresh simulations. |
| 8 · §§3,4.3 | C,G | Historical receipt 37 candidates/18 IDs, three templates, 11/11 ID-slot mismatch, 26/16 precision mismatch; 0 compatible. Category cluster counts overlap. | PASS as archived classification. No claim of measured abstention. |
| 9 · §4.3 | C,G | Both MRZ polygon pixel sets identical on 37/18; entire crop files identical on only 32/15. Century projection loses information; 25 projections match and one differs. | PASS as historical audit. Readability and independent truth NOT_VERIFIABLE here. |
| 10 · §§1,2,5–8 | L,P,A,C | Prior work already uses MRZ cross-checks and abstention. No head-to-head with those methods. Flat predicate reproduces states with equal information. | UNSUPPORTED for architectural superiority, originality established, natural FAR or deployment benefit. Retain bounded characterization, design calibration and panel diagnosis. |
| 11 · §7 | I,J | Archive integrity and manifest verified; scope and release decision below. | PARTIAL. Replace future-package wording with conditional availability of the existing internal candidate. |

Fresh archive arithmetic returned 9 D4 and 194 P5B checks with zero failures. The raw machine-readable tables are in [recount.json](recount.json). These checks read saved results. The 224 tests and direct flat comparison above separately executed development code.

## G10 · Anonymous build

Use [main.tex](main.tex), [references.bib](references.bib), table1–3.tex and coverage.tex. Compile with Tectonic 0.17 and the existing populated default bundle cache using `tectonic --only-cached --keep-logs main.tex`. [Build receipt](build.json). The local [PDF](main.pdf) has four US-letter pages, including references on page four. All four were rendered and inspected. Three tables and one coverage figure are legible; the last page has spare space in the second column. Nine inspected fonts embedded. No final overfull box or unresolved citation. The final BibTeX warning concerns the optional publisher address of LMDX. The local cached acmart is v1.83. Confirm class currency against the official distribution at final typesetting. Twelve cited keys match twelve bibliography entries. Existing bibliography supplied Barr, GenMorph, LMDX and MIDV; publisher/preprint metadata and proceedings supplied additional author details. Final copyediting should normalize publication types and venues in working BibTeX entries.

Checked 3 December against the [official Research Papers call](https://conf.researchr.org/track/ease-2027/ease-2027-papers). PDF via EasyChair, ACM sigconf/review/anonymous, up to ten main pages including figures, tables and appendices, then up to two reference-only pages. Abstract due 15 January and paper 22 January 2027 AoE. The track requires double anonymity, anonymized linked supplements and compliance with SIGSOFT open science policy. Its submission instructions do not specify extra pages for the availability statement. The build places that statement in the main text. Source and extracted text scanned for organizer identifiers, paths and internal evidence-map markers; PDF Author metadata empty. No supplement link supplied. Authors still review related-work positioning, disclosures, source self-identification and final availability arrangements before submission.

## G09 · Release decision

Use the existing archive, 174483 bytes, SHA-256 `82c6912c74303668064b15d2607fb673da0f574094a49ec7156329496f57684c`. The proposed final inventory is exactly the 62 manifest entries in I plus the manifest. Fresh CRC, archive digest, extracted membership and all 62 payload hashes passed [integrity verification](integrity.json). J records the earlier clean installation and execution on Windows with Python 3.11 and Node 22, including three negative integrity controls. Reproduce in a clean extracted directory using the pinned CPU requirements, `python -I -B verify_artifacts.py`, then `python -B reproduce.py --receipt ../clean_result.json`. Full G02/G06, real readers, private pixel replay and fresh P5B draws are outside this closure. No revised ZIP or new clean-install claim.

**RELEASE_PENDING.** Retain the complete MIT notice. The named holder creates a review anonymity issue even if hosting is anonymous. Owner options are to seek a chair-approved confidential distribution route with required notices intact, or explain restricted access during review and seek approval for post-review release. A separately authorized alternative license would require the relevant rightsholder and revalidation of any revised archive. Existing candidate excludes weights, surveys and images, retains upstream notices and installs dependencies separately. Any future bundled dependency or dataset changes the inventory and license review. Owner approves exact hash, distribution rights and notices for each included component, stage and audience, hosting/access route, anonymity treatment and the matching availability statement. No upload, publication or submission performed.

## Handoff to G05 v3

Retain RQ1 transitions, conditional bounds, negative calibration result and RQ3 incompatibility diagnosis. Revise the extreme sensitivity statement and distinguish state equivalence from reason traces. Explain why a testing researcher would use the diagnosis despite equal-information equivalence. G05 v2 stays the source for this technical build. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE and TASK 6B/7B BLOCKED. No additional human evidence is required for these claims.


The anonymous TeX, BibTeX, figure, tables and PDF are retained in the dated local folder. Public Git synchronization covers this handoff, hashes, integrity/recount and build receipts. The SIGSOFT guidance invites sharing supporting artifacts and accepts explanations of partial disclosure. [SIGSOFT open science policy](https://github.com/acmsigsoft/open-science-policies/blob/master/sigsoft-open-science-policies.md)

Concurrent commits through 1908c6b supplied G05 v3 and two scientific novelty reviews after this v2 build. Integrate the existing [G05 v3](../B_MANUSCRIPT_G05_V3_20261203.md) in the next build and recheck its changed claims. The present PDF and counts document v2.
