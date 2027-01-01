import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from project import project
from validate import (
    HERE,
    compare,
    cycle,
    errors,
    hits,
    lolo,
    manifest,
    np,
    ref,
    source,
)


class Round3(unittest.TestCase):
    def test_five_original_digests(self):
        with TemporaryDirectory() as temp:
            project(Path(temp))
            self.assertEqual(manifest(Path(temp), HERE / "INPUTS.sha256"), 5)

    def test_ties(self):
        self.assertEqual(
            hits(np.array([1, 0, 1, 1]), np.array([4.0, 2.0, 2.0, 1.0]), 2), 1.5
        )

    def test_scene_split(self):
        df = source()
        self.assertEqual(
            (df.seen.sum(), len(df[~df.seen]), df[~df.seen].scene_group.nunique()),
            (481, 1319, 1135),
        )
        self.assertTrue(
            set(df[~df.seen].scene_group).isdisjoint(df[df.seen].scene_group)
        )

    def test_layout_reversal(self):
        df = source()
        for i, k, a, b in [
            (4, 68, -1.7857142857, 3.5714285714),
            (2, 101, -16.6666666667, 2.0833333333),
        ]:
            l = lolo(df, i, k)[3]
            self.assertAlmostEqual(l["k20_C_minus_JT4_pp"], a)
            self.assertAlmostEqual(l["fk_C_minus_JT4_pp"], b)

    def test_cycle(self):
        rows = cycle(source())
        self.assertEqual(
            [
                sum(r[k] for r in rows)
                for k in [
                    "R",
                    "LowEnt",
                    "OldConf",
                    "RankConfJT4",
                    "RankEntJT4",
                    "EntG50",
                    "S19c",
                    "ConfG50",
                    "JT4",
                ]
            ],
            [314, 156, 152, 141, 139.5, 133, 132, 130, 105],
        )

    def test_taxonomy(self):
        self.assertEqual(
            errors(),
            {"case_only": 1, "different_length": 14, "substitution_same_length": 25},
        )

    def test_control(self):
        self.assertEqual(compare(ref, ref), 2899)
        for x, y in [(True, 1), (float("nan"), 0.0), (1e-6, 0.0), ([True], [False])]:
            with self.assertRaises(AssertionError):
                compare(x, y)

    def test_simulation(self):
        sim = ref["phase2_simulation_power"]
        self.assertEqual(
            (sim["provenance"], sim["seed"], sim["B_per_cell"]),
            ("SIMULATION", 20270303, 2000),
        )
        self.assertLess(
            sim["regimes"]["Adverse_Sparse_HighICC"]["results_by_G"]["450"][
                "power_pct"
            ],
            80,
        )

    def test_digest_failure(self):
        with TemporaryDirectory() as temp:
            pins = HERE / "INPUTS.sha256"
            self.assertEqual(len(pins.read_text().splitlines()), 5)
            (Path(temp) / pins.read_text().splitlines()[0].split("  ")[1]).write_text(
                "invalid"
            )
            with self.assertRaises(AssertionError):
                manifest(Path(temp), pins)


if __name__ == "__main__":
    unittest.main()
