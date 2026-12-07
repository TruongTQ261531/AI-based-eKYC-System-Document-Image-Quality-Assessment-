"""Check clean/skew raw-archive joins, geometry and published EM flags independently."""

import argparse
from collections import Counter
from datetime import date
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np

DOC_NUMBERS = {"passport": "passport_number", "passport_card": "card_number",
               "driving_license": "license_number"}
READERS = ("ocrmac", "rapidocr")
CONDITIONS = ("clean", "skew")
HF_REV = "16f334a2bb9f181533baf3880c6e26233993f33e"
ZIP_HASHES = {
    "ground_truth.zip": "f2d6794d19c4bdce4be758b137ec721a445fdb355c2b4fe07180d70b56c75b2a",
    "predictions.zip": "1479bb0345e482c9f4fad73a9a19fdf0f1904adbdd82fe6b27188bc91595118a",
}
SOURCE_HASHES = {
    "data/pairs.jsonl": "763737aae7e8bf57d42ea2283b0b859ec9f8f9927037445a509a06d89ca61188",
    "results/page_scores.jsonl": "466f5e294f73d78308e6f7f67bf76abbb5ca49f3d0f1ac16287fbab69df83106",
    "scripts/build_pairs.py": "16bd1f4ef55b2f7c6ba0d660f69023c7204fa686dd61f9099cdb8e61554da685",
    "scripts/run_eval.py": "36d9ee8fa8b1d86f49570db954a83efa86eb987363b271a3ead4ef08e014b856",
}
PUNCT = str.maketrans("’‘“”–—", "''\"\"--")
FIELD_TAGS = {"field", "field_region", "field_item", "field_key", "field_value", "key_value_region"}
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(items, key):
    result = {}
    for item in items:
        value = key(item)
        if value in result:
            raise ValueError("Nonunique manifest or field key")
        result[value] = item
    return result


def truth_fields(row):
    return unique((f for f in row["fields"] if f["scored"]), lambda f: f["key"])


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", value).upper().translate(PUNCT).split())


def critical(document):
    return DOC_NUMBERS[document], "date_of_birth", "expiry_date"


def lexical_date(value, document):
    if document == "driving_license":
        month, day, year = map(int, re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value).groups())
    else:
        day_str, month_str, year_str = re.fullmatch(r"(\d{2}) ([A-Za-z]{3}),? (\d{4})", value).groups()
        month = MONTHS.index(month_str.lower()) + 1
        day, year = int(day_str), int(year_str)
    return date(year, month, day).isoformat()


def corners(box):
    l, t, r, b = box
    return [(l, t), (r, t), (r, b), (l, b)]


def rotate(points, angle, size):
    cx, cy = (d / 2 for d in size)
    co, si = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [[cx + co * (x - cx) + si * (y - cy), cy - si * (x - cx) + co * (y - cy)]
            for x, y in points]


def skew_angle(row):
    params = row["degradation_params"]
    rng = np.random.default_rng(params["seed"])
    angle = float(rng.choice([-1, 1]) * rng.uniform(2.0, 5.0))
    if round(angle, 3) != params["angle_deg"]:
        raise ValueError("The archived seed and rounded angle disagree")
    return angle


def load_jsonl(filename):
    with filename.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def read_cases(root):
    inputs = {root / "hf" / k: v for k, v in ZIP_HASHES.items()}
    inputs.update({root / "github" / k: v for k, v in SOURCE_HASHES.items()})
    if any(file_sha(path) != sha for path, sha in inputs.items()):
        raise ValueError("Pinned source or archive changed")
    pairs = unique(load_jsonl(root / "github/data/pairs.jsonl"), lambda r: (r["page_id"], r["condition"]))
    reports = unique(load_jsonl(root / "github/results/page_scores.jsonl"),
                     lambda r: (r["engine"], r["page_id"], r["condition"]))
    cases = {}
    with ZipFile(root / "hf/ground_truth.zip") as gt, ZipFile(root / "hf/predictions.zip") as pred:
        for bundle in (gt, pred):
            if len(set(bundle.namelist())) != len(bundle.namelist()):
                raise ValueError("Archive repeats member paths")
        for engine, doc, condition in product(READERS, DOC_NUMBERS, CONDITIONS):
            page = f"us_kyc__{doc}__p1"
            stem = f"{page}.{condition}"
            pair = pairs[page, condition]
            archived = reports[engine, page, condition]
            truth_name = f"gt/gritworks/{stem}.json"
            record_name = f"predictions/{engine}/{stem}"
            truth = json.loads(gt.read(truth_name))
            raw = json.loads(pred.read(record_name + ".json"))
            assembled = ElementTree.fromstring(pred.read(record_name + ".dclg"))
            if pair["gt"] != "data/" + truth_name or pair["image"] != f"data/images/{page}/{condition}.png":
                raise ValueError("Manifest does not bind the expected artifact paths")
            if {(r["page_id"], r["condition"]) for r in (truth, raw, pair, archived)} != {(page, condition)}:
                raise ValueError("Page and condition disagree")
            if (raw["engine"] != engine or raw["page_size"] != truth["image_size_px"]
                    or raw["status"] != "ConversionStatus.SUCCESS" or not raw["cells"]):
                raise ValueError("Prediction lacks engine, matching frame, or successful cells")
            if (any(r["pack"] != "us_kyc" or r["document"] != doc for r in (truth, pair, archived))
                    or truth["coordinate_system"] != "image pixels, top-left origin" or truth["synthetic"] is not True):
                raise ValueError("Ground-truth document/source/frame disagrees")
            if any(not isinstance(c["text"], str) or not 0 <= c["conf"] <= 1
                   or len(c["bbox"]) != 4 or not all(map(math.isfinite, c["bbox"]))
                   or c["bbox"][0] > c["bbox"][2] or c["bbox"][1] > c["bbox"][3] for c in raw["cells"]):
                raise ValueError("Invalid OCR line cell")
            cases[engine, doc, condition] = truth, raw, assembled, archived, pair
        corrections = Counter(c["document"] for c in json.loads(gt.read("gt_corrections.json"))["corrections"]
                              if c["document"] in DOC_NUMBERS)
    return cases, dict(corrections)


def geometry_gate(cases):
    errors = []
    per_document = {}
    birth = set()
    for doc in DOC_NUMBERS:
        clean, _, _, _, _ = cases[READERS[0], doc, "clean"]
        skew, _, _, _, _ = cases[READERS[0], doc, "skew"]
        if clean["source_pdf"] != skew["source_pdf"] or clean["image_size_px"] != skew["image_size_px"]:
            raise ValueError("Source PDF or raster dimensions differ")
        old, new = map(truth_fields, (clean, skew))
        if old.keys() != new.keys() or not set(critical(doc)) <= old.keys():
            raise ValueError("Truth frame or required roles differ")
        angle = skew_angle(skew)
        for key in old:
            first, second = old[key], new[key]
            if any(first[k] != second[k] for k in ("display_value", "canonical_value", "visibility")):
                raise ValueError("Printed truth changed across the synthetic pair")
            projected = rotate(corners(first["bbox_px"]), angle, skew["image_size_px"])
            errors.extend(abs(p - q) for pt, qt in zip(projected, second["polygon_px"], strict=True)
                          for p, q in zip(pt, qt, strict=True))
        for key in critical(doc):
            if any(fields[key]["visibility"] != "visible" for fields in (old, new)):
                raise ValueError("Critical role is not marked visible")
            for data, fields in ((clean, old), (skew, new)):
                w, h = data["image_size_px"]
                l, t, r, b = fields[key]["bbox_px"]
                if not (0 <= l < r <= w and 0 <= t < b <= h):
                    raise ValueError("Critical truth box is outside its image frame")
        for key in ("date_of_birth", "expiry_date"):
            gt = old[key]
            printed = lexical_date(gt["display_value"], doc)
            if printed != lexical_date(gt["canonical_value"], doc):
                raise ValueError("Printed and canonical dates do not match at day precision")
            if key == "date_of_birth":
                birth.add(printed)
        per_document[doc] = {"frame": clean["image_size_px"], "skew_deg": round(angle, 3),
                             "scored_fields": len(old), "visible_critical_roles": 3,
                             "literal_viz_date_precision": "day, four-digit year"}
    if max(errors) > 0.011 or len(birth) != 1:
        raise ValueError("Archive polygons or single-identity birth-date check did not reconcile")
    return {"per_document": per_document, "affine_vertices_error_max_px": max(errors),
            "checked_critical_roles": 9, "physical_document_groups": 3,
            "distinct_fictional_identity_groups": 1, "birth_date_consistent": True}


def region_hit(cells, field):
    l, t, r, b = field["bbox_px"]
    height = max(4., b - t)
    pad = height / 2
    region = []
    for cell in cells:
        x1, y1, x2, y2 = cell["bbox"]
        overlap = max(0., min(y2, b + pad) - max(y1, t - pad))
        if overlap / max(1e-6, y2 - y1) >= .5 and min(x2, r + pad) > max(x1, l - pad):
            region.append((round(y1 / height), x1, cell["text"]))
    region.sort(key=lambda item: item[:2])
    expected = norm(field["display_value"])
    text = norm(" ".join(item[2] for item in region))
    if field.get("comb"):
        expected, text = (s.replace(" ", "") for s in (expected, text))
    return bool(expected) and expected in text


def page_text(cells):
    heights = sorted(c["bbox"][3] - c["bbox"][1] for c in cells)
    line = max(4., heights[len(heights) // 2])
    ordered = sorted(cells, key=lambda c: (round((c["bbox"][1] + c["bbox"][3]) / (2 * line)), c["bbox"][0]))
    return norm(" ".join(c["text"] for c in ordered))


def target_recount(cases):
    out = {}
    for (engine, doc, condition), (truth, raw, assembled, report, pair) in cases.items():
        field_rows = truth_fields(truth)
        published = unique(report["fields"], lambda f: f["key"])
        if len(field_rows) != pair["n_scored"] or field_rows.keys() != published.keys():
            raise ValueError("Score rows do not match selected annotated fields")
        full = page_text(raw["cells"])
        assembled_text = norm(raw["document_text"])
        # DocLang stores body text after location tags, as XML tails.
        dclg_text = norm(" ".join(part for part in assembled.itertext() if part.strip()))
        tags = {element.tag.rsplit("}", 1)[-1] for element in assembled.iter()}
        resolution = assembled.find("./head/default_resolution")
        size = truth["image_size_px"]
        if resolution is None or [int(resolution.get(k)) for k in ("width", "height")] != size:
            raise ValueError("DocLang resolution disagrees with raster dimensions")
        tally = out.setdefault(f"{engine}|{condition}", Counter(raw_region_flag_differences=0,
                                                               raw_anywhere_flag_differences=0))
        tally.update(fields=len(field_rows), pages=1, raw_cells=len(raw["cells"]),
                     raw_cells_out_of_bounds=sum(not (0 <= c["bbox"][0] < c["bbox"][2] <= size[0]
                                                      and 0 <= c["bbox"][1] < c["bbox"][3] <= size[1])
                                                 for c in raw["cells"]),
                     raw_degenerate_cells=sum(c["bbox"][0] == c["bbox"][2] or c["bbox"][1] == c["bbox"][3]
                                              for c in raw["cells"]),
                     assembled_with_key_value_tags=bool(tags & FIELD_TAGS))
        for key, field in field_rows.items():
            entry = published[key]
            if entry["gt"] != field["display_value"] or entry["visibility"] != field["visibility"]:
                raise ValueError("Published field truth or visibility differs")
            expected = norm(field["display_value"])
            if field.get("comb"):
                expected = expected.replace(" ", "")
            matches = {"region": region_hit(raw["cells"], field), "anywhere": bool(expected) and expected in full,
                       "assembled_text": bool(expected) and expected in assembled_text,
                       "doclang_text": bool(expected) and expected in dclg_text}
            for metric in ("region", "anywhere"):
                if matches[metric] != entry[f"em_{metric}"]:
                    tally[f"raw_{metric}_flag_differences"] += 1
            for metric, match in matches.items():
                tally[metric] += match
                if key in critical(doc):
                    tally[f"critical_{metric}"] += match
            tally["raw_anywhere_missing_from_doclang"] += matches["anywhere"] and not matches["doclang_text"]
            tally["doclang_anywhere_new_vs_raw"] += matches["doclang_text"] and not matches["anywhere"]
            tally["raw_flags_compared"] += 2
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    cases, corrections = read_cases(args.cache)
    result = {"hf_revision": HF_REV, "geometry": geometry_gate(cases), "targeted_recount": target_recount(cases),
              "source_corrections_selected_documents": corrections, "raw_page_outputs_verified": len(cases),
              "ocr_calls": 0, "input_zip_sha256": ZIP_HASHES, "source_sha256": SOURCE_HASHES}
    args.receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
