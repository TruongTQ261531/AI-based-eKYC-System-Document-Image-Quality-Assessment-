"""Counterfactual Optical Degradation Headroom (AB-CODH), Unlabeled Agreed-Anchor
Headroom Alignment (UAHA), and Differential Optical Headroom (Delta-CODH).

Strictly ground-truth-free at runtime: operates solely on rectified document images,
detected/cropped field images, and black-box OCR recognizer outputs.
"""
from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from collections import defaultdict
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata


AXES = ("blur", "scale", "contrast")


def sha256_str(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def norm_text(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(s)).strip().split())


def edit_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if la == 0:
        return lb
    if lb == 0:
        return la
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * lb
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[lb]


def ned(a: str, b: str) -> float:
    m = max(len(a), len(b))
    return 0.0 if m == 0 else edit_distance(a, b) / m


# ---------------------------------------------------------------------------
# 1. Scale-normalized capture-physics degradation operators (tau in [0, 1])
# ---------------------------------------------------------------------------

def op_blur(crop: np.ndarray, tau: float) -> np.ndarray:
    """Stroke-normalized Gaussian defocus PSF: sigma = max(0.3, 0.42 * tau * h)."""
    if tau <= 0.0:
        return crop
    h = crop.shape[0]
    sigma = max(0.3, 0.42 * float(tau) * h)
    return cv2.GaussianBlur(crop, (0, 0), sigmaX=sigma, sigmaY=sigma)


def op_blur_raw_px(crop: np.ndarray, tau: float) -> np.ndarray:
    """Unnormalized fixed-pixel blur ablation: sigma = max(0.3, 14.0 * tau) px."""
    if tau <= 0.0:
        return crop
    sigma = max(0.3, 14.0 * float(tau))
    return cv2.GaussianBlur(crop, (0, 0), sigmaX=sigma, sigmaY=sigma)


def op_scale(crop: np.ndarray, tau: float) -> np.ndarray:
    """Spatial resolution attenuation: s = 1 / (1 + 5.5 * tau), area down + linear up."""
    if tau <= 0.0:
        return crop
    h, w = crop.shape[:2]
    scale = 1.0 / (1.0 + 5.5 * float(tau))
    nh = max(3, int(round(h * scale)))
    nw = max(4, int(round(w * scale)))
    small = cv2.resize(crop, (nw, nh), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def op_contrast(crop: np.ndarray, tau: float) -> np.ndarray:
    """Glare & illumination washout toward highlight-shifted local mean."""
    if tau <= 0.0:
        return crop
    alpha = min(0.97, 0.97 * float(tau))
    arr = crop.astype(np.float32)
    mean_val = arr.mean(axis=(0, 1), keepdims=True)
    target = 0.65 * mean_val + 0.35 * 245.0
    out = (1.0 - alpha) * arr + alpha * target
    return np.clip(out, 0.0, 255.0).astype(np.uint8)


OP_FNS: Dict[str, Callable[[np.ndarray, float], np.ndarray]] = {
    "blur": op_blur,
    "scale": op_scale,
    "contrast": op_contrast,
}


# ---------------------------------------------------------------------------
# 2. Orthogonal boundary probes & baseline feature/view generators
# ---------------------------------------------------------------------------

def make_boundary_probes(warped: np.ndarray, box: Tuple[int, int, int, int]) -> List[np.ndarray]:
    """Four deterministic boundary dilation/erosion/shift probes on rectified image."""
    ix0, iy0, ix1, iy1 = box
    bh = max(4.0, float(iy1 - iy0))
    H, W = warped.shape[:2]
    deltas = (
        (-0.25 * bh, 0.0, 0.25 * bh, 0.0),          # horizontal expand (truncation check)
        (-0.15 * bh, -0.15 * bh, 0.15 * bh, 0.15 * bh),  # isotropic expand
        (0.08 * bh, 0.06 * bh, -0.08 * bh, -0.06 * bh),  # mild erode
        (0.12 * bh, 0.0, 0.12 * bh, 0.0),           # horizontal shift
    )
    out = []
    base = warped[iy0:iy1, ix0:ix1].copy()
    for dx0, dy0, dx1, dy1 in deltas:
        nx0 = max(0, int(round(ix0 + dx0)))
        ny0 = max(0, int(round(iy0 + dy0)))
        nx1 = min(W, int(round(ix1 + dx1)))
        ny1 = min(H, int(round(iy1 + dy1)))
        if nx1 - nx0 >= 8 and ny1 - ny0 >= 6:
            out.append(warped[ny0:ny1, nx0:nx1].copy())
        else:
            out.append(base.copy())
    return out


def make_fixed_tta_views(crop: np.ndarray) -> List[np.ndarray]:
    """Fixed mild perturbation suite (GRC/DCF/Archibald baseline): 5 views."""
    h, w = crop.shape[:2]
    M1 = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), 2.0, 1.0)
    M2 = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), -2.0, 1.0)
    s = cv2.resize(crop, (max(4, int(w * 0.78)), max(4, int(h * 0.78))), interpolation=cv2.INTER_AREA)
    return [
        cv2.GaussianBlur(crop, (0, 0), sigmaX=max(0.5, 0.04 * h)),
        np.clip(crop.astype(np.float32) * 0.85 + 22.0, 0, 255).astype(np.uint8),
        cv2.warpAffine(crop, M1, (w, h), borderMode=cv2.BORDER_REPLICATE),
        cv2.warpAffine(crop, M2, (w, h), borderMode=cv2.BORDER_REPLICATE),
        cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR),
    ]


def local_visual_features(crop: np.ndarray) -> Dict[str, float]:
    """Local no-reference visual DIQA descriptors (CG-DIQA/Shemiakina/sharpness baselines)."""
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) if crop.ndim == 3 else crop
    h, w = gray.shape
    lap = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    tenengrad = float(np.mean(gx * gx + gy * gy))
    p5, p95 = float(np.percentile(gray, 5)), float(np.percentile(gray, 95))
    return {
        "crop_h": float(h),
        "crop_w": float(w),
        "lap_var": lap,
        "tenengrad": tenengrad,
        "rms_contrast": float(gray.std()),
        "michelson": float((p95 - p5) / max(1.0, p95 + p5)),
        "brightness": float(gray.mean()),
    }


# ---------------------------------------------------------------------------
# 3. Algorithm 1: Vectorized AB-CODH (+ step-depth snapshots for free ablation)
# ---------------------------------------------------------------------------

def ab_codh_batch(
    crops: Sequence[np.ndarray],
    batch_fn: Callable[[List[np.ndarray]], List[Tuple[str, float]]],
    n_steps: int = 4,
    axes: Sequence[str] = AXES,
    op_map: Optional[Dict[str, Callable[[np.ndarray, float], np.ndarray]]] = None,
    base_outputs: Optional[List[Tuple[str, float]]] = None,
    canonical_fn: Callable[[str], str] = norm_text,
) -> Dict[str, object]:
    """Compute vectorized Adaptive Bisection CODH across N crops.

    Also records step-1..step-n_steps snapshots AND discrete (uninterpolated)
    bracket midpoints for zero-extra-cost ablations.
    """
    n = len(crops)
    ops = op_map or OP_FNS
    base_outs = base_outputs if base_outputs is not None else batch_fn(list(crops))
    base_raw = [t for t, _ in base_outs]
    base_can = [canonical_fn(t) for t in base_raw]
    base_confs = [float(c) for _, c in base_outs]
    active = np.array([bool(t) for t in base_can], dtype=bool)

    axis_interp: Dict[str, np.ndarray] = {}
    axis_discrete: Dict[str, np.ndarray] = {}
    step_snapshots: Dict[int, Dict[str, np.ndarray]] = {s: {} for s in range(1, n_steps + 1)}
    total_probes = 0

    for ax in axes:
        op = ops[ax]
        lo = np.zeros(n, dtype=float)
        hi = np.ones(n, dtype=float)
        hi_ned = np.ones(n, dtype=float)
        for step in range(1, n_steps + 1):
            mids = 0.5 * (lo + hi)
            idxs = np.where(active)[0]
            if len(idxs) > 0:
                probe_crops = [op(crops[i], float(mids[i])) for i in idxs]
                total_probes += len(probe_crops)
                outs = batch_fn(probe_crops)
                for i, (ptxt, _) in zip(idxs, outs):
                    pcan = canonical_fn(ptxt)
                    if pcan == base_can[i]:
                        lo[i] = mids[i]
                    else:
                        hi[i] = mids[i]
                        hi_ned[i] = ned(base_can[i], pcan)
            step_snapshots[step][ax] = np.where(active, lo + (hi - lo) * (1.0 - hi_ned), 0.0)
        axis_interp[ax] = step_snapshots[n_steps][ax]
        axis_discrete[ax] = np.where(active, 0.5 * (lo + hi), 0.0)

    mean_h = np.mean([axis_interp[ax] for ax in axes], axis=0)
    mean_disc = np.mean([axis_discrete[ax] for ax in axes], axis=0)
    step_means = {s: np.mean([step_snapshots[s][ax] for ax in axes], axis=0) for s in range(1, n_steps + 1)}

    return {
        "base_txts": base_raw,
        "base_confs": base_confs,
        "h_opt": mean_h,
        "h_opt_discrete": mean_disc,
        "axes": axis_interp,
        "step_means": step_means,
        "probes_per_field": float(total_probes / max(1, n)),
    }


def score_probe_group(
    base_txts: Sequence[str],
    probe_outputs: Sequence[Sequence[Tuple[str, float]]],
    canonical_fn: Callable[[str], str] = norm_text,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute (exact_consistency, mean_edit_similarity) for a list of probe lists."""
    exact, sim = [], []
    for bt, plist in zip(base_txts, probe_outputs):
        bc = canonical_fn(bt)
        if not bc or not plist:
            exact.append(0.0)
            sim.append(0.0)
            continue
        pcs = [canonical_fn(pt) for pt, _ in plist]
        exact.append(float(np.mean([p == bc for p in pcs])))
        sim.append(float(np.mean([1.0 - ned(bc, p) for p in pcs])))
    return np.asarray(exact, dtype=float), np.asarray(sim, dtype=float)


def make_null_canvas(crop: np.ndarray) -> np.ndarray:
    """Zero-information semantic-destroying canvas: flat spatial mean RGB (tau -> inf limit)."""
    mean_rgb = np.round(crop.mean(axis=(0, 1), keepdims=True)).astype(np.uint8)
    return np.broadcast_to(mean_rgb, crop.shape).copy()


def null_anchor_scores(
    base_txts: Sequence[str],
    null_outputs: Sequence[Tuple[str, float]],
    raw_scores: Sequence[float],
    canonical_fn: Callable[[str], str] = norm_text,
    mode: str = "binary",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Apply Semantic-Destroying Null-Canvas Falsification (NA-CODH).

    mode="binary" (v2.0 default): exact-match gate I[f(x) != f(mean(x)*1)] * H(x; f),
      preventing accidental soft-overlap penalties on clean studio text.
    mode="soft_ned" (ablation): NED(f(x), f(mean(x)*1)) * H(x; f).
    Returns (anchored_scores, null_ned_vec, exact_fixed_point_flags).
    """
    raw = np.asarray(raw_scores, dtype=float)
    neds = np.zeros(len(raw), dtype=float)
    fps = np.zeros(len(raw), dtype=int)
    for i, (bt, (nt, _)) in enumerate(zip(base_txts, null_outputs)):
        bc = canonical_fn(bt)
        nc = canonical_fn(nt)
        if not bc:
            neds[i] = 0.0
            fps[i] = 0
        else:
            neds[i] = float(ned(bc, nc))
            fps[i] = int(bc == nc)
    if mode == "binary":
        return raw * np.where(fps == 1, 0.0, 1.0), neds, fps
    return raw * neds, neds, fps


def codh_plus(h_opt: np.ndarray, h_bnd: np.ndarray, lam: float = 0.25) -> np.ndarray:
    return (1.0 - lam) * np.asarray(h_opt, dtype=float) + lam * np.asarray(h_bnd, dtype=float)


def unlabeled_ecdf_hybrid(s_codh: np.ndarray, s_conf: np.ndarray) -> np.ndarray:
    """Zero-training, scale-invariant empirical-CDF fusion (batch/transductive mode)."""
    a = np.asarray(s_codh, dtype=float)
    b = np.asarray(s_conf, dtype=float)
    from scipy.stats import rankdata

    if len(a) == 0:
        return a.copy()
    return 0.5 * (rankdata(a, method="average") / len(a)) + 0.5 * (rankdata(b, method="average") / len(b))


def streaming_ecdf_hybrid(
    ref_codh: np.ndarray,
    ref_conf: np.ndarray,
    eval_codh: np.ndarray,
    eval_conf: np.ndarray,
) -> np.ndarray:
    """Strictly non-transductive single-capture streaming ECDF fusion fitted ONLY on unlabeled reference stream."""
    ra = np.sort(np.asarray(ref_codh, dtype=float))
    rb = np.sort(np.asarray(ref_conf, dtype=float))
    ea = np.asarray(eval_codh, dtype=float)
    eb = np.asarray(eval_conf, dtype=float)
    if len(ra) == 0 or len(rb) == 0:
        return 0.5 * ea + 0.5 * eb
    # Mid-rank empirical CDF evaluated at each streaming point against frozen unlabeled reference
    fa = 0.5 * (np.searchsorted(ra, ea, side="left") + np.searchsorted(ra, ea, side="right")) / len(ra)
    fb = 0.5 * (np.searchsorted(rb, eb, side="left") + np.searchsorted(rb, eb, side="right")) / len(rb)
    return 0.5 * fa + 0.5 * fb


# ---------------------------------------------------------------------------
# 4. Algorithm 2 (UAHA) & Algorithm 3 (Delta-CODH)
# ---------------------------------------------------------------------------

def fit_risk_threshold(scores: np.ndarray, y_correct: np.ndarray, alpha: float, min_accept: int = 15) -> float:
    """Smallest threshold achieving empirical accepted error risk <= alpha (with >= min_accept).

    Returns +inf when infeasible on calibration data so downstream transfer never leaks above-DEV samples.
    """
    s = np.asarray(scores, dtype=float)
    y = np.asarray(y_correct, dtype=int)
    best = float("inf")
    for cand in sorted(set(s.tolist())):
        mask = s >= cand
        if int(mask.sum()) >= min_accept and float(np.mean(1 - y[mask])) <= alpha:
            best = float(cand)
            break
    return best


def uaha_transfer_threshold(
    src_tau: float,
    src_unlabeled_scores: np.ndarray,
    tgt_unlabeled_scores: np.ndarray,
    agreed_mask: np.ndarray,
) -> float:
    """Unlabeled Agreed-Anchor Headroom Alignment (UAHA).

    Maps src_tau to the target scale exclusively via unlabeled agreed predictions
    (pred_src == pred_tgt != empty). Abstains (+inf) when source threshold is infeasible.
    """
    if not math.isfinite(src_tau):
        return float("inf")
    ag = np.asarray(agreed_mask, dtype=bool)
    s_u = np.asarray(src_unlabeled_scores, dtype=float)
    t_u = np.asarray(tgt_unlabeled_scores, dtype=float)
    if int(ag.sum()) < 5:
        p = float(np.mean(s_u < src_tau))
        if p >= 1.0 - 1e-12:
            return float("inf")
        return float(np.quantile(t_u, min(1.0, max(0.0, p))))
    p_anchor = float(np.mean(s_u[ag] < src_tau))
    if p_anchor >= 1.0 - 1e-12:
        return float("inf")
    return float(np.quantile(t_u[ag], min(1.0, max(0.0, p_anchor))))


def uqmt_transfer_threshold(
    src_tau: float,
    src_unlabeled_scores: np.ndarray,
    tgt_unlabeled_scores: np.ndarray,
) -> float:
    """Baseline: Unlabeled Quantile-Matched Transfer (forces Cov_tgt == Cov_src)."""
    if not math.isfinite(src_tau):
        return float("inf")
    s_u = np.asarray(src_unlabeled_scores, dtype=float)
    t_u = np.asarray(tgt_unlabeled_scores, dtype=float)
    p = float(np.mean(s_u < src_tau))
    if p >= 1.0 - 1e-12:
        return float("inf")
    return float(np.quantile(t_u, min(1.0, max(0.0, p))))


def capability_drop_circuit_breaker(
    src_unlabeled_headroom: np.ndarray,
    tgt_unlabeled_headroom: np.ndarray,
    min_delta: float = -0.02,
) -> Dict[str, float]:
    """Zero-label Capability-Drop Circuit-Breaker based on mean physical headroom shift.

    Halts blind zero-label threshold transfer (halted=1) whenever mean physical headroom
    drops below min_delta, preventing Agreed-Anchor Capacity-Bias risk blow-up.
    """
    s = np.asarray(src_unlabeled_headroom, dtype=float)
    t = np.asarray(tgt_unlabeled_headroom, dtype=float)
    delta_mean = float(np.mean(t) - np.mean(s))
    return {"delta_mean_h": delta_mean, "halted": int(delta_mean < float(min_delta))}


def j_codh_triage_score(src_scores: np.ndarray, tgt_scores: np.ndarray) -> np.ndarray:
    """Zero-parameter 2D Joint Headroom Regression Triage (J-CODH) for 3-way {C->E, E->C, E->E'} queues.

    Approximates P(Y_old=1, Y_new=0 | x) ~ H_old(x) * (1 - H_new(x)), simultaneously suppressing
    true recoveries (E->C: low H_old, high H_new) and double-failures (E->E': low H_old, low H_new).
    """
    s = np.clip(np.asarray(src_scores, dtype=float), 0.0, 1.0)
    t = np.clip(np.asarray(tgt_scores, dtype=float), 0.0, 1.0)
    return s * (1.0 - t)


def delta_codh_scores(
    src_scores: np.ndarray,
    tgt_scores: np.ndarray,
    agreed_mask: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Raw and Agreed-Anchor-Centered Differential Physical Headroom (higher => regression C->E)."""
    s = np.asarray(src_scores, dtype=float)
    t = np.asarray(tgt_scores, dtype=float)
    ag = np.asarray(agreed_mask, dtype=bool)
    raw = s - t
    cap_shift = float(np.median(t[ag] - s[ag])) if int(ag.sum()) >= 5 else 0.0
    centered = raw + cap_shift
    return raw, centered, cap_shift


# ---------------------------------------------------------------------------
# 5. Strong Supervised Comparator: MSCE/ExtractConf-style L2 Logistic + Stump Boost
# ---------------------------------------------------------------------------

def build_msce_features(record_list: Sequence[dict], reader_name: str) -> np.ndarray:
    """Feature vector for supervised MSCE/ExtractConf-style baseline (strictly runtime features)."""
    rows = []
    for r in record_list:
        rd = r["readers"][reader_name]
        pred = rd["pred"]
        nch = len(pred)
        dig_ratio = (sum(c.isdigit() for c in pred) / nch) if nch > 0 else 0.0
        rows.append([
            float(rd["conf"]),
            math.log1p(max(0.0, float(r["lap_var"]))),
            math.log1p(max(0.0, float(r["tenengrad"]))),
            float(r["crop_h"]),
            float(r["rms_contrast"]),
            float(r["michelson"]),
            float(r.get("mobilenet_clean", 0.5)),
            float(nch),
            float(dig_ratio),
            1.0 if nch > 0 else 0.0,
        ])
    return np.asarray(rows, dtype=float)


class L2LogisticCalibrator:
    """Pure NumPy/SciPy L2-regularized logistic regression (MSCE/ExtractConf linear baseline)."""

    def __init__(self, l2: float = 1.0):
        self.l2 = float(l2)
        self.mu: Optional[np.ndarray] = None
        self.sd: Optional[np.ndarray] = None
        self.w: Optional[np.ndarray] = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "L2LogisticCalibrator":
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        self.mu = X.mean(axis=0)
        self.sd = np.where(X.std(axis=0) > 1e-8, X.std(axis=0), 1.0)
        Z = np.column_stack([np.ones(len(X)), (X - self.mu) / self.sd])

        def loss_grad(w):
            logits = np.clip(Z @ w, -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-logits))
            eps = 1e-12
            nll = -np.mean(y * np.log(p + eps) + (1.0 - y) * np.log(1.0 - p + eps))
            reg = 0.5 * self.l2 * np.sum(w[1:] ** 2) / len(X)
            grad = (Z.T @ (p - y)) / len(X)
            grad[1:] += (self.l2 / len(X)) * w[1:]
            return float(nll + reg), grad

        res = minimize(loss_grad, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B")
        self.w = res.x
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        assert self.w is not None and self.mu is not None and self.sd is not None
        X = np.asarray(X, dtype=float)
        Z = np.column_stack([np.ones(len(X)), (X - self.mu) / self.sd])
        logits = np.clip(Z @ self.w, -30.0, 30.0)
        return 1.0 / (1.0 + np.exp(-logits))


class GradientBoostedStumps:
    """Deterministic pure-NumPy gradient-boosted decision stumps (nonlinear MSCE/GBDT comparator)."""

    def __init__(self, n_estimators: int = 40, lr: float = 0.15):
        self.n_estimators = int(n_estimators)
        self.lr = float(lr)
        self.init_logit = 0.0
        self.stumps: List[Tuple[int, float, float, float]] = []

    def fit(self, X: np.ndarray, y: np.ndarray) -> "GradientBoostedStumps":
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        p0 = np.clip(y.mean(), 1e-4, 1.0 - 1e-4)
        self.init_logit = float(math.log(p0 / (1.0 - p0)))
        F = np.full(len(y), self.init_logit, dtype=float)
        self.stumps = []
        n, d = X.shape
        for _ in range(self.n_estimators):
            p = 1.0 / (1.0 + np.exp(-np.clip(F, -25.0, 25.0)))
            g = y - p  # negative gradient of log-loss
            h = np.maximum(p * (1.0 - p), 1e-4)
            best_gain = -1.0
            best_stump = (0, 0.0, 0.0, 0.0)
            for j in range(d):
                col = X[:, j]
                qs = np.unique(np.quantile(col, np.linspace(0.1, 0.9, 9)))
                for thr in qs:
                    left = col <= thr
                    right = ~left
                    if left.sum() < 5 or right.sum() < 5:
                        continue
                    gl, hl = g[left].sum(), h[left].sum() + 1.0
                    gr, hr = g[right].sum(), h[right].sum() + 1.0
                    gain = 0.5 * ((gl * gl) / hl + (gr * gr) / hr)
                    if gain > best_gain:
                        best_gain = gain
                        best_stump = (j, float(thr), float(gl / hl), float(gr / hr))
            j, thr, vl, vr = best_stump
            self.stumps.append(best_stump)
            F += self.lr * np.where(X[:, j] <= thr, vl, vr)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        F = np.full(len(X), self.init_logit, dtype=float)
        for j, thr, vl, vr in self.stumps:
            F += self.lr * np.where(X[:, j] <= thr, vl, vr)
        return 1.0 / (1.0 + np.exp(-np.clip(F, -25.0, 25.0)))


# ---------------------------------------------------------------------------
# 6. Metrics & Cluster-Aware Statistical Inference
# ---------------------------------------------------------------------------

def auroc(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """Exact Mann-Whitney AUROC in O(n log n) via average mid-ranks."""
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(scores, dtype=float)
    n_pos = int(np.sum(y == 1))
    n_neg = int(len(y) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = rankdata(s, method="average")
    sum_pos = float(np.sum(ranks[y == 1]))
    return float((sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _tie_averaged_values(vals_sorted: np.ndarray, s_sorted: np.ndarray) -> np.ndarray:
    """Pure-NumPy O(n) tie-group mean replacement (zero Python loops, bit-exact)."""
    n = len(s_sorted)
    if n <= 1:
        return vals_sorted.copy()
    is_new = np.empty(n, dtype=bool)
    is_new[0] = True
    is_new[1:] = s_sorted[1:] != s_sorted[:-1]
    starts = np.flatnonzero(is_new)
    sizes = np.diff(np.append(starts, n))
    g_sums = np.add.reduceat(vals_sorted, starts)
    return np.repeat(g_sums / sizes, sizes)


def aurc(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """Exact tie-averaged expected AURC over uniform tie permutations (order-invariant, vectorized)."""
    y = np.asarray(y_true, dtype=float)
    s = np.asarray(scores, dtype=float)
    n = len(y)
    if n == 0:
        return float("nan")
    order = np.argsort(-s, kind="mergesort")
    expected_errs = _tie_averaged_values(1.0 - y[order], s[order])
    return float(np.mean(np.cumsum(expected_errs) / np.arange(1, n + 1, dtype=float)))


def risk_at_cov(y_true: Sequence[int], scores: Sequence[float], cov: float = 0.80) -> float:
    """Exact tie-averaged expected selective risk at target coverage (order-invariant, vectorized)."""
    y = np.asarray(y_true, dtype=float)
    s = np.asarray(scores, dtype=float)
    n = len(y)
    if n == 0:
        return float("nan")
    k = max(1, min(n, int(round(cov * n))))
    order = np.argsort(-s, kind="mergesort")
    expected_errs = _tie_averaged_values(1.0 - y[order], s[order])
    return float(np.mean(expected_errs[:k]))


def pr_auc(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """Mathematically exact expected Average Precision (PR-AUC) over uniform tie permutations (vectorized).

    For a tie group of size k containing p positives preceded by n0 items and t0 positives,
    the exact expectation of sum_{j=1}^k Y_{n0+j} * (t0 + sum_{i<=j} Y_{n0+i}) / (n0 + j)
    under uniform permutations is sum_{j=1}^k (p/k) * (t0 + 1 + ((p-1)/(k-1))*(j-1)) / (n0 + j)
    (with 0 for the (p-1)/(k-1) term when k == 1). Bit-exact to brute-force permutation enumeration.
    """
    y = np.asarray(y_true, dtype=float)
    s = np.asarray(scores, dtype=float)
    n = len(y)
    n_pos = float(np.sum(y == 1.0))
    if n == 0 or n_pos == 0.0 or n_pos == float(n):
        return float("nan")
    order = np.argsort(-s, kind="mergesort")
    s_sorted = s[order]
    y_sorted = y[order]
    is_new = np.empty(n, dtype=bool)
    is_new[0] = True
    is_new[1:] = s_sorted[1:] != s_sorted[:-1]
    starts = np.flatnonzero(is_new)
    sizes = np.diff(np.append(starts, n))
    g_pos = np.add.reduceat(y_sorted, starts)
    # Cumulative positives strictly before each tie group
    t0_group = np.cumsum(g_pos) - g_pos
    # Expand per-position arrays in pure vectorized NumPy
    k_vec = np.repeat(sizes.astype(float), sizes)
    p_vec = np.repeat(g_pos, sizes)
    t0_vec = np.repeat(t0_group, sizes)
    j_minus_1 = np.arange(n, dtype=float) - np.repeat(starts.astype(float), sizes)
    other_rate = np.where(k_vec > 1.0, (p_vec - 1.0) / np.maximum(k_vec - 1.0, 1.0), 0.0)
    exp_prec_given_pos = (t0_vec + 1.0 + other_rate * j_minus_1) / np.arange(1, n + 1, dtype=float)
    return float(np.sum((p_vec / k_vec) * exp_prec_given_pos) / n_pos)


def holm_bonferroni(p_values: Sequence[float]) -> List[float]:
    """Holm-Bonferroni step-down family-wise error adjusted p-values (preserves NaNs)."""
    p_arr = [float(p) for p in p_values]
    valid = [(i, p) for i, p in enumerate(p_arr) if math.isfinite(p)]
    m = len(valid)
    adj = [float("nan")] * len(p_arr)
    if m == 0:
        return adj
    valid.sort(key=lambda x: x[1])
    running = 0.0
    for rank, (orig_i, p) in enumerate(valid):
        val = min(1.0, (m - rank) * p)
        running = max(running, val)
        adj[orig_i] = running
    return adj


def bh_fdr(p_values: Sequence[float]) -> List[float]:
    """Benjamini-Hochberg FDR adjusted q-values (preserves NaNs)."""
    p_arr = [float(p) for p in p_values]
    valid = [(i, p) for i, p in enumerate(p_arr) if math.isfinite(p)]
    m = len(valid)
    adj = [float("nan")] * len(p_arr)
    if m == 0:
        return adj
    valid.sort(key=lambda x: x[1], reverse=True)
    running = 1.0
    for rev_idx, (orig_i, p) in enumerate(valid):
        rank = m - rev_idx
        val = min(1.0, (m / rank) * p)
        running = min(running, val)
        adj[orig_i] = running
    return adj


def max_tie_mass(scores: Sequence[float], y_true: Sequence[int]) -> Tuple[float, float]:
    s = np.asarray(scores, dtype=float)
    y = np.asarray(y_true, dtype=int)
    if len(s) == 0:
        return 0.0, 0.0
    top = s >= (float(np.max(s)) - 1e-6)
    return float(top.mean()), float((1 - y[top]).mean())


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n <= 0:
        return 0.0, 1.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def paired_cluster_bootstrap(
    y_true: Sequence[int],
    scores_a: Sequence[float],
    scores_b: Sequence[float],
    clusters: Sequence[object],
    metric_fn: Callable[[np.ndarray, np.ndarray], float],
    draws: int = 5000,
    seed: int = 20261215,
    min_minority_clusters: int = 10,
) -> Dict[str, float]:
    """Paired cluster bootstrap comparing metric(A) - metric(B), resampling whole clusters.

    Enforces Phipson-Smyth (1+c)/(B+1) p-value floor and suppresses p-values (NaN)
    whenever either binary class is supported by fewer than min_minority_clusters clusters.
    """
    y = np.asarray(y_true, dtype=int)
    sa = np.asarray(scores_a, dtype=float)
    sb = np.asarray(scores_b, dtype=float)
    by_cl = defaultdict(list)
    for idx, cl in enumerate(clusters):
        by_cl[cl].append(idx)
    cl_keys = sorted(by_cl.keys(), key=str)
    cl_arrays = [np.asarray(by_cl[k], dtype=int) for k in cl_keys]
    n_cl = len(cl_arrays)

    pos_cl = sum(1 for arr in cl_arrays if int(np.sum(y[arr] == 1)) > 0)
    neg_cl = sum(1 for arr in cl_arrays if int(np.sum(y[arr] == 0)) > 0)
    min_cl = min(pos_cl, neg_cl)

    pt_a = float(metric_fn(y, sa))
    pt_b = float(metric_fn(y, sb))
    pt_diff = pt_a - pt_b

    if min_cl < min_minority_clusters:
        return {
            "a": pt_a, "a_ci_lo": float("nan"), "a_ci_hi": float("nan"),
            "b": pt_b, "b_ci_lo": float("nan"), "b_ci_hi": float("nan"),
            "diff": pt_diff, "ci_lo": float("nan"), "ci_hi": float("nan"),
            "p_two_sided": float("nan"), "valid_draws": 0,
            "n_clusters": int(n_cl), "min_class_clusters": int(min_cl),
            "underpowered_suppressed": True,
        }

    rng = np.random.default_rng(seed)
    diffs = []
    vals_a = []
    vals_b = []
    for _ in range(draws):
        sampled = rng.integers(0, n_cl, size=n_cl)
        idxs = np.concatenate([cl_arrays[c] for c in sampled])
        va = metric_fn(y[idxs], sa[idxs])
        vb = metric_fn(y[idxs], sb[idxs])
        if math.isfinite(va) and math.isfinite(vb):
            vals_a.append(va)
            vals_b.append(vb)
            diffs.append(va - vb)

    if not diffs:
        return {
            "a": pt_a, "b": pt_b, "diff": pt_diff,
            "ci_lo": float("nan"), "ci_hi": float("nan"),
            "p_two_sided": float("nan"), "valid_draws": 0,
            "n_clusters": int(n_cl), "min_class_clusters": int(min_cl),
            "underpowered_suppressed": True,
        }
    d_arr = np.asarray(diffs, dtype=float)
    lo, hi = np.percentile(d_arr, [2.5, 97.5])
    # Phipson-Smyth (1 + count) / (B + 1) finite-sample floor!
    B = len(d_arr)
    p_pos = (1.0 + float(np.sum(d_arr <= 0.0))) / (B + 1.0)
    p_neg = (1.0 + float(np.sum(d_arr >= 0.0))) / (B + 1.0)
    p_two = min(1.0, 2.0 * min(p_pos, p_neg))
    a_lo, a_hi = np.percentile(vals_a, [2.5, 97.5])
    b_lo, b_hi = np.percentile(vals_b, [2.5, 97.5])
    return {
        "a": pt_a, "a_ci_lo": float(a_lo), "a_ci_hi": float(a_hi),
        "b": pt_b, "b_ci_lo": float(b_lo), "b_ci_hi": float(b_hi),
        "diff": pt_diff, "ci_lo": float(lo), "ci_hi": float(hi),
        "p_two_sided": p_two, "valid_draws": int(B),
        "n_clusters": int(n_cl), "min_class_clusters": int(min_cl),
        "underpowered_suppressed": False,
    }


# ---------------------------------------------------------------------------
# 7. Deterministic Optical-vs-Stubborn Error Taxonomy & Runtime Box Locator
# ---------------------------------------------------------------------------

_CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
_CONFUSABLE_PAIRS = {
    frozenset(("I", "1")), frozenset(("l", "1")), frozenset(("I", "l")),
    frozenset(("O", "0")), frozenset(("D", "0")), frozenset(("Q", "0")),
    frozenset(("J", "l")), frozenset(("Z", "2")), frozenset(("S", "5")),
    frozenset(("B", "8")), frozenset(("G", "6")),
}


def classify_error_mechanism(gt: str, pred: str) -> str:
    """Deterministic lexical classifier for residual error taxonomy (H5)."""
    g, p = norm_text(gt), norm_text(pred)
    if g == p:
        return "correct"
    if not p:
        return "empty_omission"
    if _CYRILLIC_RE.search(g) and not _CYRILLIC_RE.search(p):
        return "cross_script_homoglyph"
    if g.lower() == p.lower():
        return "case_only"
    if re.sub(r"\s+", "", g) == re.sub(r"\s+", "", p):
        return "whitespace_only"
    if re.sub(r"[^A-Za-z0-9]", "", g).lower() == re.sub(r"[^A-Za-z0-9]", "", p).lower():
        return "punctuation_or_case"
    # Detect unspaced DDMMYYYY / YYYYMMDD date formatting mismatch (e.g. '15071985' vs '1985-07-15')
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", g):
        yyyy, mm, dd = g.split("-")
        p_dig = re.sub(r"\D+", "", p)
        if p_dig in (dd + mm + yyyy, mm + dd + yyyy, yyyy + mm + dd):
            return "date_format_parser_mismatch"
    # Check 1-2 character sans-serif homoglyph substitution (e.g. I<->1, O<->0, J<->l)
    if len(g) == len(p):
        diffs = [(a, b) for a, b in zip(g, p) if a != b]
        if 1 <= len(diffs) <= 2 and all(frozenset((a, b)) in _CONFUSABLE_PAIRS for a, b in diffs):
            return "homoglyph_confusion"
    if abs(len(g) - len(p)) >= 1 and (p in g or g in p):
        return "truncation_or_extra_token"
    return "optical_character_corruption"


def locate_emitted_field_boxes(tokens: Sequence[dict], predictions: Dict[str, dict]) -> Dict[str, Optional[Tuple[int, int, int, int, float]]]:
    """Strictly zero-GT runtime matcher mapping each emitted critical field back to its OCR token box.

    Returns role -> (x0, y0, x1, y1, token_conf) or None if field was not emitted or unmatched.
    """
    # Resolve from the sibling standalone adapter so this module remains
    # importable outside the source repository.
    from field_adapter import parse_date_candidate

    out: Dict[str, Optional[Tuple[int, int, int, int, float]]] = {}
    for role, pred in predictions.items():
        if not isinstance(pred, dict) or pred.get("status") != "value" or not pred.get("value"):
            out[role] = None
            continue
        val = str(pred["value"]).strip()
        val_nospace = re.sub(r"\s+", "", val)
        matched = []
        for t in tokens:
            txt = str(t.get("text", "")).strip()
            if not txt:
                continue
            txt_nospace = re.sub(r"\s+", "", txt)
            hit = False
            priority = 0
            if role in ("dob", "expiry_date"):
                # Match via direct date parse or substring date parse or MRZ YYMMDD
                parsed = parse_date_candidate(txt, expanded=True)
                if parsed == val:
                    hit, priority = True, 3
                else:
                    # Inline label+date or MRZ line
                    for seg in re.split(r"[:：/]", txt):
                        if parse_date_candidate(seg.strip(), expanded=True) == val:
                            hit, priority = True, 2
                            break
                    if not hit and len(val) == 10 and "<" in txt_nospace:
                        yymmdd = val[2:4] + val[5:7] + val[8:10]
                        if yymmdd in txt_nospace:
                            hit, priority = True, 1
            else:  # id_number
                if txt_nospace == val_nospace:
                    hit, priority = True, 3
                elif val_nospace and val_nospace in txt_nospace and "<" not in txt_nospace:
                    hit, priority = True, 2
                elif val_nospace and val_nospace.upper() in txt_nospace.upper() and "<" in txt_nospace:
                    hit, priority = True, 1
            if hit:
                pts = np.asarray(t["box"], dtype=float)
                x0, y0 = int(math.floor(pts[:, 0].min())), int(math.floor(pts[:, 1].min()))
                x1, y1 = int(math.ceil(pts[:, 0].max())), int(math.ceil(pts[:, 1].max()))
                matched.append((priority, float(t.get("confidence", 0.0)), (x0, y0, x1, y1, float(t.get("confidence", 0.0)))))
        if matched:
            matched.sort(key=lambda z: (z[0], z[1]), reverse=True)
            out[role] = matched[0][2]
        else:
            out[role] = None
    return out
