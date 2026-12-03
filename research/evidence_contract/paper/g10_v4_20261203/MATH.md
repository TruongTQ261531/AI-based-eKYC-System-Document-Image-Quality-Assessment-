# G10 v4 · Finite-frame verification · 3 December 2026

| Claim | Verdict | Independent derivation or boundary |
|---|---|---|
| Matched frame | PASS | D is positive and counts completed pairs on one pointwise endpoint. Hold fixed payload, bindings, tier, authority and reader outputs. Exceptions and absent outputs do not produce paired verdicts. UNKNOWN is a returned verdict. INVALID_TEST remains in D. |
| Coverage loss | PASS | Count the two types of lost binary decisions. The shared invalid and retained binary cells cancel, giving asserted coverage minus checked coverage = (A+B)/D. A/D is the withdrawn-alarm fraction of cases. |
| Labeled FAR and sensitivity | PASS | Among N labeled nonfaults only H withdrawals remove alarms. Asserted minus checked FAR = H/N. On F labeled faults the same subtraction is K/F. Both denominators include the shared invalid and withheld outcomes in their truth class. With N=0 or F=0 the respective rate is NA. Selective risk is NA with no labeled binary decision. |
| Joint feasible set | PASS | Let h,k be nonnegative integers bounded by N,F. Setting l=A−h−k is necessary and sufficient: 0≤l≤U is equivalent to max(0,A−U)≤h+k≤A. Sufficiency follows by allocating h,k,l in three disjoint bins, assuming only D,N,F,A are known and 0≤A≤D. Additional incidence information can shrink the set. |
| Sharp marginal bounds | PASS | Other bins can absorb at most F+U withdrawals, so h≥max(0,A−F−U); h≤min(A,N). To attain either endpoint, fill the remaining bins with A−h in any order. Interchanging N and F gives the k endpoints. Marginal extrema can conflict, e.g. A=N=F=1 and U=0. |
| Coverage vs. FAR bound | PASS | A≤number of checked UNKNOWN≤D(1−C). Divide H≤min(A,N) by positive N. Equality is not required. |
| Integer count | PASS | Independently generated the Cartesian product [0,N]×[0,F]×[0,U], selected triples summing to A, projected to (h,k), and compared with the inequalities and both extrema for every D=1…16. Matched 12,596 configurations and 74,612 allocations. |
| Worked examples | PASS | With D=100,N=80,F=20,A=6,B=2, moving all withdrawals between truth classes changes the FAR reduction from 7.5 to 0 points and sensitivity loss from 0 to 30 points. Coverage loss stays 8 points. Rejection on every otherwise admissible case gives checked coverage zero; sensitivity is zero only for F>0. |
| Informative missingness | PASS for design estimand | Independently summed archived missing_mnar cell probabilities. All fault alarms / all faults = 0.188/0.200 = 94%. Known fault alarms / known faults = 0.09776/0.099632 = 98.1210856%. Same underlying distribution, different conditioning. This is an exact hypothetical mixture target, not an observed change in reader performance. |
| Interpretation of 6/72 | PARTIAL | Value 8.33% is correct per case. Conditional on an asserted alarm, withdrawals are 6/29 and 6/14. Use “fraction of cases with a withdrawn alarm”. |
| Extrapolation | NOT_VERIFIABLE | Shared erroneous truth can defeat both arms; a resolver that substitutes B for A can reverse the verdict on output A. Post-hoc rejection of removed MRZ sources also changes the rule. No identification of latent FAR, prevalence, general usefulness or diagnostic benefit follows. |

[Machine-readable counts and numerators](verification.json)
