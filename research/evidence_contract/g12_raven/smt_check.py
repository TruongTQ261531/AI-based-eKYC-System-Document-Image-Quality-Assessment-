"""Independent constraints and metric encoding for verification of a claimed hull."""

from fractions import Fraction

import z3


def verify(instance, metric, population, result, timeout_ms=3000):
    rows = instance["rows"]
    selected = [z3.Int(f"s{i}") for i in range(len(rows))]
    solver = z3.Solver()
    solver.set(timeout=timeout_ms, random_seed=0)
    for symbol, row in zip(selected, rows):
        solver.add(symbol >= 0, symbol < len(row["states"]))
    for factor in instance["constraints"]:
        solver.add(z3.Or(*(
            z3.And(*(selected[i] == j for i, j in zip(factor["scope"], choices)))
            for choices in factor["allowed"]
        )))

    sums = []
    for arm in range(2):
        numerators, denominators = [], []
        for symbol, row in zip(selected, rows):
            verdict = row["verdicts"][arm]
            issued = verdict == "FAULT" or verdict == "NO_FAULT"
            included, successful = [], []
            for i, (fault, eligible_a, eligible_b) in enumerate(row["states"]):
                eligible = (
                    population == "all"
                    or (eligible_a and eligible_b if population == "common" else (eligible_a, eligible_b)[arm])
                )
                if metric == "coverage":
                    valid, positive = eligible, issued
                elif metric == "sensitivity":
                    valid, positive = eligible and fault, verdict == "FAULT"
                elif metric == "far":
                    valid, positive = eligible and not fault, verdict == "FAULT"
                elif metric == "issued_error":
                    valid = eligible and issued
                    positive = (verdict == "FAULT" and not fault) or (verdict == "NO_FAULT" and fault)
                else:
                    raise ValueError("Unknown metric")
                if valid:
                    included.append(symbol == i)
                    if positive:
                        successful.append(symbol == i)
            denominators.append(z3.If(z3.Or(*included), 1, 0))
            numerators.append(z3.If(z3.Or(*successful), 1, 0))
        sums.extend((z3.Sum(numerators), z3.Sum(denominators)))
    na, da, nb, db = sums
    defined = z3.And(da > 0, db > 0)
    undefined = z3.Or(da == 0, db == 0)
    signed = na * db - nb * da
    if metric in ("far", "issued_error"):
        signed = -signed

    def check(*conditions):
        status = solver.check(*conditions)
        if status == z3.unknown:
            raise TimeoutError(solver.reason_unknown())
        return status == z3.sat

    def witness(value):
        if len(value) != len(selected) or any(type(i) is not int for i in value):
            raise ValueError("Malformed witness")
        return tuple(symbol == state for symbol, state in zip(selected, value))

    has_defined = check(defined)
    has_undefined = check(undefined)
    if has_defined and has_undefined:
        expected = "UNDEFINED_SOME"
    elif has_defined:
        expected = "DEFINED_ALL"
    elif has_undefined:
        expected = "UNDEFINED_ALL"
    else:
        expected = "INCONSISTENT"
    if result["status"] != expected:
        raise ValueError("Definedness mismatch")
    if has_undefined and (result["undefined"] is None or not check(undefined, *witness(result["undefined"]))):
        raise ValueError("Undefined witness is invalid")
    if not has_undefined and result["undefined"] is not None:
        raise ValueError("Unexpected undefined witness")
    if not has_defined:
        if result["lower"] is not None or result["upper"] is not None:
            raise ValueError("Unexpected endpoints")
    else:
        for side in ("lower", "upper"):
            boundary, sample = result[side]
            if not isinstance(boundary, Fraction):
                raise ValueError("Endpoint is not a rational")
            comparison = boundary.denominator * signed - boundary.numerator * da * db
            if not check(defined, comparison == 0, *witness(sample)):
                raise ValueError("Endpoint witness is invalid")
            outside = comparison < 0 if side == "lower" else comparison > 0
            if check(defined, outside):
                raise ValueError("A feasible world lies outside the claimed endpoint")
    # Independently test the published qualitative relation, including boundary ties.
    if expected == "DEFINED_ALL":
        relation = {
            (True, False, False): "A_STRICT",
            (False, True, False): "TIE",
            (False, False, True): "B_STRICT",
            (True, True, False): "A_WEAK",
            (False, True, True): "B_WEAK",
        }.get((check(defined, signed > 0), check(defined, signed == 0), check(defined, signed < 0)),
              "STRICT_REVERSAL")
        if relation != result["rank"]:
            raise ValueError("Ranking mismatch")
    elif result["rank"] is not None:
        raise ValueError("Ranking issued despite undefined or inconsistent worlds")
