"""Normal-design projections from the existing 33-template mobile pilot."""
import csv
from pathlib import Path
from statistics import NormalDist
from math import sqrt

def scenario(k, multiplier):
    pilot_se = 10.8164847626
    se = pilot_se * sqrt(33/k) * multiplier
    d = NormalDist()
    z = d.inv_cdf(.975)
    def power(effect):
        return d.cdf(-z-effect/se) + d.cdf(effect/se-z)
    lo, hi = 0., 8*se
    for _ in range(60):
        mid = (lo+hi)/2
        if power(mid) < .8:
            lo = mid
        else:
            hi = mid
    return [k, multiplier, k*750/33, k*12/33, k*10/33, se, 2*z*se, power(10), hi]

if __name__ == "__main__":
    with Path(__file__).with_name("power_scenarios.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow("templates,se_multiplier,expected_fields,expected_regressions,expected_positive_templates,se_pp,nominal_ci_width_pp,power_10pp,mde80_pp".split(","))
        for k in (9, 20, 33, 100, 304, 474, 682):
            for m in (1, 1.25, 1.5):
                w.writerow([round(x, 5) for x in scenario(k, m)])
