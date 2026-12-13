"""Fixed B0–B5 diagnostic. Only numeric summaries leave the process."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ... import qualification as q
from ...qualification_analysis import PROJECTIONS, publishable, requested_projection
from ...score import judge
from .preflight import FULL_TYPES, PANELS, check, read, timings, verified_inputs

GATES = ("B0", "B1", "B2", "B3", "B4", "B5")
SUPPORT = ("rapid_literal", "v6_literal", "v6_role", "v6_both")
DEST = Path(__file__).with_name("cross_architecture_dev_receipt.json")


def decide(text, quality, rapid_tokens, pp_tokens):
    """No references, field eligibility, panel, document type or ID as inputs."""
    output = requested_projection(text)
    values, states = q.extract_fields(pp_tokens, mode="combined_domain")
    support = {}
    for k, field in output.items():
        if field["status"] != "value":
            continue
        rapid, pp = (any(q.mapped_field(k, t["text"]) == field for t in tokens)
                     for tokens in (rapid_tokens, pp_tokens))
        role = q.mapped_field(k, values.get(k), states.get(k, "missing")) == field
        support[k] = (rapid, pp, role, pp and role)
    common = q.operational_gates(output, quality)["combined"]
    complete = common and len(support) == len(q.ROLES)
    flags = (common, complete, *(complete and all(s[i] for s in support.values()) for i in range(4)))
    return dict(output=output, support=support, gates=dict(zip(GATES, flags, strict=True)))


def freeze(panels):
    # Materialize both panels. Never send raw OCR or manifest rows to the scorer.
    decisions = {}
    for panel in PANELS:
        decisions[panel] = []
        for row in panels[panel]:
            frozen = decide(*row["inputs"])
            keys = ("identity", "kind", "modality", "fingerprint", "times")
            decisions[panel].append({**{k: row[k] for k in keys}, **frozen})
    return decisions


def score_panel(panel, rows):
    refs = {}
    scored = []
    for row, rec in zip(rows, q.records(panel), strict=True):
        check((row["identity"], row["kind"], row["modality"], row["fingerprint"]) ==
              tuple(rec[k] for k in ("physical_document_id", "document_type", "capture_modality", "sha256")),
              "Scoring input mismatch")
        specs, _ = q.dev_refs(rec)
        check(refs.setdefault(row["identity"], specs) == specs, "Paired references differ")
        if row["kind"] in FULL_TYPES:
            check(set(specs) == set(q.ROLES), "Incomplete scoring references for fixed scope")
        labels = {k: judge(row["output"][k], spec)[0] for k, spec in specs.items()}
        wrong = "wrong_value" in labels.values()
        error = any(s != "correct" for s in labels.values())
        scored.append({**row, "labels": labels, "wrong": wrong, "error": error})
    return scored


def fields(rows):
    counts = Counter(s for r in rows for s in r["labels"].values())
    result = {k: counts[k] for k in ("correct", "wrong_value", "missing", "malformed", "abstained")}
    result["eligible"] = sum(counts.values())
    for status in ("correct", "wrong_value"):
        vectors = [r["support"][k] for r in rows for k, s in r["labels"].items() if s == status]
        result[status + "_support"] = {key: sum(v[i] for v in vectors) for i, key in enumerate(SUPPORT)}
    return result


def workload(correct, harmful, budget):
    total = correct + harmful
    if budget > total:
        return {"feasible": 0, "shortfall": budget - total}
    return dict(feasible=1, expected_harmful=budget * harmful / total,
                minimum=max(0, budget - correct), maximum=min(budget, harmful))


def counts(rows):
    bad = [r for r in rows if r["error"]]
    wrong = sum(r["wrong"] for r in bad)
    return dict(accepted=len(rows), correct=len(rows) - len(bad), harmful=len(bad),
                wrong_value=wrong, nonvalue_only=len(bad) - wrong,
                harmful_ids=len({r["identity"] for r in bad}))


def summarize(rows, primary=True, budgets=False):
    common = [r for r in rows if r["gates"]["B0"]]
    result = dict(captures=len(rows), physical_ids=len({r["identity"] for r in rows}),
                  fields=fields(rows), errors=sum(r["error"] for r in rows),
                  wrong_value_captures=sum(r["wrong"] for r in rows),
                  nonvalue_only_captures=sum(r["error"] and not r["wrong"] for r in rows),
                  gates={"B0": counts(common)})
    if primary:
        for key in GATES[1:]:
            accepted = [r for r in rows if r["gates"][key]]
            stats = counts(accepted)
            check(not stats["nonvalue_only"], "Nonvalue passed completeness")
            parents = {"B1": ("B0",), "B5": ("B0", "B1", "B3", "B4")}
            for ref in parents.get(key, ("B0", "B1")):
                prior = result["gates"][ref]
                for outcome in ("correct", "harmful"):
                    stats[f"lost_{outcome}_vs_{ref}"] = prior[outcome] - stats[outcome]
            result["gates"][key] = stats
    if budgets:
        result["workloads"] = {
            key: {str(b): workload(g["correct"], g["harmful"], b) for b in (10, 20, 30, 40)}
            for key, g in result["gates"].items()}
    return result


def reconcile(panel, full):
    f, b = full["fields"], full["gates"]["B0"]
    actual = (f["correct"], f["eligible"], f["wrong_value"], f["malformed"],
              f["correct_support"]["rapid_literal"], f["wrong_value_support"]["rapid_literal"],
              b["accepted"], b["correct"], b["wrong_value"], b["nonvalue_only"])
    expected = {"dev30": (97, 160, 27, 36, 96, 15, 34, 21, 13, 0),
                "pilot20": (64, 108, 17, 27, 62, 8, 23, 14, 9, 0)}
    check(actual == expected[panel], "Historical Vintern reconciliation failed")


def report(panel, all_rows):
    full = summarize(all_rows, primary=False)
    reconcile(panel, full)
    rows = [r for r in all_rows if r["kind"] in FULL_TYPES]
    other = [r for r in all_rows if r["kind"] not in FULL_TYPES]
    primary = summarize(rows, budgets=True)
    check(primary["captures"] == {"dev30": 42, "pilot20": 28}[panel], "Primary scope")
    primary["fields_after_B1"] = fields([r for r in rows if r["gates"]["B1"]])
    primary["by_type"] = {k: summarize([r for r in rows if r["kind"] == k]) for k in sorted(FULL_TYPES)}
    primary["by_modality"] = {m: summarize([r for r in rows if r["modality"] == m])
                              for m in ("scan", "photo")}
    primary["type_modality_gates"] = {
        k: {m: {g: counts([r for r in rows if r["kind"] == k and r["modality"] == m and r["gates"][g]])
                for g in GATES} for m in ("scan", "photo")} for k in sorted(FULL_TYPES)}
    return dict(full_panel=full, outside_contract_B0=summarize(other, primary=False),
                seven_types=primary, archived_seconds=dict(full=timings(all_rows), seven_types=timings(rows),
                                                          B1_eligible=timings([r for r in rows if r["gates"]["B1"]])))


def run():
    frozen = freeze(verified_inputs())
    # The first reads of scoring fields occur after the final gate decision.
    results = {p: report(p, score_panel(p, frozen[p])) for p in PANELS}
    original = read(q.HERE / "qualification_vlm_aggregate.json")
    reproduced = publishable(("partial-42", *PROJECTIONS), compare_modern=True)
    check(json.loads(json.dumps(reproduced, allow_nan=False)) == original, "Vintern qualification replay")
    residual = results["dev30"]["seven_types"]["gates"]["B5"]["harmful_ids"]
    results["dev30"]["reaches_five_id_screen"] = int(residual >= 5)
    return results


def numeric_only(data):
    if isinstance(data, dict):
        return all(numeric_only(v) for v in data.values())
    return type(data) in (int, float)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Require byte-identical aggregate replay")
    args = parser.parse_args()
    report_data = run()
    check(numeric_only(report_data), "Non-numeric output")
    payload = (json.dumps(report_data, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()
    if args.check:
        check(DEST.read_bytes() == payload, "Aggregate replay differs")
    else:
        with DEST.open("xb") as stream:
            stream.write(payload)
    print(DEST.name, "verified", len(payload))
