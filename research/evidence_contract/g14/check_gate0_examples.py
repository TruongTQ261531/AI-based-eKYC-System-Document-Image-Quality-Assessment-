"""Exact synthetic witnesses for the Gate 0 reduction. Reads no benchmark data."""

from fractions import Fraction
from itertools import combinations, product
from math import log, sqrt


TRUTHS = ("001", "01", "other")
OUTPUTS = (*TRUTHS, None, "abstained", "malformed")


def losses(admissions, correctness):
    old, new = (accept * (1 - correct) for accept, correct in zip(admissions, correctness, strict=True))
    return new - old, new * (1 - old), old * (1 - new)


def fully_correct(prediction, truth, scope):
    if not scope:
        return None
    return int(all(prediction.get(k) == truth[k] for k in scope))


def structural_range(admissions, same_under_frozen_scorer):
    if admissions == (0, 0) or (admissions == (1, 1) and same_under_frozen_scorer):
        return (0, 0), (0, 0), (0, 0)
    if admissions == (0, 1):
        return (0, 1), (0, 1), (0, 0)
    if admissions == (1, 0):
        return (-1, 0), (0, 0), (0, 1)
    return (-1, 1), (0, 1), (0, 1)


def check_logic():
    worlds = 0
    for admissions in product((0, 1), repeat=2):
        for predictions in product(OUTPUTS, repeat=2):
            bounds = structural_range(admissions, predictions[0] == predictions[1])
            for truth in TRUTHS:
                correctness = tuple(int(p == truth) for p in predictions)
                d, new, resolved = losses(admissions, correctness)
                assert d == new - resolved
                c_old, c_new = (a * y for a, y in zip(admissions, correctness, strict=True))
                assert c_new - c_old == admissions[1] - admissions[0] - d
                assert all(lo <= x <= hi for x, (lo, hi) in zip((d, new, resolved), bounds, strict=True))
                worlds += 1
    return worlds


def check_examples():
    assert losses((1, 1), (0, 0)) == (0, 0, 0)  # Equal predictions can both be wrong.
    identical_output = {"number": "001"}
    truth = {"number": "001", "date": "2000-01-01"}
    old_scope, new_scope = ("number",), ("number", "date")
    different_scope = tuple(fully_correct(identical_output, truth, scope) for scope in (old_scope, new_scope))
    assert losses((1, 1), different_scope) == (1, 1, 0)
    # An empty eligible scope is outside this cohort, not a vacuously correct observation.
    assert fully_correct(identical_output, truth, ()) is None
    # Same marginal correctness and admissions can hide one new and one resolved harm.
    assert tuple(map(sum, zip(losses((1, 1), (1, 0)), losses((1, 1), (0, 1))))) == (0, 1, 1)
    assert losses((1, 1), (1, 1)) == (0, 0, 0)
    assert losses((0, 1), (0, 0)) == (1, 1, 0)
    assert losses((0, 1), (1, 1)) == (0, 0, 0)
    # Both readers' admissions grow monotonically as their shared cutoff is relaxed.
    assert [losses(a, (0, 0))[:2] for a in ((0, 0), (0, 1), (1, 1))] == [(0, 0), (1, 1), (0, 0)]


def check_residual_reduction():
    """Compare stratification with explicit range normalization on every tiny sample."""
    verified_subsets = 0
    for residuals in product((0, 1), repeat=3):
        # Exact structural zeros, a one-sided uncertain stratum, a singleton.
        widths = (0, 0, 1, 1, 1, 0)
        offsets = (0, 0, 0, 0, 0, -1)
        complete = (0, 0, *residuals, -1)
        unknown = (2, 3, 4)
        pool_size = len(complete)
        for n in range(len(unknown) + 1):
            estimates = []
            for sample in combinations(unknown, n):
                sample_sum = sum(complete[i] for i in sample)
                raw_identified = (Fraction(sample_sum - 1, pool_size),
                                  Fraction(sample_sum - 1 + len(unknown) - n, pool_size))
                residual_sum = sum(Fraction(complete[i] - offsets[i], widths[i]) for i in sample)
                mapped = (Fraction(sum(offsets) + residual_sum, pool_size),
                          Fraction(sum(offsets) + residual_sum + len(unknown) - n, pool_size))
                assert mapped == raw_identified
                assert mapped[0] <= Fraction(sum(complete), pool_size) <= mapped[1]
                if n:
                    direct = Fraction(-1, pool_size) + Fraction(len(unknown) * sample_sum, pool_size * n)
                    adapted = Fraction(sum(offsets), pool_size) + Fraction(len(unknown) * residual_sum, pool_size * n)
                    assert direct == adapted
                    estimates.append(adapted)
                    width = 0 if n == len(unknown) else len(unknown) / pool_size * sqrt(log(10) / (2 * n))
                    direct_upper = min(float(raw_identified[1]), float(direct) + width)
                    adapted_upper = min(float(mapped[1]), float(adapted) + width)
                    assert direct_upper == adapted_upper
                    assert (direct_upper <= .25) == (adapted_upper <= .25)
                verified_subsets += 1
            if n:
                assert sum(estimates) / len(estimates) == Fraction(sum(complete), pool_size)
    # With no labels the two possible truths straddle the same margin.
    assert Fraction(0, 2) <= Fraction(1, 4) < Fraction(1, 2)
    return verified_subsets


if __name__ == "__main__":
    check_examples()
    print(f"PASS: {check_logic()} synthetic truth worlds and {check_residual_reduction()} finite-pool subset cases")
