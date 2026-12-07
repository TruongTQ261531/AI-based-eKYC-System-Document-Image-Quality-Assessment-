"""Replay the locked Docling mechanism pilot on external OCR cells and project KIE."""

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import platform
import re

import cv2
import numpy as np
import scipy

from research.layout_kie import extract
from research.recovery_runtime import semantic

from .verify_docling_archive import (
    DOC_NUMBERS, READERS, corners, critical, geometry_gate, lexical_date, norm,
    read_cases, region_hit, rotate, skew_angle, target_recount, truth_fields,
)

SOURCE_BLOBS = {
    "research/layout_kie.py": "bb1093781f9533868d5bb7834f1cfc48c4e5fd4a",
    "research/recovery_runtime.py": "aaa8059cbd5fe7b5bf1313e0869078113e19a276",
    "ekyc/document_fields.py": "3291e78a440662f5a34f13ecd22235f79ebffd01",
}
CONTRASTS = {
    "native_clean_to_skew": ("clean", "skew"),
    "rotate_clean_tokens": ("clean", "clean_to_skew"),
    "normalize_skew_tokens": ("skew", "skew_to_clean"),
    "normalized_clean_to_skew": ("clean", "skew_to_clean"),
    "clean_tokens_in_skew_frame_to_native_skew_ocr": ("clean_to_skew", "skew"),
}


def verify_native_sources():
    for path, expected in SOURCE_BLOBS.items():
        data = Path(path).read_bytes().replace(b"\r\n", b"\n")
        git_blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if git_blob != expected:
            raise ValueError(f"Pinned source changed: {path}")


def cells_for_parser(raw):
    return [{"text": c["text"], "confidence": c["conf"], "box": corners(c["bbox"])} for c in raw["cells"]
            if c["bbox"][0] < c["bbox"][2] and c["bbox"][1] < c["bbox"][3]]


def transcript(cells):
    return [(c["text"], c["confidence"]) for c in cells]


def reframe(cells, angle, size):
    matrix = cv2.getRotationMatrix2D((size[0] / 2, size[1] / 2), angle, 1.)
    original = np.array([c["box"] for c in cells], dtype=np.float64)
    mapped = cv2.transform(original, matrix)
    independent = np.array([rotate(q, angle, size) for q in original])
    roundtrip = cv2.transform(mapped, cv2.invertAffineTransform(matrix))
    error = max(float(np.max(np.abs(mapped - independent))), float(np.max(np.abs(roundtrip - original))))
    if error > 1e-9:
        raise ValueError("Affine implementations or roundtrip differ")
    result = [dict(cell, box=quad.tolist()) for cell, quad in zip(cells, mapped, strict=True)]
    if transcript(result) != transcript(cells):
        raise ValueError("Coordinate-only arm changed text, order or confidence")
    return result, error


def matched_frame(source_page, assigned_frame, size, gt):
    return (source_page, assigned_frame, tuple(size)) == (
        gt["page_id"], gt["condition"], tuple(gt["image_size_px"]))


def for_region(cells):
    def bbox(quad):
        x, y = zip(*quad, strict=True)
        return min(x), min(y), max(x), max(y)
    return [dict(text=c["text"], bbox=bbox(c["box"])) for c in cells]


def canonical_id(value):
    return re.sub(r"\s+", "", norm(value))


def score_parser(fields, truth, document):
    number, birth, expiry = critical(document)
    roles = {"document_number": "id_number", "date_of_birth": "dob", "expiry_date": "expiry_date"}
    expected = {"document_number": canonical_id(truth[number]["display_value"]),
                "date_of_birth": lexical_date(truth[birth]["display_value"], document),
                "expiry_date": lexical_date(truth[expiry]["display_value"], document)}
    result = {}
    for role, native_key in roles.items():
        value = fields.get(native_key)
        if not value:
            result[role] = "missing"
        else:
            observed = canonical_id(value) if role == "document_number" else value
            result[role] = "correct" if observed == expected[role] else "wrong"
    return result


def pair(first, second):
    return ("correct" if first else "wrong") + "_to_" + ("correct" if second else "wrong")


def report_pairs(arms, contrasts, roles):
    return {name: dict(Counter(pair(arms[first][role], arms[second][role]) for role in roles))
            for name, (first, second) in contrasts.items()}


def add_group(total, local):
    for label, counts in local.items():
        total.setdefault(label, Counter()).update(counts)


def select_flags(statuses):
    return {arm: {role: result == "correct" for role, result in fields.items()}
            for arm, fields in statuses.items()}


def run(cases):
    per_engine = {}
    primary_numbers = []
    rejected_mismatch = accepted_matched = dropped = unchanged = 0
    max_error = 0.
    for engine, doc in product(READERS, DOC_NUMBERS):
        gc, rc, _, _, _ = cases[engine, doc, "clean"]
        gs, rs, _, _, _ = cases[engine, doc, "skew"]
        size = gc["image_size_px"]
        angle = skew_angle(gs)
        clean, skew = map(cells_for_parser, (rc, rs))
        dropped += len(rc["cells"]) + len(rs["cells"]) - len(clean) - len(skew)
        clean_to_skew, error_clean = reframe(clean, angle, size)
        skew_to_clean, error_skew = reframe(skew, -angle, size)
        max_error = max(max_error, error_clean, error_skew)
        unchanged += 2
        arms = {"clean": clean, "skew": skew, "clean_to_skew": clean_to_skew, "skew_to_clean": skew_to_clean}
        fields = truth_fields(gc)
        keys = critical(doc)
        result = per_engine.setdefault(engine, {"parsers": {}, "region_pairs": {}, "recognition_witness_pairs": Counter()})
        recognition = {}
        for name, cells in (("clean", clean), ("skew", skew)):
            text = [norm(line["text"]) for line in cells]
            recognition[name] = {key: any(norm(fields[key]["display_value"]) in s for s in text) for key in keys}
        result["recognition_witness_pairs"].update(pair(recognition["clean"][key], recognition["skew"][key])
                                                    for key in keys)
        for name, parser in (("layout_kie", lambda cells: extract(cells)[0]), ("row_semantic", semantic)):
            statuses = {arm: score_parser(parser(cells), fields, doc) for arm, cells in arms.items()}
            flags = select_flags(statuses)
            stats = result["parsers"].setdefault(name, {
                "number_pairs": {}, "date_pairs": {}, "number_status": {}, "date_status": {},
                "reciprocal_native_number_regressions": 0, "reciprocal_native_date_regressions": 0,
                "layout_sensitive_number_with_literal_both_frames": 0,
            })
            number_role = "document_number"
            date_roles = ("date_of_birth", "expiry_date")
            add_group(stats["number_pairs"], report_pairs(flags, CONTRASTS, (number_role,)))
            add_group(stats["date_pairs"], report_pairs(flags, CONTRASTS, date_roles))
            for arm, values in statuses.items():
                stats["number_status"].setdefault(arm, Counter())[values[number_role]] += 1
                stats["date_status"].setdefault(arm, Counter()).update(values[key] for key in date_roles)

            def reciprocal(role):
                return (flags["clean"][role] and not flags["skew"][role]
                        and flags["skew_to_clean"][role] and not flags["clean_to_skew"][role])
            stats["reciprocal_native_number_regressions"] += reciprocal(number_role)
            stats["reciprocal_native_date_regressions"] += sum(map(reciprocal, date_roles))
            stats["layout_sensitive_number_with_literal_both_frames"] += (
                recognition["clean"][keys[0]] and recognition["skew"][keys[0]]
                and (flags["clean"][number_role] != flags["clean_to_skew"][number_role]
                     or flags["skew"][number_role] != flags["skew_to_clean"][number_role]))
            if name == "layout_kie":
                primary_numbers.append({"engine": engine, "document_type": doc,
                                        "arms": {arm: values[number_role] for arm, values in statuses.items()},
                                        "literal_witness_clean": recognition["clean"][keys[0]],
                                        "literal_witness_skew": recognition["skew"][keys[0]]})
        region_scores = {}
        # The unguarded arm intentionally uses skew boxes against clean truth. KIE never sees it.
        for tag, arm, gt_row, claimed, real in (
            ("clean_native", "clean", gc, "clean", True),
            ("skew_native", "skew", gs, "skew", True),
            ("skew_mismatch", "skew", gc, "skew", False),
            ("skew_normalized", "skew_to_clean", gc, "clean", True),
        ):
            accepted = matched_frame(rc["page_id"], claimed, size, gt_row)
            if accepted != real:
                raise ValueError("Frame consistency control failed")
            accepted_matched += accepted
            rejected_mismatch += not accepted
            box_cells = for_region(arms[arm])
            gt_fields = truth_fields(gt_row)
            region_scores[tag] = {key: region_hit(box_cells, gt_fields[key]) for key in keys}
        region_contrasts = {
            "clean_to_skew_valid_frames": ("clean_native", "skew_native"),
            "skew_valid_to_intentional_mismatch": ("skew_native", "skew_mismatch"),
            "intentional_mismatch_to_normalized": ("skew_mismatch", "skew_normalized"),
            "skew_valid_to_normalized": ("skew_native", "skew_normalized"),
        }
        add_group(result["region_pairs"], report_pairs(region_scores, region_contrasts, keys))
    return {"by_reader": per_engine, "layout_number_outcomes": primary_numbers,
            "frame_guard": {"rejected_deliberate_mismatches": rejected_mismatch, "accepted_valid_joins": accepted_matched},
            "invariants": {"transcripts_verified": unchanged, "degenerate_lines_omitted": dropped,
                           "max_independent_affine_or_roundtrip_error_px": max_error}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--receipt", type=Path, required=True)
    args = cli.parse_args()
    verify_native_sources()
    cases, _ = read_cases(args.cache)
    geometry_gate(cases)
    for tally in target_recount(cases).values():
        if tally["raw_region_flag_differences"] or tally["raw_anywhere_flag_differences"]:
            raise ValueError("Targeted archival EM verification no longer passes")
    receipt = run(cases)
    receipt.update(runtime={"python": platform.python_version(), "numpy": np.__version__,
                            "opencv": cv2.__version__, "scipy": scipy.__version__},
                   parser_git_blobs=SOURCE_BLOBS, reader_calls=0, image_downloads=0, training_fits=0,
                   external_ocr_page_outputs=len(cases), independent_native_kie=False,
                   document_groups=3, fictional_identity_groups=1)
    args.receipt.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
