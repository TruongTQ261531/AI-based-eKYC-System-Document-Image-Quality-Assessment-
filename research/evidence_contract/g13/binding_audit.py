"""G13.10 read-only binding diagnostic on the frozen development cache.

No image reads, model inference, training, network calls or holdout access.
GT is used exclusively for retrospective scoring, never to construct predictions.
Output is aggregate counts only; role-regex hits and token presence are proxies,
not causal fault attribution. Run from the repository root:
python -m research.evidence_contract.g13.binding_audit --self-test
python -m research.evidence_contract.g13.binding_audit
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from ekyc.document_fields import PATTERNS, date_value, fold
from .pilot import prediction, refs
from .score import judge

ROOT = Path("research/evidence_contract/local/g13")
ROLES = ("id_number", "dob", "expiry_date", "issue_date",
         "personal_number", "student_id")


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def field_counts(role, spec, kind, tokens, raw_fields):
    def correct(value):
        return judge(prediction(role, value, kind), spec)[0] == "correct"

    exact = [t for t in tokens if correct(t)]
    status = judge(prediction(role, raw_fields.get(role), kind), spec)[0]
    out = Counter(eligible=1)
    out["output_" + status] += 1
    out["exact_token_present"] += bool(exact)
    out["exact_token_multiple_occurrences"] += len(exact) > 1
    out["exact_token_present_but_output_failed"] += bool(exact) and status != "correct"
    out["failed_without_exact_standalone_token"] += not exact and status != "correct"
    out["output_correct_without_exact_standalone_token"] += not exact and status == "correct"
    # A regex match anywhere in tokens is only a lexical proxy, not a verified label.
    hit = any(re.search(PATTERNS[role], fold(t)) for t in tokens)
    out["role_regex_hit"] += hit
    out["exact_token_present_failed_without_role_regex_hit"] += bool(exact) and status != "correct" and not hit
    out["exact_token_present_failed_with_role_regex_hit"] += bool(exact) and status != "correct" and hit
    out["failed_reference_matches_other_output_role"] += (
        status != "correct" and any(correct(raw_fields.get(k)) for k in ROLES if k != role)
    )
    if role in ("dob", "expiry_date"):
        out["exact_token_present_legacy_date_rejects_all"] += bool(exact) and all(not date_value(t) for t in exact)
        out["exact_token_present_failed_legacy_date_rejects_all"] += (
            bool(exact) and status != "correct" and all(not date_value(t) for t in exact)
        )
    return out


def audit(run):
    manifest = ROOT / "captures.jsonl"
    config = read(run / "run.json")
    if config["files"]["captures.jsonl"] != sha(manifest):
        raise ValueError("Manifest hash does not match frozen run")
    rows = [json.loads(line) for line in manifest.read_bytes().splitlines() if line.strip()]
    if len(rows) != 40:
        raise ValueError("Expected the original 40-capture development panel")
    roster = defaultdict(set)
    for rec in rows:
        if rec["split_assignment"] != "development_pilot":
            raise ValueError("Non-development input rejected")
        identity, modality = rec["physical_document_id"], rec["capture_modality"]
        if modality not in ("scan", "photo") or modality in roster[identity]:
            raise ValueError("Unexpected or duplicate capture")
        roster[identity].add(modality)
    if len(roster) != 20 or any(m != {"scan", "photo"} for m in roster.values()):
        raise ValueError("Incomplete development pairs")

    saved = [json.loads(line) for line in (run / "predicted.jsonl").read_bytes().splitlines() if line.strip()]
    by_id = {r["physical_document_id"]: r for r in saved}
    if len(saved) != 20 or set(by_id) != set(roster):
        raise ValueError("Saved scorer roster mismatch")

    total = Counter()
    grouped = defaultdict(Counter)
    checks = 0
    for i, rec in enumerate(rows):
        raw = read(run / f"{i:03d}_predicted.json")
        if raw["image_sha256"] != rec["sha256"]:
            raise ValueError("Cached observation input hash mismatch")
        ref = refs(rec)
        scored = by_id[rec["physical_document_id"]]
        modality, kind = rec["capture_modality"], rec["document_type"]
        if scored["split"] not in ("pilot", "development") or scored["fields"] != ref or scored["document_type"] != kind:
            raise ValueError("Saved scorer reference mismatch")
        fields = raw["raw_fields"]
        expected = {key: prediction(key, fields.get(key), kind) for key in ref}
        if expected != raw["predictions"] or expected != scored[modality]["predictions"]:
            raise ValueError("Saved predictions do not match frozen field adapter")
        tokens = [t["text"] for t in raw["tokens"]]
        if not all(isinstance(t, str) for t in tokens):
            raise ValueError("Non-string OCR token")
        checks += 1
        for role, spec in ref.items():
            counts = field_counts(role, spec, kind, tokens, fields)
            total.update(counts)
            for group in ("modality/" + modality, "role/" + role, "type/" + kind,
                          "type_role/" + kind + "/" + role):
                grouped[group].update(counts)
    if (total["eligible"], total["exact_token_present"], total["output_correct"]) != (108, 98, 0):
        raise ValueError("Aggregate does not reconcile with archived G13 predicted arm")
    return {
        "scope": "Frozen G13 predicted arm; retrospective development diagnostic only",
        "manifest_sha256": sha(manifest),
        "saved_scored_rows_sha256": sha(run / "predicted.jsonl"),
        "capture_checks": checks,
        "physical_ids": len(roster),
        "total": dict(total),
        "groups": {k: dict(v) for k, v in sorted(grouped.items())},
        "limitations": [
            "Token presence does not establish correct field binding.",
            "Role-regex hits are lexical proxies, not verified printed labels.",
            "Legacy date rejection is a format compatibility witness, not causal attribution.",
            "Other-role reference equality can occur by coincidence.",
            "Do not use exposed references or counts to claim independent validation."
        ]
    }


def self_test():
    spec = {"kind": "date", "truth": "2000-12-31"}
    a = field_counts("dob", spec, "esp_id", ["31 12 2000"], {})
    if not (a["exact_token_present"] == 1 and a["output_missing"] == 1
            and a["exact_token_present_failed_legacy_date_rejects_all"] == 1
            and a["exact_token_present_failed_without_role_regex_hit"] == 1):
        raise AssertionError("Date format fixture")
    b = field_counts("dob", spec, "esp_id", ["Date of birth", "31 12 2000"],
                     {"expiry_date": "2000-12-31"})
    if b["failed_reference_matches_other_output_role"] != 1 or b["role_regex_hit"] != 1:
        raise AssertionError("Role fixture")
    c = field_counts("id_number", {"kind": "identifier", "truth": "001"},
                     "esp_id", ["1"], {"id_number": "1"})
    if c["exact_token_present"] or c["output_wrong_value"] != 1:
        raise AssertionError("Identifier fixture")
    print("G13.10 binding audit: 3 synthetic checks passed; no study inference")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=ROOT / "modular_2079243aed8e")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        print(json.dumps(audit(args.run), sort_keys=True, indent=2))
