"""Targeted regression checks for estimands, monotonicity and certificate rejection."""

from copy import deepcopy
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from unittest import TestCase

from .historical import ratio_hull
from .model import common_margin, convolve
from .smt_check import verify

FIXTURES = json.loads((Path(__file__).parent / "fixtures.json").read_text(encoding="utf-8"))


class BoundsTest(TestCase):
    def test_rank_reverses_on_common_eligibility(self):
        x = FIXTURES["common_eligibility_reversal"]
        answer = convolve(x, "sensitivity", "common")
        self.assertEqual((answer["rank"], answer["lower"][0], answer["upper"][0]), ("STRICT_REVERSAL", -1, 1))
        self.assertEqual(convolve(x, "sensitivity", "all")["rank"], "TIE")

    def test_shared_factor_can_remove_rank_ambiguity(self):
        x = FIXTURES["coupling_removes_reversal"]
        self.assertEqual(convolve(x, "sensitivity", "common")["rank"], "TIE")
        relaxed = {**x, "constraints": []}
        result = convolve(relaxed, "sensitivity", "common")
        self.assertEqual((result["lower"][0], result["upper"][0]), (Fraction(-1, 2), Fraction(1, 2)))

    def test_arm_populations_can_reverse_a_common_population_result(self):
        x = FIXTURES["unequal_arm_support"]
        self.assertEqual(convolve(x, "far", "common")["rank"], "A_STRICT")
        answer = convolve(x, "far", "arm")
        self.assertEqual(answer["rank"], "B_STRICT")
        self.assertEqual(answer["lower"][0], Fraction(-1, 6))

    def test_swapping_arms_and_reordering_rows(self):
        x = deepcopy(FIXTURES["unequal_arm_support"])
        first = convolve(x, "far", "arm")
        x["rows"].reverse()
        for case in x["rows"]:
            case["verdicts"].reverse()
            for state in case["states"]:
                state[1], state[2] = state[2], state[1]
        second = convolve(x, "far", "arm")
        self.assertEqual(first["lower"][0], -second["upper"][0])
        self.assertEqual(first["upper"][0], -second["lower"][0])

    def test_exact_margin_is_strict_and_empty_world_is_not_certified(self):
        x = FIXTURES["unequal_arm_support"]
        self.assertEqual(common_margin(x, "far", "common", Fraction(1)), "NOT_CERTIFIED")
        self.assertEqual(common_margin(x, "far", "common", Fraction(99, 100)), "CERTIFIED")
        empty = {**x, "constraints": [{"scope": [0], "allowed": []}]}
        self.assertEqual(common_margin(empty, "far", "common", Fraction(0)), "INCONSISTENT")

    def test_undefined_must_block_universal_certification(self):
        x = FIXTURES["common_eligibility_reversal"]
        relaxed = {**x, "constraints": []}
        answer = convolve(relaxed, "sensitivity", "common")
        self.assertEqual(answer["status"], "UNDEFINED_SOME")
        self.assertIsNone(answer["rank"])
        self.assertEqual(common_margin(relaxed, "sensitivity", "common", Fraction(0)), "UNDEFINED_WORLD")

    def test_smt_rejects_tampered_hull_and_malformed_witness(self):
        instance = FIXTURES["common_eligibility_reversal"]
        result = convolve(instance, "sensitivity", "common")
        for corrupted in (
            {**result, "lower": (Fraction(0), result["lower"][1])},
            {**result, "upper": (result["upper"][0], (1, 1))},
            {**result, "upper": result["lower"]},
            {**result, "status": "UNDEFINED_ALL"},
            {**result, "rank": "A_STRICT"},
        ):
            with self.assertRaises(ValueError):
                verify(instance, "sensitivity", "common", corrupted)

    def test_fail_closed_unknown_input(self):
        x = deepcopy(FIXTURES["unequal_arm_support"])
        x["rows"][0]["verdicts"][1] = "VERDICT_UNSUPPORTED"
        with self.assertRaises(ValueError):
            convolve(x, "far", "common")

    def test_sorted_ratio_hull_matches_every_subset(self):
        for scores in ([], [-1], [-1, 0, 1], [1, 1, -1, 0, -1]):
            for signed_count in range(-2, 3):
                values = [Fraction(signed_count + sum(selected), 3 + n)
                          for n in range(len(scores) + 1) for selected in combinations(scores, n)]
                self.assertEqual(ratio_hull(signed_count, 3, scores), (min(values), max(values)))
