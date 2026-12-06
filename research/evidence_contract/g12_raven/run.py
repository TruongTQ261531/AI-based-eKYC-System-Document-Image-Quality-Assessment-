"""Reproducible synthetic development checks. No reader, labels, or private data."""

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
from pathlib import Path
import platform
from random import Random
from time import perf_counter

from .model import METRICS, POPULATIONS, VERDICTS, common_margin, convolve, exhaustive
from .smt_check import verify

ROOT = Path(__file__).resolve().parent
BASELINE = "98ce57ee4c3eaa2dd3490eb470b79a37330df494"
SEEDS = (617, 8377, 9091, 52111)
SMT_TIMEOUT_MS = 3000


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()


def generate():
    states = ((True, False, False), (True, True, True))
    relations = (((0, 1), (1, 0)), ((0, 0), (1, 1)), tuple(product(range(2), repeat=2)))
    for i, pattern in enumerate(product(VERDICTS[:3], repeat=4)):
        rows = [{"id": str(j), "verdicts": pattern[2*j:2*j+2], "states": states} for j in range(2)]
        for j, relation in enumerate(relations):
            yield f"systematic-{i}-{j}", {"rows": rows, "constraints": [{"scope": (0, 1), "allowed": relation}]}
    for seed in SEEDS:
        rng = Random(seed)
        universe = list(product((False, True), repeat=3))
        for n in range(3, 7):
            for topology in ("free", "split", "path", "cycle"):
                rows = [{"id": str(i), "verdicts": rng.choices(VERDICTS, k=2),
                         "states": rng.sample(universe, 2 + (i % 2))} for i in range(n)]
                edges = {
                    "free": [],
                    "split": [(i, i+1) for i in range(0, n-1, 2)],
                    "path": [(i, i+1) for i in range(n-1)],
                    "cycle": [(i, (i+1) % n) for i in range(n)],
                }[topology]
                factors = []
                for a, b in edges:
                    choices = list(product(range(len(rows[a]["states"])), range(len(rows[b]["states"]))))
                    factors.append({"scope": (a, b), "allowed": [s for s in choices if rng.random() < .6]})
                yield f"{seed}-{n}-{topology}", {"rows": rows, "constraints": factors}


def semantic_key(answer):
    lo, hi = answer["lower"], answer["upper"]
    return (answer["status"], answer["rank"], None if lo is None else lo[0], None if hi is None else hi[0])


def check_corpus(fixtures):
    instances = list(fixtures.items()) + list(generate())
    counts = Counter()
    outcomes = Counter()
    timeouts = []
    for name, instance in instances:
        if name.startswith("systematic"):
            queries = (("sensitivity", "common"), ("coverage", "all"))
        else:
            queries = product(METRICS, POPULATIONS)
        for metric, population in queries:
            answer = convolve(instance, metric, population)
            reference = exhaustive(instance, metric, population)
            key = semantic_key(answer)
            if key != semantic_key(reference):
                raise AssertionError((name, metric, population, key, semantic_key(reference)))
            counts["enumeration_agreement"] += 1
            outcomes[key[0]] += 1
            if key[1]:
                outcomes[key[1]] += 1
            for payload in (answer, reference):
                try:
                    verify(instance, metric, population, payload, timeout_ms=SMT_TIMEOUT_MS)
                    counts["smt_verified_reports"] += 1
                except TimeoutError as exc:
                    timeouts.append([name, metric, population, str(exc)])
                except ValueError as exc:
                    raise AssertionError((name, metric, population, str(exc))) from exc

            if population != "arm" and metric != "issued_error":
                for margin in (Fraction(0), Fraction(1, 5), Fraction(1)):
                    expected = key[0] if key[0] == "INCONSISTENT" else "UNDEFINED_WORLD"
                    if key[0] == "DEFINED_ALL":
                        expected = "CERTIFIED" if key[2] > margin else "NOT_CERTIFIED"
                    actual = common_margin(instance, metric, population, margin)
                    if expected != actual:
                        raise AssertionError((name, metric, population, margin, actual, expected))
                    counts["margin_agreement"] += 1
    return {"instances": len(instances), "corpus_sha256": digest(instances), "checks": dict(counts),
            "outcomes": dict(outcomes), "smt_timeouts": timeouts}


def examples(fixtures):
    results = {}
    for name, instance in fixtures.items():
        metric = "far" if name == "unequal_arm_support" else "sensitivity"
        answers = {scope: convolve(instance, metric, scope) for scope in POPULATIONS}
        if instance["constraints"]:
            relaxed = deepcopy(instance)
            relaxed["constraints"] = []
            answers["independent_rows"] = convolve(relaxed, metric, "common")
        results[name] = {"metric": metric, "answers": answers}
    return results


def stress():
    """Shared input and fresh calls. Development timings include Python preprocessing."""
    result = []
    for seed in SEEDS:
        rng = Random(seed)
        for n in (8, 16, 32):
            rows = [{"id": str(i), "verdicts": rng.choices(VERDICTS[:3], k=2),
                     "states": ((True, False, False), (True, True, True))} for i in range(n)]
            rows[0]["states"] = ((True, True, True),)
            for block in (1, 2, 4):
                edges = [(i, i+1) for i in range(1, n-1) if (i-1)//block == i//block]
                instance = {"rows": rows, "constraints": [{"scope": edge, "allowed": ((0, 0), (1, 1))}
                                                            for edge in edges]}
                times = {}
                for method in ("hull", "threshold"):
                    measurements = []
                    for _ in range(3):
                        start = perf_counter()
                        if method == "hull":
                            hull = convolve(instance, "sensitivity", "common")
                        else:
                            value = common_margin(instance, "sensitivity", "common", Fraction(1, 5))
                        measurements.append(perf_counter() - start)
                    times[method] = measurements
                expected = "CERTIFIED" if hull["lower"][0] > Fraction(1, 5) else "NOT_CERTIFIED"
                if value != expected:
                    raise AssertionError((seed, n, block))
                result.append({"seed": seed, "n": n, "block": block, "certificate": value,
                               "lower": str(hull["lower"][0]), "upper": str(hull["upper"][0]), "wall_s": times})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, help="Path to a new JSON receipt")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new filename to preserve the previous receipt")
    start = perf_counter()
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    receipt = {
        "scope": "SYNTHETIC_ONLY", "baseline": BASELINE, "python": platform.python_version(),
        "system": platform.system(), "architecture": platform.machine(), "z3": version("z3-solver"),
        "seeds": SEEDS, "smt_timeout_ms_each_query": SMT_TIMEOUT_MS,
        "inputs_sha256": {name: sha256((ROOT / name).read_bytes()).hexdigest()
                          for name in ("model.py", "smt_check.py", "fixtures.json", "run.py")},
        "exactness": check_corpus(fixtures), "examples": examples(fixtures), "stress": stress(),
    }
    receipt["wall_seconds"] = perf_counter() - start
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(receipt, handle, indent=2, default=str)
        handle.write("\n")
    print(json.dumps({**receipt["exactness"], "wall_seconds": receipt["wall_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
