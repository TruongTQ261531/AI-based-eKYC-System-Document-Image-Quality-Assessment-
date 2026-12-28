# Sensitivity to withholding the entire ID histogram

**POST_HOC_REANALYSIS.** This deliberately discards available information. The recovered histogram supports a tighter calculation in the main report.

## Assumptions

The locked roster and code specify two captures per physical ID, ten types of 36 IDs each, identical target outputs under both cutoffs and the historical stratified sample-variance formula. The joint tables confirm no reverse admissions or changes in correctness. These aggregate checks cannot re-establish the private roster itself. Monotonicity makes each capture's extra erroneous admission an indicator. The mean within ID is therefore in {0, 1/2, 1}. There are 30 extra errors, so the sum S of the ID means is 15.

## Continuous relaxation

For K equal strata of size n, N = Kn, call the stratum totals S_j. Expanding the historical estimator,

    V = n / ((n−1) N²) · [sum_i D_i² − sum_j S_j² / n].

Because 0 ≤ D ≤ 1, D² ≤ D. Cauchy–Schwarz gives sum_j S_j² ≥ S²/K. Hence

    V ≤ n / ((n−1) N²) · (S − S²/N).

The result is at most 0.000114087302, giving SE ≤ 1.068117 pp and a lower t endpoint ≥ 2.065932 pp with 350 df. The continuous equality conditions require integer-valued ID outcomes and equal stratum totals of 1.5. They cannot hold together.

## Sharp discrete result

With m events in a stratum, replacing two halves by a one and a zero increases the squared sum, holding the total fixed. Thus the maximum sum of squares is floor(m/2) + (m mod 2)/4. The score to maximize per stratum after multiplying the residual sum of squares by 4n is

    F(m) = n · [4 floor(m/2) + (m mod 2)] − m².

The dynamic program starts at B(0,0) = 0 and maximizes B(j−1,r−m)+F(m) over feasible m between 0 and 2n for each cumulative total r. It enumerates all possible type totals without assuming independence of captures. Divide B(K,30) by 4(n−1)N². Tests compare against complete enumerations for three small designs.

Five strata containing two double-event IDs each and five containing one each attain the optimum. This hypothetical allocation contradicts the recovered distinct-ID counts, as expected in a sensitivity calculation that only conditions on the grand total. The maximum variance is 0.000113536155, SE 1.065533 pp and minimum lower endpoint 2.071013 pp. Both bounds clear the 2 pp margin under the stated assumptions. They constrain the endpoints of the specified t procedure, without establishing distribution-free coverage or new confirmatory evidence.
