"""G13 fixed development configuration. Public helpers contain no reference values."""
from datetime import datetime
import re

from .score import normalize

DATE_FORMAT = {
    "alb_id": "%d-%m-%Y", "aze_passport": "%d.%m.%Y", "esp_id": "%d %m %Y",
    "est_id": "%d.%m.%Y", "fin_id": "%d. %m. %Y", "lva_passport": "%d.%m.%Y.",
    "rus_internalpassport": "%d.%m.%Y", "srb_passport": "%d.%m.%Y", "svk_id": "%d.%m.%Y",
}


def canonical_date(value, document_type):
    if not isinstance(value, str):
        return None
    value = value.strip(" \t\n\r")
    for fmt in ("%Y-%m-%d", DATE_FORMAT.get(document_type)):
        if fmt is None:
            continue
        try:
            date = datetime.strptime(value, fmt)
        except ValueError:
            continue
        if date.strftime(fmt) == value:
            return date.date().isoformat()
    return None


def refs(record):
    by_key = {f["author_key"]: f["value"] for f in record["fields"]}
    code = record["document_type"]
    result = {"id_number": {"kind": "identifier", "truth": by_key["number"]}}
    if code in DATE_FORMAT:
        for source, target in (("birth_date", "dob"), ("expiry_date", "expiry_date")):
            if source == "expiry_date" and code == "rus_internalpassport":
                continue
            truth = canonical_date(by_key[source], code)
            if truth is None:
                raise ValueError("Date reference outside declared source format")
            result[target] = {"kind": "date", "truth": truth}
    return result


def prediction(key, value, document_type):
    if value is None:
        return {"status": "missing"}
    if not isinstance(value, str) or not value.strip():
        return {"status": "malformed"}
    if key in ("dob", "expiry_date"):
        value = canonical_date(value, document_type)
        if value is None:
            return {"status": "malformed"}
    return {"status": "value", "value": value}


def schema(predictions, fields):
    for key, spec in fields.items():
        pred = predictions[key]
        if pred["status"] != "value" or normalize(pred["value"], spec) is None:
            return False
        if key == "id_number" and not re.fullmatch(r"[A-Za-z0-9-]+", pred["value"]):
            return False
    return True
