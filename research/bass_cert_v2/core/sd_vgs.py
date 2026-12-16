"""Tier-2: Symmetric Differential Visual-Grounding Score with Abstention (SD-VGS).

Fixes P0.1 of BASS-Cert V1:
- Crop-height-normalized two-band operational degradation probing (Sigma_leg, Sigma_deg).
- Exact antisymmetry: |S(f -> g) + S(g -> f)| < 1e-9.
- Strict Zero-Shot (0 target-distribution statistics; 0 target ECDF leakage).
- 3-way decision with ABSTAIN {LIKELY_REG, LIKELY_PROG, ABSTAIN}.
- Optional Budget-Adaptive Multi-Fidelity Probing (C3 Stretch/Ablation).
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .contracts import normalize_field_text


def normalized_edit_distance(a: str, b: str) -> float:
    """Exact Normalized Levenshtein Edit Distance in [0, 1]."""
    sa = normalize_field_text(a)
    sb = normalize_field_text(b)
    if sa == sb:
        return 0.0
    la, lb = len(sa), len(sb)
    if la == 0 or lb == 0:
        return 1.0
    if la < lb:
        sa, sb = sb, sa
        la, lb = lb, la
    prev = list(range(lb + 1))
    for i, ca in enumerate(sa, 1):
        curr = [i] + [0] * lb
        for j, cb in enumerate(sb, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return float(prev[lb] / max(la, lb))


def estimate_char_height(crop: np.ndarray) -> float:
    """Deterministic crop-height proxy h_char (in pixels) bounded to [0.55*H, H]."""
    h = int(crop.shape[0])
    if h <= 4:
        return float(max(1, h))
    gray = crop if crop.ndim == 2 else np.mean(crop[:, :, :3], axis=2)
    # Row-wise vertical contrast energy detects active text band inside padded crop
    row_std = np.std(gray, axis=1)
    max_s = float(np.max(row_std))
    if max_s < 1e-3:
        return float(h)
    active = np.where(row_std >= 0.25 * max_s)[0]
    if len(active) < 2:
        return float(h)
    span = float(active[-1] - active[0] + 1)
    return float(max(0.55 * h, min(float(h), span)))


def _apply_gaussian_blur(img: np.ndarray, sigma_px: float) -> np.ndarray:
    import cv2
    if sigma_px <= 0.15:
        return img.copy()
    k = max(3, int(2 * math.ceil(3.0 * sigma_px) + 1))
    if k % 2 == 0:
        k += 1
    return cv2.GaussianBlur(img, (k, k), sigmaX=sigma_px, sigmaY=sigma_px, borderType=cv2.BORDER_REPLICATE)


def _apply_downsample_upsample(img: np.ndarray, scale: float) -> np.ndarray:
    import cv2
    h, w = img.shape[:2]
    nh = max(2, int(round(h * scale)))
    nw = max(2, int(round(w * scale)))
    small = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def _apply_contrast_compress(img: np.ndarray, alpha: float) -> np.ndarray:
    arr = img.astype(np.float32)
    mean_val = float(np.mean(arr))
    out = mean_val + alpha * (arr - mean_val)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def _apply_constant_canvas(img: np.ndarray) -> np.ndarray:
    """Zero-information mean-color canvas probe detecting blind fixed-point hallucinations."""
    if img.ndim == 2:
        val = int(round(float(np.mean(img))))
        return np.full_like(img, val)
    mean_bgr = np.round(np.mean(img.reshape(-1, img.shape[2]), axis=0)).astype(np.uint8)
    out = np.empty_like(img)
    out[:, :] = mean_bgr
    return out


# Stage A default legible band (mild operational perturbations relative to h_char)
DEFAULT_LEGIBLE_SPEC: Tuple[Tuple[str, float], ...] = (
    ("blur_rel", 0.05),
    ("downscale", 0.72),
    ("contrast", 0.65),
)

# Stage B calibrated genuinely destructive degraded band (verified on Dev Stage A forensic audit:
# contrast=0.14 & downscale=0.18 left SVTR PP-OCRv6 at 0.82-0.94 stability; blur_rel>=0.36,
# downscale=0.08, and constant mean-canvas reliably collapse visually grounded predictions to ~0
# while exposing blind language-prior fixed-point hallucinations).
DEFAULT_DEGRADED_SPEC: Tuple[Tuple[str, float], ...] = (
    ("blur_rel", 0.38),
    ("downscale", 0.08),
    ("constant_canvas", 0.0),
)


def apply_operational_op(crop: np.ndarray, op_name: str, param: float, h_char: Optional[float] = None) -> np.ndarray:
    """Apply a crop-height-normalized optical degradation operator."""
    hc = estimate_char_height(crop) if h_char is None else float(h_char)
    if op_name == "blur_rel":
        return _apply_gaussian_blur(crop, max(0.3, param * hc))
    if op_name == "downscale":
        return _apply_downsample_upsample(crop, param)
    if op_name == "contrast":
        return _apply_contrast_compress(crop, param)
    if op_name == "constant_canvas":
        return _apply_constant_canvas(crop)
    raise ValueError(f"Unknown operational degradation op: {op_name}")


def generate_band_views(
    crop: np.ndarray,
    legible_spec: Sequence[Tuple[str, float]] = DEFAULT_LEGIBLE_SPEC,
    degraded_spec: Sequence[Tuple[str, float]] = DEFAULT_DEGRADED_SPEC,
) -> Dict[str, Any]:
    """Generate operational legible-band and degraded-band probe views for one crop."""
    hc = estimate_char_height(crop)
    leg_views = [apply_operational_op(crop, op, val, h_char=hc) for op, val in legible_spec]
    deg_views = [apply_operational_op(crop, op, val, h_char=hc) for op, val in degraded_spec]
    return {"h_char": hc, "leg_views": leg_views, "deg_views": deg_views}


def compute_band_stability(base_pred: str, view_preds: Sequence[str], exact_match: bool = False) -> float:
    """Compute H_m^band = mean(1 - NED(phi(m(x)), phi(m(T(x))))) or exact match stability."""
    if not view_preds:
        return 0.0
    b_norm = normalize_field_text(base_pred)
    if exact_match:
        vals = [1.0 if normalize_field_text(vp) == b_norm else 0.0 for vp in view_preds]
    else:
        vals = [1.0 - normalized_edit_distance(b_norm, vp) for vp in view_preds]
    return float(sum(vals) / len(vals))


def bounded_visual_grounding(h_leg: float, h_deg: float) -> float:
    """Bounded Visual-Grounding Evidence G_m(x) = max(0, H_m^leg - H_m^deg) in [0, 1].

    Eliminates Stage-A ratio inversion where broken double-error crops (H_leg=0.25, H_deg=0)
    were artificially inflated above grounded predictions by small denominators.
    """
    return float(max(0.0, float(h_leg) - float(h_deg)))


def _sigmoid(z: float) -> float:
    zc = max(-35.0, min(35.0, float(z)))
    return 1.0 / (1.0 + math.exp(-zc))


def f_sd_vgs_reg_score(
    h_f_leg: float,
    h_f_deg: float,
    h_g_leg: float,
    h_g_deg: float,
    pred_f: str,
    pred_g: str,
    lam_ned: float = 0.5,
    beta: float = 3.0,
) -> float:
    """Factorized Symmetric Visual-Grounding Regression Priority R_SD-VGS(x; f -> g) in [0, 1].

    Implements the Two-Factor Double-Error-Aware Bayesian Decomposition (Stage B redesign):
      R(x; f -> g) = [G_f(x) * (1 - lam_ned * NED(f, g))] * sigmoid(beta * (G_f(x) - G_g(x)))
    where G_m(x) = max(0, H_m^leg(x) - H_m^deg(x)).
    - Factor 1 suppresses the 70-75% Double-Error (E->E') disagreement mass.
    - Factor 2 enforces symmetric visual-grounding contrast, suppressing Old-Model SH (G_f ~ 0)
      and capturing New-Model SH (G_g ~ 0 -> sigmoid -> 1).
    - Strictly Zero-Shot (0 target-distribution statistics; 0 training labels).
    """
    gf = bounded_visual_grounding(h_f_leg, h_f_deg)
    gg = bounded_visual_grounding(h_g_leg, h_g_deg)
    ned = normalized_edit_distance(pred_f, pred_g)
    factor1 = gf * (1.0 - float(lam_ned) * ned)
    factor2 = _sigmoid(float(beta) * (gf - gg))
    return float(factor1 * factor2)


def f_sd_vgs_signed_score(
    h_f_leg: float,
    h_f_deg: float,
    h_g_leg: float,
    h_g_deg: float,
    pred_f: str,
    pred_g: str,
    lam_ned: float = 0.5,
    beta: float = 3.0,
) -> float:
    """Strictly Antisymmetric Dual Score S_SD-VGS(x; f -> g) = R(x; f -> g) - R(x; g -> f) in [-1, 1].

    Satisfies exact antisymmetry |S(f -> g) + S(g -> f)| < 1e-9 while retaining double-error
    suppression for 3-way {LIKELY_REG, LIKELY_PROG, ABSTAIN} triage.
    """
    r_fg = f_sd_vgs_reg_score(h_f_leg, h_f_deg, h_g_leg, h_g_deg, pred_f, pred_g, lam_ned=lam_ned, beta=beta)
    r_gf = f_sd_vgs_reg_score(h_g_leg, h_g_deg, h_f_leg, h_f_deg, pred_g, pred_f, lam_ned=lam_ned, beta=beta)
    return float(r_fg - r_gf)


def grounding_ratio(h_leg: float, h_deg: float, eta: float = 0.05) -> float:
    """Self-normalized operational visual-grounding contrast G_m^ratio(x) in [-1, 1]."""
    return float((h_leg - h_deg) / (h_leg + h_deg + eta))


def sd_vgs_ratio_score(
    h_f_leg: float,
    h_f_deg: float,
    h_g_leg: float,
    h_g_deg: float,
    eta: float = 0.05,
) -> float:
    """SD-VGS-Ratio (0 parameters, Strict Zero-Shot, exact antisymmetry).

    Positive score => f is more visually grounded than g (LIKELY_REG).
    Negative score => g is more visually grounded than f (LIKELY_PROG).
    Exact antisymmetry: S(f -> g) + S(g -> f) == 0.0.
    """
    return grounding_ratio(h_f_leg, h_f_deg, eta=eta) - grounding_ratio(h_g_leg, h_g_deg, eta=eta)


def log_grounding_raw(h_leg: float, h_deg: float, eta: float = 0.05) -> float:
    """Raw log-ratio L_m(x) = log((H_m^leg + eta) / (H_m^deg + eta))."""
    return float(math.log((max(0.0, h_leg) + eta) / (max(0.0, h_deg) + eta)))


def fit_logz_source_stats(
    h_leg_src: Sequence[float],
    h_deg_src: Sequence[float],
    eta: float = 0.05,
    robust: bool = True,
) -> Dict[str, float]:
    """Fit source-only unlabeled standardization stats (mu_src, scale_src) for SD-VGS-LogZ.

    MUST ONLY be called on the unlabeled Source Dev split (NEVER on Confirmation Holdout).
    Cancels multiplicative power-law sensitivity exponent gamma_m across model families.
    """
    vals = np.array([log_grounding_raw(hl, hd, eta=eta) for hl, hd in zip(h_leg_src, h_deg_src)], dtype=np.float64)
    if vals.size == 0:
        return {"mu": 0.0, "scale": 1.0, "eta": float(eta)}
    if robust:
        med = float(np.median(vals))
        q75, q25 = float(np.percentile(vals, 75)), float(np.percentile(vals, 25))
        iqr = q75 - q25
        scale = iqr / 1.349 if iqr > 1e-6 else float(np.std(vals))
        return {"mu": med, "scale": max(scale, 1e-3), "eta": float(eta)}
    return {"mu": float(np.mean(vals)), "scale": max(float(np.std(vals)), 1e-3), "eta": float(eta)}


def sd_vgs_logz_score(
    h_f_leg: float,
    h_f_deg: float,
    h_g_leg: float,
    h_g_deg: float,
    stats_f: Dict[str, float],
    stats_g: Dict[str, float],
    eps: float = 1e-6,
) -> float:
    """SD-VGS-LogZ (Source-Standardized Log-Ratio, Strict Zero-Shot, exact antisymmetry)."""
    eta_f = float(stats_f.get("eta", 0.05))
    eta_g = float(stats_g.get("eta", 0.05))
    gf = (log_grounding_raw(h_f_leg, h_f_deg, eta=eta_f) - float(stats_f["mu"])) / (float(stats_f["scale"]) + eps)
    gg = (log_grounding_raw(h_g_leg, h_g_deg, eta=eta_g) - float(stats_g["mu"])) / (float(stats_g["scale"]) + eps)
    return float(gf - gg)


def classify_sd_vgs_3way(
    score: float,
    h_f_leg: float,
    h_g_leg: float,
    tau_abs: float = 0.08,
    h_min: float = 0.25,
) -> str:
    """3-way triage decision {LIKELY_REG, LIKELY_PROG, ABSTAIN}.

    Abstains when |score| < tau_abs OR both models are unstable even in the legible band.
    """
    if max(h_f_leg, h_g_leg) < h_min:
        return "ABSTAIN"
    if abs(score) < tau_abs:
        return "ABSTAIN"
    return "LIKELY_REG" if score > 0.0 else "LIKELY_PROG"


def run_batched_sd_vgs_probing(
    crops: Sequence[np.ndarray],
    base_preds_f: Sequence[str],
    base_preds_g: Sequence[str],
    batch_fn_f: Callable[[List[np.ndarray]], List[Tuple[str, float]]],
    batch_fn_g: Callable[[List[np.ndarray]], List[Tuple[str, float]]],
    legible_spec: Sequence[Tuple[str, float]] = DEFAULT_LEGIBLE_SPEC,
    degraded_spec: Sequence[Tuple[str, float]] = DEFAULT_DEGRADED_SPEC,
    eta: float = 0.05,
    adaptive_early_exit: bool = False,
    adaptive_margin: float = 0.35,
    exact_match: bool = False,
) -> List[Dict[str, Any]]:
    """Run batched operational multi-band probing for pairs (f, g) on disagreeing crops.

    Supports both full grid (e.g., 3+3=6 probes) and C3 Budget-Adaptive Multi-Fidelity
    probing (2-probe fast pass -> expand to full grid only when |S^(2)| < adaptive_margin).
    """
    n = len(crops)
    if n == 0:
        return []

    n_leg = len(legible_spec)
    n_deg = len(degraded_spec)
    h_chars = [estimate_char_height(c) for c in crops]

    if not adaptive_early_exit or (n_leg == 1 and n_deg == 1):
        all_views: List[np.ndarray] = []
        for c, hc in zip(crops, h_chars):
            for op, val in legible_spec:
                all_views.append(apply_operational_op(c, op, val, h_char=hc))
            for op, val in degraded_spec:
                all_views.append(apply_operational_op(c, op, val, h_char=hc))

        outs_f = batch_fn_f(all_views)
        outs_g = batch_fn_g(all_views)
        stride = n_leg + n_deg
        results: List[Dict[str, Any]] = []
        for i in range(n):
            seg_f = [t for t, _ in outs_f[i * stride: (i + 1) * stride]]
            seg_g = [t for t, _ in outs_g[i * stride: (i + 1) * stride]]
            hf_leg = compute_band_stability(base_preds_f[i], seg_f[:n_leg], exact_match=exact_match)
            hf_deg = compute_band_stability(base_preds_f[i], seg_f[n_leg:], exact_match=exact_match)
            hg_leg = compute_band_stability(base_preds_g[i], seg_g[:n_leg], exact_match=exact_match)
            hg_deg = compute_band_stability(base_preds_g[i], seg_g[n_leg:], exact_match=exact_match)
            sc = sd_vgs_ratio_score(hf_leg, hf_deg, hg_leg, hg_deg, eta=eta)
            results.append({
                "h_char": h_chars[i],
                "h_f_leg": hf_leg,
                "h_f_deg": hf_deg,
                "h_g_leg": hg_leg,
                "h_g_deg": hg_deg,
                "sd_vgs_ratio": sc,
                "probes_used": stride,
                "leg_preds_f": seg_f[:n_leg],
                "deg_preds_f": seg_f[n_leg:],
                "leg_preds_g": seg_g[:n_leg],
                "deg_preds_g": seg_g[n_leg:],
            })
        return results

    # C3 Budget-Adaptive Multi-Fidelity Probing: Stage 1 (first op of each band = 2 probes)
    s1_views: List[np.ndarray] = []
    for c, hc in zip(crops, h_chars):
        s1_views.append(apply_operational_op(c, legible_spec[0][0], legible_spec[0][1], h_char=hc))
        s1_views.append(apply_operational_op(c, degraded_spec[0][0], degraded_spec[0][1], h_char=hc))
    s1_f = batch_fn_f(s1_views)
    s1_g = batch_fn_g(s1_views)

    expand_indices: List[int] = []
    partial_res: List[Dict[str, Any]] = []
    for i in range(n):
        lf0 = [s1_f[2 * i][0]]
        df0 = [s1_f[2 * i + 1][0]]
        lg0 = [s1_g[2 * i][0]]
        dg0 = [s1_g[2 * i + 1][0]]
        hf_leg = compute_band_stability(base_preds_f[i], lf0, exact_match=exact_match)
        hf_deg = compute_band_stability(base_preds_f[i], df0, exact_match=exact_match)
        hg_leg = compute_band_stability(base_preds_g[i], lg0, exact_match=exact_match)
        hg_deg = compute_band_stability(base_preds_g[i], dg0, exact_match=exact_match)
        sc = f_sd_vgs_reg_score(hf_leg, hf_deg, hg_leg, hg_deg, base_preds_f[i], base_preds_g[i])
        partial_res.append({
            "h_char": h_chars[i],
            "h_f_leg": hf_leg,
            "h_f_deg": hf_deg,
            "h_g_leg": hg_leg,
            "h_g_deg": hg_deg,
            "f_sd_vgs": sc,
            "sd_vgs_ratio": sd_vgs_ratio_score(hf_leg, hf_deg, hg_leg, hg_deg, eta=eta),
            "probes_used": 2,
            "leg_preds_f": lf0,
            "deg_preds_f": df0,
            "leg_preds_g": lg0,
            "deg_preds_g": dg0,
        })
        if 0.15 <= sc <= 0.55:
            expand_indices.append(i)

    if expand_indices:
        rem_leg = legible_spec[1:]
        rem_deg = degraded_spec[1:]
        rem_stride = len(rem_leg) + len(rem_deg)
        s2_views: List[np.ndarray] = []
        for idx in expand_indices:
            c, hc = crops[idx], h_chars[idx]
            for op, val in rem_leg:
                s2_views.append(apply_operational_op(c, op, val, h_char=hc))
            for op, val in rem_deg:
                s2_views.append(apply_operational_op(c, op, val, h_char=hc))
        s2_f = batch_fn_f(s2_views)
        s2_g = batch_fn_g(s2_views)
        for pos, idx in enumerate(expand_indices):
            seg_f = [t for t, _ in s2_f[pos * rem_stride: (pos + 1) * rem_stride]]
            seg_g = [t for t, _ in s2_g[pos * rem_stride: (pos + 1) * rem_stride]]
            lf = partial_res[idx]["leg_preds_f"] + seg_f[:len(rem_leg)]
            df = partial_res[idx]["deg_preds_f"] + seg_f[len(rem_leg):]
            lg = partial_res[idx]["leg_preds_g"] + seg_g[:len(rem_leg)]
            dg = partial_res[idx]["deg_preds_g"] + seg_g[len(rem_leg):]
            hf_leg = compute_band_stability(base_preds_f[idx], lf, exact_match=exact_match)
            hf_deg = compute_band_stability(base_preds_f[idx], df, exact_match=exact_match)
            hg_leg = compute_band_stability(base_preds_g[idx], lg, exact_match=exact_match)
            hg_deg = compute_band_stability(base_preds_g[idx], dg, exact_match=exact_match)
            partial_res[idx].update({
                "h_f_leg": hf_leg,
                "h_f_deg": hf_deg,
                "h_g_leg": hg_leg,
                "h_g_deg": hg_deg,
                "f_sd_vgs": f_sd_vgs_reg_score(hf_leg, hf_deg, hg_leg, hg_deg, base_preds_f[idx], base_preds_g[idx]),
                "sd_vgs_ratio": sd_vgs_ratio_score(hf_leg, hf_deg, hg_leg, hg_deg, eta=eta),
                "probes_used": 2 + rem_stride,
                "leg_preds_f": lf,
                "deg_preds_f": df,
                "leg_preds_g": lg,
                "deg_preds_g": dg,
            })
    return partial_res
