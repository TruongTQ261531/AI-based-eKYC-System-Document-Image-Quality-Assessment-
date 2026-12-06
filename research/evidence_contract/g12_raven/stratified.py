"""Exact denominator-stratified baseline using integer feasibility in Z3."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import z3

from .model import METRICS, POPULATIONS, counts, flags, validate
from .run import ROOT, generate


def solve(instance, metric, population, timeout_ms=3000):
    validate(instance, metric, population)
    rows = instance["rows"]
    choices = [z3.Int(f"index_{i}") for i in range(len(rows))]
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    for row, index in zip(rows, choices):
        solver.add(index >= 0, index < len(row["states"]))
    for factor in instance["constraints"]:
        solver.add(z3.Or(*[z3.And(*[choices[j] == k for j, k in zip(factor["scope"], allowed)])
                          for allowed in factor["allowed"]]))
    contributions = [
        [counts(row, j, metric, population) for j in range(len(row["states"]))]
        for row in rows
    ]
    na, da, nb, db = [
        z3.Sum([z3.If(index == state, vector[coordinate], 0)
                for index, table in zip(choices, contributions) for state, vector in enumerate(table)])
        for coordinate in range(4)
    ]

    def sat(*assumptions):
        verdict = solver.check(*assumptions)
        if verdict == z3.unknown:
            raise TimeoutError(solver.reason_unknown())
        return verdict == z3.sat

    undefined = sat(z3.Or(da == 0, db == 0))
    solver.push()
    solver.add(da > 0, db > 0)
    strata = []
    while sat():
        witness = solver.model()
        d1, d2 = (witness.eval(var).as_long() for var in (da, db))
        strata.append((d1, d2))
        solver.add(z3.Or(da != d1, db != d2))
    solver.pop()

    def maximum(objective, d1, d2):
        limit = d1 * d2
        lo, hi = -limit, limit
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if sat(da == d1, db == d2, objective >= mid):
                lo = mid
            else:
                hi = mid - 1
        return Fraction(lo, limit)

    lower = upper = None
    if strata:
        polarity = -1 if metric in ("far", "issued_error") else 1
        linear = [(d1, d2, polarity * (d2 * na - d1 * nb)) for d1, d2 in strata]
        lower = min(-maximum(-expr, d1, d2) for d1, d2, expr in linear)
        upper = max(maximum(expr, d1, d2) for d1, d2, expr in linear)
    return flags(bool(strata) or undefined, bool(strata), undefined), lower, upper, len(strata)


def main():
    from .model import convolve

    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new receipt name")
    start = perf_counter()
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    instances = list(fixtures.items()) + list(generate())
    total = strata = 0
    maximum_strata = 0
    timeouts = []
    for name, instance in instances:
        queries = (("sensitivity", "common"), ("coverage", "all")) if name.startswith("systematic") else (
            (metric, population) for metric in METRICS for population in POPULATIONS
        )
        for metric, population in queries:
            reference = convolve(instance, metric, population)
            lo, hi = (reference[side][0] if reference[side] is not None else None for side in ("lower", "upper"))
            try:
                status, lower, upper, count = solve(instance, metric, population)
            except TimeoutError as exc:
                timeouts.append([name, metric, population, str(exc)])
                continue
            if (status, lower, upper) != (reference["status"], lo, hi):
                raise AssertionError((name, metric, population, status, lower, upper, reference))
            total += 1
            strata += count
            maximum_strata = max(count, maximum_strata)
    receipt = {"scope": "SYNTHETIC_ONLY", "comparison": "integer stratification vs convolution",
               "z3": z3.get_version_string(), "instances": len(instances), "queries_equal": total,
               "total_nonempty_strata": strata, "maximum_strata_per_query": maximum_strata,
               "timeouts": timeouts, "wall_seconds": perf_counter() - start,
               "input_hashes": {f: sha256((ROOT / f).read_bytes()).hexdigest()
                                for f in ("stratified.py", "model.py", "run.py", "fixtures.json")}}
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(receipt, out, indent=2)
        out.write("\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
