"""Tier-1: Disagreement & Deterministic Necessary-Condition Contract Partitioner.

Implements the 6-level Oracle Taxonomy and 4-cell contract partition
C_t in {(0,0), (0,1), (1,0), (1,1)} with audited GT defect rate eta_GT.
Free-text fields strictly default to UNKNOWN_ABSTAIN -> cell (1,1).
NEVER declares confirmed true regression from cell (1,0) alone.
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple


class OracleLevel(str, Enum):
    SOUND_DETERMINISTIC_ORACLE = "SOUND_DETERMINISTIC_ORACLE"
    NECESSARY_CONDITION_VALIDATOR = "NECESSARY_CONDITION_VALIDATOR"
    ONE_SIDED_VIOLATION_DETECTOR = "ONE_SIDED_VIOLATION_DETECTOR"
    CROSS_FIELD_METAMORPHIC_RELATION = "CROSS_FIELD_METAMORPHIC_RELATION"
    GROUND_TRUTH_ORACLE = "GROUND_TRUTH_ORACLE"
    UNKNOWN_ABSTAIN = "UNKNOWN_ABSTAIN"


@dataclass(frozen=True)
class ContractResult:
    valid: bool
    oracle_level: OracleLevel
    contract_name: str
    applicable: bool


def normalize_field_text(text: Any, preserve_case: bool = False, strip_internal_ws: bool = False) -> str:
    """Pre-registered deterministic text canonicalization phi(.)."""
    if text is None:
        return ""
    s = unicodedata.normalize("NFC", str(text))
    s = " ".join(s.split()).strip()
    if strip_internal_ws:
        s = re.sub(r"\s+", "", s)
    if not preserve_case:
        s = s.upper()
    return s


# --- ICAO Doc 9303 Check Digit (Sound Deterministic Oracle) ---
_ICAO_WEIGHTS = (7, 3, 1)


def icao9303_char_val(ch: str) -> Optional[int]:
    if "0" <= ch <= "9":
        return ord(ch) - ord("0")
    if "A" <= ch <= "Z":
        return ord(ch) - ord("A") + 10
    if ch == "<":
        return 0
    return None


def icao9303_check_digit(data: str) -> Optional[int]:
    total = 0
    for idx, ch in enumerate(data.upper()):
        v = icao9303_char_val(ch)
        if v is None:
            return None
        total += v * _ICAO_WEIGHTS[idx % 3]
    return total % 10


def validate_mrz_line_td3(text: str) -> bool:
    """Deterministic necessary check for ICAO 9303 TD3 MRZ line (44 chars) or TD1 (30 chars)."""
    s = re.sub(r"\s+", "", normalize_field_text(text))
    if len(s) not in (30, 36, 44):
        return False
    if not re.fullmatch(r"[A-Z0-9<]+", s):
        return False
    # TD3 Line 2 check digits: doc_no[0:9]+chk[9], dob[13:19]+chk[19], exp[21:27]+chk[27]
    if len(s) == 44 and not s.startswith(("P<", "I<", "A<", "C<", "V<")):
        checks = [(s[0:9], s[9]), (s[13:19], s[19]), (s[21:27], s[27])]
        for seg, chk in checks:
            if not chk.isdigit():
                return False
            cd = icao9303_check_digit(seg)
            if cd is None or cd != int(chk):
                return False
    return True


def validate_calendar_date(text: str) -> bool:
    """Deterministic necessary validator for calendar dates (multiple international eKYC formats)."""
    s = normalize_field_text(text)
    if not s:
        return False
    # Strip trailing/leading punctuation artifacts
    s_clean = s.strip(".,;:")
    fmts = (
        "%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y.%m.%d", "%Y/%m/%d",
        "%d %m %Y", "%m/%d/%Y", "%m-%d-%Y", "%d.%m.%y", "%d/%m/%y", "%d-%m-%y",
        "%d%m%Y", "%Y%m%d", "%d %b %Y", "%d %B %Y", "%b %d %Y",
    )
    for fmt in fmts:
        try:
            dt = datetime.strptime(s_clean, fmt)
            if 1900 <= dt.year <= 2100:
                return True
        except ValueError:
            continue
    # Also accept spaced month abbreviations like "12 JAN/JAN 1990" if numeric day+year present
    m = re.match(r"^(\d{1,2})\s+[A-Z]{3}(?:/[A-Z]{3})?\s+(\d{2,4})$", s_clean)
    if m:
        day = int(m.group(1))
        yr = int(m.group(2))
        if 1 <= day <= 31 and (0 <= yr <= 99 or 1900 <= yr <= 2100):
            return True
    return False


def validate_calendar_date_intl(text: str) -> bool:
    """International eKYC calendar date validator extending `validate_calendar_date` with
    whitespace-around-separator normalization (e.g. '27. 08. 2001') and compact 6-digit DDMMYY."""
    s = normalize_field_text(text)
    if not s:
        return False
    s_clean = re.sub(r"\s*([./\-])\s*", r"\1", s)
    if validate_calendar_date(s_clean):
        return True
    if re.fullmatch(r"\d{6}", s_clean):
        d1, m1 = int(s_clean[0:2]), int(s_clean[2:4])
        if 1 <= m1 <= 12 and 1 <= d1 <= 31:
            return True
    return False


def validate_numeric_id(text: str, min_digits: int = 4, max_len: int = 24) -> bool:
    """Necessary condition: digits-only (optional standard separators -/. or space) within length bounds."""
    s = normalize_field_text(text)
    if not s or len(s) > max_len:
        return False
    digits = re.sub(r"[\s\-/.]", "", s)
    return digits.isdigit() and len(digits) >= min_digits


def validate_alphanum_id(text: str, min_len: int = 4, max_len: int = 24) -> bool:
    """Necessary condition for alphanumeric identity document numbers (must contain >= 1 digit, no illegal symbols)."""
    s = normalize_field_text(text)
    if not s:
        return False
    compact = re.sub(r"[\s\-/.]", "", s)
    if not (min_len <= len(compact) <= max_len):
        return False
    if not re.fullmatch(r"[A-Z0-9]+", compact):
        return False
    return any(ch.isdigit() for ch in compact)


def validate_amount_numeric(text: str) -> bool:
    """Necessary condition for receipt monetary amounts (CORD-v2 total/price/tax)."""
    s = normalize_field_text(text)
    if not s:
        return False
    # Strip leading/trailing currency tokens (RP, IDR, USD, $, EUR, etc.)
    cleaned = re.sub(r"^(?:RP\.?|IDR|USD|EUR|GBP|SGD|MYR|VND|\$|€|£)\s*", "", s)
    cleaned = re.sub(r"\s*(?:RP\.?|IDR|USD|EUR|VND|\$)$", "", cleaned).strip()
    if not cleaned:
        return False
    return bool(re.fullmatch(r"-?\d{1,3}(?:[.,\s]\d{3})*(?:[.,]\d{1,2})?|-?\d+(?:[.,]\d{1,2})?", cleaned))


def validate_gender_code(text: str) -> bool:
    s = normalize_field_text(text)
    return s in {"M", "F", "X", "MALE", "FEMALE", "NAM", "NU", "NỮ", "M/M", "F/F", "Ж", "М"}


def classify_field_structure(field_key: str, field_type_hint: Optional[str] = None) -> Tuple[str, str]:
    """Map a field key into Axis-5 structure slice and contract type.

    Returns (structure_slice, contract_type) where:
      structure_slice in {"checksum_invariant", "structured_no_checksum", "free_text"}
      contract_type in {"mrz", "amount_total", "date", "numeric_id", "alphanum_id", "gender", "free_text"}
    """
    hint = (field_type_hint or "").lower().strip()
    key = (field_key or "").lower().strip()
    combined = f"{hint} {key}"

    if "mrz" in combined:
        return ("checksum_invariant", "mrz")
    if any(
        tok in combined
        for tok in (
            "total_price",
            "subtotal_price",
            "subtotal",
            "cashprice",
            "changeprice",
            "tax_price",
            "creditcardprice",
            "emoneyprice",
            "service_price",
            "discount_price",
            "unitprice",
            "vat",
            "price",
            "amount",
        )
    ):
        # Receipt amounts use necessary-condition numeric regex (no cryptographic checksum)
        return ("structured_no_checksum", "amount_total")
    if any(tok in combined for tok in ("birth_date", "dob", "issue_date", "expiry_date", "exp_date", "date")):
        return ("structured_no_checksum", "date")
    if any(tok in combined for tok in ("ssn", "personal_num", "pin", "numeric_id")):
        return ("structured_no_checksum", "numeric_id")
    if "name_code" not in combined and any(
        tok in combined for tok in ("doc_num", "id_num", "number", "passport_no", "lic_num", "code", "serial")
    ):
        return ("structured_no_checksum", "alphanum_id")
    if any(tok in combined for tok in ("gender", "sex")):
        return ("structured_no_checksum", "gender")
    return ("free_text", "free_text")


def evaluate_necessary_contract(text: str, contract_type: str) -> ContractResult:
    """Evaluate V_nec(text, contract_type) under the 6-level Oracle Taxonomy."""
    ct = (contract_type or "free_text").lower().strip()
    if ct == "mrz":
        return ContractResult(
            valid=validate_mrz_line_td3(text),
            oracle_level=OracleLevel.SOUND_DETERMINISTIC_ORACLE,
            contract_name="icao9303_mrz",
            applicable=True,
        )
    if ct == "date":
        return ContractResult(
            valid=validate_calendar_date(text),
            oracle_level=OracleLevel.NECESSARY_CONDITION_VALIDATOR,
            contract_name="calendar_date",
            applicable=True,
        )
    if ct == "numeric_id":
        return ContractResult(
            valid=validate_numeric_id(text),
            oracle_level=OracleLevel.NECESSARY_CONDITION_VALIDATOR,
            contract_name="numeric_id",
            applicable=True,
        )
    if ct == "alphanum_id":
        return ContractResult(
            valid=validate_alphanum_id(text),
            oracle_level=OracleLevel.NECESSARY_CONDITION_VALIDATOR,
            contract_name="alphanum_id",
            applicable=True,
        )
    if ct == "amount_total":
        return ContractResult(
            valid=validate_amount_numeric(text),
            oracle_level=OracleLevel.NECESSARY_CONDITION_VALIDATOR,
            contract_name="amount_numeric",
            applicable=True,
        )
    if ct == "gender":
        return ContractResult(
            valid=validate_gender_code(text),
            oracle_level=OracleLevel.NECESSARY_CONDITION_VALIDATOR,
            contract_name="gender_code",
            applicable=True,
        )
    # Free-text fields strictly abstain -> default to (1,1) so zero unsupported pruning occurs.
    return ContractResult(
        valid=True,
        oracle_level=OracleLevel.UNKNOWN_ABSTAIN,
        contract_name="free_text_abstain",
        applicable=False,
    )


def partition_contract_cell(
    pred_f: str,
    pred_g: str,
    contract_type: str,
    bind_f: Optional[str] = None,
    bind_g: Optional[str] = None,
) -> Dict[str, Any]:
    """Tier-1 disagreement indicator A_t and contract cell C_t in {(0,0),(0,1),(1,0),(1,1)}.

    Note: If pred_f == pred_g AND bind_f == bind_g, A_t = 0 (agreement).
    For free-text fields (applicable=False), C_t is always (1,1).
    """
    nf = normalize_field_text(pred_f)
    ng = normalize_field_text(pred_g)
    disagree = (nf != ng) or (bind_f != bind_g)
    rf = evaluate_necessary_contract(nf, contract_type)
    rg = evaluate_necessary_contract(ng, contract_type)
    cell = (1 if rf.valid else 0, 1 if rg.valid else 0)
    return {
        "disagree": int(disagree),
        "cell": cell,
        "cell_str": f"({cell[0]},{cell[1]})",
        "contract_applicable": bool(rf.applicable),
        "oracle_level": rf.oracle_level.value,
        "contract_name": rf.contract_name,
        # Proposition 2: residual regression-capable indicator R_t = 1 iff A_t=1 and cell in {(1,0),(1,1)}
        "regression_capable": int(disagree and cell in ((1, 0), (1, 1))),
        # Tier-1 zero-label pruning applies ONLY to cell (0,0) (NEVER to (0,1)!)
        "prunable_zero_label": int(disagree and cell == (0, 0)),
    }


def document_level_eta_gt_upper(
    doc_violation_indicators: Sequence[bool],
    alpha: float = 0.025,
) -> Dict[str, Any]:
    """Exact finite-sample (1 - alpha) upper bound on document-level contract defect rate
    eta_GT^doc = E[V_bar_d], valid under ARBITRARY intra-document clustering (deff > 1).

    Proof: For each independent document d, the document-average violation fraction
    V_bar_d in [0, 1] is pointwise dominated by W_d = I{V_bar_d > 0} in {0, 1}.
    Hence E[V_bar_d] <= E[W_d], and the exact Clopper-Pearson upper bound on
    (sum_d W_d, N_doc) at level alpha is strictly valid in finite samples without
    any field-level i.i.d. assumption.
    """
    n_docs = len(doc_violation_indicators)
    n_viol_docs = int(sum(1 for w in doc_violation_indicators if bool(w)))
    eta_hat = n_viol_docs / n_docs if n_docs > 0 else 1.0
    eta_up = _clopper_pearson_upper(n_viol_docs, n_docs, alpha=alpha)
    return {
        "n_docs": n_docs,
        "n_violating_docs": n_viol_docs,
        "eta_doc_hat": eta_hat,
        "eta_doc_upper": eta_up,
        "alpha": alpha,
    }


def _clopper_pearson_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """Exact one-sided Clopper-Pearson upper confidence bound for Binomial proportion."""
    if n <= 0:
        return 1.0
    if k >= n:
        return 1.0
    try:
        from scipy.stats import beta as beta_dist
        return float(beta_dist.ppf(1.0 - alpha, k + 1, n - k))
    except Exception:
        # Exact conservative fallback (Hoeffding / Wilson) when scipy absent
        p = k / n
        if k == 0:
            return float(1.0 - alpha ** (1.0 / n))
        return float(min(1.0, p + math.sqrt(math.log(1.0 / alpha) / (2.0 * n))))


def audit_eta_gt(
    gt_records: Iterable[Tuple[str, str]],
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """Audit ground-truth defect rate eta_GT on Dev split prior to Stage C freeze.

    gt_records: iterable of (gt_text, contract_type).
    Returns exact empirical defect count, rate, and Clopper-Pearson upper bound per contract type and overall.
    """
    by_type: Dict[str, List[int]] = {}
    all_viol = 0
    all_applicable = 0
    for gt_text, ctype in gt_records:
        res = evaluate_necessary_contract(gt_text, ctype)
        if not res.applicable:
            continue
        viol = 0 if res.valid else 1
        by_type.setdefault(ctype, []).append(viol)
        all_viol += viol
        all_applicable += 1

    per_contract = {}
    for ctype, vlist in sorted(by_type.items()):
        n = len(vlist)
        k = sum(vlist)
        per_contract[ctype] = {
            "n_applicable": n,
            "n_gt_violations": k,
            "eta_gt_empirical": (k / n) if n > 0 else 0.0,
            "eta_gt_upper_95": _clopper_pearson_upper(k, n, alpha=alpha),
        }

    return {
        "n_applicable_total": all_applicable,
        "n_gt_violations_total": all_viol,
        "eta_gt_empirical": (all_viol / all_applicable) if all_applicable > 0 else 0.0,
        "eta_gt_upper_95": _clopper_pearson_upper(all_viol, all_applicable, alpha=alpha) if all_applicable > 0 else 0.0,
        "per_contract": per_contract,
    }
