"""Core geometry, 2x2 factorial interventions, CER, failure taxonomy, and paired cluster statistics.

All transformations are deterministic, single-warp, dimension-preserving across C00/C10/C01/C11,
and guarantee full target containment in the primary non-clipping analysis.
"""
from __future__ import annotations

import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision13"))
sys.path.insert(0, str(ROOT / "reviewer_artifact_v12"))
sys.path.insert(0, str(ROOT / "antigravity_delta" / "local"))

from analyze import weights as tie_weights  # noqa: E402
from codh_core import edit_distance, local_visual_features, norm_text  # noqa: E402
from stats13 import ap as expected_ap, rank as tie_rank  # noqa: E402

CONDITIONS = ("C00", "C10", "C01", "C11")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cer(reference: str, hypothesis: str) -> float:
    """Character Error Rate: Levenshtein edit distance divided by normalized reference length."""
    ref = norm_text(reference)
    hyp = norm_text(hypothesis)
    if len(ref) == 0:
        return 0.0 if len(hyp) == 0 else 1.0
    return float(edit_distance(ref, hyp) / len(ref))


def classify_error_type(reference: str, hypothesis: str) -> str:
    """Deterministic output-level error category (strictly string-level, no internal-architecture claims)."""
    ref = norm_text(reference)
    hyp = norm_text(hypothesis)
    if hyp == ref:
        return "correct"
    if not hyp:
        return "empty"
    if hyp.upper() == ref.upper():
        return "case_only"
    if "".join(hyp.upper().split()) == "".join(ref.upper().split()):
        return "whitespace_or_format"
    if len(hyp) < len(ref):
        return "deletion_or_truncation"
    if len(hyp) > len(ref):
        return "insertion_or_spurious"
    return "substitution_same_length"


def quad_from_docxpand(position: Dict[str, Dict[str, float]], img_w: int, img_h: int) -> np.ndarray:
    """Convert DocXPand normalized quadrilateral {p1..p4} into float32 pixel coordinates."""
    q = np.float32([
        [float(position[k]["x"]) * img_w, float(position[k]["y"]) * img_h]
        for k in ("p1", "p2", "p3", "p4")
    ])
    return q


def quad_dimensions(quad: np.ndarray) -> Tuple[int, int]:
    """Compute canonical rectified field (width, height) matching reviewer_artifact_v12/run.py."""
    q = np.asarray(quad, dtype=np.float32)
    assert q.shape == (4, 2) and cv2.isContourConvex(q), "Field quadrilateral must be convex (4,2)"
    edges = np.linalg.norm(np.roll(q, -1, axis=0) - q, axis=1)
    w, h = [int(round(max(edges[i], edges[i + 2]))) for i in (0, 1)]
    assert w >= 2 and h >= 2 and max(w, h) < 10000, f"Invalid field size: {(w, h)}"
    return w, h


def apply_gaussian_blur(img: np.ndarray, sigma: float) -> np.ndarray:
    """Controlled isotropic Gaussian blur; sigma <= 0 returns exact bit-identical copy."""
    if sigma <= 0.0:
        return img.copy()
    return cv2.GaussianBlur(img, (0, 0), sigmaX=float(sigma), sigmaY=float(sigma), borderType=cv2.BORDER_REPLICATE)


def build_factorial_crops(
    image: np.ndarray,
    quad: np.ndarray,
    *,
    pad_frac: float = 0.25,
    blur_sigma_frac: float = 0.08,
    shift_x_frac: float = 0.18,
    shift_y_frac: float = 0.18,
    allow_partial_clip: bool = False,
) -> Dict[str, Any]:
    """Generate all four paired 2x2 factorial crops (C00, C10, C01, C11) from one source image.

    Single-warp construction guarantees:
      - Identical perspective interpolation across all 4 conditions.
      - Identical output crop dimensions (w + 2p, h + 2p) across all 4 conditions.
      - Exact identity when blur_sigma_frac == 0 (C10 == C00) or shift == (0, 0) (C01 == C00).
      - Strictly verified full target containment (containment_ratio == 1.0) when allow_partial_clip=False.
      - Zero blur border-bleed confounding by blurring a padded local canvas before slicing.
    """
    assert image.ndim in (2, 3) and image.size > 0
    im_h, im_w = image.shape[:2]
    q = np.asarray(quad, dtype=np.float32)
    w, h = quad_dimensions(q)

    p = int(round(h * pad_frac))
    out_w = w + 2 * p
    out_h = h + 2 * p

    dx = int(round(h * shift_x_frac))
    dy = int(round(h * shift_y_frac))
    sigma = float(blur_sigma_frac * h) if blur_sigma_frac > 0.0 else 0.0

    # Target box inside C00 is [p, p, p + w, p + h]; inside C01 (window shifted by +dx, +dy on canvas)
    # target box coordinates become [p - dx, p - dy, p + w - dx, p + h - dy].
    tx0, ty0 = p - dx, p - dy
    tx1, ty1 = p + w - dx, p + h - dy
    ix0, iy0 = max(0, tx0), max(0, ty0)
    ix1, iy1 = min(out_w, tx1), min(out_h, ty1)
    inter_area = max(0, ix1 - ix0) * max(0, iy1 - iy0)
    target_area = w * h
    containment_ratio = float(inter_area / target_area)
    target_fully_inside = bool(tx0 >= 0 and ty0 >= 0 and tx1 <= out_w and ty1 <= out_h)

    if not allow_partial_clip:
        assert target_fully_inside and math.isclose(containment_ratio, 1.0, abs_tol=1e-12), (
            f"Shift ({dx},{dy}) exceeds padding {p} for field {(w,h)}; containment={containment_ratio:.4f}"
        )

    # Extra margin on local canvas so Gaussian blur kernel (>= 4*sigma) never touches canvas borders
    blur_halo = int(math.ceil(4.0 * sigma)) + 4 if sigma > 0.0 else 0
    mx = abs(dx) + blur_halo
    my = abs(dy) + blur_halo
    can_w = out_w + 2 * mx
    can_h = out_h + 2 * my

    # Target quad maps to [mx + p, my + p] .. [mx + p + w - 1, my + p + h - 1]
    dst = np.float32([
        [mx + p, my + p],
        [mx + p + w - 1, my + p],
        [mx + p + w - 1, my + p + h - 1],
        [mx + p, my + p + h - 1],
    ])
    M = cv2.getPerspectiveTransform(q, dst)
    Minv = np.linalg.inv(M)

    # Verify whether the C00 and C01 crop corners stay inside the source image bounds
    def corners_inside(x0: int, y0: int, x1: int, y1: int) -> bool:
        pts = np.float32([[[x0, y0], [x1 - 1, y0], [x1 - 1, y1 - 1], [x0, y1 - 1]]])
        src_pts = cv2.perspectiveTransform(pts, Minv)[0]
        return bool(
            (src_pts[:, 0] >= 0.0).all()
            and (src_pts[:, 1] >= 0.0).all()
            and (src_pts[:, 0] <= im_w - 1.0).all()
            and (src_pts[:, 1] <= im_h - 1.0).all()
        )

    quad_in_frame = bool((q[:, 0] >= 0).all() and (q[:, 1] >= 0).all() and (q[:, 0] <= im_w).all() and (q[:, 1] <= im_h).all())
    c00_in_frame = corners_inside(mx, my, mx + out_w, my + out_h)
    c01_in_frame = corners_inside(mx + dx, my + dy, mx + dx + out_w, my + dy + out_h)

    canvas_clean = cv2.warpPerspective(
        image, M, (can_w, can_h), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255)
    )
    canvas_blur = apply_gaussian_blur(canvas_clean, sigma)

    crops = {
        "C00": canvas_clean[my : my + out_h, mx : mx + out_w].copy(),
        "C10": canvas_blur[my : my + out_h, mx : mx + out_w].copy(),
        "C01": canvas_clean[my + dy : my + dy + out_h, mx + dx : mx + dx + out_w].copy(),
        "C11": canvas_blur[my + dy : my + dy + out_h, mx + dx : mx + dx + out_w].copy(),
    }

    for cond, crop in crops.items():
        assert crop.shape[:2] == (out_h, out_w), f"Dimension mismatch on {cond}: {crop.shape[:2]} != {(out_h, out_w)}"

    metrics = {}
    for cond, crop in crops.items():
        vf = local_visual_features(crop)
        vf["crop_sha256_prefix"] = sha256_bytes(crop.tobytes())[:16]
        metrics[cond] = vf

    return {
        "crops": crops,
        "geometry": {
            "field_w": w,
            "field_h": h,
            "pad_px": p,
            "out_w": out_w,
            "out_h": out_h,
            "dx_px": dx,
            "dy_px": dy,
            "sigma_px": sigma,
            "target_fully_inside": target_fully_inside,
            "containment_ratio": containment_ratio,
            "quad_in_frame": quad_in_frame,
            "c00_in_frame": c00_in_frame,
            "c01_in_frame": c01_in_frame,
            "all_in_frame": bool(quad_in_frame and c00_in_frame and c01_in_frame),
        },
        "visual_metrics": metrics,
    }


def factorial_effects(r00: float, r10: float, r01: float, r11: float) -> Dict[str, float]:
    """Compute canonical 2x2 main effects and interaction from condition rates r_ab."""
    blur_effect = 0.5 * ((r10 - r00) + (r11 - r01))
    crop_effect = 0.5 * ((r01 - r00) + (r11 - r10))
    interaction = r11 - r10 - r01 + r00
    return {
        "r00": float(r00),
        "r10": float(r10),
        "r01": float(r01),
        "r11": float(r11),
        "blur_effect": float(blur_effect),
        "crop_effect": float(crop_effect),
        "interaction": float(interaction),
    }


def paired_cluster_bootstrap_statistic(
    clusters: Sequence[Any],
    stat_fn: Callable[[np.ndarray], Dict[str, float]],
    *,
    draws: int = 5000,
    seed: int = 20261231,
) -> Dict[str, Any]:
    """Whole-cluster paired bootstrap preserving all records within each cluster across conditions."""
    by_cl: Dict[Any, List[int]] = defaultdict(list)
    for idx, cl in enumerate(clusters):
        by_cl[cl].append(idx)
    keys = sorted(by_cl.keys(), key=str)
    cl_arrays = [np.asarray(by_cl[k], dtype=int) for k in keys]
    n_cl = len(cl_arrays)

    all_idx = np.arange(len(clusters), dtype=int)
    point = stat_fn(all_idx)
    metric_names = list(point.keys())

    rng = np.random.default_rng(seed)
    samples: Dict[str, List[float]] = {m: [] for m in metric_names}
    valid_draws = 0
    for _ in range(draws):
        chosen = rng.integers(0, n_cl, size=n_cl)
        idxs = np.concatenate([cl_arrays[c] for c in chosen])
        val = stat_fn(idxs)
        if val is None:
            continue
        any_valid = False
        for m in metric_names:
            v = val.get(m, float("nan"))
            if v is not None and math.isfinite(float(v)):
                samples[m].append(float(v))
                any_valid = True
        if any_valid:
            valid_draws += 1

    out: Dict[str, Any] = {
        "n_clusters": n_cl,
        "requested_draws": draws,
        "valid_draws": valid_draws,
        "seed": seed,
        "metrics": {},
    }
    for m in metric_names:
        arr = np.asarray(samples[m], dtype=float)
        B = len(arr)
        if B == 0:
            out["metrics"][m] = {
                "point": point[m],
                "ci95_lo": None,
                "ci95_hi": None,
                "sd": None,
                "p_two_sided_sign_tail": None,
                "valid_draws": 0,
            }
            continue
        lo, hi = np.percentile(arr, [2.5, 97.5])
        p_le = (1.0 + float(np.sum(arr <= 0.0))) / (B + 1.0)
        p_ge = (1.0 + float(np.sum(arr >= 0.0))) / (B + 1.0)
        p_two = min(1.0, 2.0 * min(p_le, p_ge))
        out["metrics"][m] = {
            "point": float(point[m]) if point[m] is not None and math.isfinite(float(point[m])) else None,
            "mean": float(arr.mean()),
            "sd": float(arr.std(ddof=1)) if B > 1 else 0.0,
            "ci95_lo": float(lo),
            "ci95_hi": float(hi),
            "p_two_sided_sign_tail": float(p_two),
            "valid_draws": int(B),
        }
    return out


def evaluate_queue(
    disagree_flags: Sequence[bool],
    old_ok: Sequence[int],
    new_ok: Sequence[int],
    score_map: Dict[str, Sequence[float]],
    *,
    fixed_k: Optional[int] = None,
) -> Dict[str, Any]:
    """Evaluate fixed-budget triage on a single condition queue with exact tie handling and edge-case safety."""
    d_mask = np.asarray(disagree_flags, dtype=bool)
    o_ok = np.asarray(old_ok, dtype=int)
    n_ok = np.asarray(new_ok, dtype=int)
    reg_all = o_ok * (1 - n_ok)
    fix_all = (1 - o_ok) * n_ok
    assert int(reg_all[~d_mask].sum()) == 0, "Regression occurred without disagreement"

    q_idx = np.flatnonzero(d_mask)
    n_q = int(len(q_idx))
    y = reg_all[q_idx]
    n_reg = int(y.sum())
    n_fix = int(fix_all[q_idx].sum())
    n_dbl = int(n_q - n_reg - n_fix)

    base = {
        "n_fields": int(len(d_mask)),
        "queue_size": n_q,
        "regressions": n_reg,
        "recoveries": n_fix,
        "double_failures": n_dbl,
        "regression_rate_in_queue": float(n_reg / n_q) if n_q > 0 else None,
        "k_pct20": int(max(1, round(n_q / 5))) if n_q > 0 else 0,
        "k_fixed": int(fixed_k) if fixed_k is not None else None,
        "methods": {},
    }

    if n_q == 0:
        for name in score_map:
            base["methods"][name] = {
                "empty_queue": True,
                "pct20_hits": 0.0,
                "pct20_missed": 0.0,
                "pct20_recall": None,
                "fixed_hits": 0.0 if fixed_k is not None else None,
                "fixed_missed": 0.0 if fixed_k is not None else None,
                "fixed_recall": None,
                "ap": None,
            }
        return base

    k20 = base["k_pct20"]
    for name, vals in score_map.items():
        s = np.asarray(vals, dtype=float)[q_idx]
        w20 = tie_weights(s, k20)
        h20 = float(w20 @ y)
        rec20 = float(h20 / n_reg) if n_reg > 0 else None
        ap_val = float(expected_ap(y, tie_rank(s))) if (0 < n_reg < n_q) else (1.0 if n_reg == n_q else None)
        entry: Dict[str, Any] = {
            "empty_queue": False,
            "pct20_k": k20,
            "pct20_hits": h20,
            "pct20_missed": float(n_reg - h20),
            "pct20_recall": rec20,
            "ap": ap_val,
        }
        if fixed_k is not None:
            if 0 < fixed_k <= n_q:
                wf = tie_weights(s, fixed_k)
                hf = float(wf @ y)
                entry.update({
                    "fixed_k": int(fixed_k),
                    "fixed_hits": hf,
                    "fixed_missed": float(n_reg - hf),
                    "fixed_recall": float(hf / n_reg) if n_reg > 0 else None,
                })
            else:
                entry.update({
                    "fixed_k": int(fixed_k),
                    "fixed_hits": None,
                    "fixed_missed": None,
                    "fixed_recall": None,
                })
        base["methods"][name] = entry
    return base


def stability_correctness_quadrants(
    ok_flags: Sequence[int],
    t4_scores: Sequence[float],
    threshold: float,
) -> Dict[str, Any]:
    """Classify observations into 4 stability-correctness quadrants using a pre-locked threshold."""
    ok = np.asarray(ok_flags, dtype=int)
    t4 = np.asarray(t4_scores, dtype=float)
    n = len(ok)
    stable = t4 >= float(threshold)
    cs = int(np.sum((ok == 1) & stable))
    cu = int(np.sum((ok == 1) & (~stable)))
    ws = int(np.sum((ok == 0) & stable))
    wu = int(np.sum((ok == 0) & (~stable)))
    assert cs + cu + ws + wu == n
    mean_t4_ok = float(t4[ok == 1].mean()) if np.any(ok == 1) else None
    mean_t4_err = float(t4[ok == 0].mean()) if np.any(ok == 0) else None
    return {
        "n": n,
        "threshold": float(threshold),
        "correct_stable": cs,
        "correct_unstable": cu,
        "wrong_stable": ws,
        "wrong_unstable": wu,
        "correct_stable_pct": 100.0 * cs / n if n else 0.0,
        "correct_unstable_pct": 100.0 * cu / n if n else 0.0,
        "wrong_stable_pct": 100.0 * ws / n if n else 0.0,
        "wrong_unstable_pct": 100.0 * wu / n if n else 0.0,
        "wrong_stable_share_of_errors_pct": (100.0 * ws / (ws + wu)) if (ws + wu) > 0 else None,
        "mean_t4_correct": mean_t4_ok,
        "mean_t4_wrong": mean_t4_err,
        "t4_separation_gap": (mean_t4_ok - mean_t4_err) if (mean_t4_ok is not None and mean_t4_err is not None) else None,
    }
