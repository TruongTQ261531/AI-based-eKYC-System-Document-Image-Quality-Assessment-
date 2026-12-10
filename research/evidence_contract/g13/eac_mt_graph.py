"""GT-free visual candidate graph derived from the frozen adapter's pre-assignment rules."""
from dataclasses import dataclass
from math import isfinite
import re
import unicodedata

from .eac_mt_core import FAMILIES, ROLES
from .field_adapter import box_rect, classify_label_segment, is_id_candidate, parse_date_candidate, parse_label_token


RECTIFIED = {"four_corner_warp", "completed_expanded_warp"}
FRAMES = RECTIFIED | {"raw_fallback", "raw"}
TD3_LINE1 = re.compile(r"P[A-Z<][A-Z<]{3}[A-Z<]{39}")
TD3_LINE2 = re.compile(r"[A-Z0-9<]{9}[0-9<][A-Z<]{3}[0-9]{7}[MFX<][0-9]{7}[A-Z0-9<]{16}")


@dataclass(frozen=True)
class Token:
    index: int
    text: str
    box: tuple
    rect: tuple


@dataclass(frozen=True)
class Edge:
    role: str
    value: str
    anchor: int
    candidate: int
    strength: float
    kind: str


@dataclass(frozen=True)
class Graph:
    frame: str
    tokens: tuple
    edges: tuple
    anchors: dict
    strengths: dict
    ambiguous_headers: tuple
    mrz_region: tuple | None
    excluded_mrz_tokens: tuple


def canonical_tokens(tokens, frame):
    if frame not in FRAMES:
        raise ValueError("Expected a declared cached OCR coordinate frame")
    rows = []
    for token in tokens:
        if token.get("frame", frame) != frame:
            raise ValueError("Token frame differs from its declared capture frame")
        box = tuple(tuple(float(c) for c in p) for p in token["box"])
        if len(box) != 4 or any(len(p) != 2 or not all(map(isfinite, p)) for p in box):
            raise ValueError("Expected a finite four-corner OCR box")
        text = token["text"].strip()
        if text:
            rows.append((box, text))
    return tuple(Token(i, text, box, box_rect(box)) for i, (box, text) in enumerate(sorted(rows)))


def canonical_candidate(role, literal):
    if role in FAMILIES[1]:
        return parse_date_candidate(literal, expanded=True)
    if role in FAMILIES[0] and is_id_candidate(literal):
        return unicodedata.normalize("NFC", re.sub(r"\s+", "", literal))
    return None


def association(anchor, value):
    """Frozen right/down geometry and dummy-assignment cutoff, before assignment."""
    lx1, ly1, lx2, ly2 = anchor
    vx1, vy1, vx2, vy2 = value
    lh, vh = max(5.0, ly2 - ly1), max(5.0, vy2 - vy1)
    dy = abs((vy1 + vy2 - ly1 - ly2) / 2)
    dx = vx1 - lx2
    right = -.25 * lh <= dx <= 8 * lh and dy <= .75 * max(lh, vh)
    overlap = min(lx2, vx2) - max(lx1, vx1)
    offset = abs(vx1 - lx1)
    down = ((vy1 + vy2 - ly1 - ly2) / 2 > .25 * lh
            and -.45 * min(lh, vh) <= vy1 - ly2 <= 3.5 * max(lh, vh)
            and (overlap >= -.5 * lh or offset <= 1.5 * lh)
            and offset <= 2.8 * lh)
    candidates = []
    if right:
        candidates.append((max(0, dx) / lh + 2 * dy / lh, "right"))
    if down:
        candidates.append((1.2 + max(0, vy1 - ly2) / lh + offset / (1.5 * lh), "below"))
    cost, kind = min(candidates, default=(6.0, "none"))
    return (1 - cost / 6, kind) if cost < 6 else None


def mrz_text(text):
    return re.sub(r"\s+", "", text).upper()


def mrz_region(tokens):
    """A two-line TD3 detection from OCR structure and spatial alignment only."""
    first = [t for t in tokens if TD3_LINE1.fullmatch(mrz_text(t.text))]
    second = [t for t in tokens if TD3_LINE2.fullmatch(mrz_text(t.text))]
    regions = []
    for a in first:
        for b in second:
            x1, y1, x2, y2 = a.rect
            u1, v1, u2, v2 = b.rect
            h = max(y2 - y1, v2 - v1, 5)
            if not (0 < (v1 + v2 - y1 - y2) / 2 <= 4 * h):
                continue
            if min(x2, u2) - max(x1, u1) < .65 * min(x2 - x1, u2 - u1):
                continue
            regions.append((min(x1, u1) - h / 2, y1 - h / 4, max(x2, u2) + h / 2, v2 + h / 4))
    return regions[0] if len(regions) == 1 else None


def inside(rect, region):
    x1, y1, x2, y2 = rect
    a, b, c, d = region
    return a <= (x1 + x2) / 2 <= c and b <= (y1 + y2) / 2 <= d


def ambiguous_label(text):
    head = re.split(r"[:：]", text, maxsplit=1)[0]
    roles = {hit[0] for part in head.split("/") if (hit := classify_label_segment(part))}
    return len(roles.intersection(ROLES)) > 1


def build_graph(tokens, frame, *, exclude_mrz=False):
    all_tokens = canonical_tokens(tokens, frame)
    region = mrz_region(all_tokens)
    excluded = tuple(t.index for t in all_tokens if exclude_mrz and region and inside(t.rect, region))
    anchors = {r: [] for r in ROLES}
    strengths = {r: None for r in ROLES}
    edges, nodes, values, ambiguous = [], [], [], []
    if exclude_mrz and region is None:
        return Graph(frame, all_tokens, (), anchors, strengths, (), None, ())
    for t in all_tokens:
        if t.index in excluded:
            continue
        label = parse_label_token(t.text)
        if label is None:
            if ambiguous_label(t.text):
                ambiguous.append(t.index)
            else:
                values.append(t)
            continue
        role, inline = label
        if role not in ROLES:
            continue
        anchors[role].append(t.index)
        if inline:
            value = canonical_candidate(role, inline)
            if value is not None:
                edges.append(Edge(role, value, t.index, t.index, 1.0, "inline"))
        else:
            nodes.append((role, t))
    parsed = {family: [(v, canonical_candidate(family[0], v.text)) for v in values] for family in FAMILIES}
    for role, label in nodes:
        family = next(f for f in FAMILIES if role in f)
        for candidate, value in parsed[family]:
            match = association(label.rect, candidate.rect) if value is not None else None
            if match:
                edges.append(Edge(role, value, label.index, candidate.index, *match))
    for role in ROLES:
        if anchors[role]:
            strengths[role] = {}
    for edge in edges:
        scores = strengths[edge.role]
        scores[edge.value] = max(scores.get(edge.value, 0.0), edge.strength)
    return Graph(frame, all_tokens, tuple(edges), anchors, strengths, tuple(ambiguous), region, excluded)
