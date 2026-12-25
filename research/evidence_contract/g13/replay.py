"""Replay the fixed G13 pilot from private observations. Output numeric evidence only."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import mean, median

import cv2
import torch

from .pilot import prediction, refs, schema
from .pilot_analysis import analyze, compare, load_rows, matched_gate_budget
from .run_modular import CONFIGS, LOCAL, LOCK, MANIFEST, READER, mrz_gate
from .score import judge
from .verify_inputs import read, sha, verify
from .vlm import raw_path


def check_modular(rows, records, run, arm):
    observations = {row["physical_document_id"]: row for row in rows}
    recovered, states, time = Counter(), Counter(), []
    threshold = read(LOCK)["review_thresholds"][READER]["fixed_completion"]
    for i, r in enumerate(records):
        mode, kind = r["capture_modality"], r["document_type"]
        raw = read(run / f"{i:03d}_{arm}.json")
        row = observations[r["physical_document_id"]]
        cap = row[mode]
        fields = refs(r)
        preds = {k: prediction(k, raw["raw_fields"].get(k), kind) for k in fields}
        tokens = raw["tokens"]
        g = cap["gates"]
        measured_confidence = mean(t["confidence"] for t in tokens) if tokens else 0.0
        if (preds != cap["predictions"] or row["fields"] != fields or g != raw["gates"]
                or not math.isclose(cap["confidence"], measured_confidence)
                or g["schema"] != schema(preds, fields)
                or g["mrz"] != mrz_gate(tokens, r["MRZ_applicability"])
                or g["confidence"] != bool(tokens and cap["confidence"] >= threshold)
                or g["combined"] != all(g[k] is not False for k in ("schema", "mrz", "quality", "confidence"))):
            raise ValueError("Saved modular predictions or gate computation do not replay")
        for key, spec in fields.items():
            if any(judge(prediction(key, t["text"], kind), spec)[0] == "correct" for t in tokens):
                recovered[mode] += 1
        states[raw["mode"]] += 1
        time.append(raw["reader_geometry_gate_seconds"] + raw["quality_seconds"])
    return dict(exact_label_free_standalone_tokens=dict(recovered),
                geometry_modes=dict(states), observed_seconds_sum=sum(time),
                observed_seconds_median=median(time))


def replay(run, orientation):
    inputs = verify(run)
    records = [json.loads(line) for line in MANIFEST.read_bytes().splitlines()]
    td3 = {r["physical_document_id"] for r in records if r["MRZ_applicability"]}
    eval_paths = {key: run / (key + ".jsonl") for key in CONFIGS}
    eval_paths["vlm"] = LOCAL / "vlm_base_raw" / "observations.jsonl"
    rows = {key: load_rows(p) for key, p in eval_paths.items()}
    report = {key: analyze(data, td3) for key, data in rows.items()}
    for arm in CONFIGS:
        report[arm]["runtime_and_token_diagnostic"] = check_modular(rows[arm], records, run, arm)
    vlm_raw = [read(raw_path(r["physical_document_id"], r["capture_modality"])) for r in records]
    vlm_config = read(LOCAL / "vlm_base_raw/config.json")
    seconds = [r["wall_seconds"] for r in vlm_raw]
    report["vlm"]["runtime"] = dict(
        generation_seconds_sum=sum(seconds), generation_seconds_median=median(seconds),
        cold_load_seconds=vlm_raw[0]["cold_load_seconds"],
        peak_allocated_bytes=max(r["peak_allocated_bytes"] for r in vlm_raw),
        max_process_rss_bytes=max(r["process_rss_bytes"] for r in vlm_raw),
        cuda_device=vlm_raw[0]["device"], torch_version=vlm_raw[0]["torch_version"],
        max_token_hits=sum(r["generated_tokens"] == vlm_config["max_new_tokens"] for r in vlm_raw),
    )
    report.update(
        input_audit=inputs, modular_run=read(run / "run.json"), vlm_run=vlm_config,
        saved_scored_rows_sha256={key: sha(p) for key, p in eval_paths.items()},
        oracle_transitions=compare(rows["predicted"], rows["oracle"]),
        vlm_matched_common_schema=matched_gate_budget(rows["predicted"], rows["vlm"], "schema"),
        full_coverage_accepted_capture_risk={
            key: sum(any(judge(row[m]["predictions"][f], spec)[0] != "correct"
                         for f, spec in row["fields"].items()) for row in data for m in ("scan", "photo"))
            for key, data in rows.items()
        },
        full_coverage_captures=len(records),
        replay_environment=dict(opencv=cv2.__version__, torch=str(torch.__version__)),
    )
    if orientation:
        corrected = load_rows(orientation / "observations.jsonl")
        report["oracle_author_order_sensitivity"] = {
            "reprocessed_captures": len(list(orientation.glob("*_oracle.json"))),
            "config": read(orientation / "config.json"),
            "scored_rows_sha256": sha(orientation / "observations.jsonl"),
            "predicted_to_corrected_transitions": compare(rows["predicted"], corrected),
            "outcomes": analyze(corrected, td3),
        }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modular", type=Path)
    parser.add_argument("--orientation", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.modular, args.orientation), indent=2, sort_keys=True, allow_nan=False))
