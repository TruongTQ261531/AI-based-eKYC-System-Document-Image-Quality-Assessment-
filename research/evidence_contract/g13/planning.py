"""Design sensitivity only. All probabilities below are assumptions, not estimates."""
import json
from statistics import NormalDist

import numpy as np
from scipy.stats import binom


def expected_wilson_width(n, p):
    """Average two-sided 95% Wilson interval width over X ~ Binomial(n, p)."""
    x = np.arange(n + 1)
    z = NormalDist().inv_cdf(0.975)
    phat = x / n
    widths = 2 * z * np.sqrt(phat * (1 - phat) / n + z**2 / (4 * n**2))
    return float(binom.pmf(x, n, p) @ widths / (1 + z**2 / n))


def mcnemar_power(n, forward, reverse):
    """Unconditional power of an exact two-sided conditional binomial test."""
    discordance = forward + reverse
    if discordance == 0:
        return 0.0
    d = np.arange(n + 1)
    # Largest lower-tail integer whose cumulative probability is <= .025.
    critical = binom.ppf(0.025, d, 0.5).astype(int)
    critical -= binom.cdf(critical, d, 0.5) > 0.025
    q = forward / discordance
    reject = binom.cdf(critical, d, q) + binom.sf(d - critical - 1, d, q)
    return float(binom.pmf(d, n, discordance) @ reject)


def scenarios():
    rows = []
    for n in (250, 384):
        rows.append(dict(
            ids=n,
            assumed_id_prevalence=0.01,
            expected_affected_ids=n * 0.01,
            probability_at_most_three=float(binom.cdf(3, n, 0.01)),
            expected_95pct_width_pp=100 * expected_wilson_width(n, 0.01),
            paired_power=[
                dict(forward=f, reverse=r, power=mcnemar_power(n, f, r))
                for f, r in ((0.05, 0.01), (0.05, 0.03))
            ],
        ))
    return rows


if __name__ == "__main__":
    print(json.dumps(scenarios(), indent=2))
