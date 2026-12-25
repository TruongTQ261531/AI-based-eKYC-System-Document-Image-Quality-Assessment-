"""GT-free per-capture evidence for subsequent testing-method development."""
from collections import Counter

from .field_adapter import extract_fields
from .qualification import ROLES, mapped_field, operational_gates, vlm_fields


def capture_evidence(raw, quality, mode="combined_domain"):
    """Consume a reader result and an image-only quality flag."""
    tokens = raw.get("tokens")
    if tokens is None:
        fields = vlm_fields(raw["text"])
        support = confidence = source = None
    else:
        values, status = extract_fields(tokens, mode)
        fields = {role: mapped_field(role, values.get(role), status.get(role, "missing")) for role in ROLES}
        support = {
            role: [i for i, t in enumerate(tokens) if mapped_field(role, t["text"]) == pred]
            if pred["status"] == "value" else None
            for role, pred in fields.items()
        }
        confidence = (sum(t["confidence"] for t in tokens) / len(tokens)) if tokens else 0.0
        source = raw.get("source_boxes")
    return dict(fields=fields, gates=operational_gates(fields, quality), tokens=tokens,
                exact_token_indices=support, source_boxes=source, native_confidence=confidence,
                geometry=raw.get("geometry", raw.get("mode")),
                inference_seconds=raw.get("seconds", raw.get("ocr_geometry_gate_seconds",
                                                             raw.get("reader_geometry_gate_seconds"))))


def paired_evidence(first, second):
    """Return agreement only for two value outputs with comparable role semantics."""
    agreement = {}
    for k in ROLES:
        a, b = first["fields"][k], second["fields"][k]
        agreement[k] = a["value"] == b["value"] if a["status"] == b["status"] == "value" else None
    first_evidence, second_evidence = first["exact_token_indices"], second["exact_token_indices"]
    visibility = {}
    if first_evidence is not None and second_evidence is not None:
        for k in ROLES:
            a, b = first_evidence[k], second_evidence[k]
            visibility[k] = (bool(a), bool(b)) if a is not None and b is not None else None
    return dict(prediction_agreement=agreement, exact_token_support_presence=visibility)


def auxiliary_support(frozen_output, ocr_tokens):
    """Count standalone support from an explicitly separate OCR verifier."""
    counts = Counter()
    for role, field in frozen_output.items():
        if field["status"] == "value":
            counts["assessed_values"] += 1
            counts["literal_matches"] += any(mapped_field(role, t["text"]) == field for t in ocr_tokens)
    return dict(counts)
