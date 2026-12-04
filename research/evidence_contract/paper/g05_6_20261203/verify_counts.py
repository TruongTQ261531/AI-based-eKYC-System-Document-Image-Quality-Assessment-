"""Recount the frozen G05.6 grid with weighted metadata classes and integer sets."""
from collections import Counter
from itertools import product
import json
from pathlib import Path


def records():
    # The sixteen malformed descriptions give I for every method.
    yield ((), False, 16)
    for raw, scale, width in product(range(4), (1, 2), (1, 2)):
        start = raw * scale
        support = tuple(range(start, start + (1 if width == 1 else width * scale)))
        # One valid role/binding combination and three invalid combinations.
        for eligible, weight in ((True, 1), (False, 3)):
            yield support, eligible, weight


def verdict(values, endpoint, q):
    if endpoint == "eq":
        hits = sum(v == q for v in values)
    else:
        hits = sum(v >= q for v in values)
    return "F" if hits == 0 else "T" if hits == len(values) else "U"


def recount(domain, entries):
    cells = Counter()
    excluded = 0
    stress = domain == "correlated_counter"
    for rs in product(entries, repeat=1 if domain == "invoice" else 2):
        first, last = rs[0][0], rs[-1][0]
        typed = all(r[1] for r in rs)
        weight = rs[0][2] * (rs[1][2] if len(rs) == 2 else 1)
        if stress and (not typed or min(len(first), len(last)) < 2):
            continue
        values = set(first) if len(rs) == 1 else {b-a for a in first for b in last}
        if stress and 1 not in values:
            excluded += weight
            continue
        exact = all(len(r[0]) == 1 for r in rs)
        representative = [] if not values else [first[0] if len(rs) == 1 else last[0]-first[0]]
        for ep, q in product(("eq", "ge"), range(-8, 9)):
            ordinary = verdict(values, ep, q) if typed else "I"
            target = verdict({1}, ep, q) if stress else ordinary
            point = verdict(representative, ep, q) if values else "I"
            conservative = "I" if not typed else point if exact else "U"
            for method, prediction in zip(("B0", "B1", "B2", "C"),
                                          (point, conservative, ordinary, ordinary)):
                cells[ep, method, target, prediction] += weight
    return cells, excluded


def main():
    saved = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    entries = tuple(records())
    checked = 0
    for domain in ("invoice", "counter", "correlated_counter"):
        cells, excluded = recount(domain, entries)
        if domain == "correlated_counter" and excluded != saved["counts"]["stress_inconsistent_pairs"]:
            raise ValueError(f"Excluded pairs: {excluded}")
        for ep, method, gold, pred in product(("eq", "ge"), ("B0", "B1", "B2", "C"), "IUTF", "IUTF"):
            actual = cells[ep, method, gold, pred]
            expected = saved["result"][domain + "/" + ep]["methods"][method]["confusion"][gold][pred]
            if actual != expected:
                raise ValueError((domain, ep, method, gold, pred, actual, expected))
            checked += 1
    print(f"Matched {checked} confusion cells and the excluded-pair count.")


if __name__ == "__main__":
    main()
