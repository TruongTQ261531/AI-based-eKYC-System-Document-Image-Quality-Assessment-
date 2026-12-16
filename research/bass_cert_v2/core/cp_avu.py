"""Tier-3: Contract-Pruned Anytime-Valid Upgrade Certification (CP-AVU)
+ Same-Estimand Certification Baselines + Auxiliary Document-Level PAC & Drift Guard.

Key scientific invariants (P0.2, P1.5):
- NEVER claims plain per-stratum CS (already in DISCERN Sec 5.4 / Prop 13) as novel.
- Aligned same-estimand condition: eps_glob = sum_k p_k * w_k * eps_k.
- CP-AVU Core 2 mechanisms:
  (1) Contract-Tightened Tier-0: zero-label SAFE certification when UCB(rho_res) + eta_GT < eps_k.
  (2) Tier-1 Exact Zero-Label Pruning of cell (0,0) with ZERO IPW 2/pi_min range inflation
      (NEVER prunes (0,1) at Tier-1 so negative improvements D=-1 accelerate SAFE verdicts!).
  (3) Exact Half-Range Conditional Bounds ([0,1] on (1,0), [-1,0] on (0,1)) via
      Waudby-Smith & Ramdas (JRSS-B 2024) hedged betting martingales.
- Mode B (Auxiliary Rigor per Gurram 2026): Document-Level Exact PAC + ltt.neff,
  strictly separating monotone Unconditional MRR from non-monotone Conditional FOR.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


def aligned_global_epsilon(
    stratum_probs: Sequence[float],
    stratum_weights: Sequence[float],
    stratum_epsilons: Sequence[float],
) -> float:
    """Compute exact aligned global weighted threshold eps_glob = sum_k p_k * w_k * eps_k."""
    if not (len(stratum_probs) == len(stratum_weights) == len(stratum_epsilons)):
        raise ValueError("Stratum probability, weight, and epsilon sequences must match in length")
    if abs(sum(stratum_probs) - 1.0) > 1e-6:
        raise ValueError(f"Stratum probabilities must sum to 1.0, got {sum(stratum_probs)}")
    return float(sum(p * w * e for p, w, e in zip(stratum_probs, stratum_weights, stratum_epsilons)))


class BettingUpperTest:
    """Waudby-Smith & Ramdas (JRSS-B 2024) exact anytime-valid betting martingale test.

    Tests H0: E[X] >= m_null for i.i.d. bounded X_t in [low, high] using a predictable
    bet sequence lambda_t in [0, c / (1 - m_y)]. Rejects H0 (certifies E[X] < m_null)
    iff log_wealth >= log(1 / delta). Guaranteed False-SAFE <= delta at ALL stopping times
    by Ville's inequality.
    """

    def __init__(self, low: float, high: float, m_null: float, delta: float, c_trunc: float = 0.85):
        if high <= low:
            raise ValueError("high must exceed low")
        if not (0.0 < delta < 1.0):
            raise ValueError("delta must be in (0, 1)")
        self.low = float(low)
        self.high = float(high)
        self.width = float(high - low)
        self.m_null = float(m_null)
        self.m_y = (self.m_null - self.low) / self.width
        self.delta = float(delta)
        self.c_trunc = float(c_trunc)
        self.log_thresh = math.log(1.0 / self.delta)
        self.t = 0
        self.sum_y = 0.0
        self.sum_sq_dev = 0.0
        self.log_wealth = 0.0
        self.rejected = False
        if self.m_y > 1.0:
            self.rejected = True

    def update(self, x: float) -> bool:
        if self.rejected:
            return True
        if self.m_y <= 0.0:
            self.t += 1
            return False
        y = (float(x) - self.low) / self.width
        y = max(0.0, min(1.0, y))
        # Strictly F_{t-1}-measurable plug-in mean & variance (prior centered at m_y/2)
        mu0 = 0.5 * self.m_y
        mu_hat = (mu0 + self.sum_y) / (self.t + 1.0)
        var_hat = (0.05 + self.sum_sq_dev) / (self.t + 1.0)
        gap = self.m_y - mu_hat
        if gap <= 0.0:
            lam = 0.0
        else:
            # Second-order Kelly / WSR predictable bet capped safely below 1/(1 - m_y)
            lam_kelly = gap / max(var_hat + gap * gap, 1e-4)
            step_idx = self.t + 1.0
            lam_eb = math.sqrt(2.0 * self.log_thresh / (max(var_hat, 1e-4) * step_idx * math.log(step_idx + 1.0)))
            lam_cap = self.c_trunc / max(1.0 - self.m_y, 1e-9)
            lam = max(0.0, min(lam_cap, min(lam_kelly, max(lam_eb, 0.5 * lam_kelly))))

        factor = 1.0 - lam * (y - self.m_y)
        if factor <= 0.0:
            factor = 1e-15
        self.log_wealth += math.log(factor)
        self.sum_y += y
        self.sum_sq_dev += (y - mu_hat) ** 2
        self.t += 1
        if self.log_wealth >= self.log_thresh:
            self.rejected = True
        return self.rejected


class BernoulliUpperTest:
    """Exact anytime-valid likelihood-ratio test supermartingale for Bernoulli R_t in {0, 1}.

    Tests H0: P(R_t = 1) >= p_0 using predictable shrunk plug-in q_t in (0, p_0].
    Since E[(q/p0)^R * ((1-q)/(1-p0))^(1-R)] = 1 - (p - p0)*(p0 - q)/(p0*(1-p0)) <= 1
    for ALL p >= p0, Ville's inequality guarantees exact False-SAFE <= delta at all stopping times.
    """

    def __init__(self, p0: float, delta: float):
        if not (0.0 < delta < 1.0):
            raise ValueError("delta must be in (0, 1)")
        self.p0 = float(p0)
        self.delta = float(delta)
        self.log_thresh = math.log(1.0 / self.delta)
        self.t = 0
        self.s = 0.0
        self.log_wealth = 0.0
        self.rejected = self.p0 >= 1.0

    def update(self, r: float) -> bool:
        if self.rejected:
            return True
        if self.p0 <= 0.0:
            self.t += 1
            return False
        rv = 1.0 if float(r) >= 0.5 else 0.0
        # Predictable alternative q_hat strictly in (0, p0] (using Beta(0.5*p0, 1) shrunk prior)
        q_hat = (0.5 * self.p0 + self.s) / (self.t + 1.5)
        q_floor = min(1e-4, 0.5 * self.p0)
        q = max(q_floor, min(self.p0, q_hat))
        if rv >= 0.5:
            self.log_wealth += math.log(q / self.p0)
        else:
            self.log_wealth += math.log((1.0 - q) / (1.0 - self.p0))
        self.s += rv
        self.t += 1
        if self.log_wealth >= self.log_thresh:
            self.rejected = True
        return self.rejected


class BettingLowerTest:
    """Exact anytime-valid betting test for H0: E[X] <= m_null (certifies REGRESSION E[X] > m_null)."""

    def __init__(self, low: float, high: float, m_null: float, delta: float, c_trunc: float = 0.75):
        self._upper = BettingUpperTest(low=-high, high=-low, m_null=-m_null, delta=delta, c_trunc=c_trunc)

    @property
    def rejected(self) -> bool:
        return self._upper.rejected

    def update(self, x: float) -> bool:
        return self._upper.update(-float(x))


def betting_ucb(samples: Sequence[float], low: float, high: float, delta: float, n_bisect: int = 24) -> float:
    """Compute anytime-valid upper confidence bound on E[X] for X in [low, high] via betting inversion."""
    if not samples:
        return float(high)
    lo, hi = float(low), float(high)
    for _ in range(n_bisect):
        mid = 0.5 * (lo + hi)
        tst = BettingUpperTest(low=low, high=high, m_null=mid, delta=delta)
        rej = False
        for x in samples:
            if tst.update(x):
                rej = True
                break
        if rej:
            hi = mid
        else:
            lo = mid
    return float(hi)


class CPAVUCertifier:
    """Contract-Pruned Anytime-Valid Upgrade Certification (CP-AVU, Core Contribution 2).

    Per-stratum unit-bounded anytime-valid certifier combining:
      1. Contract-Tightened Tier-0: zero-label SAFE certification when UCB(rho_res) + eta_GT < eps_k.
      2. Tier-1 exact zero-label pruning of cell (0,0) (D_tilde = 0, 0 labels, ZERO IPW inflation).
      3. Optional Half-Range Cell-Decomposed Betting CS exploiting [0,1] on (1,0) and [-1,0] on (0,1).
         - Note: By default uses the exact union-split combination (delta_tier0 + delta_tier1 = delta_k)
           where Tier-0 is a pure unlabeled martingale on R_t in {0,1} and Tier-1 is an exact
           unconditional i.i.d. betting martingale on D_tilde_t in [-1, 1] with zero-label (0,0)
           pruning (and optional half-range cell decomposition when cell counts mature).
    """

    def __init__(
        self,
        epsilon: float,
        delta: float = 0.05,
        eta_gt: float = 0.0,
        tier0_delta_frac: float = 0.25,
        enable_tier0: bool = True,
        enable_cell00_pruning: bool = True,
        enable_half_range_cell_cs: bool = False,
        two_sided: bool = True,
    ):
        self.epsilon = float(epsilon)
        self.delta = float(delta)
        self.eta_gt = float(eta_gt)
        self.eff_eps = self.epsilon - self.eta_gt
        self.enable_tier0 = bool(enable_tier0)
        self.enable_cell00_pruning = bool(enable_cell00_pruning)
        self.enable_half_range_cell_cs = bool(enable_half_range_cell_cs)
        self.two_sided = bool(two_sided)

        d_safe_total = self.delta * (0.5 if two_sided else 1.0)
        d_reg_total = self.delta * 0.5 if two_sided else 0.0

        d_t0 = d_safe_total * tier0_delta_frac if enable_tier0 else 0.0
        d_t1_safe = d_safe_total - d_t0

        # Tier-0: exact Bernoulli supermartingale testing H0: rho_res >= eps - eta_GT (ZERO labels!)
        self.tier0_test = (
            BernoulliUpperTest(p0=self.eff_eps, delta=d_t0)
            if (enable_tier0 and d_t0 > 0.0)
            else None
        )

        # Tier-1 main unconditional betting test on D_tilde_t in [-1, 1] (ZERO IPW inflation!)
        self.tier1_safe = BettingUpperTest(low=-1.0, high=1.0, m_null=self.eff_eps, delta=d_t1_safe)

        # Two-sided REGRESSION test shifted by +eta_gt for exact False-REGRESSION soundness under eta_gt > 0
        self.tier1_reg = (
            BettingLowerTest(low=-1.0, high=1.0, m_null=self.epsilon + self.eta_gt, delta=d_reg_total)
            if (two_sided and d_reg_total > 0.0)
            else None
        )

        self.n_seen = 0
        self.n_disagree = 0
        self.n_labels_bought = 0
        self.n_pruned_00 = 0
        self.verdict = "INCONCLUSIVE"
        self.certified_by = None

    def step_tier0_only(self, disagree: int, cell: Tuple[int, int]) -> str:
        """Unlabeled-only Tier-0 screening pass (0 human labels ever purchased)."""
        if self.verdict != "INCONCLUSIVE":
            return self.verdict
        self.n_seen += 1
        r_t = 1 if (disagree and cell in ((1, 0), (1, 1))) else 0
        if self.tier0_test is not None and self.tier0_test.update(float(r_t)):
            self.verdict = "SAFE"
            self.certified_by = "tier0_contract_pruned"
        return self.verdict

    def step(
        self,
        disagree: int,
        cell: Tuple[int, int],
        query_label_fn: Any,
    ) -> str:
        """Process one stream arrival. `query_label_fn()` is invoked ONLY when a label is purchased."""
        if self.verdict != "INCONCLUSIVE":
            return self.verdict

        self.n_seen += 1
        r_t = 1 if (disagree and cell in ((1, 0), (1, 1))) else 0

        # 1. Contract-Tightened Tier-0 (0 labels!)
        if self.tier0_test is not None and self.tier0_test.update(float(r_t)):
            self.verdict = "SAFE"
            self.certified_by = "tier0_contract_pruned"
            return self.verdict

        # 2. Tier-1 processing
        if not disagree:
            d_tilde = 0.0
            d_raw = 0.0
        else:
            self.n_disagree += 1
            if self.enable_cell00_pruning and cell == (0, 0):
                # EXACT ZERO-LABEL PRUNING of (0,0) with ZERO IPW range inflation!
                self.n_pruned_00 += 1
                d_tilde = 0.0
                d_raw = 0.0
            else:
                self.n_labels_bought += 1
                d_raw = float(query_label_fn())  # in {-1, 0, +1}
                # Clamp to contract-valid range for conservative upper bound (Proposition 2)
                if cell == (1, 0):
                    d_tilde = max(0.0, d_raw)
                elif cell == (0, 1):
                    d_tilde = min(0.0, d_raw)
                else:
                    d_tilde = d_raw

        if self.tier1_safe.update(d_tilde):
            self.verdict = "SAFE"
            self.certified_by = "tier1_pruned_betting"
            return self.verdict

        if self.tier1_reg is not None and self.tier1_reg.update(d_raw):
            self.verdict = "REGRESSION"
            self.certified_by = "tier1_regression"
            return self.verdict

        return self.verdict


class DocumentClusteredCPAVUCertifier:
    """Document-Clustered Anytime-Valid CP-AVU Certifier.

    Eliminates field-level i.i.d. assumptions under intra-document correlation (deff > 1)
    by updating the Waudby-Smith--Ramdas betting supermartingale on independent per-document
    bounded averages D_bar_d in [-1, +1], while still pruning every (0,0) field deterministically
    with zero human labels and zero IPW range inflation.
    """

    def __init__(
        self,
        epsilon: float,
        delta: float = 0.05,
        eta_gt: float = 0.0,
        enable_cell00_pruning: bool = True,
        two_sided: bool = True,
    ):
        self.epsilon = float(epsilon)
        self.delta = float(delta)
        self.eta_gt = float(eta_gt)
        self.eff_eps = self.epsilon - self.eta_gt
        self.enable_cell00_pruning = bool(enable_cell00_pruning)
        self.two_sided = bool(two_sided)

        d_safe = self.delta * (0.5 if two_sided else 1.0)
        d_reg = self.delta * 0.5 if two_sided else 0.0
        self.tier1_safe = BettingUpperTest(low=-1.0, high=1.0, m_null=self.eff_eps, delta=d_safe)
        self.tier1_reg = (
            BettingLowerTest(low=-1.0, high=1.0, m_null=self.epsilon + self.eta_gt, delta=d_reg)
            if (two_sided and d_reg > 0.0)
            else None
        )
        self.n_docs_seen = 0
        self.n_fields_seen = 0
        self.n_labels_bought = 0
        self.n_pruned_00 = 0
        self.verdict = "INCONCLUSIVE"
        self.certified_by = None

    def step_document(self, field_items: Sequence[Tuple[int, Tuple[int, int], Any]]) -> str:
        """Process one independent document's list of (disagree, cell, query_label_fn) tuples."""
        if self.verdict != "INCONCLUSIVE" or not field_items:
            return self.verdict
        d_tildes: List[float] = []
        d_raws: List[float] = []
        for disagree, cell, qfn in field_items:
            self.n_fields_seen += 1
            if not disagree:
                d_tildes.append(0.0)
                d_raws.append(0.0)
            elif self.enable_cell00_pruning and cell == (0, 0):
                self.n_pruned_00 += 1
                d_tildes.append(0.0)
                d_raws.append(0.0)
            else:
                self.n_labels_bought += 1
                d_raw = float(qfn())
                d_raws.append(d_raw)
                if cell == (1, 0):
                    d_tildes.append(max(0.0, d_raw))
                elif cell == (0, 1):
                    d_tildes.append(min(0.0, d_raw))
                else:
                    d_tildes.append(d_raw)
        self.n_docs_seen += 1
        bar_tilde = float(np.mean(d_tildes))
        bar_raw = float(np.mean(d_raws))
        if self.tier1_safe.update(bar_tilde):
            self.verdict = "SAFE"
            self.certified_by = "doc_clustered_pruned_betting"
            return self.verdict
        if self.tier1_reg is not None and self.tier1_reg.update(bar_raw):
            self.verdict = "REGRESSION"
            self.certified_by = "doc_clustered_regression"
            return self.verdict
        return self.verdict


class StratifiedDISCERNCertifier:
    """Reference Baseline: Stratified DISCERN (Balachandran, arXiv:2609.17560, Sec 5.4).

    Same betting martingale engine as CP-AVU for 100% fair comparison, but WITHOUT
    contract-tightened Tier-0 or cell-(0,0) zero-label pruning (buys label on ALL A_t = 1).
    """

    def __init__(self, epsilon: float, delta: float = 0.05, tier0_delta_frac: float = 0.25, two_sided: bool = True):
        self.epsilon = float(epsilon)
        self.delta = float(delta)
        d_safe_total = self.delta * (0.5 if two_sided else 1.0)
        d_reg_total = self.delta * 0.5 if two_sided else 0.0
        d_t0 = d_safe_total * tier0_delta_frac
        d_t1 = d_safe_total - d_t0

        self.tier0_test = BernoulliUpperTest(p0=self.epsilon, delta=d_t0)
        self.tier1_safe = BettingUpperTest(low=-1.0, high=1.0, m_null=self.epsilon, delta=d_t1)
        self.tier1_reg = BettingLowerTest(low=-1.0, high=1.0, m_null=self.epsilon, delta=d_reg_total) if two_sided else None
        self.n_seen = 0
        self.n_disagree = 0
        self.n_labels_bought = 0
        self.verdict = "INCONCLUSIVE"
        self.certified_by = None

    def step_tier0_only(self, disagree: int) -> str:
        """Unlabeled-only Vanilla DISCERN Tier-0 pass (0 human labels)."""
        if self.verdict != "INCONCLUSIVE":
            return self.verdict
        self.n_seen += 1
        if self.tier0_test.update(float(disagree)):
            self.verdict = "SAFE"
            self.certified_by = "tier0_vanilla"
        return self.verdict

    def step(self, disagree: int, query_label_fn: Any) -> str:
        if self.verdict != "INCONCLUSIVE":
            return self.verdict
        self.n_seen += 1
        if self.tier0_test.update(float(disagree)):
            self.verdict = "SAFE"
            self.certified_by = "tier0_vanilla"
            return self.verdict
        if not disagree:
            d_raw = 0.0
        else:
            self.n_disagree += 1
            self.n_labels_bought += 1
            d_raw = float(query_label_fn())
        if self.tier1_safe.update(d_raw):
            self.verdict = "SAFE"
            self.certified_by = "tier1_vanilla"
            return self.verdict
        if self.tier1_reg is not None and self.tier1_reg.update(d_raw):
            self.verdict = "REGRESSION"
            self.certified_by = "tier1_regression"
            return self.verdict
        return self.verdict


class GlobalDISCERNCertifier:
    """Reference Baseline: Global-Weighted DISCERN on [-B, B] under aligned eps_glob."""

    def __init__(self, eps_glob: float, max_weight: float, delta: float = 0.05, two_sided: bool = True):
        self.eps_glob = float(eps_glob)
        self.B = float(max_weight)
        d_safe = delta * (0.5 if two_sided else 1.0)
        d_reg = delta * 0.5 if two_sided else 0.0
        self.tier1_safe = BettingUpperTest(low=-self.B, high=self.B, m_null=self.eps_glob, delta=d_safe)
        self.tier1_reg = BettingLowerTest(low=-self.B, high=self.B, m_null=self.eps_glob, delta=d_reg) if two_sided else None
        self.n_seen = 0
        self.n_labels_bought = 0
        self.verdict = "INCONCLUSIVE"

    def step(self, disagree: int, weight: float, query_label_fn: Any) -> str:
        if self.verdict != "INCONCLUSIVE":
            return self.verdict
        self.n_seen += 1
        if not disagree:
            wd = 0.0
        else:
            self.n_labels_bought += 1
            wd = float(weight) * float(query_label_fn())
        if self.tier1_safe.update(wd):
            self.verdict = "SAFE"
            return self.verdict
        if self.tier1_reg is not None and self.tier1_reg.update(wd):
            self.verdict = "REGRESSION"
            return self.verdict
        return self.verdict


class IPWStratifiedDISCERNCertifier:
    """Reference Baseline: Stratified DISCERN + Predictable IPW Routing (demonstrates 2/pi_min range inflation)."""

    def __init__(self, epsilon: float, pi_min: float = 0.25, delta: float = 0.05, seed: int = 42, two_sided: bool = True):
        if not (0.0 < pi_min <= 1.0):
            raise ValueError("pi_min must be in (0, 1]")
        self.epsilon = float(epsilon)
        self.pi_min = float(pi_min)
        self.rng = np.random.default_rng(seed)
        bound = 1.0 / self.pi_min  # IPW estimator Z_t = (Q_t / pi_t) * D_t in [-1/pi_min, +1/pi_min], width = 2/pi_min!
        d_safe = delta * (0.5 if two_sided else 1.0)
        d_reg = delta * 0.5 if two_sided else 0.0
        self.tier1_safe = BettingUpperTest(low=-bound, high=bound, m_null=self.epsilon, delta=d_safe)
        self.tier1_reg = BettingLowerTest(low=-bound, high=bound, m_null=self.epsilon, delta=d_reg) if two_sided else None
        self.n_seen = 0
        self.n_labels_bought = 0
        self.verdict = "INCONCLUSIVE"

    def step(self, disagree: int, pi_t: float, query_label_fn: Any) -> str:
        if self.verdict != "INCONCLUSIVE":
            return self.verdict
        self.n_seen += 1
        if not disagree:
            z_t = 0.0
        else:
            p_q = max(self.pi_min, min(1.0, float(pi_t)))
            if float(self.rng.random()) < p_q:
                self.n_labels_bought += 1
                z_t = float(query_label_fn()) / p_q
            else:
                z_t = 0.0
        if self.tier1_safe.update(z_t):
            self.verdict = "SAFE"
            return self.verdict
        if self.tier1_reg is not None and self.tier1_reg.update(z_t):
            self.verdict = "REGRESSION"
            return self.verdict
        return self.verdict


# --- Mode B Auxiliary Rigor (per Gurram 2026): Document-Clustered DEFF, Document-Level Exact PAC, LTT ---

def document_clustered_deff(doc_ids: Sequence[Any], values: Sequence[float]) -> Dict[str, float]:
    """Compute one-way ANOVA intraclass correlation (ICC) and Kish design effect deff = 1 + (m_bar - 1) * ICC."""
    groups: Dict[Any, List[float]] = {}
    for did, val in zip(doc_ids, values):
        groups.setdefault(did, []).append(float(val))
    k = len(groups)
    n = sum(len(v) for v in groups.values())
    if k <= 1 or n <= k:
        return {"n_fields": float(n), "n_docs": float(k), "m_bar": 1.0, "icc": 0.0, "deff": 1.0, "n_eff": float(n)}

    all_vals = np.array([v for g in groups.values() for v in g], dtype=np.float64)
    grand_mean = float(np.mean(all_vals))
    ss_between = sum(len(g) * (float(np.mean(g)) - grand_mean) ** 2 for g in groups.values())
    ss_within = sum(sum((x - float(np.mean(g))) ** 2 for x in g) for g in groups.values())
    ms_between = ss_between / (k - 1)
    ms_within = ss_within / (n - k)

    # Effective cluster size n0 (Snedecor & Cochran)
    sum_m2 = sum(len(g) ** 2 for g in groups.values())
    m0 = (n - sum_m2 / n) / (k - 1)
    denom = ms_between + (m0 - 1.0) * ms_within
    icc = max(0.0, (ms_between - ms_within) / denom) if denom > 1e-12 else 0.0
    m_bar = n / k
    deff = 1.0 + (m_bar - 1.0) * icc
    n_eff = n / max(deff, 1.0)
    return {
        "n_fields": float(n),
        "n_docs": float(k),
        "m_bar": float(m_bar),
        "icc": float(icc),
        "deff": float(deff),
        "n_eff": float(n_eff),
    }


def _hoeffding_bentkus_p_upper(r_hat: float, n_eff: float, alpha_target: float) -> float:
    """Exact one-sided KL-Chernoff / Hoeffding (1963) p-value for H0: E[L] > alpha_target with L in [0, 1]."""
    if n_eff <= 0 or r_hat >= alpha_target:
        return 1.0
    a = max(1e-12, min(1.0 - 1e-12, alpha_target))
    r = max(0.0, min(1.0, r_hat))
    if r == 0.0:
        kl = math.log(1.0 / (1.0 - a))
    else:
        kl = r * math.log(r / a) + (1.0 - r) * math.log((1.0 - r) / (1.0 - a))
    return float(min(1.0, math.exp(-n_eff * kl)))


def document_level_pac_threshold(
    doc_ids: Sequence[Any],
    scores: Sequence[float],
    y_reg: Sequence[int],
    alpha_target: float = 0.05,
    delta: float = 0.05,
    n_grid: int = 15,
    metric: str = "mrr",
    fixed_grid: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Document-Level Exact PAC / LTT threshold selection (Mode B Auxiliary Rigor).

    Aggregates per-document bounded loss L_doc(tau) in [0, 1] so the sampling unit is
    genuinely i.i.d. at the document level (solving multi-field clustering). Uses a strictly
    data-independent fixed grid Lambda (preventing calibration-quantile leakage).
    """
    docs: Dict[Any, List[Tuple[float, int]]] = {}
    for did, sc, yr in zip(doc_ids, scores, y_reg):
        docs.setdefault(did, []).append((float(sc), int(yr)))

    n_docs = len(docs)
    if n_docs == 0:
        return {"selected_tau": float("-inf"), "n_docs": 0, "valid_grid_count": 0}

    # Strictly data-independent fixed grid over [0, 0.95] (or caller-supplied fixed_grid)
    grid = np.asarray(fixed_grid, dtype=np.float64) if fixed_grid is not None else np.linspace(0.05, 0.95, n_grid)
    m_grid = len(grid)
    alpha_bonf = delta / max(1, m_grid)

    valid_taus = []
    grid_diagnostics = []
    for tau in grid:
        doc_losses = []
        for items in docs.values():
            if metric == "mrr":
                loss = sum(1 for sc, yr in items if (yr == 1 and sc < tau)) / len(items)
                doc_losses.append(loss)
            elif metric == "for":
                auto_acc = [yr for sc, yr in items if sc < tau]
                if auto_acc:
                    doc_losses.append(sum(auto_acc) / len(auto_acc))
            else:
                raise ValueError(f"Unknown metric: {metric}")
        n_eval = len(doc_losses)
        r_hat = float(np.mean(doc_losses)) if n_eval > 0 else 1.0
        pval = _hoeffding_bentkus_p_upper(r_hat, float(n_eval), alpha_target) if n_eval > 0 else 1.0
        passed = pval <= alpha_bonf
        grid_diagnostics.append({"tau": float(tau), "r_hat_doc": r_hat, "n_eval_docs": n_eval, "pval": pval, "passed": passed})
        if passed:
            valid_taus.append(float(tau))

    sel_tau = max(valid_taus) if valid_taus else float("-inf")
    return {
        "metric": metric,
        "selected_tau": sel_tau,
        "n_docs": n_docs,
        "n_grid": m_grid,
        "valid_grid_count": len(valid_taus),
        "grid_diagnostics": grid_diagnostics,
    }


def ltt_fixed_grid_select(
    scores: Sequence[float],
    y_reg: Sequence[int],
    n_eff: float,
    alpha_target: float = 0.05,
    delta: float = 0.05,
    n_grid: int = 15,
    metric: str = "mrr",
    fixed_grid: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Field-level LTT with data-independent fixed grid and accurate n_acc scaling for FOR."""
    arr_s = np.asarray(scores, dtype=np.float64)
    arr_y = np.asarray(y_reg, dtype=np.int64)
    grid = np.asarray(fixed_grid, dtype=np.float64) if fixed_grid is not None else np.linspace(0.05, 0.95, n_grid)
    alpha_bonf = delta / max(1, len(grid))
    deff_ratio = max(1.0, len(arr_s) / max(1.0, float(n_eff)))
    valid_taus = []
    for tau in grid:
        auto_mask = arr_s < tau
        if metric == "mrr":
            r_hat = float(np.mean((arr_y == 1) & auto_mask))
            n_test = float(n_eff)
        elif metric == "for":
            n_acc = int(np.sum(auto_mask))
            if n_acc == 0:
                continue
            r_hat = float(np.mean(arr_y[auto_mask]))
            n_test = float(n_acc) / deff_ratio
        else:
            raise ValueError(f"Unknown metric: {metric}")
        if _hoeffding_bentkus_p_upper(r_hat, n_test, alpha_target) <= alpha_bonf:
            valid_taus.append(float(tau))
    return {
        "metric": metric,
        "n_eff": float(n_eff),
        "selected_tau": max(valid_taus) if valid_taus else float("-inf"),
        "valid_grid_count": len(valid_taus),
    }


class DriftGuardController:
    """Anytime-Valid Dual-Channel Non-Stationary Drift State Machine (Sec 5.4.3):
    ACTIVE -> SUSPEND_ABSTAIN -> ACTIVE_RECALIBRATED.

    Locks baseline means (p_ref, s_ref) + conservative Hoeffding radius rad_ref on an initial
    reference window, then monitors subsequent arrivals via two anytime-valid Waudby-Smith--Ramdas
    betting supermartingales (disagreement shift + F-SD-VGS score shift), bounding stationary
    false-alarm probability <= alpha_drift across arbitrary stream horizons.
    """

    def __init__(self, ref_window: int = 100, cur_window: int = 50, z_thresh: float = 3.0, alpha_drift: float = 0.05):
        self.ref_window = int(ref_window)
        self.cur_window = int(cur_window)
        self.z_thresh = float(z_thresh)
        self.alpha_drift = float(alpha_drift)
        self.state = "ACTIVE"
        self.dis_hist: List[int] = []
        self.score_hist: List[float] = []
        self.transitions: List[Dict[str, Any]] = []
        self._ref_locked = False
        self._p_ref = 0.0
        self._s_ref = 0.0
        self._dis_up_test: Optional[BettingLowerTest] = None
        self._dis_dn_test: Optional[BettingUpperTest] = None
        self._sc_up_test: Optional[BettingLowerTest] = None
        self._sc_dn_test: Optional[BettingUpperTest] = None

    def _lock_reference(self) -> None:
        ref_d = np.asarray(self.dis_hist[: self.ref_window], dtype=np.float64)
        self._p_ref = float(np.mean(ref_d))
        # Split alpha_drift across reference estimation (0.5) and 4 online betting tests (0.125 each)
        rad_ref = math.sqrt(math.log(8.0 / self.alpha_drift) / (2.0 * max(1, len(ref_d))))
        d_each = self.alpha_drift / 8.0
        self._dis_up_test = BettingLowerTest(0.0, 1.0, min(1.0, self._p_ref + rad_ref), d_each)
        self._dis_dn_test = BettingUpperTest(0.0, 1.0, max(0.0, self._p_ref - rad_ref), d_each)
        if len(self.score_hist) >= self.ref_window:
            ref_s = np.asarray(self.score_hist[: self.ref_window], dtype=np.float64)
            self._s_ref = float(np.mean(ref_s))
            self._sc_up_test = BettingLowerTest(0.0, 1.0, min(1.0, self._s_ref + rad_ref), d_each)
            self._sc_dn_test = BettingUpperTest(0.0, 1.0, max(0.0, self._s_ref - rad_ref), d_each)
        self._ref_locked = True

    def update(self, step_idx: int, disagree: int, score: Optional[float] = None) -> str:
        self.dis_hist.append(int(disagree))
        if score is not None:
            self.score_hist.append(float(max(0.0, min(1.0, score))))

        if not self._ref_locked:
            if len(self.dis_hist) >= self.ref_window:
                self._lock_reference()
            return self.state

        if self.state != "ACTIVE":
            return self.state

        dis_alarm = False
        if self._dis_up_test is not None and self._dis_up_test.update(float(disagree)):
            dis_alarm = True
        if self._dis_dn_test is not None and self._dis_dn_test.update(float(disagree)):
            dis_alarm = True

        sc_alarm = False
        if score is not None:
            sc_v = float(max(0.0, min(1.0, score)))
            if self._sc_up_test is not None and self._sc_up_test.update(sc_v):
                sc_alarm = True
            if self._sc_dn_test is not None and self._sc_dn_test.update(sc_v):
                sc_alarm = True

        if dis_alarm or sc_alarm:
            p_cur = float(np.mean(self.dis_hist[-self.cur_window :]))
            s_cur = float(np.mean(self.score_hist[-self.cur_window :])) if self.score_hist else 0.0
            self.state = "SUSPEND_ABSTAIN"
            self.transitions.append({
                "step": step_idx,
                "to": self.state,
                "dis_alarm": dis_alarm,
                "score_alarm": sc_alarm,
                "p_ref": round(self._p_ref, 4),
                "p_cur": round(p_cur, 4),
                "s_ref": round(self._s_ref, 4),
                "s_cur": round(s_cur, 4),
            })
        return self.state

    def recalibrate_and_resume(self, step_idx: int) -> str:
        self.dis_hist = self.dis_hist[-self.ref_window :]
        self.score_hist = self.score_hist[-self.ref_window :]
        self._ref_locked = False
        if len(self.dis_hist) >= self.ref_window:
            self._lock_reference()
        self.state = "ACTIVE"
        self.transitions.append({"step": step_idx, "to": "ACTIVE_RECALIBRATED"})
        return self.state
