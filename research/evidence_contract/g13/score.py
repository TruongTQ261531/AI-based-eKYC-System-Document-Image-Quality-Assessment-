"""Score one configuration and one prespecified scan/photo pair per physical ID.

Each private JSONL row has physical_document_id, document_type, split (pilot or
development), fields, scan and photo. fields maps eligible field names to
{kind: text|identifier|date, truth: string}. Date fields may specify format
(ISO, DMY/slash, MDY/slash). Both modalities use that same declared format.
Each capture has predictions keyed by field ({status: value, value: string},
or {status: missing|malformed|abstained}) and document-level gates. All gates
are boolean decisions with true meaning accepted. A null decision denotes an
inapplicable gate. combined must always be boolean. confidence, if supplied,
is a finite scalar oriented higher = more confident. All input fields must
have a grounded, nonempty reference. Eligibility is fixed by the caller.

Print aggregates only. Run: python score.py PRIVATE_INPUT.jsonl
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
import math
from pathlib import Path
import re
import unicodedata


DATE_FORMATS = {
    "ISO": (r"[0-9]{4}-[0-9]{2}-[0-9]{2}", "%Y-%m-%d"),
    "DMY/slash": (r"[0-9]{2}/[0-9]{2}/[0-9]{4}", "%d/%m/%Y"),
    "MDY/slash": (r"[0-9]{2}/[0-9]{2}/[0-9]{4}", "%m/%d/%Y"),
}
MODALITIES = ("scan", "photo")
CATEGORIES = ("both_correct", "scan_correct_photo_wrong", "scan_wrong_photo_correct",
              "both_wrong_same_value", "both_wrong_different_values", "both_wrong_no_comparable_values")


def normalize(value, spec):
    """Only canonical Unicode and outer ASCII whitespace normalization."""
    if spec["kind"] not in ("text", "identifier", "date"):
        raise ValueError("Unsupported field kind")
    if not isinstance(value, str):
        return None
    value = unicodedata.normalize("NFC", value.strip(" \t\r\n"))
    if spec["kind"] == "date":
        pattern, fmt = DATE_FORMATS[spec.get("format", "ISO")]
        if not re.fullmatch(pattern, value):
            return None
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            return None
    return value or None


def judge(prediction, spec):
    truth = normalize(spec["truth"], spec)
    if truth is None:
        raise ValueError("Invalid eligible ground truth")
    status = prediction["status"]
    if status in ("missing", "abstained", "malformed"):
        if prediction.get("value") is not None:
            raise ValueError("Non-value status with a value")
        return status, None
    if status != "value":
        raise ValueError("Unknown prediction status")
    value = normalize(prediction["value"], spec)
    if value is None:
        return "malformed", None
    return ("correct" if value == truth else "wrong_value"), value


def category(scan, photo):
    if scan[0] == "correct":
        return "both_correct" if photo[0] == "correct" else "scan_correct_photo_wrong"
    if photo[0] == "correct":
        return "scan_wrong_photo_correct"
    if scan[1] is None or photo[1] is None:
        return "both_wrong_no_comparable_values"
    return "both_wrong_same_value" if scan[1] == photo[1] else "both_wrong_different_values"


def rate(numerator, denominator):
    return {"n": numerator, "d": denominator, "rate": numerator / denominator if denominator else None}


def gate_metrics(c):
    return {
        "eligible_captures": c["captures"],
        "coverage": rate(c["accepted"], c["captures"]),
        "field_error_conditioned_false_pass": rate(c["accepted_errors"], c["errors"]),
        "accepted_field_error_risk": rate(c["accepted_errors"], c["accepted_fields"]),
        "capture_error_conditioned_false_pass": rate(c["harmful"], c["failed"]),
        "accepted_capture_error_risk": rate(c["harmful"], c["accepted"]),
        "capture_harmful_pass_prevalence": rate(c["harmful"], c["captures"]),
    }


def risk_coverage(samples):
    # A tied group enters together. Scores must cover every eligible capture.
    curve = []
    accepted = harmful = 0
    for score in sorted(samples, reverse=True):
        n, errors = samples[score]
        accepted += n
        harmful += errors
        curve.append({"threshold": score, "accepted": accepted, "harmful": harmful})
    for point in curve:
        point.update(coverage=point["accepted"] / accepted, risk=point["harmful"] / point["accepted"])
    return curve


def evaluate(rows):
    ids = set()
    taxonomy = Counter(dict.fromkeys(CATEGORIES, 0))
    states = {m: Counter() for m in MODALITIES}
    decisions = defaultdict(Counter)
    score_bins = defaultdict(lambda: [0, 0])
    harmful_ids = failed_ids = 0
    missed_regressions = Counter()
    total_regressions = Counter()
    gate_names = split = None
    for row in rows:
        identity = row["physical_document_id"]
        if not isinstance(identity, str) or not identity.strip() or identity in ids:
            raise ValueError("Missing or duplicate physical ID")
        ids.add(identity)
        if row["split"] not in ("development", "pilot") or (split and split != row["split"]):
            raise ValueError("Expected one development or pilot split only")
        split = row["split"]
        fields = row["fields"]
        if not fields or not row["document_type"]:
            raise ValueError("Document type and eligible fields required")
        outcomes = {}
        harmful = failed = False
        for modality in MODALITIES:
            cap = row[modality]
            predictions = cap["predictions"]
            if predictions.keys() != fields.keys():
                raise ValueError("Explicit prediction status required for every eligible field")
            outcomes[modality] = {k: judge(predictions[k], spec) for k, spec in fields.items()}
            counts = Counter(status for status, _ in outcomes[modality].values())
            states[modality].update(counts)
            errors = len(fields) - counts["correct"]
            gates = cap["gates"]
            if not isinstance(gates["combined"], bool):
                raise ValueError("Expected boolean combined gate")
            if gate_names is None:
                gate_names = set(gates)
            if set(gates) != gate_names:
                raise ValueError("Inapplicable gates must have explicit null decisions")
            failed |= errors > 0
            harmful |= errors > 0 and gates["combined"]
            for name, accept in gates.items():
                counter = decisions[name]
                if accept is None:
                    continue
                if not isinstance(accept, bool):
                    raise ValueError("Invalid gate decision")
                counter.update(captures=1, accepted=int(accept), errors=errors, failed=int(errors > 0),
                               accepted_fields=len(fields) * accept, accepted_errors=errors * accept,
                               harmful=int(bool(errors) and accept))
            confidence = cap.get("confidence")
            if confidence is not None:
                if type(confidence) not in (int, float) or not math.isfinite(confidence):
                    raise ValueError("Invalid confidence")
                score_bins[confidence][0] += 1
                score_bins[confidence][1] += errors > 0
        failed_ids += failed
        harmful_ids += harmful
        for key in fields:
            label = category(outcomes["scan"][key], outcomes["photo"][key])
            taxonomy[label] += 1
            for modality, regression in (("photo", "scan_correct_photo_wrong"),
                                         ("scan", "scan_wrong_photo_correct")):
                if label == regression:
                    total_regressions[modality] += 1
                    missed_regressions[modality] += row[modality]["gates"]["combined"]
    pairs = sum(taxonomy.values())
    if not pairs:
        raise ValueError("Empty study input")
    scored = sum(count for count, _ in score_bins.values())
    return {
        "split": split, "physical_ids": len(ids), "field_pairs": pairs, "taxonomy": dict(taxonomy),
        "field_output_states": states,
        "critical_field_accuracy": {m: rate(states[m]["correct"], pairs) for m in MODALITIES},
        "critical_failure_prevalence_either_capture_per_id": rate(failed_ids, len(ids)),
        "combined_harmful_pass_prevalence_either_capture_per_id": rate(harmful_ids, len(ids)),
        "scan_to_photo_given_correct_scan": rate(total_regressions["photo"], states["scan"]["correct"]),
        "photo_to_scan_given_correct_photo": rate(total_regressions["scan"], states["photo"]["correct"]),
        "same_wrong_per_field_pair": rate(taxonomy["both_wrong_same_value"], pairs),
        "combined_missed_regressions_by_destination": {
            m: rate(missed_regressions[m], total_regressions[m]) for m in MODALITIES},
        "capture_gates": {k: gate_metrics(v) for k, v in sorted(decisions.items())},
        "confidence_availability": rate(scored, len(ids)*2),
        "capture_risk_coverage": risk_coverage(score_bins) if scored == len(ids)*2 else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig") as stream:
        result = evaluate(json.loads(line) for line in stream if line.strip())
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
