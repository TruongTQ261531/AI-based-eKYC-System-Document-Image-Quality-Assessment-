# Point utility and query break-even

**EXPLORATORY**. For hits H, missed regressions P−H, reviews K and additional calls Q, let
U = bH − m(P−H) − rK − cQ with b,m,r,c nonnegative and b+m positive.
After adding mP and scaling by b+m, compare H − hK − qQ, with h=r/(b+m), q=c/(b+m). The additive constant is common only within a queue. Benefits are equal per detected regression. We assign no value to finding a repair or a changed error and assume perfect human adjudication. Vary these assumptions before deployment.

A more expensive strategy gains ΔH hits for ΔK extra reviews and ΔQ positive extra calls. It wins against the comparator below q=(ΔH−hΔK)/ΔQ when that threshold is positive. At fixed budget, K cancels. For every strategy the output intersects these constraints against all rivals. An interval of [0,0] means only a tie at zero query cost is possible. A blank gain ratio signifies no positive hit gain. Dominance requires weakly fewer calls and reviews and weakly more hits with at least one strict improvement. A non-dominated point can still fail to maximize linear utility. Tiny discrepancies within 1e−7 hits are treated as ties for the rounded source.

The fixed-budget comparison uses eight orderings per queue at each of 10%, 20% and 30%. The flexible comparison additionally allows no review and reviewing all disagreements without extra queries. The four scenario columns give (h,q) = (0,0), (.10,.00001), (.001,.01) and (.02,.001). These choices illustrate relative costs, with no currency or service objective implied. Regret subtracts a strategy's utility from the highest in-sample utility for the flexible choice. Fixed q ranges hold reviews equal. The flexible q range fixes h=.02.

For PROSP 4→5 at 81 reviews, uncached joint T2 yields 28 hits versus 12 with incumbent confidence, at most 5,684 extra calls. Its ceiling is 355.25 calls per additional hit. The upper-envelope switch is q=16/5684≈0.002815. With incumbent T2 and T4 snapshots cached, joint T2 adds up to 2,842 calls and competes against incumbent T4 at 24⅓ hits. Its break-even falls to (28−24⅓)/2842≈0.001290 because the comparison now includes a stronger zero-cost option. Ranking ties yield fractional expectations. Joint T4 also gets 28 hits but requires up to 10,556 uncached calls. At 65 reviews on PROSP 5→6 incumbent confidence gets 10 hits and remains optimal among the eight choices for every nonnegative q under either cache model.

When review effort dominates at the illustrated ratios, PROSP 4→5 instead favors joint T4 at 30%, while PROSP 5→6 favors incumbent T4 at 10%. If queries dominate and reviewing the full queue is affordable, exhaustive inspection wins on both. In the balanced scenario, caching changes the 4→5 choice from exhaustive inspection to incumbent T4 at 30%. These are retrospective scenario optima. Outcome-dependent selection cannot estimate forward utility.

## Correction after review

The .002815 crossing above is pairwise and applies to the restricted strategy set. Incumbent T2 changes the nine-policy optimum. Selective querying changes it again. Use the expanded [analysis](PRACTITIONER_DECISION_REPORT.md#post-review-expansion) and Table S19c for the policy comparison. The old utility results remain available to make this change auditable.
