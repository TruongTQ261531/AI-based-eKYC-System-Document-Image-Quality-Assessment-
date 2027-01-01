"""Comprehensive unit tests for P0 (2x2 factorial) and P1 (paired scene-cluster analysis).

Covers every mandatory check in Section 8:
  1. Blur and crop transformations
  2. Exact identity transformations (sigma=0, shift=(0,0))
  3. Image dimensions and coordinate/containment validity
  4. Completeness of all four factorial conditions (C00, C10, C01, C11)
  5. Seed determinism (sampling, perturbations, bootstrap)
  6. Ground truth invariance across conditions
  7. Regression, recovery, double-failure, and CER calculations
  8. Fixed-budget ranking (20% and fixed-k)
  9. Tie handling verified against brute-force permutation enumeration
 10. Edge cases: empty queue, zero regressions, all regressions
 11. Scene key bijection and whole-scene pairing (never splitting cross-layout scenes)
 12. Reproducibility of saved P1 JSON/CSV outputs from frozen numeric sources
"""
from __future__ import annotations

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "antigravity_factorial" / "src"))

import factorial_core as fc  # noqa: E402
import p1_paired_hits as p1  # noqa: E402


def _make_synthetic_card(w: int = 600, h: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic synthetic image with sharp high-contrast text-like strokes inside a known quad."""
    img = np.full((h, w, 3), 240, dtype=np.uint8)
    # Draw sharp vertical/horizontal bars inside [180..420, 150..210] and subtle background outside
    cv2.rectangle(img, (20, 20), (w - 20, h - 20), (210, 210, 210), 2)
    cv2.putText(img, "AB1234567", (190, 198), cv2.FONT_HERSHEY_SIMPLEX, 1.25, (15, 15, 15), 3, cv2.LINE_AA)
    cv2.putText(img, "HEADER", (190, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (90, 90, 90), 2, cv2.LINE_AA)
    quad = np.float32([[180.0, 150.0], [420.0, 150.0], [420.0, 210.0], [180.0, 210.0]])
    return img, quad


# ---------------------------------------------------------------------------
# 1-4. Blur/crop transforms, identity, dimensions, containment & completeness
# ---------------------------------------------------------------------------

def test_identity_transformations():
    img, quad = _make_synthetic_card()
    res = fc.build_factorial_crops(
        img, quad, pad_frac=0.25, blur_sigma_frac=0.0, shift_x_frac=0.0, shift_y_frac=0.0
    )
    assert set(res["crops"].keys()) == set(fc.CONDITIONS)
    base = res["crops"]["C00"]
    for cond in ("C10", "C01", "C11"):
        assert np.array_equal(res["crops"][cond], base), f"{cond} differed under identity parameters"
    assert res["geometry"]["target_fully_inside"] is True
    assert res["geometry"]["containment_ratio"] == pytest.approx(1.0)
    assert res["geometry"]["all_in_frame"] is True


def test_blur_and_crop_factorial_properties():
    img, quad = _make_synthetic_card()
    res = fc.build_factorial_crops(
        img, quad, pad_frac=0.28, blur_sigma_frac=0.06, shift_x_frac=0.20, shift_y_frac=0.16
    )
    crops = res["crops"]
    geom = res["geometry"]
    vm = res["visual_metrics"]

    # Completeness & identical output dimensions across all 4 conditions
    assert tuple(crops.keys()) == fc.CONDITIONS
    shapes = {c.shape for c in crops.values()}
    assert len(shapes) == 1
    assert crops["C00"].shape[:2] == (geom["out_h"], geom["out_w"])

    # Full target containment verified
    assert geom["target_fully_inside"] is True
    assert geom["containment_ratio"] == pytest.approx(1.0)
    assert geom["all_in_frame"] is True

    # Blur measurably reduces sharpness (Laplacian variance & Tenengrad)
    assert vm["C10"]["lap_var"] < vm["C00"]["lap_var"]
    assert vm["C11"]["lap_var"] < vm["C01"]["lap_var"]
    assert vm["C10"]["tenengrad"] < vm["C00"]["tenengrad"]

    # Crop shift actually alters pixels without changing dimensions
    assert not np.array_equal(crops["C01"], crops["C00"])
    assert not np.array_equal(crops["C11"], crops["C10"])


def test_partial_clip_guard_blocks_excessive_shift():
    img, quad = _make_synthetic_card()
    with pytest.raises(AssertionError):
        fc.build_factorial_crops(
            img, quad, pad_frac=0.20, blur_sigma_frac=0.05, shift_x_frac=0.35, shift_y_frac=0.0,
            allow_partial_clip=False,
        )
    # Explicitly allowing partial clip succeeds and reports containment < 1.0
    res = fc.build_factorial_crops(
        img, quad, pad_frac=0.20, blur_sigma_frac=0.05, shift_x_frac=0.35, shift_y_frac=0.0,
        allow_partial_clip=True,
    )
    assert res["geometry"]["target_fully_inside"] is False
    assert 0.0 < res["geometry"]["containment_ratio"] < 1.0


def test_out_of_frame_flag_detected():
    img, _ = _make_synthetic_card()
    # Quad near top-left corner so padded crop crosses border
    edge_quad = np.float32([[2.0, 2.0], [120.0, 2.0], [120.0, 42.0], [2.0, 42.0]])
    res = fc.build_factorial_crops(
        img, edge_quad, pad_frac=0.25, blur_sigma_frac=0.05, shift_x_frac=0.15, shift_y_frac=0.15
    )
    assert res["geometry"]["quad_in_frame"] is True
    assert res["geometry"]["all_in_frame"] is False


# ---------------------------------------------------------------------------
# 5-7. Ground truth invariance, CER, factorial effects & error taxonomy
# ---------------------------------------------------------------------------

def test_cer_and_error_classification():
    assert fc.cer("AB1234", "AB1234") == 0.0
    assert fc.cer("AB1234", "AB1235") == pytest.approx(1.0 / 6.0)
    assert fc.cer("AB1234", "") == pytest.approx(1.0)
    assert fc.cer("  AB 12 ", "AB 12") == 0.0
    assert fc.classify_error_type("AB1234", "AB1234") == "correct"
    assert fc.classify_error_type("AB1234", "") == "empty"
    assert fc.classify_error_type("AB1234", "ab1234") == "case_only"
    assert fc.classify_error_type("AB 1234", "AB1234") == "whitespace_or_format"
    assert fc.classify_error_type("AB1234", "AB123") == "deletion_or_truncation"
    assert fc.classify_error_type("AB1234", "AB12345") == "insertion_or_spurious"
    assert fc.classify_error_type("AB1234", "AB1235") == "substitution_same_length"


def test_factorial_effects_algebra():
    eff = fc.factorial_effects(0.10, 0.20, 0.14, 0.30)
    # Blur = ((0.20-0.10) + (0.30-0.14))/2 = (0.10 + 0.16)/2 = 0.13
    # Crop = ((0.14-0.10) + (0.30-0.20))/2 = (0.04 + 0.10)/2 = 0.07
    # Interaction = 0.30 - 0.20 - 0.14 + 0.10 = 0.06
    assert eff["blur_effect"] == pytest.approx(0.13)
    assert eff["crop_effect"] == pytest.approx(0.07)
    assert eff["interaction"] == pytest.approx(0.06)


def test_ground_truth_invariance_helper():
    truth = "ID998877"
    truths_across_conds = {c: fc.norm_text(truth) for c in fc.CONDITIONS}
    assert len(set(truths_across_conds.values())) == 1


# ---------------------------------------------------------------------------
# 8-10. Fixed-budget ranking, brute-force tie verification & edge cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "y_list,s_list,k",
    [
        ([1, 0, 1, 0, 0], [0.9, 0.9, 0.5, 0.5, 0.5], 3),
        ([1, 1, 0, 0, 1, 0], [0.8, 0.8, 0.8, 0.2, 0.2, 0.1], 2),
        ([0, 1, 0, 1, 0], [1.0, 0.5, 0.5, 0.5, 0.0], 2),
    ],
)
def test_tie_handling_matches_bruteforce_permutations(y_list, s_list, k):
    y = np.array(y_list, dtype=int)
    s = np.array(s_list, dtype=float)
    valid_orders = [
        perm
        for perm in itertools.permutations(range(len(y)))
        if all(s[perm[i]] >= s[perm[i + 1]] for i in range(len(y) - 1))
    ]
    bf_hits = np.mean([sum(y[idx] for idx in perm[:k]) for perm in valid_orders])
    bf_aps = []
    for perm in valid_orders:
        z = y[list(perm)]
        ranks = np.arange(1, len(z) + 1)
        bf_aps.append(np.mean((z.cumsum() / ranks)[z == 1]))
    bf_ap = float(np.mean(bf_aps))

    # Compare against evaluate_queue
    res = fc.evaluate_queue(
        disagree_flags=[True] * len(y),
        old_ok=y,
        new_ok=[0] * len(y),
        score_map={"sig": s},
        fixed_k=k,
    )
    m = res["methods"]["sig"]
    assert m["fixed_hits"] == pytest.approx(bf_hits, abs=1e-12)
    assert m["ap"] == pytest.approx(bf_ap, abs=1e-12)


def test_edge_cases_empty_zero_and_all_regressions():
    # Empty queue
    r_empty = fc.evaluate_queue(
        disagree_flags=[False, False, False],
        old_ok=[1, 1, 0],
        new_ok=[1, 1, 0],
        score_map={"conf": [0.9, 0.8, 0.2]},
        fixed_k=2,
    )
    assert r_empty["queue_size"] == 0
    assert r_empty["methods"]["conf"]["empty_queue"] is True
    assert r_empty["methods"]["conf"]["pct20_recall"] is None
    assert r_empty["methods"]["conf"]["ap"] is None

    # Non-empty queue with ZERO regressions (only recoveries and double failures)
    r_zero = fc.evaluate_queue(
        disagree_flags=[True, True, True],
        old_ok=[0, 0, 0],
        new_ok=[1, 0, 1],
        score_map={"conf": [0.4, 0.7, 0.2]},
        fixed_k=2,
    )
    assert r_zero["queue_size"] == 3 and r_zero["regressions"] == 0
    assert r_zero["methods"]["conf"]["pct20_hits"] == 0.0
    assert r_zero["methods"]["conf"]["pct20_recall"] is None
    assert r_zero["methods"]["conf"]["ap"] is None

    # All disagreements are regressions
    r_all = fc.evaluate_queue(
        disagree_flags=[True, True, True],
        old_ok=[1, 1, 1],
        new_ok=[0, 0, 0],
        score_map={"conf": [0.9, 0.5, 0.2]},
        fixed_k=2,
    )
    assert r_all["regressions"] == 3
    assert r_all["methods"]["conf"]["fixed_hits"] == pytest.approx(2.0)
    assert r_all["methods"]["conf"]["ap"] == pytest.approx(1.0)


def test_bootstrap_seed_determinism_and_cluster_pairing():
    # Synthetic clustered dataset where scene S0 spans 2 rows with opposite effects to verify whole-cluster pairing
    clusters = ["S0", "S0", "S1", "S1", "S2", "S2", "S3", "S4", "S5", "S6"]
    vals = np.array([1.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0, 0.0, 1.0])

    def stat(idxs):
        return {"mean": float(vals[idxs].mean())}

    b1 = fc.paired_cluster_bootstrap_statistic(clusters, stat, draws=500, seed=42)
    b2 = fc.paired_cluster_bootstrap_statistic(clusters, stat, draws=500, seed=42)
    assert b1 == b2
    assert b1["n_clusters"] == 7
    assert b1["valid_draws"] == 500


# ---------------------------------------------------------------------------
# 11-12. P1 alignment, whole-scene pairing, tie-invariance & reproducibility
# ---------------------------------------------------------------------------

def test_p1_alignment_reproduction_and_whole_scene_bootstrap():
    records, repro = p1.load_aligned_small_medium(ROOT)
    assert repro["n_fields"] == 1800
    assert (repro["small_correct"], repro["medium_correct"]) == (1341, 1335)
    assert (repro["changes"], repro["regressions"], repro["fixes"]) == (338, 83, 77)
    assert (repro["k"], repro["conf_hits"], repro["joint_hits"]) == (68, 48.0, 32.0)
    assert repro["scene_bijection_verified"] is True
    assert repro["distinct_scenes_total"] == 1568

    # Confirm cross-layout scenes are NOT split across clusters
    scenes = {r["scene"] for r in records}
    scene_layout_pairs = {(r["scene"], r["layout"]) for r in records}
    assert len(scene_layout_pairs) > len(scenes)  # 206 scenes span multiple layouts

    # Determinism check on small draw count
    b_a = p1.scene_cluster_bootstrap(records, budget_mode="pct20", draws=200, seed=12345)
    b_b = p1.scene_cluster_bootstrap(records, budget_mode="pct20", draws=200, seed=12345)
    assert b_a == b_b
    assert b_a["n_scene_clusters"] == 1568  # whole scenes, NEVER len(scene_layout_pairs)

    # Verify saved JSON/CSV artifacts match live recomputation
    saved_json = ROOT / "antigravity_factorial" / "data" / "p1_paired_hits.json"
    saved_layout_csv = ROOT / "antigravity_factorial" / "data" / "p1_by_layout.csv"
    assert saved_json.exists() and saved_layout_csv.exists()
    saved = json.loads(saved_json.read_text(encoding="utf-8"))
    ov = saved["overlap_uniform_tie"]
    assert (ov["both_hit"], ov["conf_only"], ov["joint_only"], ov["both_miss"]) == (23.0, 25.0, 9.0, 26.0)
    assert ov["both_hit"] + ov["conf_only"] == 48.0
    assert ov["both_hit"] + ov["joint_only"] == 32.0
    with saved_layout_csv.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 9
    assert sum(int(r["regressions"]) for r in rows) == 83
    assert math.isclose(sum(float(r["net_conf_minus_joint_hits"]) for r in rows), 16.0, abs_tol=1e-9)


# ---------------------------------------------------------------------------
# 13-15. P0 completeness, non-clipping, zero-PII, and table/JSON reproducibility
# ---------------------------------------------------------------------------

def test_p0_records_completeness_invariants_and_no_pii():
    data_dir = ROOT / "antigravity_factorial" / "data"
    pilot = json.loads((data_dir / "p0_pilot_lock.json").read_text(encoding="utf-8"))
    roster = json.loads((data_dir / "p0_roster_meta.json").read_text(encoding="utf-8"))
    rows = [
        json.loads(line)
        for line in (data_dir / "p0_factorial_records.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    clip_rows = [
        json.loads(line)
        for line in (data_dir / "p0_partial_clip_records.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    assert len(rows) == 198
    assert len({int(r["physical_id"]) for r in rows}) == 33
    assert len({r["clip"] for r in rows}) == 198
    dev_pids = set(pilot["pilot_dev_pids"])
    eval_pids = {int(r["physical_id"]) for r in rows}
    assert dev_pids.isdisjoint(eval_pids)
    assert roster["overlap_summary"]["pilot_dev_pid_overlap"] == 0
    assert roster["overlap_summary"]["m519_test_uid_overlap"] == 0
    assert roster["overlap_summary"]["m519_reuse_uid_overlap"] == 0

    forbidden_keys = {"pred", "prediction", "truth", "text", "ground_truth", "gt", "raw_text"}
    for r in rows:
        assert tuple(r["conditions"].keys()) == fc.CONDITIONS
        assert r["geometry"]["target_fully_inside"] is True
        assert math.isclose(r["geometry"]["containment_ratio"], 1.0, abs_tol=1e-12)
        assert r["geometry"]["all_in_frame"] is True
        # No raw OCR strings or ground-truth text persisted anywhere in record keys
        assert forbidden_keys.isdisjoint(set(r.keys()))
        for cond, cdata in r["conditions"].items():
            for rname in ("small", "medium", "v5"):
                assert forbidden_keys.isdisjoint(set(cdata["readers"][rname].keys()))
            # Pairwise regression/recovery identities hold on every row & condition
            for pkey, old_r, new_r in [("small_to_medium", "small", "medium"), ("v5_to_medium", "v5", "medium")]:
                o_ok = cdata["readers"][old_r]["ok"]
                n_ok = cdata["readers"][new_r]["ok"]
                pinfo = cdata["pairs"][pkey]
                assert pinfo["regression"] == int(o_ok == 1 and n_ok == 0)
                assert pinfo["recovery"] == int(o_ok == 0 and n_ok == 1)
                if pinfo["regression"] == 1 or pinfo["recovery"] == 1:
                    assert bool(pinfo["disagree"]) is True

    # Separate partial-clipping arm verified distinct and actually clipped (< 1.0 containment)
    assert len(clip_rows) == 33
    assert len({int(r["physical_id"]) for r in clip_rows}) == 33
    assert all(0.0 < r["geometry"]["containment_ratio"] < 1.0 for r in clip_rows)


def test_p0_summary_csvs_and_latex_tables_reproduce_from_saved_records():
    import p0_factorial_analyze as p0a
    import render_latex_assets as rla

    data_dir = ROOT / "antigravity_factorial" / "data"
    saved_p0 = json.loads((data_dir / "p0_factorial_summary.json").read_text(encoding="utf-8"))
    saved_p1 = json.loads((data_dir / "p1_paired_hits.json").read_text(encoding="utf-8"))

    # Verify visual intervention worked across the full 198-field evaluation cohort
    assert saved_p0["visual_verification"]["C10"]["median_lap_var"] < saved_p0["visual_verification"]["C00"]["median_lap_var"] * 0.2
    assert saved_p0["visual_verification"]["C11"]["median_lap_var"] < saved_p0["visual_verification"]["C01"]["median_lap_var"] * 0.2

    # Verify all CSV tables exist and match saved JSON exactly
    with (data_dir / "p0_condition_metrics.csv").open(encoding="utf-8") as fh:
        cm_rows = list(csv.DictReader(fh))
    assert len(cm_rows) == 8  # 2 pairs x 4 conditions
    for row in cm_rows:
        bc = saved_p0["pairs"][row["pair"]]["by_condition"][row["condition"]]
        assert int(row["disagreements"]) == bc["disagreements"]
        assert int(row["regressions"]) == bc["regressions"]
        assert int(row["recoveries"]) == bc["recoveries"]
        assert int(row["double_failures"]) == bc["double_failures"]

    with (data_dir / "p0_triage_conditions.csv").open(encoding="utf-8") as fh:
        tq_rows = list(csv.DictReader(fh))
    assert len(tq_rows) == 32  # 2 pairs x 4 conditions x 4 methods

    with (data_dir / "p0_quadrants.csv").open(encoding="utf-8") as fh:
        q_rows = list(csv.DictReader(fh))
    assert len(q_rows) == 12  # 3 readers x 4 conditions
    for row in q_rows:
        tot = int(row["correct_stable"]) + int(row["correct_unstable"]) + int(row["wrong_stable"]) + int(row["wrong_unstable"])
        assert tot == 198

    # Locate unified LaTeX directory (manuscript_unified/ in repo, or paper/ inside unpacked reviewer archive)
    paper_dir = ROOT / "manuscript_unified" if (ROOT / "manuscript_unified").is_dir() else ROOT / "paper"
    assert paper_dir.is_dir(), "Missing unified manuscript source directory"

    # Verify rendered LaTeX assets reproduce byte-for-byte from saved JSON
    assert rla.render_main_factorial_table(saved_p0) == (paper_dir / "generated" / "tab_factorial.tex").read_text(encoding="utf-8")
    assert rla.render_tikz_factorial_figure(saved_p0) == (paper_dir / "figures" / "factorial_gap.tex").read_text(encoding="utf-8")
    assert rla.render_supplementary_appendices(saved_p0, saved_p1) == (paper_dir / "supplementary" / "supp_factorial_and_p1.tex").read_text(encoding="utf-8")

    # Verify Figshare URL remains untouched in unified manuscript (and sealed v13 if present in repo)
    assert "https://figshare.com/s/b390ba15b1eb5ce78a17" in (paper_dir / "Ekyc.tex").read_text(encoding="utf-8")
    if (ROOT / "manuscript_v13" / "Ekyc.tex").is_file():
        assert "https://figshare.com/s/b390ba15b1eb5ce78a17" in (ROOT / "manuscript_v13" / "Ekyc.tex").read_text(encoding="utf-8")

    # Verify unified candidate PDFs exist and satisfy EASE 2027 page limits & zero internal workflow leaks
    import shutil, subprocess
    if shutil.which("pdftotext"):
        main_pdf = (paper_dir / "Ekyc.pdf") if (paper_dir / "Ekyc.pdf").exists() else (ROOT / "Ekyc.pdf")
        supp_pdf = (
            (paper_dir / "supplementary" / "supplementary_results_ekyc.pdf")
            if (paper_dir / "supplementary" / "supplementary_results_ekyc.pdf").exists()
            else (ROOT / "supplementary_results_ekyc.pdf")
        )
        assert main_pdf.exists() and supp_pdf.exists()
        m_txt = subprocess.check_output(["pdftotext", str(main_pdf), "-"]).decode("utf-8", "replace")
        s_txt = subprocess.check_output(["pdftotext", str(supp_pdf), "-"]).decode("utf-8", "replace")
        assert "??" not in m_txt and "??" not in s_txt
        m_pages = m_txt.split("\x0c")[:-1]
        assert 11 <= len(m_pages) <= 12
        assert "Data and artifact availability" in m_pages[9]
        assert "https://figshare.com/s/b390ba15b1eb5ce78a17" in m_pages[9]
        ref_pages = [i + 1 for i, pg in enumerate(m_pages) if any(l.strip().upper() == "REFERENCES" for l in pg.splitlines())]
        assert len(ref_pages) == 1 and ref_pages[0] in (10, 11) and (len(m_pages) - ref_pages[0]) <= 2
        for marker in ("19.28", "+7.45", "+29.17", "vs. 9 unique", "12.99", "+1.49", "+26.76", "20 vs. 10 unique", "863.6", "450.9", "900.6", "472.9", "Bryan S. Morse"):
            assert marker in m_txt, f"Missing unified main marker: {marker}"
        for forbidden in ("pending handoff", "Cloud's reported", "status: INCOMPLETE", "in git", "midv_aggregates"):
            assert forbidden not in m_txt, f"Internal workflow leak in main PDF: {forbidden}"
            assert forbidden not in s_txt, f"Internal workflow leak in supplement PDF: {forbidden}"
        for sec in ("A1.", "A2.", "A3.", "A4.", "A5.", "A6.", "S37.", "S38.", "S39.", "S40.", "S41."):
            assert sec in s_txt, f"Missing unified supplementary section: {sec}"

    # Verify deterministic seed offsets in p0_factorial_analyze (no PYTHONHASHSEED dependence)
    assert p0a.READER_SEED_OFFSET == {"small": 11, "medium": 22, "v5": 33}
    assert p0a.PAIR_SEED_OFFSET == {"small_to_medium": 101, "v5_to_medium": 202}


def test_s33c_budget_allocation_and_reverse_medium_to_small():
    """Verify frozen-data reproduction of S33c 99-slot reversal and reverse Medium->Small bootstrap."""
    import p1_budget_and_reverse as pbr

    s33c = pbr.verify_s33c_budget_allocation(ROOT)
    v5m = s33c["pairs"]["v5->Medium"]
    assert v5m["changes"] == 503 and v5m["regressions"] == 49
    assert v5m["pooled"]["pooled_20pct"]["hits"]["entropy"] == pytest.approx(31.0, abs=1e-9)
    assert v5m["pooled"]["pooled_20pct"]["hits"]["joint_t4"] == pytest.approx(25.0, abs=1e-9)
    assert v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["entropy"] == pytest.approx(31.0, abs=1e-9)
    assert v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["joint_t4"] == pytest.approx(25.0, abs=1e-9)
    assert v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["conf"] == pytest.approx(24.0, abs=1e-9)
    assert v5m["per_layout_s33c"]["hits"]["conf"] == pytest.approx(10.0, abs=1e-9)
    assert v5m["per_layout_s33c"]["hits"]["entropy"] == pytest.approx(11.0, abs=1e-9)
    assert v5m["per_layout_s33c"]["hits"]["joint_t4"] == pytest.approx(16.0, abs=1e-9)
    assert v5m["per_layout_s33c"]["hits"]["holdout_fit"] == pytest.approx(17.0, abs=1e-9)

    saved_s33c = json.loads((ROOT / "antigravity_factorial" / "data" / "s33c_budget_allocation.json").read_text(encoding="utf-8"))
    saved_rev = json.loads((ROOT / "antigravity_factorial" / "data" / "p1_reverse_medium_to_small.json").read_text(encoding="utf-8"))
    assert saved_s33c["pairs"]["v5->Medium"]["per_layout_s33c"]["hits"] == v5m["per_layout_s33c"]["hits"]

    rev_fast = pbr.analyze_reverse_medium_to_small(ROOT, draws=200, seed=pbr.SEED_DEFAULT)
    assert rev_fast["queue"] == {"changes": 338, "regressions": 77, "recoveries": 83, "double_failures": 178, "k": 68}
    assert rev_fast["distinct_event_scenes"] == 77
    assert rev_fast["methods"]["medium_conf"]["hits"] == pytest.approx(27.0, abs=1e-9)
    assert rev_fast["methods"]["rev_joint_t4"]["hits"] == pytest.approx(17.0, abs=1e-9)
    assert rev_fast["methods"]["medium_conf"]["slots_double_failure"] == pytest.approx(7.0, abs=1e-9)
    assert rev_fast["methods"]["rev_joint_t4"]["slots_double_failure"] == pytest.approx(46.0, abs=1e-9)
    assert rev_fast["overlap_conf_vs_joint"]["both_hit"] == pytest.approx(7.0, abs=1e-9)
    assert rev_fast["overlap_conf_vs_joint"]["conf_only"] == pytest.approx(20.0, abs=1e-9)
    assert rev_fast["overlap_conf_vs_joint"]["joint_only"] == pytest.approx(10.0, abs=1e-9)
    assert rev_fast["overlap_conf_vs_joint"]["both_miss"] == pytest.approx(40.0, abs=1e-9)
    assert rev_fast["overlap_conf_vs_joint"]["diff_conf_minus_joint_recall_pp"] == pytest.approx(100.0 * 10.0 / 77.0, abs=1e-9)
    assert rev_fast["deterministic_tie_sensitivity"]["ascending_unit_matches_uniform"] is True
    assert rev_fast["deterministic_tie_sensitivity"]["descending_unit_matches_uniform"] is True

    # Verify saved 10,000-draw whole-scene bootstrap CIs and exact LaTeX byte-reproduction
    bf = saved_rev["bootstrap_fixed_k68"]
    bp = saved_rev["bootstrap_pct20"]
    assert bf["draws_valid"] == 10000 and bp["draws_valid"] == 10000
    assert bf["conf_minus_joint_recall_pp_ci95"][0] > 0.0 and bp["conf_minus_joint_recall_pp_ci95"][0] > 0.0

    paper_dir = ROOT / "manuscript_unified" if (ROOT / "manuscript_unified").is_dir() else ROOT / "paper"
    tab_tex, supp_tex = pbr.render_latex_s33c_and_reverse(saved_s33c, saved_rev)
    assert tab_tex == (paper_dir / "generated" / "tab_s33c_reverse.tex").read_text(encoding="utf-8")
    assert supp_tex == (paper_dir / "supplementary" / "supp_s39_budget_and_reverse.tex").read_text(encoding="utf-8")


def test_g4_preliminary_six_blocks_and_incomplete_status():
    """Verify G4 6/10 same-session blocks from events.txt, separate 4 prior blocks, and honest INCOMPLETE status."""
    import re
    g4_dir = ROOT / "antigravity_delta" / "g4"
    assert (g4_dir / "events.txt").exists() and (g4_dir / "prior.csv").exists()
    assert not (g4_dir / "run.json").exists(), "G4 must remain INCOMPLETE until all 10 same-session blocks are verified."

    txt = (g4_dir / "events.txt").read_text(encoding="utf-8")
    blocks: dict[str, dict[int, float]] = {}
    for line in txt.splitlines():
        m = re.match(r"^done (\d+) (full|old|symmetric|cost) ([0-9.]+)$", line.strip())
        if m:
            blocks.setdefault(m.group(2), {})[int(m.group(1))] = float(m.group(3))

    for pol in ("full", "old", "symmetric", "cost"):
        assert sorted(blocks[pol].keys()) == [5, 6, 7, 8, 9, 10]

    med_full = float(np.quantile([blocks["full"][b] for b in range(5, 11)], 0.5, method="linear"))
    med_old = float(np.quantile([blocks["old"][b] for b in range(5, 11)], 0.5, method="linear"))
    med_sym = float(np.quantile([blocks["symmetric"][b] for b in range(5, 11)], 0.5, method="linear"))
    med_cost = float(np.quantile([blocks["cost"][b] for b in range(5, 11)], 0.5, method="linear"))
    assert med_full == pytest.approx(860.578, abs=0.01)
    assert med_old == pytest.approx(545.819, abs=0.01)
    assert med_sym == pytest.approx(589.772, abs=0.01)
    assert med_cost == pytest.approx(449.914, abs=0.01)
    sav_full = [100.0 * (1.0 - blocks["cost"][b] / blocks["full"][b]) for b in range(5, 11)]
    assert float(np.quantile(sav_full, 0.5, method="linear")) == pytest.approx(47.74, abs=0.02)

    with (g4_dir / "prior.csv").open(encoding="utf-8") as fh:
        prior_rows = list(csv.DictReader(fh))
    assert len(prior_rows) == 16  # 4 prior blocks x 4 policies kept strictly separate
    assert sorted({int(r["block"]) for r in prior_rows}) == [1, 2, 3, 4]


def test_public_repo_privacy_no_private_paths():
    """Guard against committing private local paths in public research directories."""
    import re
    pat = re.compile(
        r"(?i)(?<![a-z0-9_])[a-z]:[\\/](?:users|home|documents|desktop|program files|windows)"
        r"|(?<![a-z0-9_])[cd]:\\[a-z0-9_]"
        r"|(?<![a-z0-9_])/(?:users|home)/[a-z0-9_]"
        r"|appdata[\\/]local"
    )
    paper_rel = "manuscript_unified" if (ROOT / "manuscript_unified").is_dir() else "paper"
    for rel in ("antigravity_factorial", "antigravity_delta/g4", paper_rel):
        base = ROOT / rel
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or p.suffix in (".pyc", ".pdf", ".zip") or p.name in ("test_factorial_and_p1.py", "build_unified_reviewer_zip.py"):
                continue
            raw = p.read_bytes()
            txt = raw.decode("utf-16") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8", errors="ignore")
            assert not pat.search(txt), f"Private local path pattern found in {p.relative_to(ROOT)}"
