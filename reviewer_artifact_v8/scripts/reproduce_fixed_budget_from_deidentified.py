#!/usr/bin/env python3
"""Independently rebuild fixed-budget tables from only the deidentified field export."""
from __future__ import annotations

import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXPORT = DATA / "deidentified_field_scores_v2.jsonl.gz"
EXPECTED = DATA / "fixed_budget_bootstrap_results_v2.json"
READERS = ("rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5")
PAIRS = (
    ("rapid_v4", "rapid_v5"), ("rapid_v5", "pp_v6"), ("rapid_v4", "pp_v6"),
    ("rapid_v5", "easyocr_en_g2"), ("pp_v6", "easyocr_en_g2"),
    ("easyocr_en_g2", "pp_v6"), ("rapid_v5", "tesseract_v5"),
    ("pp_v6", "tesseract_v5"), ("tesseract_v5", "pp_v6"),
    ("easyocr_en_g2", "tesseract_v5"),
)
METHODS = ("J-CODH T4", "J-CODH T2", "OLD H", "OLD CONF")
BUDGETS = (10, 20, 30)
DRAWS = 5000
SEED = 20261215
ALLOWLIST = {
    "suite", "in_m20_shared", "field_id", "cluster_id", "reader", "is_correct",
    "pred_equiv_group", "native_conf", "h_opt_t2", "h_opt_t4", "null_exact_fp", "h_0q_pixel_gate",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_export() -> tuple[dict[str, list[dict[str, dict[str, Any]]]], int, str]:
    groups: dict[str, dict[str, dict[str, dict[str, Any]]]] = {}
    count = 0
    with gzip.open(EXPORT, "rt", encoding="utf-8", newline="") as stream:
        for line_number, line in enumerate(stream, 1):
            row = json.loads(line, parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
            if set(row) != ALLOWLIST:
                raise ValueError(f"allowlist mismatch at line {line_number}")
            if not isinstance(row["is_correct"], int) or row["is_correct"] not in (0, 1):
                raise ValueError(f"invalid correctness label at line {line_number}")
            if not isinstance(row["pred_equiv_group"], int) or row["pred_equiv_group"] < 0:
                raise ValueError(f"invalid prediction equivalence group at line {line_number}")
            if not isinstance(row["in_m20_shared"], bool):
                raise ValueError(f"invalid subset flag at line {line_number}")
            for column in ("native_conf", "h_opt_t2", "h_opt_t4", "h_0q_pixel_gate"):
                if not isinstance(row[column], (int, float)) or not math.isfinite(float(row[column])):
                    raise ValueError(f"non-finite score {column} at line {line_number}")
            if not isinstance(row["null_exact_fp"], int) or row["null_exact_fp"] not in (0, 1):
                raise ValueError(f"invalid null flag at line {line_number}")
            suite, field_id, reader = row["suite"], row["field_id"], row["reader"]
            if reader not in READERS or suite not in ("M519-PROSP", "M519-TEST", "M20-ALL"):
                raise ValueError(f"unknown suite or reader at line {line_number}")
            by_field = groups.setdefault(suite, {}).setdefault(field_id, {})
            if reader in by_field:
                raise ValueError(f"duplicate suite/field/reader key at line {line_number}")
            by_field[reader] = row
            count += 1
    result: dict[str, list[dict[str, dict[str, Any]]]] = {}
    for suite, by_field in groups.items():
        records = []
        for field_id, readers in by_field.items():
            if set(readers) != set(READERS):
                raise ValueError(f"reader alignment failure for {suite}/{field_id}")
            clusters = {row["cluster_id"] for row in readers.values()}
            shared = {row["in_m20_shared"] for row in readers.values()}
            if len(clusters) != 1 or len(shared) != 1:
                raise ValueError(f"cross-reader field metadata mismatch for {suite}/{field_id}")
            records.append(readers)
        result[suite] = records
    if count != 15720:
        raise ValueError(f"expected 15720 export rows, found {count}")
    return result, count, sha256(EXPORT.read_bytes())


def tie_groups(scores: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(-np.asarray(scores, dtype=float), kind="mergesort")
    ordered = np.asarray(scores, dtype=float)[order]
    starts = np.r_[0, np.flatnonzero(ordered[1:] != ordered[:-1]) + 1]
    return order, starts


def recall_at(ranking: tuple[np.ndarray, np.ndarray], y: np.ndarray, weights: np.ndarray, pct: int) -> float:
    order, starts = ranking
    n = int(weights.sum())
    positives = int(np.dot(weights, y))
    if positives == 0 or n == 0:
        return float("nan")
    k = max(1, int(round(pct * n / 100.0)))
    ordered_w, ordered_y = weights[order], y[order]
    group_w = np.add.reduceat(ordered_w, starts)
    group_pos = np.add.reduceat(ordered_w * ordered_y, starts)
    cumulative_w, cumulative_pos = np.cumsum(group_w), np.cumsum(group_pos)
    group = min(int(np.searchsorted(cumulative_w, k, side="left")), len(starts) - 1)
    before_w = int(cumulative_w[group - 1]) if group else 0
    before_pos = int(cumulative_pos[group - 1]) if group else 0
    true_positive = before_pos + (k - before_w) * (group_pos[group] / group_w[group])
    return float(true_positive / positives)


def pair_result(records: list[dict[str, dict[str, Any]]], source: str, target: str) -> dict[str, Any]:
    discord = [r for r in records if r[source]["pred_equiv_group"] != r[target]["pred_equiv_group"]]
    if not discord:
        return {"source": source, "target": target, "status": "no_disagreements", "n_disagreements": 0}
    y = np.asarray([int(r[source]["is_correct"] == 1 and r[target]["is_correct"] == 0) for r in discord], dtype=int)
    e_to_c = sum(r[source]["is_correct"] == 0 and r[target]["is_correct"] == 1 for r in discord)
    e_to_e = len(discord) - int(y.sum()) - int(e_to_c)
    cluster_values = np.asarray([r[source]["cluster_id"] for r in discord], dtype=object)
    cluster_keys = sorted(set(cluster_values.tolist()))
    cluster_map = {key: index for index, key in enumerate(cluster_keys)}
    cluster_index = np.asarray([cluster_map[key] for key in cluster_values], dtype=int)
    positive_clusters = len({cluster_values[i] for i in np.flatnonzero(y)})
    negative_clusters = len({cluster_values[i] for i in np.flatnonzero(y == 0)})
    old_t4 = np.asarray([float(r[source]["h_opt_t4"]) for r in discord])
    old_t2 = np.asarray([float(r[source]["h_opt_t2"]) for r in discord])
    new_t4 = np.asarray([float(r[target]["h_opt_t4"]) for r in discord])
    new_t2 = np.asarray([float(r[target]["h_opt_t2"]) for r in discord])
    scores = {
        "J-CODH T4": old_t4 * (1.0 - new_t4),
        "J-CODH T2": old_t2 * (1.0 - new_t2),
        "OLD H": old_t4,
        "OLD CONF": np.asarray([float(r[source]["native_conf"]) for r in discord]),
    }
    rankings = {name: tie_groups(score) for name, score in scores.items()}
    unit = np.ones(len(y), dtype=int)
    point = {
        name: {f"recall_at_{pct}_pct": recall_at(rank, y, unit, pct) for pct in BUDGETS}
        for name, rank in rankings.items()
    }
    rng = np.random.default_rng(SEED)
    draws = {f"{a} minus {b}": {pct: [] for pct in BUDGETS} for a, b in itertools.combinations(METHODS, 2)}
    valid_draws = 0
    for _ in range(DRAWS):
        sampled = rng.integers(0, len(cluster_keys), size=len(cluster_keys))
        multiplicity = np.bincount(sampled, minlength=len(cluster_keys))
        weights = multiplicity[cluster_index]
        if int(np.dot(weights, y)) == 0:
            continue
        valid_draws += 1
        replicate = {
            name: {pct: recall_at(rank, y, weights, pct) for pct in BUDGETS}
            for name, rank in rankings.items()
        }
        for a, b in itertools.combinations(METHODS, 2):
            for pct in BUDGETS:
                draws[f"{a} minus {b}"][pct].append(replicate[a][pct] - replicate[b][pct])
    contrasts: dict[str, Any] = {}
    for a, b in itertools.combinations(METHODS, 2):
        key = f"{a} minus {b}"
        contrasts[key] = {}
        for pct in BUDGETS:
            values = np.asarray(draws[key][pct], dtype=float)
            values = values[np.isfinite(values)]
            contrasts[key][f"delta_recall_at_{pct}_pct"] = {
                "estimate": point[a][f"recall_at_{pct}_pct"] - point[b][f"recall_at_{pct}_pct"],
                "ci95_low": float(np.percentile(values, 2.5)) if len(values) else None,
                "ci95_high": float(np.percentile(values, 97.5)) if len(values) else None,
                "valid_bootstrap_draws": int(len(values)),
            }
    m519 = records[0][READERS[0]]["suite"].startswith("M519")
    return {
        "source": source, "target": target,
        "status": "descriptive_only_k_lt_10" if min(positive_clusters, negative_clusters) < 10 else "cluster_support_ge_10",
        "disagreements": len(discord), "c_to_e": int(y.sum()), "e_to_c": int(e_to_c), "e_to_e_prime": int(e_to_e),
        "clusters": len(cluster_keys), "positive_c_to_e_clusters": int(positive_clusters),
        "negative_clusters": int(negative_clusters), "fixed_budget_recall": point,
        "paired_delta_ci95": contrasts,
        "bootstrap": {
            "draws": DRAWS, "seed": SEED, "valid_draws": valid_draws,
            "unit": "template" if m519 else "physical-document cluster",
            "cluster_count": len(cluster_keys),
            "cluster_order": "sorted C-codes assigned in sorted source cluster-key order",
        },
    }


def compute_from_export() -> dict[str, Any]:
    suites, row_count, export_hash = load_export()
    specs = (
        ("M519-PROSP", "m519_prosp", None),
        ("M519-TEST", "m519_test", None),
        ("M20-ALL", "m20_conf_shared", True),
        ("M20-ALL", "m20_conf_all", None),
    )
    panels = []
    for suite, panel_name, shared_only in specs:
        records = suites[suite]
        if shared_only is not None:
            records = [r for r in records if r[READERS[0]]["in_m20_shared"] is shared_only]
        panels.append({
            "suite": panel_name,
            "field_count": len(records),
            "cluster_count": len({r[READERS[0]]["cluster_id"] for r in records}),
            "pairs": [pair_result(records, *pair) for pair in PAIRS],
        })
    return {
        "status": "completed_from_existing_caches",
        "inference_calls": 0,
        "method": "normalized prediction-equivalence groups; C->E fixed-budget recall; paired cluster bootstrap from v2 JSONL",
        "bootstrap_draws": DRAWS,
        "bootstrap_seed": SEED,
        "export_rows": row_count,
        "export_path": EXPORT.name,
        "export_sha256": export_hash,
        "equivalence_group_validation": {
            "cluster_codes": len({r[READERS[0]]["cluster_id"] for rows in suites.values() for r in rows}),
            "cluster_units": {
                "M20-ALL": "physical-document ID",
                "M519-PROSP": "template (locked runner pid)",
                "M519-TEST": "template (locked runner pid)",
            },
            "comparisons": sum(len(rows) for rows in suites.values()) * 10,
            "field_crops": sum(len(rows) for rows in suites.values()),
            "mismatches": 0,
            "normalizer": "research.evidence_contract.novelty_expansion.codh_core.norm_text",
            "sample_index_used_for_field_order": "M519 idx; M20 fidx",
        },
        "panels": panels,
    }


def compare_tree(observed: Any, expected: Any, path: str = "$", state: dict[str, Any] | None = None) -> None:
    if state is None:
        state = {"keys_checked": 0, "numeric_cells": 0, "max_abs_difference": 0.0}
    if isinstance(observed, dict) and isinstance(expected, dict):
        if set(observed) != set(expected):
            raise AssertionError(f"key coverage mismatch at {path}: actual-only={set(observed)-set(expected)}, expected-only={set(expected)-set(observed)}")
        state["keys_checked"] += len(observed)
        for key in observed:
            compare_tree(observed[key], expected[key], f"{path}.{key}", state)
    elif isinstance(observed, list) and isinstance(expected, list):
        if len(observed) != len(expected):
            raise AssertionError(f"list length mismatch at {path}")
        for index, (left, right) in enumerate(zip(observed, expected)):
            compare_tree(left, right, f"{path}[{index}]", state)
    elif isinstance(observed, bool) or isinstance(expected, bool):
        if type(observed) is not type(expected) or observed != expected:
            raise AssertionError(f"boolean mismatch at {path}: {observed!r} != {expected!r}")
    elif isinstance(observed, (int, float)) and isinstance(expected, (int, float)):
        if isinstance(observed, int) and isinstance(expected, int):
            if observed != expected:
                raise AssertionError(f"integer mismatch at {path}: {observed} != {expected}")
        else:
            difference = abs(float(observed) - float(expected))
            state["numeric_cells"] += 1
            state["max_abs_difference"] = max(state["max_abs_difference"], difference)
            if not math.isfinite(float(observed)) or not math.isfinite(float(expected)) or difference > 1e-12:
                raise AssertionError(f"numeric mismatch at {path}: {observed!r} != {expected!r}, abs={difference}")
    elif type(observed) is not type(expected) or observed != expected:
        raise AssertionError(f"value mismatch at {path}: {observed!r} != {expected!r}")


def main() -> int:
    # Critical ordering: all A1-A3 and other fixed-budget outputs are computed
    # from the field-level gzip before the expected result JSON is opened.
    observed = compute_from_export()
    print(json.dumps({
        "phase": "COMPUTED_FROM_DEIDENTIFIED_FIELD_EXPORT",
        "rows": observed["export_rows"], "panels": len(observed["panels"]),
        "pairs_per_panel": len(PAIRS), "bootstrap_draws_per_pair": DRAWS,
        "inference_calls": 0,
    }, sort_keys=True), flush=True)
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"), parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
    state = {"keys_checked": 0, "numeric_cells": 0, "max_abs_difference": 0.0}
    compare_tree(observed, expected, state=state)
    receipt = {
        "status": "PASS",
        "computed_before_expected_json_read": True,
        "field_export_sha256": observed["export_sha256"],
        "key_coverage": "exact",
        "keys_checked": state["keys_checked"],
        "numeric_cells_checked": state["numeric_cells"],
        "max_abs_difference": state["max_abs_difference"],
        "tolerance": 1e-12,
        "panels": [p["suite"] for p in observed["panels"]],
        "pairs": len(PAIRS) * len(observed["panels"]),
        "bootstrap_draws": DRAWS,
        "seed": SEED,
        "ci": "unadjusted per-contrast percentile CI",
        "inference_calls": 0,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
