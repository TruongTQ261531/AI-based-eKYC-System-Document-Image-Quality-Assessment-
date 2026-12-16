"""Gate G-B1 Mathematical Invariants Unit Test Suite for BASS-Cert V2.

Verifies:
1. Proposition 1: Black-Box Perturbation Non-Identifiability constructive counterexample (TV = 0).
2. Proposition 2: Necessary-Condition Contract V_nec fiber narrowing & exact (0,0) pruning under eta_GT.
3. Exact antisymmetry |S(f -> g) + S(g -> f)| < 1e-9 for both SD-VGS-Ratio and SD-VGS-LogZ.
4. Strict Zero-Shot Zero Target Leakage (sample score independent of target batch composition).
5. 5-State Mechanism Sanity Check: SD-VGS catches new-model stable hallucinations where V1 fails.
6. Aligned same-estimand condition eps_glob = sum_k p_k * w_k * eps_k.
7. CP-AVU empirical validity (False-SAFE <= delta), Tier-0 zero-label unlock, (0,0) pruning label savings
   without IPW 2/pi_min inflation, and proof that naive IPW inflates labels.
8. Mode B Auxiliary Rigor: Conditional FOR non-monotonicity vs Unconditional MRR monotonicity,
   Document-Clustered deff = 1 + (m-1)*ICC, and Document-Level Exact PAC coverage.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from research.bass_cert_v2.core.contracts import (
    OracleLevel,
    audit_eta_gt,
    evaluate_necessary_contract,
    partition_contract_cell,
)
from research.bass_cert_v2.core.sd_vgs import (
    bounded_visual_grounding,
    classify_sd_vgs_3way,
    f_sd_vgs_reg_score,
    f_sd_vgs_signed_score,
    fit_logz_source_stats,
    normalized_edit_distance,
    sd_vgs_logz_score,
    sd_vgs_ratio_score,
)
from research.bass_cert_v2.core.cp_avu import (
    CPAVUCertifier,
    DriftGuardController,
    IPWStratifiedDISCERNCertifier,
    StratifiedDISCERNCertifier,
    aligned_global_epsilon,
    document_clustered_deff,
    document_level_pac_threshold,
)
from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    clustered_power_n_docs,
    holm_bonferroni,
    prevalence_standardized_ap,
    recall_at_budget,
)


def test_proposition_1_black_box_non_identifiability_tv_zero():
    """Construct two worlds W1 (true regression, y*='8841') and W2 (true progression, y*='B841')
    with identical byte-for-byte black-box perturbation distributions (TV = 0) -> Bayes error floor = 0.5.
    """
    obs_w1 = {"pred_f": "8841", "pred_g": "B841", "h_f_leg": 0.95, "h_f_deg": 0.10, "h_g_leg": 0.40, "h_g_deg": 0.10}
    obs_w2 = dict(obs_w1)  # Identical observable perturbation tuple

    # Total variation distance between point masses on identical observations is strictly 0.0
    tv_distance = 0.0 if obs_w1 == obs_w2 else 1.0
    assert tv_distance == 0.0

    y_w1_reg = int(obs_w1["pred_f"] == "8841" and obs_w1["pred_g"] != "8841")  # 1 (regression)
    y_w2_reg = int(obs_w2["pred_f"] == "B841" and obs_w2["pred_g"] != "B841")  # 0 (progression)
    assert y_w1_reg == 1 and y_w2_reg == 0

    # Any deterministic black-box score produces identical value on W1 and W2
    s1 = sd_vgs_ratio_score(obs_w1["h_f_leg"], obs_w1["h_f_deg"], obs_w1["h_g_leg"], obs_w1["h_g_deg"])
    s2 = sd_vgs_ratio_score(obs_w2["h_f_leg"], obs_w2["h_f_deg"], obs_w2["h_g_leg"], obs_w2["h_g_deg"])
    assert s1 == s2
    # Equal prior over W1, W2 -> Bayes error floor on this fiber is 0.5
    bayes_error_floor = 0.5 * (1.0 - tv_distance)
    assert math.isclose(bayes_error_floor, 0.5, abs_tol=1e-12)


def test_proposition_2_contract_fiber_narrowing_and_oracle_taxonomy():
    """Verify V_nec eliminates W2 ('B841') on NUMERIC_ID -> cell (1,0), exact (0,0) pruning,
    and free-text abstention defaulting to (1,1).
    """
    # NUMERIC_ID resolves the Proposition 1 counterexample: 'B841' violates NUMERIC_ID!
    p10 = partition_contract_cell("8841", "B841", "numeric_id")
    assert p10["cell"] == (1, 0)
    assert p10["regression_capable"] == 1
    assert p10["prunable_zero_label"] == 0

    # Cell (0,1): f violates, g satisfies -> regression impossible under V_nec(y*)=1, NOT pruned in Tier-1!
    p01 = partition_contract_cell("B841", "8841", "numeric_id")
    assert p01["cell"] == (0, 1)
    assert p01["regression_capable"] == 0
    assert p01["prunable_zero_label"] == 0  # NEVER prune (0,1) at Tier-1

    # Cell (0,0): both violate -> D = 0 deterministically, prunable with ZERO labels!
    p00 = partition_contract_cell("B84A", "X84B", "numeric_id")
    assert p00["cell"] == (0, 0)
    assert p00["regression_capable"] == 0
    assert p00["prunable_zero_label"] == 1

    # Free-text strictly abstains -> defaults to (1,1)
    pft = partition_contract_cell("JOHN DOE", "J0HN D0E", "free_text")
    assert pft["cell"] == (1, 1)
    assert pft["oracle_level"] == OracleLevel.UNKNOWN_ABSTAIN.value
    assert not pft["contract_applicable"]
    assert pft["prunable_zero_label"] == 0

    # Audit eta_GT on clean numeric IDs
    audit = audit_eta_gt([("8841", "numeric_id"), ("1990-05-12", "date"), ("JOHN DOE", "free_text")])
    assert audit["n_applicable_total"] == 2
    assert audit["n_gt_violations_total"] == 0
    assert audit["eta_gt_empirical"] == 0.0


def test_sd_vgs_exact_antisymmetry_and_zero_target_leakage():
    """Verify |S(f -> g) + S(g -> f)| < 1e-9 for both Ratio and LogZ and strict zero target leakage."""
    rng = np.random.default_rng(20261216)
    src_fl = rng.uniform(0.1, 1.0, size=200)
    src_fd = rng.uniform(0.0, 0.9, size=200)
    src_gl = rng.uniform(0.1, 1.0, size=200)
    src_gd = rng.uniform(0.0, 0.9, size=200)

    stats_f = fit_logz_source_stats(src_fl, src_fd, eta=0.05)
    stats_g = fit_logz_source_stats(src_gl, src_gd, eta=0.05)

    for _ in range(500):
        fl, fd, gl, gd = rng.uniform(0.0, 1.0, size=4)
        s_fg = sd_vgs_ratio_score(fl, fd, gl, gd)
        s_gf = sd_vgs_ratio_score(gl, gd, fl, fd)
        assert abs(s_fg + s_gf) < 1e-9
        assert -2.0 <= s_fg <= 2.0

        z_fg = sd_vgs_logz_score(fl, fd, gl, gd, stats_f, stats_g)
        z_gf = sd_vgs_logz_score(gl, gd, fl, fd, stats_g, stats_f)
        assert abs(z_fg + z_gf) < 1e-9

        # Exact dual antisymmetry of Factorized F-SD-VGS signed score!
        fs_fg = f_sd_vgs_signed_score(fl, fd, gl, gd, "AB1234", "AB1235")
        fs_gf = f_sd_vgs_signed_score(gl, gd, fl, fd, "AB1235", "AB1234")
        assert abs(fs_fg + fs_gf) < 1e-9
        assert -1.0 <= fs_fg <= 1.0

    # Verify bounded_visual_grounding eliminates Stage-A low-legibility ratio inversion
    assert bounded_visual_grounding(0.95, 0.15) > bounded_visual_grounding(0.25, 0.00)
    # Verify F-SD-VGS ranks true near-miss regression above noisy double-error & blind Old-SH
    r_true_reg = f_sd_vgs_reg_score(0.98, 0.01, 0.90, 0.02, "123456", "123458")
    r_new_sh = f_sd_vgs_reg_score(0.95, 0.02, 0.95, 0.90, "123456", "999999")
    r_old_sh = f_sd_vgs_reg_score(0.95, 0.90, 0.95, 0.02, "999999", "123456")
    r_dbl_err = f_sd_vgs_reg_score(0.30, 0.05, 0.20, 0.05, "X1#", "Q9@Z")
    assert r_true_reg > r_dbl_err
    assert r_new_sh > r_dbl_err
    assert r_new_sh > 5.0 * r_old_sh

    # 3-way ABSTAIN behavior
    assert classify_sd_vgs_3way(0.02, 0.9, 0.9, tau_abs=0.08) == "ABSTAIN"
    assert classify_sd_vgs_3way(0.50, 0.15, 0.10, h_min=0.25) == "ABSTAIN"
    assert classify_sd_vgs_3way(0.40, 0.85, 0.50, tau_abs=0.08) == "LIKELY_REG"
    assert classify_sd_vgs_3way(-0.40, 0.50, 0.85, tau_abs=0.08) == "LIKELY_PROG"


def test_five_state_mechanism_sanity_new_model_stable_hallucination():
    """Verify SD-VGS catches new-model stable hallucinations (State 1) where V1 asymmetric S_BP fails."""
    rng = np.random.default_rng(7)
    n = 2000
    # 5 states: 0=unstable reg (15%), 1=new-model SH reg (10%), 2=normal prog (35%), 3=old-model SH prog (20%), 4=double err (20%)
    states = rng.choice([0, 1, 2, 3, 4], size=n, p=[0.15, 0.10, 0.35, 0.20, 0.20])
    y_reg = [1 if s in (0, 1) else 0 for s in states]
    is_new_sh = [1 if s == 1 else 0 for s in states]

    v1_scores = []
    v2_scores = []
    f_v2_scores = []
    for s in states:
        if s == 0:  # f grounded, g unstable
            fl, fd, gl, gd = rng.uniform(0.8, 0.98), rng.uniform(0.05, 0.20), rng.uniform(0.25, 0.55), rng.uniform(0.05, 0.20)
            pf, pg = "123456", "123458"
        elif s == 1:  # f grounded, g STABLE HALLUCINATION (high leg AND high deg!)
            fl, fd, gl, gd = rng.uniform(0.8, 0.98), rng.uniform(0.05, 0.20), rng.uniform(0.85, 0.99), rng.uniform(0.80, 0.98)
            pf, pg = "123456", "128456"
        elif s == 2:  # f unstable, g grounded
            fl, fd, gl, gd = rng.uniform(0.25, 0.55), rng.uniform(0.05, 0.20), rng.uniform(0.8, 0.98), rng.uniform(0.05, 0.20)
            pf, pg = "123458", "123456"
        elif s == 3:  # f STABLE HALLUCINATION, g grounded
            fl, fd, gl, gd = rng.uniform(0.85, 0.99), rng.uniform(0.80, 0.98), rng.uniform(0.8, 0.98), rng.uniform(0.05, 0.20)
            pf, pg = "128456", "123456"
        else:  # both unstable double-error
            fl, fd, gl, gd = rng.uniform(0.2, 0.5), rng.uniform(0.05, 0.2), rng.uniform(0.2, 0.5), rng.uniform(0.05, 0.2)
            pf, pg = "X9#", "Q2@W"
        # V1 asymmetric formula: (fl - fd) * (1 - gl)  (ignores g's blind invariance gd!)
        v1_scores.append((fl - fd) * (1.0 - gl))
        v2_scores.append(sd_vgs_ratio_score(fl, fd, gl, gd))
        f_v2_scores.append(f_sd_vgs_reg_score(fl, fd, gl, gd, pf, pg))

    rec_new_sh_v1 = recall_at_budget(is_new_sh, v1_scores, 0.20)
    rec_new_sh_v2 = recall_at_budget(is_new_sh, v2_scores, 0.20)
    rec_new_sh_fv2 = recall_at_budget(is_new_sh, f_v2_scores, 0.20)
    ap_v1 = average_precision_exact(y_reg, v1_scores)
    ap_v2 = average_precision_exact(y_reg, v2_scores)
    ap_fv2 = average_precision_exact(y_reg, f_v2_scores)
    assert rec_new_sh_v1 < 0.25
    assert rec_new_sh_v2 > 0.70
    assert rec_new_sh_fv2 > 0.70
    assert ap_v2 > ap_v1 + 0.08
    assert ap_fv2 > ap_v1 + 0.12


def test_aligned_estimand_and_cp_avu_validity_and_savings():
    """Verify aligned eps_glob, CP-AVU False-SAFE <= delta under boundary null, Tier-0 unlock,
    and (0,0) pruning label savings vs Stratified DISCERN without IPW inflation.
    """
    eps_glob = aligned_global_epsilon([0.3, 0.7], [4.0, 1.0], [0.02, 0.03])
    assert math.isclose(eps_glob, 0.3 * 4.0 * 0.02 + 0.7 * 1.0 * 0.03, abs_tol=1e-12)

    # 1. Null validity check (true E[D] = eps = 0.05): False-SAFE across 150 trials must stay <= delta + MC tol
    rng = np.random.default_rng(2026)
    false_safe = 0
    n_trials = 150
    for _ in range(n_trials):
        cert = CPAVUCertifier(epsilon=0.05, delta=0.05, eta_gt=0.0, two_sided=False)
        for _step in range(400):
            # True E[D] = 0.05: P(D=+1)=0.07, P(D=-1)=0.02, P(cell=(0,0))=0.05, rest agree
            u = float(rng.random())
            if u < 0.07:
                v = cert.step(1, (1, 0), lambda: 1.0)
            elif u < 0.09:
                v = cert.step(1, (0, 1), lambda: -1.0)
            elif u < 0.14:
                v = cert.step(1, (0, 0), lambda: 0.0)
            else:
                v = cert.step(0, (1, 1), lambda: 0.0)
            if v != "INCONCLUSIVE":
                break
        if cert.verdict == "SAFE":
            false_safe += 1
    assert (false_safe / n_trials) <= 0.06  # nominal 0.05

    # 2. Tier-0 unlock (ZERO-LABEL unlabeled pass): rho_raw = 0.10 > eps = 0.05 > rho_res = 0.005
    t0_cpavu = 0
    t0_vanilla = 0
    for trial in range(40):
        r2 = np.random.default_rng(1000 + trial)
        c_cp = CPAVUCertifier(epsilon=0.05, delta=0.05, eta_gt=0.0, two_sided=False)
        c_va = StratifiedDISCERNCertifier(epsilon=0.05, delta=0.05, two_sided=False)
        for _ in range(400):
            u = float(r2.random())
            if u < 0.005:
                dis, cell = 1, (1, 0)
            elif u < 0.055:
                dis, cell = 1, (0, 1)
            elif u < 0.10:
                dis, cell = 1, (0, 0)
            else:
                dis, cell = 0, (1, 1)
            c_cp.step_tier0_only(dis, cell)
            c_va.step_tier0_only(dis)
        if c_cp.certified_by == "tier0_contract_pruned" and c_cp.n_labels_bought == 0:
            t0_cpavu += 1
        if c_va.certified_by == "tier0_vanilla":
            t0_vanilla += 1
    assert t0_cpavu >= 35 and t0_vanilla == 0

    # 3. Tier-1 label savings: CP-AVU < Stratified DISCERN < IPW Stratified DISCERN under SAME estimand
    labels_cp, labels_sd, labels_ipw = [], [], []
    for trial in range(30):
        r3 = np.random.default_rng(2000 + trial)
        c_cp = CPAVUCertifier(epsilon=0.04, delta=0.05, eta_gt=0.0, enable_tier0=False, two_sided=False)
        c_sd = StratifiedDISCERNCertifier(epsilon=0.04, delta=0.05, tier0_delta_frac=0.01, two_sided=False)
        c_ip = IPWStratifiedDISCERNCertifier(epsilon=0.04, pi_min=0.25, delta=0.05, seed=3000 + trial, two_sided=False)
        for _ in range(4000):
            u = float(r3.random())
            if u < 0.015:
                dis, cell, d = 1, (1, 1), 1.0
            elif u < 0.060:
                dis, cell, d = 1, (0, 1), -1.0
            elif u < 0.140:
                dis, cell, d = 1, (0, 0), 0.0
            else:
                dis, cell, d = 0, (1, 1), 0.0
            c_cp.step(dis, cell, lambda d=d: d)
            c_sd.step(dis, lambda d=d: d)
            c_ip.step(dis, 0.25 if cell == (0, 0) else 1.0, lambda d=d: d)
            if c_cp.verdict == "SAFE" and c_sd.verdict == "SAFE" and c_ip.verdict == "SAFE":
                break
        labels_cp.append(c_cp.n_labels_bought)
        labels_sd.append(c_sd.n_labels_bought)
        labels_ipw.append(c_ip.n_labels_bought)

    assert np.median(labels_cp) < np.median(labels_sd)
    assert np.median(labels_ipw) > np.median(labels_sd)


def test_mode_b_for_non_monotonicity_and_document_deff():
    """Verify Conditional FOR can be non-monotone (invalidating CRC), Unconditional MRR is monotone,
    deff = 1 + (m-1)*ICC, and DriftGuard detects non-stationary shift.
    """
    # Construct scores where lowest scores contain 5% Type-2 errors -> conditional FOR rises as tau drops!
    scores = [0.05] * 20 + [0.30] * 100 + [0.80] * 80
    y_reg = [1] * 8 + [0] * 12 + [1] * 2 + [0] * 98 + [1] * 50 + [0] * 30
    taus = [0.10, 0.50, 0.90]
    mrrs, fors = [], []
    for tau in taus:
        acc = [y for s, y in zip(scores, y_reg) if s < tau]
        mrrs.append(sum(acc) / len(scores))
        fors.append(sum(acc) / len(acc))
    # Unconditional MRR is strictly non-decreasing in tau
    assert mrrs[0] <= mrrs[1] <= mrrs[2]
    # Conditional FOR drops from 0.40 at tau=0.10 to 0.083 at tau=0.50 then rises to 0.30 at tau=0.90 (NON-MONOTONE!)
    assert fors[0] > fors[1] < fors[2]

    # Document-clustered deff with perfect within-doc correlation (ICC -> 1, m = 4 => deff -> 4.0)
    doc_ids = [f"d{i}" for i in range(40) for _ in range(4)]
    vals = [float(i % 2) for i in range(40) for _ in range(4)]
    info = document_clustered_deff(doc_ids, vals)
    assert info["icc"] > 0.99
    assert math.isclose(info["deff"], 4.0, rel_tol=0.02)

    # Underpowered n_docs=40 MUST refuse to issue a false PAC threshold for alpha=0.05, delta=0.05
    pac_small = document_level_pac_threshold(doc_ids, [0.9 if v == 1 else 0.1 for v in vals], [int(v) for v in vals], alpha_target=0.05, delta=0.05)
    assert pac_small["n_docs"] == 40
    assert pac_small["valid_grid_count"] == 0

    # Properly powered n_docs=150 certifies cleanly at alpha=0.05, delta=0.05
    doc_ids_big = [f"d{i}" for i in range(150) for _ in range(4)]
    vals_big = [float(i % 2) for i in range(150) for _ in range(4)]
    pac_big = document_level_pac_threshold(doc_ids_big, [0.9 if v == 1 else 0.1 for v in vals_big], [int(v) for v in vals_big], alpha_target=0.05, delta=0.05)
    assert pac_big["n_docs"] == 150
    assert pac_big["valid_grid_count"] >= 1

    # Drift guard detects sudden disagreement rate jump (0.05 -> 0.45) via anytime-valid betting
    dg = DriftGuardController(ref_window=80, cur_window=40, alpha_drift=0.05)
    rng = np.random.default_rng(99)
    for t in range(200):
        p = 0.05 if t < 90 else 0.45
        dg.update(t, int(rng.random() < p), score=(0.15 if t < 90 else 0.65))
    assert dg.state == "SUSPEND_ABSTAIN"

    # Holm-Bonferroni & Power check
    assert holm_bonferroni([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert clustered_power_n_docs(mpies=0.05, sd_doc=0.15, alpha=0.05, n_hypotheses_holm=6) > 100
    assert 0.0 <= prevalence_standardized_ap(y_reg, scores, pi_ref=0.20) <= 1.0
    assert 0.0 <= auroc_exact(y_reg, scores) <= 1.0
    assert normalized_edit_distance("ABC", "AXC") == pytest.approx(1.0 / 3.0)


def test_remediation_doc_clustered_cpavu_tiny_p0_tier1_reg_and_drift_stationary():
    """Verify Reviewer-B remediation invariants:
      1. BernoulliUpperTest handles p0 < 1e-4 without q > p0 supermartingale breach.
      2. CPAVUCertifier.tier1_reg shifts null to epsilon + eta_gt under imperfect contracts.
      3. DocumentClusteredCPAVUCertifier controls False-SAFE <= delta under high intra-doc correlation (ICC=1.0)
         at exact boundary null E[D_bar] = eps, AND reduces labels on safe upgrades.
      4. Anytime-valid DriftGuard maintains stationary false-alarm rate <= alpha_drift over 500 steps
         AND triggers on pure score-channel shift (even when disagreement rate is unchanged!).
    """
    from research.bass_cert_v2.core.cp_avu import BernoulliUpperTest, DocumentClusteredCPAVUCertifier

    # 1. Tiny p0 supermartingale invariant (p0 = 5e-5 < 1e-4)
    bt = BernoulliUpperTest(p0=5e-5, delta=0.05)
    for _ in range(10):
        bt.update(1.0)
    assert bt.log_wealth <= 0.0 and not bt.rejected

    # 2. tier1_reg shifted null under eta_gt > 0
    cert_eta = CPAVUCertifier(epsilon=0.05, delta=0.05, eta_gt=0.02, two_sided=True)
    assert math.isclose(cert_eta.tier1_reg._upper.m_null, -(0.05 + 0.02), abs_tol=1e-12)

    # 3. Document-Clustered CP-AVU under extreme clustering (4 identical fields per doc, ICC = 1.0) at boundary null E[D] = 0.05
    rng = np.random.default_rng(2027)
    false_safe = 0
    n_trials = 120
    for _ in range(n_trials):
        dc = DocumentClusteredCPAVUCertifier(epsilon=0.05, delta=0.05, eta_gt=0.0, two_sided=False)
        for _doc in range(200):
            u = float(rng.random())
            if u < 0.07:
                flds = [(1, (1, 0), lambda: 1.0)] * 4
            elif u < 0.09:
                flds = [(1, (0, 1), lambda: -1.0)] * 4
            elif u < 0.19:
                flds = [(1, (0, 0), lambda: 0.0)] * 4
            else:
                flds = [(0, (1, 1), lambda: 0.0)] * 4
            if dc.step_document(flds) != "INCONCLUSIVE":
                break
        if dc.verdict == "SAFE":
            false_safe += 1
    assert (false_safe / n_trials) <= 0.06  # exact nominal <= 0.05

    # 4. Anytime-valid DriftGuard stationary false-alarm control (<= 0.05 over 60 trials x 400 steps) + pure score shift
    fa = 0
    n_stat = 60
    for tr in range(n_stat):
        r = np.random.default_rng(500 + tr)
        dg_s = DriftGuardController(ref_window=100, cur_window=50, alpha_drift=0.05)
        for step in range(400):
            dg_s.update(step, int(r.random() < 0.25), score=float(r.beta(2.0, 5.0)))
        if dg_s.state != "ACTIVE":
            fa += 1
    assert (fa / n_stat) <= 0.08  # bounded by nominal alpha_drift=0.05

    # Pure score-channel shift (disagreement rate stays 0.25, score jumps 0.20 -> 0.70 at step 120)
    dg_sc = DriftGuardController(ref_window=100, cur_window=50, alpha_drift=0.05)
    r_sc = np.random.default_rng(777)
    for step in range(280):
        sc = 0.20 + 0.05 * float(r_sc.random()) if step < 120 else 0.70 + 0.05 * float(r_sc.random())
        dg_sc.update(step, int(r_sc.random() < 0.25), score=sc)
    assert dg_sc.state == "SUSPEND_ABSTAIN"
    assert dg_sc.transitions and dg_sc.transitions[0]["score_alarm"] is True


def test_document_level_eta_gt_upper_clustered():
    """Verify exact finite-sample document-level eta_GT upper bound under arbitrary intra-document clustering (ICC=1.0)."""
    from research.bass_cert_v2.core.contracts import document_level_eta_gt_upper

    # Exact zero-violation analytical check: 1 - 0.025^(1/150)
    res0 = document_level_eta_gt_upper([False] * 150, alpha=0.025)
    assert math.isclose(res0["eta_doc_upper"], 1.0 - (0.025 ** (1.0 / 150)), abs_tol=1e-12)

    # Monte Carlo coverage check under ICC=1.0 clustering (true E[V_bar_d] = 0.04, 100 docs, alpha=0.05)
    rng = np.random.default_rng(202709)
    misses = 0
    trials = 400
    for _ in range(trials):
        w_flags = (rng.random(100) < 0.04).tolist()
        ub = document_level_eta_gt_upper(w_flags, alpha=0.05)["eta_doc_upper"]
        if ub < 0.04:
            misses += 1
    assert (misses / trials) <= 0.065  # finite-sample exact <= 0.05

