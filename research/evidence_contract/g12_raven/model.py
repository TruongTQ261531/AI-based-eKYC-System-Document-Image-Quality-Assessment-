"""Finite development model for fixed verdicts and uncertain evaluation support."""

from fractions import Fraction
from itertools import product

VERDICTS = ("FAULT", "NO_FAULT", "UNKNOWN", "INVALID_TEST", "MISSING_OUTPUT")
ISSUED = frozenset(VERDICTS[:2])
METRICS = ("sensitivity", "far", "coverage", "issued_error")
POPULATIONS = ("all", "common", "arm")
ZERO = (0, 0, 0, 0)


def validate(instance, metric, population):
    if metric not in METRICS or population not in POPULATIONS:
        raise ValueError("Unsupported metric or population")
    rows, constraints = instance["rows"], instance["constraints"]
    ids = [row["id"] for row in rows]
    if not rows or any(not isinstance(key, str) or not key for key in ids) or len(set(ids)) != len(ids):
        raise ValueError("Expected nonempty frame with unique row IDs")
    for row in rows:
        if len(row["verdicts"]) != 2 or any(v not in VERDICTS for v in row["verdicts"]):
            raise ValueError("Expected two frozen verdicts")
        states = row["states"]
        if not states or any(len(s) != 3 or any(type(x) is not bool for x in s) for s in states):
            raise ValueError("Expected Boolean triples for fault and eligibility")
        if len({tuple(state) for state in states}) != len(states):
            raise ValueError("Duplicate row state")
    for factor in constraints:
        scope = factor["scope"]
        if not scope or any(type(i) is not int or not 0 <= i < len(rows) for i in scope):
            raise ValueError("Invalid constraint scope")
        if len(set(scope)) != len(scope):
            raise ValueError("Constraint scope repeats a row")
        for allowed in factor["allowed"]:
            if len(allowed) != len(scope) or any(
                type(j) is not int or not 0 <= j < len(rows[i]["states"]) for i, j in zip(scope, allowed)
            ):
                raise ValueError("Invalid allowed assignment")


def worlds(rows, factors, indices):
    """Enumerate a subproblem; every passed factor must lie inside indices."""
    allowed = [(factor["scope"], {tuple(x) for x in factor["allowed"]}) for factor in factors]
    for choices in product(*(range(len(rows[i]["states"])) for i in indices)):
        world = dict(zip(indices, choices))
        if all(tuple(world[i] for i in scope) in table for scope, table in allowed):
            yield world


def counts(row, index, metric, population):
    fault, eligible_a, eligible_b = row["states"][index]
    support = {"all": (True, True), "common": (eligible_a and eligible_b,) * 2,
               "arm": (eligible_a, eligible_b)}[population]
    vector = []
    for eligible, verdict in zip(support, row["verdicts"]):
        issued = verdict in ISSUED
        alarm = verdict == "FAULT"
        if metric == "sensitivity":
            include, event = fault, alarm
        elif metric == "far":
            include, event = not fault, alarm
        elif metric == "coverage":
            include, event = True, issued
        else:
            include, event = issued, alarm != fault
        denominator = eligible and include
        vector.extend((int(denominator and event), int(denominator)))
    return tuple(vector)


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def contrast(vector, metric):
    na, da, nb, db = vector
    polarity = -1 if metric in ("far", "issued_error") else 1
    return polarity * (Fraction(na, da) - Fraction(nb, db))


def flags(any_world, has_defined, has_undefined):
    if not any_world:
        return "INCONSISTENT"
    if not has_defined:
        return "UNDEFINED_ALL"
    return "UNDEFINED_SOME" if has_undefined else "DEFINED_ALL"


def rank(lower, upper):
    if lower > 0:
        return "A_STRICT"
    if upper < 0:
        return "B_STRICT"
    if lower == upper == 0:
        return "TIE"
    if lower == 0:
        return "A_WEAK"
    if upper == 0:
        return "B_WEAK"
    return "STRICT_REVERSAL"


def summarize(vectors, metric):
    lower = upper = None
    undefined = None
    for vector, world in vectors.items():
        if vector[1] == 0 or vector[3] == 0:
            undefined = world
            continue
        value = contrast(vector, metric)
        if lower is None or value < lower[0]:
            lower = (value, world)
        if upper is None or value > upper[0]:
            upper = (value, world)
    status = flags(bool(vectors), lower is not None, undefined is not None)
    relation = rank(lower[0], upper[0]) if status == "DEFINED_ALL" else None
    return {"status": status, "rank": relation, "lower": lower, "upper": upper, "undefined": undefined}


def exhaustive(instance, metric, population):
    """Reference enumeration without component decomposition or optimization."""
    validate(instance, metric, population)
    rows = instance["rows"]
    vectors = {}
    for world in worlds(rows, instance["constraints"], range(len(rows))):
        vector = ZERO
        for i, row in enumerate(rows):
            vector = add(vector, counts(row, world[i], metric, population))
        vectors.setdefault(vector, tuple(world.values()))
    return summarize(vectors, metric)


def component_vectors(instance, metric, population):
    rows, constraints = instance["rows"], instance["constraints"]
    links = [set() for _ in rows]
    for factor in constraints:
        for i in factor["scope"]:
            links[i].update(factor["scope"])
    unused = set(range(len(rows)))
    while unused:
        stack = [min(unused)]
        members = set()
        while stack:
            i = stack.pop()
            if i in unused:
                unused.remove(i)
                members.add(i)
                stack.extend(sorted(links[i] & unused))
        indices = sorted(members)
        factors = [factor for factor in constraints if factor["scope"][0] in members]
        vectors = {}
        for assignment in worlds(rows, factors, indices):
            vector = ZERO
            for i, state in assignment.items():
                vector = add(vector, counts(rows[i], state, metric, population))
            vectors.setdefault(vector, assignment)
        yield vectors


def convolve(instance, metric, population):
    """Compose exact count supports, retaining one witness for each vector."""
    validate(instance, metric, population)
    totals = {ZERO: {}}
    for component in component_vectors(instance, metric, population):
        merged = {}
        for left, left_world in totals.items():
            for right, right_world in component.items():
                total = add(left, right)
                if total not in merged:
                    merged[total] = left_world | right_world
        totals = merged
        if not totals:
            break
    return summarize({v: tuple(w[i] for i in range(len(w))) for v, w in totals.items()}, metric)


def common_margin(instance, metric, population, margin):
    """Exact A > margin using a common denominator and disjoint constraints."""
    validate(instance, metric, population)
    if population == "arm" or metric == "issued_error":
        raise ValueError("This certificate requires a common denominator by construction")
    if not isinstance(margin, Fraction) or not 0 <= margin <= 1:
        raise ValueError("Expected a rational margin between zero and one")
    polarity = -1 if metric == "far" else 1
    weakest_denominator = 0
    weakest_score = 0
    for component in component_vectors(instance, metric, population):
        if not component:
            return "INCONSISTENT"
        weakest_denominator += min(v[1] for v in component)
        weakest_score += min(
            margin.denominator * polarity * (na - nb) - margin.numerator * d
            for na, d, nb, _ in component
        )
    if weakest_denominator == 0:
        return "UNDEFINED_WORLD"
    return "CERTIFIED" if weakest_score > 0 else "NOT_CERTIFIED"
