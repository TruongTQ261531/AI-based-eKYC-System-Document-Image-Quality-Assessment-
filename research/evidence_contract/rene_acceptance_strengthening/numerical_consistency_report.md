# Numerical consistency

The [verifier](verify_claims.py) compares historical file hashes, checks the ledger, matches citations, regenerates plotted values and checks the anonymous package. S7a has 207 contrasts across three budgets and three comparators on 23 queues. The score replay agrees with the values and both confidence limits to within 0.000051 percentage points at printed precision. S13's 819 overlapping rows match the eight-ordering analysis within 1e-7 expected hits. S14 is regenerated from the controls CSV. Counts, denominators, query bounds and empirical latency are separately labeled.

The clean-room replay checked 5,276 keys including 2,640 numeric cells against the original fixed-budget tree with maximum absolute difference zero. The S8 labels have different units across the end-to-end application and isolated crop outputs. That reporting correction changes no historical measurement. See [discrepancies](discrepancies.csv) for limits.
