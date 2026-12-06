"""Exact rounding sensitivity for the two published scoring regimes in Chen Table 4."""

import argparse
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

DOI_URL = "https://arxiv.org/html/2610.16067v3"
N = 1080
ROWS = (
    ("DeepSeek-V4.1-Flash", "98.0", "64.4"),
    ("Qwen3.7-Plus", "97.7", "73.1"),
    ("Qwen3.8-Max", "95.9", "71.9"),
    ("Qwen3.8-Flash", "85.6", "52.5"),
)
POOLED_PASSES = (2829 + 1244, 2829)


def consistent_counts(pct):
    target = Fraction(pct)
    half_decimal = Fraction(1, 20)
    return tuple(x for x in range(N + 1) if abs(Fraction(100*x, N) - target) <= half_decimal)


def evaluate():
    worlds = []
    for index, total in enumerate(POOLED_PASSES, 1):
        candidates = [consistent_counts(row[index]) for row in ROWS]
        worlds.append([counts for counts in product(*candidates) if sum(counts) == total])
    if not all(worlds):
        raise ValueError("Table rounding and reported transition totals disagree")
    pairs = []
    for a, b in combinations(range(len(ROWS)), 2):
        by_policy = [[Fraction(world[a] - world[b], N) * 100 for world in group] for group in worlds]
        values = [value for group in by_policy for value in group]
        pairs.append({"a": ROWS[a][0], "b": ROWS[b][0],
                      "archived_pp": [min(by_policy[0]), max(by_policy[0])],
                      "state_corrected_pp": [min(by_policy[1]), max(by_policy[1])],
                      "joint_policy_hull_pp": [min(values), max(values)],
                      "strict_reversal": min(values) < 0 < max(values)})
    return {"scope": "REUSED_PUBLISHED_AGGREGATES", "source": DOI_URL, "source_location": "Section 4.1; Table 4",
            "episodes_per_agent": N, "pooled_passes": POOLED_PASSES,
            "archived_count_vectors": worlds[0], "state_corrected_count_vectors": worlds[1], "pairs": pairs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    result = evaluate()
    with options.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2, default=str)
        out.write("\n")
    for pair in result["pairs"]:
        if pair["strict_reversal"]:
            print(pair["a"], pair["b"], [str(value) for value in pair["joint_policy_hull_pp"]])


if __name__ == "__main__":
    main()
