# G05.6 · Symbolic contribution validation — protocol v1 · 03/12/2026

Status: EXPLORATORY_SYMBOLIC / NOT_CONFIRMATORY. Baseline 84d942b854685fcf605a5aed51e801730a73b94e; follows [G05 v5 publication review](../G05_V5_SCIENTIFIC_SIGNIFICANCE_PUBLICATION_REVIEW_20261203_VI.md). Owner requested this stage. This protocol precedes evaluation of its grid. It is not a registered external study, independently authored benchmark, or amendment to frozen D4. No original images, human labels, model calls, training, deployment data or C2/IFV access. New symbolic design only. No claim of actual reader fault rates or reviewer utility.

## Question and falsifier

Can the lesson that reference admissibility depends on the intended endpoint (rather than just syntax or exact precision) be reproduced in a different finite symbolic evaluation design? A useful diagnostic must not issue a binary conclusion from an ineligible reference or from information permitting both answers; it must not reject all coarsened but informative evidence. If equal-information conventional reasoning matches the candidate, no algorithmic advantage is established. If the candidate disagrees with the independently specified exhaustive semantics on the declared independent-world grid, the candidate fails. Stress with a correlated-world constraint tests the limits of the independent-interval assumption; record any lost decisions rather than tune the method. No significance threshold inferred from grid frequencies. This extends only reference eligibility/endpoint diagnosis, not the entire five-stage checklist.

## Domains and grid (fixed)

Two abstract tasks, not real datasets or document formats:
- Invoice: test the declared integer total in base units (one required source; field identity total rather than subtotal).
- Counter pair: test signed difference after minus before in base units (two required sources; correct source identity and binding per observation). Negative differences allowed (no monotonicity assumption).

Record has raw integer 0,1,2,3 or malformed string "x"; scale 1 or 2 base units per raw unit; precision exact or bucket (two consecutive raw-unit bins). Correct role and correct binding each independently boolean. Cartesian product includes malformed and invalid combinations; no sampling, balancing, or data-dependent exclusions. Exact record denotes singleton scale*raw; bucket denotes all integers scale*raw through scale*(raw+2)-1 inclusive (contiguous integer base-unit interval). Syntax valid exactly for integer raw; source eligibility requires every record syntax-valid and correct role and binding. Role/binding booleans are symbolic observed metadata, not validated truth in the real world. Invoice has one record; counter pair all ordered pairs of records. Both endpoints: equality to query integer q and greater-than-or-equal q, q in {-8,-7,...,8}. These are Boolean predicates, not exact-value reconstruction; an inequality or a negative equality can be determined from a coarse value. Domain values limited to the record-defined sets. Counter relation evaluates all pairs of possible values, no independence of real data is asserted; independent Cartesian worlds are a formal assumption.

Target status is INELIGIBLE (I) for malformed input, wrong role or wrong binding. Otherwise enumerate all allowed integer worlds and evaluate the specified predicate: T if all true, F if all false, U if both. Gold here means formal expected predicate status, NOT independent fault truth or externally adjudicated label. Implement enumerator separately from interval candidate; both are based on same explicit specification.

## Fixed methods

- B0 syntax/representative: rejects malformed input only; treats lower bound as point value, ignores role/binding and coarsening. Deliberately weak illustrative comparator, not an established MRZ method.
- B1 typed exact: checks syntax/role/binding, normalizes units, answers only when all required records exact; otherwise U. Conservative illustrative precision gate, not D4 implementation.
- B2 conventional interval predicate: checks same eligibility as B1; computes lower/upper bound of total or difference by standard interval arithmetic, answers T/F only if predicate uniformly true/false; otherwise U. Strong equal-information baseline.
- C candidate endpoint-aware preflight: independently stages syntax → role/binding → normalize supported unit → endpoint applicability; computes min/max possible endpoint value for this linear expression and applies entailment condition. Same information as B2; algebra predicts parity. No advantage in novelty should be claimed from equivalent formulation. Explicitly retain I separate from U.
- Exhaustive evaluator (specification reference) enumerates possible values and evaluates predicate across all allowed worlds. Not a competing algorithm timed for performance.

## Stress grid

Separate nonempty correlated-world counter subset: role/binding correct, syntax valid, both precision bucket, all scales/raw values as above. Require after = before + 1. Filter pairs with no possible world under constraint and report excluded count as inconsistent evidence, not UNKNOWN. Compare all 34 queries per remaining pair with exhaustive restricted worlds. All B0/B1/B2/C continue using the original independent-world input contract (no constraint supplied to methods); this is a declared missing-information stress, not a fair performance ranking. Test whether candidate over-abstains or issues unsound decisions when independent interval is a superset of actual worlds. A conventional constraint-aware reasoner could use this extra information; no new method is proposed. Do not modify methods after observing results.

## Outputs and criteria

For each method/domain/endpoint aggregate counts of I/U/T/F targets; exact status matches; unsupported binary decisions (prediction T/F when gold I/U or opposite definite); missed determinate opportunities (prediction I/U when gold T/F); opposite binary separately; confusion matrix. Distinguish reference ineligibility from withheld judgment. Report all grid counts, not population accuracy; deterministic exhaustive checks, no p-values/confidence intervals, no repeated trials treated as independent observations. Check full-grid C vs reference and C vs B2; stress C unsupported/missed counts. Retain counterexamples and negative outcomes. No throughput claims. No actual reader/output faults or statistical gate validation.

## Prior-art constraint

Possible-world certainty and three-valued semantics already established: Libkin, How to Define Certain Answers, IJCAI 2015 https://ijcai.org/proceedings/2015/609; SQL's Three-Valued Logic and Certain Answers, ICDT 2015 https://doi.org/10.4230/LIPIcs.ICDT.2015.94; Console, Libkin, Peterfreund, Querying Incomplete Numerical Data: Between Certain and Possible Answers https://arxiv.org/abs/2210.15395. Targeted metadata/abstract checks only. This study uses elementary interval reasoning as a worked diagnostic, not a claim of new logic or novel interval algorithm. A second formal design authored by the same AI is not independent empirical validation; external validity/significance remains for author review.

Freeze this protocol before running. A reproducible executable, result receipt and review will be separate artifacts. Preserve G05 v4, G09 RELEASE_PENDING, GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, C2/IFV deferred. Research submission HOLD unless independent evidence and author judgment justify a change.
