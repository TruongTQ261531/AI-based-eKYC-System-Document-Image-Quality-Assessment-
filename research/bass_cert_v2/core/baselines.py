"""Fair Ranking Baselines for BASS-Cert V2 (Sec 10.4 & 21.12 — Zero Strawman Baselines).

Implements all 11 mandatory ranking comparators on identical splits, GT, and caches:
  1. Random
  2. Raw Confidence Diff (conf_f - conf_g)
  3. MaxP (1 - conf_g)
  4. DeepGini (Feng et al., ISSTA 2020)
  5. Token/Word Entropy
  6. Word-Level Temperature Scaling (Slossberg et al., ECCVW 2022, fitted strictly on Dev)
  7. Naive Perturbation Stability / J-CODH (H_f * (1 - H_g))
  8. ECDF-Only Perturbation (Dev-fitted ECDF diff)
  9. V1 Asymmetric Band-Pass S_BP ((H_f^leg - H_f^deg) * (1 - H_g^leg))
 10. RiskBlend-Adapted Proxy (Srinivasan & Raphael 2026, explicitly tagged SUPERVISED_DEV_LABELED)
 11. Auxiliary-OCR Disagreement Proxy (LOCUS/DocOCR-Eval-inspired 3rd-engine NED contrast)
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import minimize_scalar

from .sd_vgs import normalized_edit_distance


def _clip_prob(p: float, eps: float = 1e-6) -> float:
    return float(max(eps, min(1.0 - eps, float(p))))


def _logit(p: float) -> float:
    pc = _clip_prob(p)
    return math.log(pc / (1.0 - pc))


def _sigmoid(z: float) -> float:
    if z >= 0:
        ez = math.exp(-min(z, 60.0))
        return 1.0 / (1.0 + ez)
    ez = math.exp(max(z, -60.0))
    return ez / (1.0 + ez)


def random_scores(n: int, seed: int = 20261216) -> List[float]:
    rng = np.random.default_rng(seed)
    return [float(x) for x in rng.random(n)]


def raw_conf_diff_scores(conf_f: Sequence[float], conf_g: Sequence[float]) -> List[float]:
    return [float(cf) - float(cg) for cf, cg in zip(conf_f, conf_g)]


def maxp_scores(conf_g: Sequence[float]) -> List[float]:
    return [1.0 - float(cg) for cg in conf_g]


def deepgini_scores(conf_g: Sequence[float], conf_f: Optional[Sequence[float]] = None) -> List[float]:
    """DeepGini impurity (Feng et al. ISSTA 2020). Higher uncertainty in g => higher regression priority."""
    out = []
    for i, cg in enumerate(conf_g):
        pg = _clip_prob(cg)
        gini_g = 1.0 - (pg * pg + (1.0 - pg) * (1.0 - pg))
        if conf_f is not None:
            pf = _clip_prob(conf_f[i])
            gini_f = 1.0 - (pf * pf + (1.0 - pf) * (1.0 - pf))
            out.append(float(gini_g - gini_f))
        else:
            out.append(float(gini_g))
    return out


def token_entropy_scores(conf_g: Sequence[float], conf_f: Optional[Sequence[float]] = None) -> List[float]:
    """Binary / word confidence Shannon entropy (higher uncertainty in g => higher regression priority)."""
    def _ent(p: float) -> float:
        pc = _clip_prob(p)
        return -(pc * math.log(pc) + (1.0 - pc) * math.log(1.0 - pc))

    out = []
    for i, cg in enumerate(conf_g):
        eg = _ent(cg)
        if conf_f is not None:
            out.append(float(eg - _ent(conf_f[i])))
        else:
            out.append(float(eg))
    return out


def fit_word_temperature(confs_dev: Sequence[float], correct_dev: Sequence[int]) -> float:
    """Fit scalar temperature T > 0 minimizing word-level NLL strictly on Dev split (Slossberg 2022)."""
    if len(confs_dev) < 5:
        return 1.0
    logits = np.array([_logit(c) for c in confs_dev], dtype=np.float64)
    y = np.array([int(v) for v in correct_dev], dtype=np.float64)

    def nll(log_t: float) -> float:
        t = math.exp(log_t)
        z = np.clip(logits / t, -40.0, 40.0)
        p = 1.0 / (1.0 + np.exp(-z))
        p = np.clip(p, 1e-7, 1.0 - 1e-7)
        return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    res = minimize_scalar(nll, bounds=(-2.5, 3.0), method="bounded")
    return float(math.exp(res.x)) if res.success else 1.0


def word_temp_scaling_scores(
    conf_f: Sequence[float],
    conf_g: Sequence[float],
    temp_f: float,
    temp_g: float,
) -> List[float]:
    """Calibrated confidence difference P_TS(f correct) - P_TS(g correct) using Dev-fitted temperatures."""
    out = []
    for cf, cg in zip(conf_f, conf_g):
        pf = _sigmoid(_logit(cf) / max(temp_f, 1e-3))
        pg = _sigmoid(_logit(cg) / max(temp_g, 1e-3))
        out.append(float(pf - pg))
    return out


def naive_perturbation_scores(h_f_leg: Sequence[float], h_g_leg: Sequence[float]) -> List[float]:
    """Naive Perturbation / J-CODH baseline: H_f * (1 - H_g)."""
    return [float(hf) * (1.0 - float(hg)) for hf, hg in zip(h_f_leg, h_g_leg)]


def ecdf_only_scores(
    h_f_dev: Sequence[float],
    h_g_dev: Sequence[float],
    h_f_eval: Sequence[float],
    h_g_eval: Sequence[float],
) -> List[float]:
    """Dev-fitted ECDF difference F_f^dev(H_f) - F_g^dev(H_g) (strictly zero target leakage)."""
    sf = np.sort(np.asarray(h_f_dev, dtype=np.float64))
    sg = np.sort(np.asarray(h_g_dev, dtype=np.float64))
    if sf.size == 0 or sg.size == 0:
        return [float(a) - float(b) for a, b in zip(h_f_eval, h_g_eval)]
    ef = np.searchsorted(sf, np.asarray(h_f_eval, dtype=np.float64), side="right") / sf.size
    eg = np.searchsorted(sg, np.asarray(h_g_eval, dtype=np.float64), side="right") / sg.size
    return [float(a - b) for a, b in zip(ef, eg)]


def v1_asymmetric_s_bp_scores(
    h_f_leg: Sequence[float],
    h_f_deg: Sequence[float],
    h_g_leg: Sequence[float],
) -> List[float]:
    """V1 Asymmetric Band-Pass formula: (H_f^leg - H_f^deg) * (1 - H_g^leg)."""
    return [float(fl - fd) * (1.0 - float(gl)) for fl, fd, gl in zip(h_f_leg, h_f_deg, h_g_leg)]


def fit_and_score_riskblend_proxy(
    dev_rows: Sequence[Dict[str, Any]],
    eval_rows: Sequence[Dict[str, Any]],
    l2_reg: float = 1.0,
) -> Dict[str, Any]:
    """RiskBlend-Adapted Supervised Proxy (Srinivasan & Raphael 2026).

    EXPLICITLY TAGGED AS `SUPERVISED_DEV_LABELED` (uses y_reg labels on Dev split only!).
    Uses L2-regularized logistic regression via scipy.optimize.minimize (zero sklearn dependency).
    """
    from scipy.optimize import minimize

    def _featurize(rows: Sequence[Dict[str, Any]]) -> np.ndarray:
        feats = []
        for r in rows:
            cf = float(r.get("conf_f", 0.5))
            cg = float(r.get("conf_g", 0.5))
            pf = str(r.get("pred_f", ""))
            pg = str(r.get("pred_g", ""))
            ned = normalized_edit_distance(pf, pg)
            cell = tuple(r.get("cell", (1, 1)))
            feats.append([
                cf,
                cg,
                cf - cg,
                ned,
                math.log1p(len(pf)),
                math.log1p(len(pg)),
                1.0 if cell == (1, 0) else 0.0,
                1.0 if cell == (0, 1) else 0.0,
                1.0 if cell == (0, 0) else 0.0,
            ])
        return np.asarray(feats, dtype=np.float64)

    X_dev = _featurize(dev_rows)
    y_dev = np.asarray([int(r["y_reg"]) for r in dev_rows], dtype=np.float64)
    X_eval = _featurize(eval_rows)

    if len(dev_rows) < 10 or np.sum(y_dev) == 0 or np.sum(y_dev) == len(y_dev):
        return {
            "tag": "SUPERVISED_DEV_LABELED",
            "scores": raw_conf_diff_scores(
                [r.get("conf_f", 0.5) for r in eval_rows],
                [r.get("conf_g", 0.5) for r in eval_rows],
            ),
            "fitted": False,
        }

    mu = np.mean(X_dev, axis=0)
    sd = np.where(np.std(X_dev, axis=0) > 1e-6, np.std(X_dev, axis=0), 1.0)
    Z_dev = (X_dev - mu) / sd
    Z_eval = (X_eval - mu) / sd
    Z_dev_b = np.hstack([Z_dev, np.ones((Z_dev.shape[0], 1))])
    Z_eval_b = np.hstack([Z_eval, np.ones((Z_eval.shape[0], 1))])

    def loss_and_grad(w: np.ndarray) -> Tuple[float, np.ndarray]:
        z = np.clip(Z_dev_b @ w, -35.0, 35.0)
        p = 1.0 / (1.0 + np.exp(-z))
        nll = -np.mean(y_dev * np.log(np.clip(p, 1e-7, 1.0)) + (1.0 - y_dev) * np.log(np.clip(1.0 - p, 1e-7, 1.0)))
        reg = 0.5 * l2_reg * float(np.sum(w[:-1] ** 2)) / len(y_dev)
        grad = (Z_dev_b.T @ (p - y_dev)) / len(y_dev)
        grad[:-1] += (l2_reg / len(y_dev)) * w[:-1]
        return float(nll + reg), grad

    res = minimize(loss_and_grad, np.zeros(Z_dev_b.shape[1]), jac=True, method="BFGS")
    w_opt = res.x
    logits_eval = np.clip(Z_eval_b @ w_opt, -35.0, 35.0)
    probs_eval = 1.0 / (1.0 + np.exp(-logits_eval))
    return {
        "tag": "SUPERVISED_DEV_LABELED",
        "scores": [float(x) for x in probs_eval],
        "fitted": bool(res.success),
    }


def auxiliary_ocr_proxy_scores(
    preds_f: Sequence[str],
    preds_g: Sequence[str],
    preds_aux: Sequence[str],
) -> List[float]:
    """LOCUS/DocOCR-Eval-inspired 3rd-engine proxy: NED(g, aux) - NED(f, aux)."""
    return [
        float(normalized_edit_distance(pg, pa) - normalized_edit_distance(pf, pa))
        for pf, pg, pa in zip(preds_f, preds_g, preds_aux)
    ]
