"""Focused synthetic unit tests for G13.11-B statistical corrections."""
import unittest

from research.evidence_contract.g13.stats_correction import (
    cluster_deff_and_ci,
    compute_aurc_from_pairs,
    mcnemar_power_clamped,
    newcombe_paired_ci,
    stratified_cluster_ratio_ci,
    wilson_ci,
)


def make_row(pid, doc_type, scan_ok, photo_ok, conf=(0.9, 0.8)):
    spec = {"kind": "identifier", "truth": "001"}
    ok = {"status": "value", "value": "001"}
    bad = {"status": "missing"}
    return {
        "physical_document_id": pid,
        "document_type": doc_type,
        "split": "development",
        "fields": {"a": spec, "b": spec},
        "scan": {
            "predictions": {"a": ok if scan_ok[0] else bad, "b": ok if scan_ok[1] else bad},
            "gates": {"combined": all(scan_ok), "schema": all(scan_ok), "quality": True, "confidence": True, "mrz": None},
            "confidence": conf[0],
        },
        "photo": {
            "predictions": {"a": ok if photo_ok[0] else bad, "b": ok if photo_ok[1] else bad},
            "gates": {"combined": all(photo_ok), "schema": all(photo_ok), "quality": True, "confidence": True, "mrz": None},
            "confidence": conf[1],
        },
    }


class TestStatsCorrection(unittest.TestCase):
    def test_mcnemar_power_clamped_bounds(self):
        p = mcnemar_power_clamped(384, 5 / 30, 0.0)
        self.assertGreaterEqual(p, 0.0)
        self.assertLessEqual(p, 1.0)
        self.assertEqual(mcnemar_power_clamped(200, 0.0, 0.0), 0.0)

    def test_wilson_and_newcombe_bounds(self):
        lo, hi = wilson_ci(0, 30)
        self.assertEqual(lo, 0.0)
        self.assertGreater(hi, 0.05)
        n_lo, n_hi = newcombe_paired_ci(17, 5, 0, 8)
        self.assertLess(n_lo, 5 / 30)
        self.assertGreater(n_hi, 5 / 30)
        self.assertGreaterEqual(n_lo, -1.0)
        self.assertLessEqual(n_hi, 1.0)

    def test_cluster_deff_positive_icc(self):
        # Perfectly correlated scan/photo within ID -> DEFF == 2.0 (rho = 1.0)
        rows = [
            make_row(f"id{i}", "t1", (True, True), (True, True)) if i < 5
            else make_row(f"id{i}", "t1", (False, False), (False, False))
            for i in range(10)
        ]
        res = cluster_deff_and_ci(rows, lambda r, m: r[m]["gates"]["schema"])
        self.assertAlmostEqual(res["cluster_deff"], 2.0 * 10 / 9, places=3)  # N/(N-1) finite sample
        self.assertGreater(res["cluster_t_95"][1] - res["cluster_t_95"][0], res["naive_wilson_95"][1] - res["naive_wilson_95"][0])

    def test_stratified_cluster_ratio_and_aurc(self):
        rows = [
            make_row("a1", "t1", (True, True), (True, False)),
            make_row("a2", "t1", (True, True), (True, True)),
            make_row("b1", "t2", (True, True), (False, False)),
            make_row("b2", "t2", (True, True), (True, True)),
        ]
        res = stratified_cluster_ratio_ci(rows)
        self.assertAlmostEqual(res["estimate_pp"], -37.5)
        self.assertEqual(res["stratified_df"], 2)
        self.assertLess(res["stratified_t_95_pp"][0], res["estimate_pp"])
        self.assertGreater(res["stratified_t_95_pp"][1], res["estimate_pp"])

        aurc, opt, eaurc, rand = compute_aurc_from_pairs([(0.9, False), (0.8, False), (0.5, True), (0.3, True)])
        self.assertAlmostEqual(aurc, opt)
        self.assertAlmostEqual(eaurc, 0.0)
        self.assertAlmostEqual(rand, 0.5)


if __name__ == "__main__":
    unittest.main()
