"""Build only columns read by the supplied Round 3 script from repository sources.
Temporary projections are not the original CSV byte streams.
"""

import gzip
import json
import zipfile

import pandas as pd
from validate import ROOT, lines, pairs, read, source


def project(tmp):
    d = source(csv_parse=False)
    d["scene_seen_in_validation"] = d.pop("seen").astype(int)
    d["outside_frame"] = d.pop("outside").astype(int)
    d["projected_width_at_h48"] = [
        48 * w / h for _, w, h in read(ROOT / "round2/dimensions.json")
    ]
    rows = lines(ROOT / "antigravity_delta/data/width.jsonl")[96:]
    for i, r in enumerate(["v4", "v5", "small", "medium"]):
        for key, j in [
            ("string_changed_width", 0),
            ("confidence_w480", 6),
            ("t4_w480", 7),
        ]:
            d[r + "_" + key] = [x[2][i][j] for x in rows]
    for i, (a, b) in enumerate(pairs[:4]):
        d[a + "_to_" + b + "_disagree_w480"] = [x[3][1][i] for x in rows]
    d.to_csv(tmp / "03_DocXPand_1800_fields.csv", index=False)
    facts = []
    for x in lines(ROOT / "antigravity_factorial/data/p0_factorial_records.jsonl"):
        for c, v in x["conditions"].items():
            f = {
                "condition": c,
                "id_group": x["physical_id"],
                "field_ordinal": x["field_id"],
            }
            for m, z in v["readers"].items():
                for key in [
                    "conf",
                    "ok",
                    "entropy",
                    "t2",
                    "t4",
                    "pred_len",
                    "cer",
                    "ocr_calls_extra",
                ]:
                    f[m + "_" + key] = z[key]
            for m, z in v["pairs"].items():
                for key in ["disagree", "regression", "recovery", "double_failure"]:
                    f[m + "_" + key] = z[key]
            facts.append(f)
    pd.DataFrame(facts).to_csv(tmp / "04_MIDV_factorial_792_rows.csv", index=False)
    kinds = ["number", "birth_date", "expiry_date", "MRZ"]
    fields = []
    for i, (side, scene, items) in enumerate(
        lines(ROOT / "antigravity_delta/data/extended.jsonl")
    ):
        if not items:
            # Preserve an empty image as an unscored image-only record. No field or outcome.
            fields.append(
                {
                    "image_ordinal": i,
                    "layout_side_group": side,
                    "scene_group": scene,
                    "outside_or_invalid": 1,
                }
            )
        for kind, flag, *scores in items:
            assert flag or len(scores) == 3
            a, b, q = scores if scores else (None, None, None)
            fields.append(
                {
                    "image_ordinal": i,
                    "layout_side_group": side,
                    "scene_group": scene,
                    "field_kind": kinds[kind],
                    "outside_or_invalid": flag,
                    "v5_correct": a,
                    "medium_correct": b,
                    "strings_disagree": q,
                }
            )
    expanded = pd.DataFrame(fields)
    assert expanded.field_kind.isna().sum() == 180 and len(expanded) == 4065
    assert (
        (expanded.outside_or_invalid == 1) & expanded.field_kind.notna()
    ).sum() == 70
    assert (expanded.outside_or_invalid == -1).sum() == 93
    expanded.to_csv(tmp / "05_DocXPand_extended_labels.csv", index=False)
    with zipfile.ZipFile(
        ROOT / "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
    ) as f:
        mobile = pd.DataFrame(
            map(
                json.loads,
                gzip.decompress(
                    f.read(
                        "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
                    )
                ).splitlines(),
            )
        )
    mobile = mobile.rename(
        columns={"pred_equiv_group": "pred_equiv_group_within_field"}
    )
    for k in ["field", "cluster"]:
        mobile[k + "_group"] = pd.factorize(mobile[k + "_id"], sort=True)[0]
    mobile[
        [
            "suite",
            "reader",
            "field_group",
            "cluster_group",
            "pred_equiv_group_within_field",
            "is_correct",
            "in_m20_shared",
            "native_conf",
            "h_opt_t2",
            "h_opt_t4",
        ]
    ].to_csv(tmp / "06_MIDV_deidentified_score_records.csv", index=False)
    tables = [
        pd.read_csv(p).assign(source_table=p.name)
        for p in sorted((ROOT / "round2/out").glob("*.csv"))
    ]
    pd.concat(tables, ignore_index=True).to_csv(
        tmp / "07_Round2_verified_tables.csv", index=False
    )
