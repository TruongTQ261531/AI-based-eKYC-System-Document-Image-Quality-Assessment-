import unittest

from audit import compute, np, queues, take
from ledger import table
from scipy.stats import binom, binomtest
from sensitivity import power


class TestReview(unittest.TestCase):
    def test_ties(self):
        w = np.array([[2, 1, 3, 1]])
        s = np.array([1, 1, 0.8, 0.2])
        for method, expect in [
            ({}, [4 / 3, 2 / 3, 0, 0]),
            ({"strict": True}, [2, 0, 0, 0]),
            ({"inclusive": True}, [2, 1, 0, 0]),
        ]:
            np.testing.assert_allclose(take(w, s, [2], **method)[0], expect)

    def test_cluster_copies(self):
        for name, ng, rows in queues():
            if not ng:
                continue
            a = np.array(rows)
            copies = np.random.default_rng(73).multinomial(ng, np.ones(ng) / ng)
            w = copies[a[:, 0].astype(int)]
            k = round(len(a) / 5)
            r, _, sel, *_ = compute(a, w[None, :], np.array([k]))
            ids = np.repeat(np.arange(len(a)), w)
            rank = sorted(ids, key=lambda i: -a[i, 3])
            for method, eligible in [
                ("Gate50", rank[: (len(ids) + 1) // 2]),
                ("JointT4", ids),
                ("S19c", [i for i in ids if a[i, 3] >= a[rank[2 * k - 1], 3]]),
            ]:
                score = lambda i, a=a: a[i, 5] * (1 - a[i, 6])
                cut = sorted(map(score, eligible), reverse=True)[k - 1]
                above = [i for i in eligible if score(i) > cut]
                tied = [i for i in eligible if score(i) == cut]
                expected = r[above].sum() + (k - len(above)) * r[tied].mean()
                self.assertAlmostEqual(sel[method][0] @ r, expected)

    def test_ledger(self):
        r = table("paid")
        self.assertEqual(
            [
                sum(x["comparison"] == k for x in r)
                for k in ["higher", "equal", "lower"]
            ],
            [17, 4, 13],
        )
        self.assertEqual(len({(x["queue"], x["method"]) for x in r}), 34)
        self.assertTrue(all(x["screen_split"] == "0" for x in table("queues")))
        self.assertEqual(
            [float(x["hits"]) for x in r[:6]], [23.5, 24.333333333, 28, 28, 8, 9]
        )

    def test_partition(self):
        for x in table("overlap"):
            a, b, c, d = [float(x[k]) for k in ["both", "A_only", "B_only", "neither"]]
            self.assertAlmostEqual(a + b + c + d, int(x["R"]))
            self.assertAlmostEqual(
                b - c, float(x["F_B_minus_A"]) + float(x["D_B_minus_A"])
            )
        for x in table("methods"):
            self.assertAlmostEqual(
                sum(float(x[k]) for k in ["hits", "F_slots", "D_slots"]), int(x["k"])
            )

    def test_bootstrap(self):
        rows = table("bootstrap")
        self.assertEqual(len(rows), 110)
        for x in rows:
            self.assertEqual(int(x["valid"]) + int(x["invalid"]), 10000)
            self.assertEqual(
                int(x["clusters"]), 33 if x["queue"].startswith("fact") else 1568
            )
            self.assertLessEqual(float(x["lo_pp"]), float(x["hi_pp"]))

    def test_mcnemar(self):
        exact = sum(
            binom.pmf(i, 24, 0.44) * binom.pmf(j, i, 0.12 / 0.44)
            for i in range(1, 25)
            for j in range(i + 1)
            if binomtest(j, i).pvalue < 0.05
        )
        self.assertAlmostEqual(exact, power(24, 0.12, 0.2))

    def test_directions(self):
        for q, r, loss, hits in [
            ("doc_SM", 83, 6, [48, 32, 39, 38]),
            ("doc_MS", 77, 20, [27, 17, 25, 27]),
            ("doc_5M", 49, 3, [26, 25, 25, 25]),
        ]:
            row = next(z for z in table("queues") if z["queue"] == q)
            self.assertEqual([int(row["R"]), int(row["dropped"])], [r, loss])
            found = {
                z["method"]: float(z["hits"])
                for z in table("methods")
                if z["queue"] == q
            }
            self.assertEqual(
                [found[k] for k in ("OldConf", "JointT4", "Gate50", "S19c")], hits
            )


if __name__ == "__main__":
    unittest.main()
