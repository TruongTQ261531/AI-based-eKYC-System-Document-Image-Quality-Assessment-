# G05.6 — Scientific Contribution Validation · 03/12/2026

**Status: SYMBOLIC_VALIDATION_COMPLETE / EQUAL_INFORMATION_PARITY / GENERALIZATION_LIMIT_OBSERVED / NOVELTY_NOT_ESTABLISHED / RESEARCH_SUBMISSION_HOLD.** This is a new, separate exploratory symbolic study, not external validation, a prospective eKYC experiment, or a change to frozen D4. User requested execution of G05.6. No private data, labels, images, training, inference, or production reference actions.

## Protocol and provenance

[Protocol v1](PROTOCOL.md) committed before evaluation at 1917909936902755826bee878166393c3535b5b4 (blob 371be2e94122fc11f704fd280f301f836412d09f). [Executable](run_symbolic.js) committed at 27079339c7dc0d0f5accd051a410dfb8154b39b7 (blob 373ac60c500a54fc7464cfa4ddbcbfd66bfa67f2). The exact function serialized into this dependency-free Node script executed in the JavaScript tool runtime; no local Node invocation claimed. [Complete results](results.json) committed at 0c4c3a59c0cd602ab7d2bea0fd4e8b05ba70d0e2 (blob 0c2baec104bd72fe3586faf6076f17c221fc87da). Reproduce with node run_symbolic.js from this directory; compare JSON. Protocol, source and output read back from GitHub. The AI authored both specification and implementations; the exhaustive reference uses enumeration rather than interval computation but is not externally authored or independently reviewed. No method tuning after results.

## Main grid

80 records (five raw values including malformed, two scales, two precision types, two role flags, two binding flags). 80 invoice record sets and 6,400 ordered counter record pairs, 34 queries each, 220,320 total. Status counts I=211072, U=1242, T=2300, F=5706. Ineligible combinations dominate (95.80%); raw status-match percentage is not a real-world accuracy estimate. No probabilistic sampling or independence claims.

| Method | Matches / 220320 | Unsupported binary | Missed determinate | Opposite determinate | Matches among 9248 eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| B0 syntax representative | 86886 | 133434 | 0 | 0 | 8006 |
| B1 typed exact | 214762 | 0 | 5558 | 0 | 3690 |
| B2 standard interval | 220320 | 0 | 0 | 0 | 9248 |
| C staged endpoint-aware | 220320 | 0 | 0 | 0 | 9248 |

B0 issues 132192 binary statuses on ineligible cases and 1242 binary statuses on eligible indeterminate queries. B1 misses 5558 of 8006 determinate opportunities, not 5558 independent real faults. B2 and C match reference and one another on every query; no candidate advantage. All target and confusion matrix totals checked at execution. These are exhaustive finite-domain counts, not estimates, significance tests or confidence intervals.

## Stress: correlated counter values

36 of 64 eligible bucket-record pairs admit at least one world with after=before+1; 28 excluded as inconsistent before evaluating queries, as predeclared. 1224 queries over the 36 pairs. All reference predicates determinate, T=396/F=828.

| Method | Matches / 1224 | Unsupported binary | Missed determinate |
| --- | ---: | ---: | ---: |
| B0 | 1122 | 102 | 0 |
| B1 | 0 | 0 | 1224 |
| B2 | 888 | 0 | 336 |
| C | 888 | 0 | 336 |

C and B2 miss 336/1224 (27.45%) determinate queries when a constraint is withheld from their independent-world input contract. They do not issue contradictory binary conclusions in this stress. This is missing-information stress, not evidence that one implementation fails on identical full information. A constraint-aware conventional reasoner can use the extra relation. Negative result is retained.

Example: before and after both denote {0,1}. Independent worlds permit differences -1,0,1; equality to 1 is U. Restricted worlds satisfying after=before+1 give difference 1 only; equality is T. C returns U under its original information contract. Another example: an invoice bucket {0,1} suffices to refute equality to -8; B1 abstains because precision is not exact, whereas B2 and C both correctly return F. These are symbolic counterexamples, not observed document errors.

## Interpretation and publication decision

Supported narrowly: syntax/representative and blanket exactness checks can be inappropriate for the intended predicate; role, binding, units, precision and permitted worlds must be specified. Coarse evidence can support some Boolean predicates without determining the exact value. A standard interval approach already captures this on the stated linear independent-world tasks. This is a different endpoint than D4's frozen exact native-value comparator; it does not make C2 eligible or authorize weakening D4 precision. The symbolic task does not test matched real reader outputs, independent natural fault truth, statistical calibration or practical usability of the five-stage checklist.

Prior art: [Libkin, How to Define Certain Answers, IJCAI 2015](https://www.ijcai.org/Abstract/15/609) and [Console, Libkin, Peterfreund, Querying Incomplete Numerical Data, 2023](https://www.research.ed.ac.uk/en/publications/querying-incomplete-numerical-data-between-certain-and-possible-a/) institutional/proceedings metadata and abstracts support that possible-world certainty and incomplete numerical query reasoning are established. This is not a systematic review and no new logic or interval algorithm is claimed.

G05.6 provides a worked transfer example and an explicit boundary/negative result, **not** evidence of novelty, independent empirical transfer or practical value. Given parity with a conventional strong baseline and a deliberately constructed grid, retain Research submission HOLD. Recommend no further arbitrary synthetic expansions to inflate sample counts. Next decisive work, if pursuing Research: externally specified use case or independent methodological review with a concrete decision affected by the diagnostic and a comparison to established practices. Such a study requires separate scope and authorization if it touches real data. Otherwise assess a bounded Short/Emerging framing against actual CFP. Do not infer track acceptance.

## Handoff

Codex can independently execute the script, compare JSON, inspect role/binding and bucket semantics, verify the confusion totals and stress exclusion count, and review whether the reference implementation shares hidden assumptions. This is optional targeted review; do not rerun the full D4/P5B suite. Keep G05 v4 as the G10 build input until scientific review determines whether to include a short symbolic example. No manuscript rewrite or G09 package expansion authorized by this artifact. Preserve GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, G03.6/G07B blocked, C2 reference actions deferred, G09 RELEASE_PENDING. No additional human survey or signatures.
