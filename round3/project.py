"""Regenerate the five deidentified input CSVs from existing public records."""

import csv
import gzip
import json
import zipfile

from validate import HERE, ROOT, lines, manifest, pairs, read


def ranks(keys):
    return {k: i for i, k in enumerate(sorted(set(keys)), 1)}


def write(path, records):
    entries = list(records)
    columns = list(dict.fromkeys(k for row in entries for k in row))
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=columns, lineterminator="\r\n")
        out.writeheader()
        for row in entries:
            out.writerow({k: int(v) if type(v) is bool else v for k, v in row.items()})


def fronts():
    val, groups = read(ROOT / "revision13/scene_groups.json")
    scenes = ranks(groups)
    seen = set(val)
    doc = read(ROOT / "reviewer_artifact_v12/results/doc_scores.json")
    test = read(ROOT / "revision13/test.json")
    widths = lines(ROOT / "antigravity_delta/data/width.jsonl")[96:]
    dims = read(ROOT / "round2/dimensions.json")
    for i, (x, g, d, t, (idx, w, h)) in enumerate(
        zip(widths, groups, doc, test, dims, strict=True)
    ):
        assert i == idx == d["unit"] == t["i"]
        row = {
            "field_ordinal": i,
            "scene_group": scenes[g],
            "layout_group": t["g"] + 1,
            "scene_seen_in_validation": g in seen,
            "outside_frame": d["outside"],
            "padded_crop_w": w,
            "padded_crop_h": h,
            "projected_width_at_h48": 48 * w / h,
        }
        for name, raw, base in zip(
            ["v4", "v5", "small", "medium"], x[2], t["r"], strict=True
        ):
            keys = [
                "string_changed_width",
                "fold_changed_width",
                "correct_w320",
                "correct_w480",
                "confidence_w320",
                "t4_w320",
                "confidence_w480",
                "t4_w480",
            ]
            for key, value in zip(keys, raw, strict=True):
                row[name + "_" + key] = value
            for key in ["entropy", "gini", "margin", "minimum", "empty"]:
                row[name + "_" + key] = base[key]
        for j, (a, b) in enumerate(pairs[:4]):
            for k, width in enumerate([320, 480]):
                row[f"{a}_to_{b}_disagree_w{width}"] = x[3][k][j]
        yield row


def factorial():
    records = lines(ROOT / "antigravity_factorial/data/p0_factorial_records.jsonl")
    ids = ranks(x["physical_id"] for x in records)
    for x in records:
        for c, v in sorted(x["conditions"].items()):
            row = {
                "field_ordinal": x["field_id"],
                "id_group": ids[x["physical_id"]],
                "condition": c,
                "reference_length": x["ref_len"],
                "reference_ascii": x["ref_is_ascii"],
            }
            for k in [
                "field_w",
                "field_h",
                "pad_px",
                "out_w",
                "out_h",
                "dx_px",
                "dy_px",
                "sigma_px",
                "target_fully_inside",
                "containment_ratio",
                "quad_in_frame",
                "all_in_frame",
            ]:
                row[k] = x["geometry"][k]
            for k in [
                "crop_h",
                "crop_w",
                "lap_var",
                "tenengrad",
                "rms_contrast",
                "michelson",
                "brightness",
            ]:
                row[k] = v["visual"][k]
            for m in ["v5", "small", "medium"]:
                for key in [
                    "ok",
                    "cer",
                    "empty",
                    "pred_len",
                    "len_diff",
                    "conf",
                    "entropy",
                    "margin",
                    "gini",
                    "minimum",
                    "t2",
                    "t4",
                    "t4_raw",
                    "null_fixed_point",
                    "ocr_calls_total",
                    "ocr_calls_extra",
                    "changed_from_C00",
                    "edit_dist_from_C00",
                ]:
                    row[m + "_" + key] = v["readers"][m][key]
            for pair in ["small_to_medium", "v5_to_medium"]:
                for key in [
                    "disagree",
                    "regression",
                    "recovery",
                    "double_failure",
                    "both_correct",
                    "inter_model_edit_dist",
                ]:
                    row[pair + "_" + key] = v["pairs"][pair][key]
            yield row


def extended():
    kinds = ["number", "birth_date", "expiry_date", "MRZ"]
    for i, (side, scene, items) in enumerate(
        lines(ROOT / "antigravity_delta/data/extended.jsonl")
    ):
        common = {"image_ordinal": i, "layout_side_group": side, "scene_group": scene}
        if not items:
            yield dict(**common, field_kind="no_field", outside_or_invalid=1)
        for j, (kind, flag, *scores) in enumerate(items):
            assert flag or len(scores) == 3
            a, b, q = scores if scores else (None, None, None)
            yield dict(
                **common,
                field_ordinal_within_image=j,
                field_kind=kinds[kind],
                outside_or_invalid=flag,
                v5_correct=a,
                medium_correct=b,
                strings_disagree=q,
            )


def mobile():
    with zipfile.ZipFile(
        ROOT / "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
    ) as f:
        records = list(
            map(
                json.loads,
                gzip.decompress(
                    f.read(
                        "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
                    )
                ).splitlines(),
            )
        )
    fields, clusters = [
        ranks((r["suite"], r[key]) for r in records)
        for key in ["field_id", "cluster_id"]
    ]
    for r in records:
        s = r["suite"]
        yield {
            "suite": s,
            "field_group": fields[s, r["field_id"]],
            "cluster_group": clusters[s, r["cluster_id"]],
            "reader": r["reader"],
            "pred_equiv_group_within_field": int(r["pred_equiv_group"]) + 1,
            "is_correct": r["is_correct"],
            "native_conf": r["native_conf"],
            "h_opt_t2": r["h_opt_t2"],
            "h_opt_t4": r["h_opt_t4"],
            "in_m20_shared": r["in_m20_shared"],
        }


def frozen():
    for path in sorted((ROOT / "round2/out").glob("*.csv")):
        with path.open(newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 1):
                yield dict(source_table=path.name, source_row=i, **r)


def project(tmp):
    names = [
        r.split("  ", 1)[1] for r in (HERE / "INPUTS.sha256").read_text().splitlines()
    ]
    for name, fn in zip(
        names, [fronts, factorial, extended, mobile, frozen], strict=True
    ):
        write(tmp / name, fn())
    assert manifest(tmp, HERE / "INPUTS.sha256") == 5
