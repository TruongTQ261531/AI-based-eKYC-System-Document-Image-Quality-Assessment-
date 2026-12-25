"""Conditional Cyrillic OCR development sensitivity on both frozen panels."""
from collections import Counter
import json
from pathlib import Path
import re
from statistics import median

import cv2

from .field_adapter import extract_fields
from .pilot_analysis import analyze, compare, matched_gate_budget
from .qualification import (PANELS, ROOT, ROLES, additional_metrics, digest, mapped_field, modular_reader,
                            observed_rows, operational_gates, process_peak_rss, records)
from .qualification_analysis import silent_error_composition
from .run_modular import write_once


WEIGHTS = {
    "cyrillic_v5.onnx": "5371ee1ddaa7983cc62d0818d99e982b6804638c85e4f960d59a574094e172e5",
    "cyrillic_v5.yml": "5c76cc91fa98410178a09f498db10050d0ec1634a660053d3005ab7be581f501",
}


def fields(tokens):
    values, states = extract_fields(tokens)
    return {k: mapped_field(k, values.get(k), states[k]) for k in ROLES}


def fallback(primary, candidate_tokens):
    words = {w.casefold() for t in candidate_tokens
             for w in re.findall(r"[\u0400-\u052f]{2,}", t["text"])}
    if len(words) < 2:
        return primary, False
    candidate = fields(candidate_tokens)
    return {k: candidate[k] if primary[k]["status"] in ("missing", "abstained")
            and candidate[k]["status"] == "value" else primary[k] for k in ROLES}, True


def run():
    reader = None
    receipt = {}
    for panel in PANELS:
        _, quality_cache, _, manifest = PANELS[panel]
        base, td3, _ = observed_rows("pp-v6-medium", panel)
        by_id = {row["physical_document_id"]: row for row in base}
        # Copies contain private scorer data under the same restrictions as the input.
        changed = json.loads(json.dumps(base))
        changed_by_id = {r["physical_document_id"]: r for r in changed}
        out = ROOT / "cyrillic-fallback" / panel
        out.mkdir(parents=True, exist_ok=True)
        config = dict(manifest_sha256=manifest, weights=WEIGHTS, code_sha256=digest(__file__),
                      reader_sha256=digest(Path(__file__).with_name("qualification.py")),
                      policy_sha256=digest(Path(__file__).with_name("CYRILLIC_SENSITIVITY.md")))
        write_once(out / "run.json", json.dumps(config, sort_keys=True))
        calls, selected, memory = 0, 0, 0
        fills = Counter()
        seconds = []
        for i, r in enumerate(records(panel)):
            path = Path(r["image_path"])
            old = json.loads((ROOT / "pp-v6-medium" / panel / f"{i:03d}.json").read_bytes())
            if old["image_sha256"] != r["sha256"]:
                raise ValueError("Source OCR observation mismatch")
            primary = fields(old["tokens"])
            predicted = primary
            if primary["id_number"]["status"] != "value":
                calls += 1
                dest = out / f"{i:03d}.json"
                if dest.exists():
                    raw = json.loads(dest.read_bytes())
                else:
                    if digest(path) != r["sha256"]:
                        raise ValueError("Fallback image hash mismatch")
                    if reader is None:
                        reader = modular_reader(WEIGHTS, "cyrillic_v5")
                    raw = reader(cv2.imread(str(path), cv2.IMREAD_COLOR))
                    raw.update(image_sha256=r["sha256"], peak_rss_bytes=process_peak_rss())
                    write_once(dest, json.dumps(raw, ensure_ascii=False, allow_nan=False))
                if raw["image_sha256"] != r["sha256"]:
                    raise ValueError("Fallback cache image mismatch")
                predicted, eligible = fallback(primary, raw["tokens"])
                selected += eligible
                fills.update(k for k in ROLES if predicted[k] != primary[k])
                seconds.append(raw["seconds"])
                memory = max(memory, raw["peak_rss_bytes"] or 0)
            identity, modality = r["physical_document_id"], r["capture_modality"]
            cap = changed_by_id[identity][modality]
            policy = operational_gates(predicted, by_id[identity][modality]["gates"]["quality"])
            cap.update(predictions={k: predicted[k] for k in changed_by_id[identity]["fields"]},
                       gates={**cap["gates"], **policy}, confidence=None)
        scores = analyze(changed, td3)
        scores.update(
            **additional_metrics(changed), transitions_vs_v6=compare(base, changed),
            matched_budget_vs_v6=matched_gate_budget(base, changed, "combined"),
            accepted_composition=silent_error_composition(changed),
            config=config, extra_reader_calls=calls, eligible_fallback_script=selected,
            filled_fields=dict(fills), extra_reader_seconds=sum(seconds),
            median_extra_call_seconds=median(seconds) if seconds else None,
            peak_observed_host_bytes=memory or None, attrition=0,
        )
        receipt[panel] = scores
    print(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    run()
