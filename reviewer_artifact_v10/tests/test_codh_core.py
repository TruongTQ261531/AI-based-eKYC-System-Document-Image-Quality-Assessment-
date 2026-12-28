"""Unit tests for codh_core.py verifying determinism, physics monotonicity,
UAHA scale invariance, Delta-CODH antisymmetry, zero-GT isolation, and stats.
"""
import unittest
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from codh_core import (
    GradientBoostedStumps,
    L2LogisticCalibrator,
    ab_codh_batch,
    auroc,
    aurc,
    bh_fdr,
    capability_drop_circuit_breaker,
    classify_error_mechanism,
    codh_plus,
    delta_codh_scores,
    fit_risk_threshold,
    holm_bonferroni,
    j_codh_triage_score,
    local_visual_features,
    locate_emitted_field_boxes,
    make_boundary_probes,
    make_fixed_tta_views,
    make_null_canvas,
    max_tie_mass,
    ned,
    null_anchor_scores,
    op_blur,
    op_contrast,
    op_scale,
    paired_cluster_bootstrap,
    pr_auc,
    risk_at_cov,
    score_probe_group,
    streaming_ecdf_hybrid,
    uaha_transfer_threshold,
    unlabeled_ecdf_hybrid,
)


class TestCODHCore(unittest.TestCase):
    def _synthetic_crop(self, contrast=200):
        img = np.full((32, 128, 3), 240, dtype=np.uint8)
        img[8:24, 15:25] = 240 - contrast
        img[8:24, 40:50] = 240 - contrast
        img[8:24, 70:85] = 240 - contrast
        return img

    def test_operators_identity_and_degradation(self):
        crop = self._synthetic_crop()
        for fn in (op_blur, op_scale, op_contrast):
            self.assertTrue(np.array_equal(fn(crop, 0.0), crop))
            deg_lo = fn(crop, 0.2)
            deg_hi = fn(crop, 0.9)
            self.assertEqual(deg_lo.shape, crop.shape)
            self.assertEqual(deg_hi.shape, crop.shape)
            # Higher degradation should reduce local gradient energy / contrast
            f0 = local_visual_features(crop)
            f_hi = local_visual_features(deg_hi)
            self.assertLess(f_hi["tenengrad"], f0["tenengrad"])

    def test_ab_codh_monotonicity_and_determinism(self):
        clean = self._synthetic_crop(contrast=220)
        weak = self._synthetic_crop(contrast=40)

        # Synthetic black-box recognizer: returns "ABC123" iff RMS contrast > 20, else garbled
        def mock_batch(crops):
            out = []
            for c in crops:
                std = float(c.std())
                if std > 18.0:
                    out.append(("ABC123", 0.95))
                elif std > 10.0:
                    out.append(("ABC128", 0.85))
                else:
                    out.append(("XXX", 0.40))
            return out

        r1 = ab_codh_batch([clean, weak], mock_batch, n_steps=4)
        r2 = ab_codh_batch([clean, weak], mock_batch, n_steps=4)
        self.assertTrue(np.allclose(r1["h_opt"], r2["h_opt"]))
        # Clean high-contrast crop must have strictly greater headroom than weak crop
        self.assertGreater(r1["h_opt"][0], r1["h_opt"][1])
        self.assertAlmostEqual(r1["probes_per_field"], 12.0)
        self.assertEqual(set(r1["step_means"].keys()), {1, 2, 3, 4})

    def test_boundary_and_tta_shapes(self):
        doc = np.full((200, 400, 3), 230, dtype=np.uint8)
        doc[50:80, 100:220] = 30
        bprobes = make_boundary_probes(doc, (100, 50, 220, 80))
        self.assertEqual(len(bprobes), 4)
        ttas = make_fixed_tta_views(doc[50:80, 100:220])
        self.assertEqual(len(ttas), 5)
        ex, sm = score_probe_group(["1234"], [[("1234", 0.9), ("1235", 0.8)]])
        self.assertAlmostEqual(ex[0], 0.5)
        self.assertAlmostEqual(sm[0], 0.875)

    def test_uaha_monotone_scale_invariance(self):
        # If target score is any strictly increasing transform of source score on agreed anchors,
        # UAHA must recover the exact mapped threshold on the target scale!
        rng = np.random.default_rng(7)
        s = rng.uniform(0.2, 0.9, size=200)
        t = 0.5 + 0.5 * (s ** 2)  # nonlinear shift like v5 -> v6
        ag = np.ones(200, dtype=bool)
        src_tau = 0.65
        expected_tau = 0.5 + 0.5 * (src_tau ** 2)
        uaha_tau = uaha_transfer_threshold(src_tau, s, t, ag)
        self.assertAlmostEqual(uaha_tau, expected_tau, delta=0.02)

    def test_delta_codh_antisymmetry_and_centering(self):
        s = np.array([0.8, 0.7, 0.6, 0.2, 0.9, 0.85, 0.75, 0.65])
        t = s + 0.10  # global +0.10 capacity boost on target
        t[0] = 0.25   # regression on index 0!
        ag = np.array([False, True, True, True, True, True, True, True])
        raw, cen, shift = delta_codh_scores(s, t, ag)
        self.assertAlmostEqual(shift, 0.10, places=6)
        self.assertGreater(cen[0], 0.5)   # strongly flags regression
        self.assertAlmostEqual(cen[1], 0.0, places=6)  # unbiased zero on agreed anchors

    def test_unlabeled_ecdf_hybrid_and_calibrators(self):
        a = np.array([0.1, 0.5, 0.9, 0.9])
        b = np.array([0.2, 0.4, 0.8, 1.0])
        h = unlabeled_ecdf_hybrid(a, b)
        self.assertEqual(len(h), 4)
        self.assertLess(h[0], h[-1])

        rng = np.random.default_rng(42)
        X = rng.normal(size=(120, 4))
        y = (X[:, 0] + 0.5 * X[:, 1] > 0).astype(int)
        lr = L2LogisticCalibrator().fit(X, y)
        gb = GradientBoostedStumps(n_estimators=20).fit(X, y)
        self.assertGreater(auroc(y, lr.predict_proba(X)), 0.85)
        self.assertGreater(auroc(y, gb.predict_proba(X)), 0.85)

    def test_cluster_bootstrap_and_error_classifier(self):
        y = [1, 1, 1, 1, 0, 0, 0, 0] * 5
        sa = [0.9, 0.85, 0.8, 0.75, 0.2, 0.15, 0.1, 0.05] * 5
        sb = [0.5] * len(y)
        cl = [i // 4 for i in range(len(y))]
        res = paired_cluster_bootstrap(y, sa, sb, cl, auroc, draws=500, seed=1, min_minority_clusters=4)
        self.assertAlmostEqual(res["a"], 1.0)
        self.assertAlmostEqual(res["b"], 0.5)
        self.assertGreater(res["ci_lo"], 0.3)
        self.assertGreaterEqual(res["p_two_sided"], 2.0 / 501.0)

        # Underpowered k < 10 clusters must suppress p-values cleanly!
        res_supp = paired_cluster_bootstrap(y, sa, sb, cl, auroc, draws=500, seed=1, min_minority_clusters=10)
        self.assertTrue(res_supp["underpowered_suppressed"])
        self.assertTrue(np.isnan(res_supp["p_two_sided"]))

        self.assertEqual(classify_error_mechanism("24 СЕР/AUG 91", "24 CEP/AUG 91"), "cross_script_homoglyph")
        self.assertEqual(classify_error_mechanism("10 08 1981", "10081981"), "whitespace_only")
        self.assertEqual(classify_error_mechanism("ABC123", "abc123"), "case_only")
        self.assertEqual(classify_error_mechanism("I05101999Q", "105101999Q"), "homoglyph_confusion")
        self.assertEqual(classify_error_mechanism("626977734", "6269777"), "truncation_or_extra_token")
        self.assertEqual(classify_error_mechanism("1985-07-15", "15071985"), "date_format_parser_mismatch")

    def test_locate_emitted_field_boxes(self):
        tokens = [
            {"text": "626977734", "confidence": 0.99, "box": [[10, 20], [90, 20], [90, 45], [10, 45]]},
            {"text": "19.05.1999", "confidence": 0.95, "box": [[10, 60], [110, 60], [110, 85], [10, 85]]},
        ]
        preds = {
            "id_number": {"status": "value", "value": "626977734"},
            "dob": {"status": "value", "value": "1999-05-19"},
            "expiry_date": {"status": "missing"},
        }
        boxes = locate_emitted_field_boxes(tokens, preds)
        self.assertEqual(boxes["id_number"][:4], (10, 20, 90, 45))
        self.assertEqual(boxes["dob"][:4], (10, 60, 110, 85))
        self.assertIsNone(boxes["expiry_date"])

    def test_degenerate_fixed_point_null_falsification(self):
        # Reproduce Degenerate Fixed-Point Pathology: blank crop elicits constant stub "3"
        blank = np.zeros((32, 128, 3), dtype=np.uint8)
        clean = self._synthetic_crop(contrast=220)

        def biased_ocr(crops):
            out = []
            for c in crops:
                if float(c.std()) > 15.0:
                    out.append(("987654321", 0.96))
                else:
                    out.append(("3", 0.02))  # degenerate constant hallucination on blank/flat canvas!
            return out

        res = ab_codh_batch([clean, blank], biased_ocr, n_steps=4)
        # Without null-anchoring, blank crop is a degenerate fixed point of blur & downscale -> huge spurious headroom!
        self.assertGreater(res["axes"]["blur"][1], 0.9)
        self.assertGreater(res["axes"]["scale"][1], 0.9)

        null_canvases = [make_null_canvas(c) for c in (clean, blank)]
        null_outs = biased_ocr(null_canvases)
        na_bin, neds, fps = null_anchor_scores(res["base_txts"], null_outs, res["h_opt"], mode="binary")
        na_soft, _, _ = null_anchor_scores(res["base_txts"], null_outs, res["h_opt"], mode="soft_ned")
        self.assertEqual(int(fps[0]), 0)
        self.assertEqual(int(fps[1]), 1)
        self.assertAlmostEqual(float(na_bin[1]), 0.0, places=6)
        self.assertAlmostEqual(float(na_bin[0]), float(res["h_opt"][0]), places=6)
        # ned("987654321", "3") == 8/9 (soft overlap scaling ablation)
        self.assertAlmostEqual(float(neds[0]), 8.0 / 9.0, places=6)
        self.assertAlmostEqual(float(na_soft[0]), (8.0 / 9.0) * float(res["h_opt"][0]), places=6)

    def test_stage_g_tie_invariant_metrics_and_triage(self):
        import itertools

        # Bit-exact verification of vectorized pr_auc & aurc against brute-force uniform tie permutations!
        y_small = np.array([1, 0, 0, 1, 0, 1])
        s_small = np.array([1.0, 1.0, 1.0, 0.5, 0.5, 0.2])
        # Enumerate all permutations within tie groups
        g0 = list(itertools.permutations([1, 0, 0]))
        g1 = list(itertools.permutations([1, 0]))
        aps, aurcs = [], []
        for p0 in g0:
            for p1 in g1:
                y_ord = np.array(list(p0) + list(p1) + [1], dtype=float)
                ranks = np.arange(1, len(y_ord) + 1, dtype=float)
                aps.append(float(np.sum(y_ord * (np.cumsum(y_ord) / ranks)) / y_ord.sum()))
                aurcs.append(float(np.mean(np.cumsum(1.0 - y_ord) / ranks)))
        self.assertAlmostEqual(pr_auc(y_small, s_small), float(np.mean(aps)), places=12)
        self.assertAlmostEqual(aurc(y_small, s_small), float(np.mean(aurcs)), places=12)
        # All-tied edge case [1,0,0,0,0] -> exact harmonic mean / 5 = 0.456666666667
        self.assertAlmostEqual(pr_auc([1, 0, 0, 0, 0], [1.0] * 5), sum(1.0 / j for j in range(1, 6)) / 5.0, places=12)

        # Exact tie-invariance under reversal
        y = np.array([1, 1, 0, 1, 0, 0, 1, 0])
        s = np.array([1.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.2, 0.2])
        self.assertAlmostEqual(aurc(y, s), aurc(y[::-1], s[::-1]), places=10)
        self.assertAlmostEqual(risk_at_cov(y, s, 0.5), risk_at_cov(y[::-1], s[::-1], 0.5), places=10)
        self.assertAlmostEqual(pr_auc(y, s), pr_auc(y[::-1], s[::-1]), places=10)

        # Infeasible fit_risk_threshold must return +inf so UAHA/raw transfer abstains completely!
        tau_infeas = fit_risk_threshold(np.array([0.1, 0.2, 0.3, 0.4]), np.array([0, 0, 0, 0]), alpha=0.05, min_accept=2)
        self.assertTrue(np.isinf(tau_infeas) and tau_infeas > 0)
        self.assertTrue(np.isinf(uaha_transfer_threshold(tau_infeas, np.array([0.1, 0.2]), np.array([0.5, 0.9]), np.array([True, True]))))

        # J-CODH separates C->E from BOTH E->C and E->E'!
        h_old = np.array([0.85, 0.10, 0.15])  # [C->E, E->C, E->E']
        h_new = np.array([0.10, 0.85, 0.05])
        j = j_codh_triage_score(h_old, h_new)
        self.assertGreater(j[0], j[2])
        self.assertGreater(j[0], j[1])

        # Streaming ECDF invariance (single-point evaluation matches batch query!)
        ref_a = np.linspace(0.0, 1.0, 50)
        ref_b = np.linspace(0.0, 1.0, 50)
        ea = np.array([0.2, 0.8])
        eb = np.array([0.3, 0.9])
        st = streaming_ecdf_hybrid(ref_a, ref_b, ea, eb)
        self.assertAlmostEqual(st[0], streaming_ecdf_hybrid(ref_a, ref_b, ea[:1], eb[:1])[0], places=10)

        # UAHA infeasible p_anchor == 1.0 guard must exceed max(t_u)!
        s_u = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
        t_u = np.array([0.2, 0.3, 0.4, 0.5, 0.6, 0.95])
        ag = np.array([True, True, True, True, True, False])
        tau_inf = uaha_transfer_threshold(0.99, s_u, t_u, ag)
        self.assertGreater(tau_inf, float(np.max(t_u)))

        # Capability-drop circuit-breaker + multiplicity controls
        self.assertEqual(capability_drop_circuit_breaker([0.6, 0.7], [0.2, 0.3])["halted"], 1)
        self.assertEqual(capability_drop_circuit_breaker([0.5, 0.6], [0.6, 0.7])["halted"], 0)
        hb = holm_bonferroni([0.001, 0.02, 0.04, float("nan")])
        self.assertAlmostEqual(hb[0], 0.003, places=6)
        self.assertTrue(np.isnan(hb[3]))
        q = bh_fdr([0.001, 0.02, 0.04])
        self.assertLessEqual(q[0], q[1])


if __name__ == "__main__":
    unittest.main()
