"""RU-ID-v1. Development-only adapter, with no reference inputs."""
from dataclasses import dataclass
import re

from ... import qualification as q
from ...field_adapter import box_rect
from ..role_assignment.role_assignment_replay import geometry, NONVALUE

RU = "rus_internalpassport"
ID = "id_number"
DOB = "dob"
FORMS = {"compact": r"[0-9]{10}", "four_six": r"[0-9]{4} [0-9]{6}",
         "two_two_six": r"[0-9]{2} [0-9]{2} [0-9]{6}"}
LABELS = {
    ID: r"номер паспорта|серия и номер паспорта|паспорт №|passport (?:number|no\.?)|document number",
    DOB: r"дата рождения|date of birth",
    "other": r"дата выдачи|date of issue|personal number|личный номер|код подразделения",
}


def form(text):
    if isinstance(text, str):
        for name, pattern in FORMS.items():
            if re.fullmatch(pattern, text):
                return name
    return "invalid"


def canonical(text):
    return text.replace(" ", "") if form(text) != "invalid" else None


def typed_gate(fields, quality):
    number = fields[ID]
    return bool(quality and number["status"] == "value" and canonical(number["value"]) and
                q.schema(fields, {DOB: {"kind": "date"}}))


@dataclass(frozen=True)
class Evidence:
    source: str
    line: int
    literal: str
    semantic: str
    role: str
    binding: str


def split_label(text):
    for role, pattern in LABELS.items():
        hit = re.fullmatch("(?:" + pattern + r")(?:[ :]+(.+)|:)?", text, re.I)
        if hit:
            return role, hit[1]
    return None, text


def grouped(lines):
    """Keep immutable source text. A TSV line carries the original word order.

    A maximal run is never shortened to reach ten digits. A line with extra
    context needs an explicit inline label to bind a subspan.
    """
    for i, t in enumerate(lines):
        text = t["text"]
        label, body = split_label(text)
        if body is None or canonical(body) or q.parse_date_candidate(body):
            yield i, t, label, body, False
            continue
        if text != text.strip() or any(c.isspace() and c != " " for c in text):
            yield i, t, label, body, False
            continue
        spans = list(re.finditer(r"(?<!\S)[0-9]+(?: +[0-9]+)*(?!\S)", text))
        runs = [s for s in spans if sum(c.isdigit() for c in s[0]) >= 9]
        if not runs:
            yield i, t, label, body, False
            continue
        for s in runs:
            prefix = text[:s.start()].rstrip(" ")
            explicit = next((k for k, pat in LABELS.items()
                             if re.search(r"(?:^| )(?:" + pat + r"):?$", prefix, re.I)), None)
            yield i, t, explicit, s[0], True


def parse(observation, lines):
    """One frame and segmentation at a time. Never concatenate OCR lines.

    Tesseract's sealed line text is a single-space join of its words. Modular
    tokens are already line observations. Only whole values count for binding.
    """
    labels, values, evidence = [], [], []
    invalid = 0
    for index, t, label, body, partial in grouped(lines):
        rect = box_rect(t["box"])
        if body is None:
            labels.append((label, rect))
            continue
        date = q.parse_date_candidate(body)
        number = canonical(body)
        if number or date:
            role, sem = (ID, number) if number else (DOB, date)
            values.append((index, body, rect, label, role, sem, partial))
        elif label == ID or (date is None and sum(c.isdigit() for c in body) >= 9):
            invalid += 1

    for i, text, rect, inline, role, sem, partial in values:
        nearby = {name for name, box in labels if geometry(box, rect) < 6}
        if inline is not None:
            binding = "inline" if inline == role else "conflict"
        elif nearby == {role} and not partial:
            binding = "geometry"
        else:
            binding = "conflict" if nearby else "none"
        evidence.append(Evidence(observation, i, text, sem, role, binding))
    return evidence, invalid


def resolve(evidence, role):
    eligible = [e for e in evidence if e.role == role and e.binding in ("inline", "geometry")]
    if not eligible:
        return None, "unsupported"
    if len({e.semantic for e in eligible}) != 1:
        return None, "ambiguous"
    if role == ID and len({e.literal for e in eligible}) != 1:
        return None, "ambiguous"
    return eligible[0], "bound"


def emitted_literal(fields, evidence):
    """B2 can recover a PP spelling only for an already emitted PP number."""
    current = fields[ID]
    if current["status"] != "value":
        return fields
    digits = canonical(current["value"])
    matches = {e.literal for e in evidence if e.source == "pp" and e.role == ID
               and e.semantic == digits and e.binding != "conflict"}
    if len(matches) != 1 or digits is None:
        return fields
    return {**fields, ID:q.mapped_field(ID, next(iter(matches)))}


def policies(kind, strong, historical_gate, quality, streams):
    outputs = dict.fromkeys(("B0","B1","B2","B3"), strong)
    gates = dict.fromkeys(outputs, historical_gate)
    diagnostics, evidence = {}, []
    if kind == RU:
        for name, lines in streams.items():
            candidates, rejected = parse(name, lines)
            diagnostics[name] = rejected
            evidence.extend(candidates)
        outputs["B2"] = emitted_literal(strong, evidence)
        updated = outputs["B2"].copy()
        for role in (ID, DOB):
            if updated[role]["status"] in NONVALUE:
                hit, _ = resolve(evidence, role)
                if hit:
                    updated[role] = q.mapped_field(role, hit.literal)
        outputs["B3"] = updated
        for b in ("B1","B2","B3"):
            gates[b] = typed_gate(outputs[b], quality)
    return outputs, gates, evidence, diagnostics
