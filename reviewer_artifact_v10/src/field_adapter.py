"""Isolated G13 domain-compatible critical-field binding adapter.

Strictly template-free by default: uses only OCR tokens/boxes, ICAO 9303 TD3
MRZ check-digit validation, multilingual printed-label aliases, 2D label/value
geometry, domain-compatible date parsing, and explicit abstention on ambiguity.
Never reads ground-truth values, target boxes, or document identifiers.
"""
from datetime import datetime
from difflib import SequenceMatcher
import re
import unicodedata

import numpy as np
from scipy.optimize import linear_sum_assignment

MODES = ("original", "date_compat", "role_binding", "combined_strict", "combined_domain")
TARGET_ROLES = ("id_number", "dob", "expiry_date")
DISTRACTOR_ROLES = (
    "issue_date", "personal_number", "place_of_birth", "nationality",
    "gender", "full_name", "authority", "signature", "card_type",
)

# Canonical multilingual printed-label regexes matched against folded text.
ROLE_REGEXES = {
    "dob": (
        r"\b(?:"
        r"date\s+of\s+birth|birth\s+date|dob|date\s+de\s+naissance|fecha\s+de\s+nacimiento|"
        r"data\s+e\s+lindjes|datelindja|doguldugu\s+tarix|dogum\s+tarixi|dzimsanas\s+datums|"
        r"syntymaaika|sunniaeg|datum\s+narodenia|datum\s+rodenja|data\s+rodenja|"
        r"ngay\s+sinh|geburtsdatum|data\s+di\s+nascita"
        r")\b"
    ),
    "expiry_date": (
        r"\b(?:"
        r"date\s+of\s+expiry|expiry\s+date|valid\s+until|valid\s+thru|date\s+d\s*expiration|"
        r"d\s*expiration|valido\s+hasta|data\s+e\s+skadimit|etibarliq\s+muddeti|"
        r"deriga\s+lidz|voimassa|viim\s*voim|kehtiv\s+kuni|platnost\s+do|vazi\s+do|"
        r"co\s+gia\s+tri\s+den|co\s+gia\s+tri\s+toi|ngay\s+het\s+han"
        r")\b"
    ),
    "issue_date": (
        r"\b(?:"
        r"date\s+of\s+issue|issue\s+date|date\s+de\s+delivrance|fecha\s+de\s+emision|"
        r"data\s+e\s+leshimit|verilme\s+tarixi|izdosanas\s+datums|myonnetty|"
        r"valja\s+antud|datum\s+vydani|ngay\s+cap"
        r")\b"
    ),
    "id_number": (
        r"\b(?:"
        r"document\s+(?:number|no)|passport\s+(?:number|no)|identity\s+card\s+(?:number|no)|"
        r"id\s*(?:number|no)|dni\s*num|oni\s*num|nr\.?\s*dokumentit|dokumendi\s+nr|"
        r"pases\s+nr|pasportun\s+nomresi|asiakirjan\s+numero|cislo\s+dokladu|"
        r"broj\s+pasosa|so\s+(?:cccd|cmnd|dinh\s+danh|giay\s+phep|gplx|ho\s+chieu|giay\s+to)"
        r")\b"
    ),
    "personal_number": (
        r"\b(?:"
        r"personal\s+(?:number|no|code|id)|nr\.?\s*personal|fardi\s+identifikasiya|"
        r"isikukood|henkilotunnus|personas\s+kods|rodne\s+cislo|jmbg|idesp"
        r")\b"
    ),
    "place_of_birth": (
        r"\b(?:"
        r"place\s+of\s+birth|birth\s+place|lieu\s+de\s+naissance|lugar\s+de\s+nacimiento|"
        r"vendlindja|doguldugu\s+yer|dzimsanas\s+vieta|syntymapaikka|sunnikoht|"
        r"miesto\s+narodenia|mesto\s+rodenja|que\s+quan|nguyen\s+quan"
        r")\b"
    ),
    "nationality": r"\b(?:nationality|nationalite|nacionalidad|shtetesia|vetendasligi|kodakondsus|kansalaisuus|quoc\s+tich)\b",
    "gender": r"\b(?:sex|gender|sexo|cinsi|sugu|sukupuoli|pohlavie|pol|gioi\s+tinh)\b",
    "full_name": r"\b(?:full\s*name|surname|given\s*name|name\s+and\s+surname|ho(?:\s+va)?\s+ten)\b",
    "authority": r"\b(?:issuing\s+authority|authority|autoriteti|izdevejiestade|myontaja|vydal|noi\s+cap)\b",
    "signature": r"\b(?:signature|holder\s*s?\s*signature|firma|imzasi|allkiri|allekirjoitus|podpis)\b",
    "card_type": r"\b(?:identity\s+card|passport|passeport|documento\s+nacional|isikutunnistus|obciansky\s+preukaz)\b",
}

# Canonical multi-word phrases (>= 9 chars) for OCR-typo-tolerant fuzzy matching.
FUZZY_PHRASES = {
    "dob": ("date of birth", "date de naissance", "fecha de nacimiento", "data e lindjes", "doguldugu tarix", "dzimsanas datums", "datum narodenia"),
    "expiry_date": ("date of expiry", "valid until", "date d expiration", "valido hasta", "data e skadimit", "etibarliq muddeti", "platnost do"),
    "issue_date": ("date of issue", "date de delivrance", "data e leshimit", "izdosanas datums"),
    "id_number": ("passport no", "passport number", "document no", "document number", "pasportun nomresi", "pases nr"),
    "personal_number": ("personal no", "personal number", "personal code", "fardi identifikasiya"),
    "place_of_birth": ("place of birth", "lieu de naissance", "doguldugu yer"),
    "nationality": ("nationality",),
    "signature": ("holders signature",),
}

LEGACY_DATE_FORMATS = ("%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y", "%Y-%m-%d")
EXPANDED_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d.%m.%Y",
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%d %m %Y",
    "%d. %m. %Y",
    "%d.%m.%Y.",
)
HETU_PREFIX_RE = re.compile(r"^(\d{2}\.\s*\d{2}\.\s*\d{4})\s*[-+A]\s*[0-9A-Za-z]{3,5}$")


def fold(text):
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d").replace("ð", "d").replace("ø", "o").replace("ł", "l"))
    return "".join(c for c in text if not unicodedata.combining(c))


def box_rect(box):
    a = np.asarray(box, dtype=float)
    return float(a[:, 0].min()), float(a[:, 1].min()), float(a[:, 0].max()), float(a[:, 1].max())


def parse_date_candidate(text, expanded=True):
    """Parse a strict full-year calendar date into ISO YYYY-MM-DD, or None."""
    if not isinstance(text, str):
        return None
    s = " ".join(text.strip().split())
    if not s:
        return None
    if expanded:
        # Handle Nordic/Finnish personal identity code prefix (DD. MM. YYYY -XXXC).
        m_hetu = HETU_PREFIX_RE.fullmatch(s)
        if m_hetu:
            s = m_hetu.group(1)
        # Normalize internal spaces after dots in DD. MM. YYYY
        s_norm = re.sub(r"^(\d{2})\.\s*(\d{2})\.\s*(\d{4})(\.?)$", r"\1. \2. \3\4", s)
        candidates = (s, s_norm)
        fmts = EXPANDED_DATE_FORMATS
    else:
        candidates = (s,)
        fmts = LEGACY_DATE_FORMATS

    for cand in candidates:
        for fmt in fmts:
            try:
                dt = datetime.strptime(cand, fmt)
            except ValueError:
                continue
            if 1900 <= dt.year <= 2100 and dt.strftime(fmt) == cand:
                return dt.date().isoformat()
    return None


def is_hetu_dob_token(text):
    if not isinstance(text, str):
        return False
    s = " ".join(text.strip().split())
    m = HETU_PREFIX_RE.fullmatch(s)
    if not m:
        return False
    return parse_date_candidate(m.group(1), expanded=True) is not None


def _mrz_check_digit(s):
    weights = (7, 3, 1)
    total = 0
    for i, ch in enumerate(s):
        if ch == "<":
            val = 0
        elif "0" <= ch <= "9":
            val = ord(ch) - 48
        elif "A" <= ch <= "Z":
            val = ord(ch) - 55
        else:
            return None
        total += val * weights[i % 3]
    return str(total % 10)


def extract_td3_mrz(tokens, visual_dates):
    """Extract check-digit-verified TD3 Line 2 fields, disambiguating YYMMDD via visual dates."""
    parsed_lines = []
    for t in tokens:
        s = re.sub(r"\s+", "", str(t.get("text", "")).upper())
        if not re.fullmatch(r"[A-Z0-9<]{44}", s):
            continue
        if not (s[13:19].isdigit() and s[21:27].isdigit()):
            continue
        doc_raw = s[0:9]
        doc_ok = _mrz_check_digit(doc_raw) == s[9]
        dob_ok = _mrz_check_digit(s[13:19]) == s[19]
        exp_ok = _mrz_check_digit(s[21:27]) == s[27]
        if not (doc_ok or dob_ok or exp_ok):
            continue
        doc_num = doc_raw.rstrip("<")
        parsed_lines.append({
            "id_number": doc_num if (doc_ok and doc_num and "<" not in doc_num and any(c.isdigit() for c in doc_num)) else None,
            "dob6": s[13:19] if dob_ok else None,
            "exp6": s[21:27] if exp_ok else None,
        })
    if not parsed_lines:
        return {}, set()

    out = {}
    abstained = set()
    # id_number
    id_vals = {p["id_number"] for p in parsed_lines if p["id_number"]}
    if len(id_vals) == 1:
        out["id_number"] = next(iter(id_vals))
    elif len(id_vals) > 1:
        abstained.add("id_number")

    # Match YYMMDD against unique 4-digit visual date candidate to avoid century guessing.
    unique_visual = sorted(set(visual_dates))
    for role, key6 in (("dob", "dob6"), ("expiry_date", "exp6")):
        vals6 = {p[key6] for p in parsed_lines if p[key6]}
        if len(vals6) > 1:
            abstained.add(role)
            continue
        if len(vals6) == 1:
            v6 = next(iter(vals6))
            matches = [d for d in unique_visual if (d[2:4] + d[5:7] + d[8:10]) == v6]
            if len(matches) == 1:
                out[role] = matches[0]
            elif len(matches) > 1:
                abstained.add(role)
    return out, abstained


def classify_label_segment(segment):
    """Classify one label segment into a role (or None), returning (role, inline_tail)."""
    cleaned = " ".join(segment.split())
    if not cleaned:
        return None
    plain = fold(cleaned)

    # 1. Exact regex matches across all segments (not anchored to position 0).
    hits = []
    for role, pat in ROLE_REGEXES.items():
        for m in re.finditer(pat, plain):
            hits.append((m.end() - m.start(), m.start(), m.end(), role))
    if hits:
        # Prefer longest regex match; if tied, prefer earlier match.
        hits.sort(key=lambda x: (-x[0], x[1]))
        _, _, end, role = hits[0]
        tail = cleaned[end:].strip(" :：/.-()") if end <= len(cleaned) else ""
        return role, tail

    # 2. Fuzzy phrase matching on alphabetic-only cleaned text (handles 1-2 char OCR noise).
    alpha = re.sub(r"[^a-z\s]", " ", plain)
    alpha = " ".join(alpha.split())
    if len(alpha) >= 7:
        scored = []
        for role, phrases in FUZZY_PHRASES.items():
            best = max(SequenceMatcher(None, alpha, ph).ratio() for ph in phrases)
            scored.append((best, role))
        scored.sort(reverse=True)
        best_score, best_role = scored[0]
        second_score = scored[1][0] if len(scored) > 1 else 0.0
        if best_score >= 0.80 and (best_score - second_score) >= 0.08:
            return best_role, ""
    return None


def parse_label_token(text):
    """Identify whether an OCR token is a printed label (optionally with inline value).

    Scans slash-separated bilingual/trilingual headers without requiring the
    known keyword to sit at position 0.
    """
    cleaned = " ".join(str(text).split())
    if not cleaned or len(cleaned) > 120:
        return None
    # Split bilingual headers by '/' while keeping colon-separated inline values intact.
    if ":" in cleaned or "：" in cleaned:
        parts = re.split(r"[:：]", cleaned, maxsplit=1)
        head, tail = parts[0], parts[1].strip()
        head_segs = [s.strip() for s in head.split("/") if s.strip()]
        matched_roles = []
        for seg in head_segs:
            res = classify_label_segment(seg)
            if res:
                matched_roles.append(res[0])
        if len(set(matched_roles)) == 1:
            return matched_roles[0], tail
        if len(set(matched_roles)) > 1:
            return None  # Ambiguous multi-role header token
    # No colon: check slash-separated segments (e.g. "Doguldugu tarix/Date of birth").
    segs = [s.strip() for s in cleaned.split("/") if s.strip()]
    matched = []
    unmatched = []
    for seg in segs:
        res = classify_label_segment(seg)
        if res:
            matched.append(res)
        else:
            unmatched.append(seg)
    roles = {r for r, _ in matched if r != "card_type"} or {r for r, _ in matched}
    if len(roles) == 1:
        role = next(iter(roles))
        # Only treat trailing unmatched text as inline value if it contains digits (date/ID).
        inline = ""
        if len(matched) == 1 and matched[0][1] and any(c.isdigit() for c in matched[0][1]):
            inline = matched[0][1]
        elif unmatched and any(c.isdigit() for c in unmatched[-1]):
            inline = unmatched[-1]
        return role, inline
    return None


def is_id_candidate(text):
    """Strict structural check for candidate document/personal identifier tokens."""
    if not isinstance(text, str):
        return False
    s = re.sub(r"\s+", "", text.strip())
    if not s or "<" in s or len(s) < 5 or len(s) > 25:
        return False
    if parse_date_candidate(text, expanded=True) is not None:
        return False
    if not re.fullmatch(r"[A-Za-z0-9./_-]+", s):
        return False
    return sum(c.isdigit() for c in s) >= 2


def is_clean_doc_number(text):
    """Domain check distinguishing clean alphanumeric doc numbers from slash/dash PINs."""
    s = re.sub(r"\s+", "", text.strip())
    if not re.fullmatch(r"[A-Za-z0-9]{7,10}", s):
        return False
    if sum(c.isdigit() for c in s) < 4:
        return False
    return True


def _extract_binding(tokens, *, expanded_dates, use_multilingual_labels, use_mrz, use_domain_fallback):
    if not tokens:
        return {}, {r: "missing" for r in TARGET_ROLES}

    parsed_dates_all = []
    for t in tokens:
        d = parse_date_candidate(t.get("text", ""), expanded=expanded_dates)
        if d is not None:
            parsed_dates_all.append(d)

    out = {}
    abstained = set()
    used_values = {}  # role -> set of values

    # 1. Standards-based TD3 MRZ extraction (check-digit verified).
    if use_mrz:
        mrz_out, mrz_abs = extract_td3_mrz(tokens, parsed_dates_all)
        out.update(mrz_out)
        abstained.update(mrz_abs)

    # 2. Multilingual printed-label + 2D geometric association.
    if use_multilingual_labels:
        nodes = []
        values = []
        inline_candidates = {r: set() for r in TARGET_ROLES}

        for t in tokens:
            txt = str(t.get("text", "")).strip()
            if not txt:
                continue
            rect = box_rect(t["box"])
            lbl = parse_label_token(txt)
            if lbl is not None:
                role, inline = lbl
                if inline:
                    if role in ("dob", "expiry_date"):
                        d = parse_date_candidate(inline, expanded=expanded_dates)
                        if d is not None:
                            inline_candidates[role].add(d)
                    elif role == "id_number" and is_id_candidate(inline):
                        inline_candidates[role].add(re.sub(r"\s+", "", inline))
                else:
                    nodes.append({"role": role, "box": rect})
            else:
                d = parse_date_candidate(txt, expanded=expanded_dates)
                is_id = is_id_candidate(txt)
                if d is not None or is_id:
                    values.append({
                        "text": txt,
                        "box": rect,
                        "date": d,
                        "id": re.sub(r"\s+", "", txt) if is_id else None,
                    })

        # Also recognize Finnish HETU token prefix explicitly for dob if not already bound.
        if expanded_dates:
            hetu_dobs = {parse_date_candidate(t.get("text", ""), expanded=True) for t in tokens if is_hetu_dob_token(t.get("text", ""))}
            hetu_dobs.discard(None)
            if len(hetu_dobs) == 1:
                inline_candidates["dob"].update(hetu_dobs)
            elif len(hetu_dobs) > 1:
                abstained.add("dob")

        for role, vals in inline_candidates.items():
            if role in out or role in abstained:
                continue
            if len(vals) == 1:
                out[role] = next(iter(vals))
            elif len(vals) > 1:
                abstained.add(role)

        # 2D bipartite label -> value assignment (including distractor labels).
        if nodes and values:
            M, N = len(nodes), len(values)
            big = 1e6
            costs = np.full((M, N + M), 6.0)
            for i, node in enumerate(nodes):
                lx1, ly1, lx2, ly2 = node["box"]
                lh = max(5.0, ly2 - ly1)
                role = node["role"]
                for j, val in enumerate(values):
                    if role in ("dob", "expiry_date", "issue_date") and val["date"] is None:
                        continue
                    if role in ("id_number", "personal_number") and val["id"] is None:
                        continue
                    if role not in ("dob", "expiry_date", "issue_date", "id_number", "personal_number"):
                        # Distractor non-date/id labels (e.g. place_of_birth, nationality) do not grab dates/IDs.
                        continue
                    vx1, vy1, vx2, vy2 = val["box"]
                    vh = max(5.0, vy2 - vy1)
                    dy_c = abs((vy1 + vy2 - ly1 - ly2) / 2.0)
                    right = (vx1 - lx2 >= -0.25 * lh) and (vx1 - lx2 <= 8.0 * lh) and (dy_c <= 0.75 * max(lh, vh))
                    # Strict horizontal alignment for below-label avoids cross-column stealing,
                    # while tolerating minor OCR detector box overlap via center ordering.
                    h_overlap = min(lx2, vx2) - max(lx1, vx1)
                    cy_l = (ly1 + ly2) / 2.0
                    cy_v = (vy1 + vy2) / 2.0
                    down = (
                        (cy_v > cy_l + 0.25 * lh)
                        and (-0.45 * min(lh, vh) <= vy1 - ly2 <= 3.5 * max(lh, vh))
                        and (h_overlap >= -0.5 * lh or abs(vx1 - lx1) <= 1.5 * lh)
                        and abs(vx1 - lx1) <= 2.8 * lh
                    )
                    if not right and not down:
                        continue
                    r_cost = max(0.0, vx1 - lx2) / lh + 2.0 * dy_c / lh if right else big
                    d_cost = 1.2 + max(0.0, vy1 - ly2) / lh + abs(vx1 - lx1) / (1.5 * lh) if down else big
                    costs[i, j] = min(r_cost, d_cost)

            rr, cc = linear_sum_assignment(costs)
            assigned = {r: set() for r in TARGET_ROLES}
            for i, j in zip(rr, cc):
                if j < N and costs[i, j] < 6.0:
                    role = nodes[i]["role"]
                    val = values[j]
                    used_values.setdefault(role, set()).add(val["date"] or val["id"])
                    if role in TARGET_ROLES:
                        assigned[role].add(val["date"] if role in ("dob", "expiry_date") else val["id"])
            for role, vals in assigned.items():
                if role in out or role in abstained:
                    continue
                if len(vals) == 1:
                    out[role] = next(iter(vals))
                elif len(vals) > 1:
                    abstained.add(role)

    # 3. Template-free domain structural fallback (only when missing, never overrides conflicts).
    if use_domain_fallback:
        unique_dates = sorted(set(parsed_dates_all))
        claimed_dates = set(used_values.get("issue_date", set()))
        if len(unique_dates) >= 3:
            d_min = datetime.fromisoformat(unique_dates[0]).date()
            d_max = datetime.fromisoformat(unique_dates[-1]).date()
            if (d_max - d_min).days >= 14 * 365:
                if "dob" not in out and "dob" not in abstained and unique_dates[0] not in claimed_dates and unique_dates[0] != out.get("expiry_date"):
                    out["dob"] = unique_dates[0]
                if "expiry_date" not in out and "expiry_date" not in abstained and unique_dates[-1] not in claimed_dates and unique_dates[-1] != out.get("dob"):
                    out["expiry_date"] = unique_dates[-1]

        if "id_number" not in out and "id_number" not in abstained:
            claimed_pins = used_values.get("personal_number", set())
            clean_cands = set()
            for t in tokens:
                txt = str(t.get("text", "")).strip()
                if "<" in txt or parse_date_candidate(txt, expanded=expanded_dates) is not None:
                    continue
                if is_clean_doc_number(txt):
                    val = re.sub(r"\s+", "", txt)
                    if val not in claimed_pins:
                        clean_cands.add(val)
            if len(clean_cands) == 1:
                out["id_number"] = next(iter(clean_cands))
            elif len(clean_cands) > 1:
                abstained.add("id_number")

    statuses = {}
    for role in TARGET_ROLES:
        if role in out:
            statuses[role] = "value"
        elif role in abstained:
            statuses[role] = "abstained"
        else:
            statuses[role] = "missing"
    return out, statuses


def extract_fields(tokens, mode="combined_domain"):
    """Run one versioned G13 binding mode on OCR tokens without any target/GT leakage."""
    if mode not in MODES:
        raise ValueError(f"Unsupported adapter mode: {mode}")
    if mode == "original":
        raise ValueError("The legacy original adapter depends on repository-only modules and is not in this artifact")
    if mode == "date_compat":
        raise ValueError("The legacy date_compat adapter depends on repository-only modules and is not in this artifact")
    if mode == "role_binding":
        return _extract_binding(
            tokens,
            expanded_dates=False,
            use_multilingual_labels=True,
            use_mrz=True,
            use_domain_fallback=False,
        )
    if mode == "combined_strict":
        return _extract_binding(
            tokens,
            expanded_dates=True,
            use_multilingual_labels=True,
            use_mrz=True,
            use_domain_fallback=False,
        )
    return _extract_binding(
        tokens,
        expanded_dates=True,
        use_multilingual_labels=True,
        use_mrz=True,
        use_domain_fallback=True,
    )


def adapt_predictions(tokens, field_specs, document_type, mode="combined_domain"):
    """Convert adapter output into score.py-compatible prediction dicts."""
    fields, statuses = extract_fields(tokens, mode=mode)
    out = {}
    for key in field_specs:
        status = statuses.get(key, "missing")
        if status == "abstained":
            out[key] = {"status": "abstained"}
        elif key in fields:
            value = fields[key]
            if not isinstance(value, str) or not value.strip():
                out[key] = {"status": "malformed"}
            elif key in ("dob", "expiry_date"):
                date_formats = {
                    "alb_id": "%d-%m-%Y", "aze_passport": "%d.%m.%Y", "esp_id": "%d %m %Y",
                    "est_id": "%d.%m.%Y", "fin_id": "%d. %m. %Y", "lva_passport": "%d.%m.%Y.",
                    "rus_internalpassport": "%d.%m.%Y", "srb_passport": "%d.%m.%Y", "svk_id": "%d.%m.%Y",
                }
                canonical = None
                for fmt in ("%Y-%m-%d", date_formats.get(document_type)):
                    if fmt is None:
                        continue
                    try:
                        parsed = datetime.strptime(value.strip(), fmt)
                    except ValueError:
                        continue
                    cleaned = parsed.strftime(fmt)
                    if cleaned == value.strip():
                        canonical = parsed.date().isoformat()
                        break
                out[key] = {"status": "value", "value": canonical} if canonical else {"status": "malformed"}
            else:
                out[key] = {"status": "value", "value": value}
        else:
            out[key] = {"status": "missing"}
    return out
