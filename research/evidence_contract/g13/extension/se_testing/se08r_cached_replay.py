"""SE.08-R cache-only posthoc contract evaluation. No inference or file writes."""
import argparse
import json
import math

FULL = frozenset(("id_number", "dob", "expiry_date"))
SEVEN = frozenset(("alb_id", "aze_passport", "esp_id", "est_id", "fin_id", "srb_passport", "svk_id"))
ROLES = {k: FULL for k in SEVEN | {"lva_passport"}}
ROLES.update(grc_passport=frozenset(("id_number",)),
             rus_internalpassport=frozenset(("id_number", "dob")))
VALID = frozenset(("correct", "wrong_value"))
MASKS = ("none", "common", "presence", "common_presence", "common_presence_seven")
BUDGETS = (50, 70, 80, 90)


def masks(row, arm):
    # Fixed external metadata applicability. Correct OR wrong_value is valid
    # normalized-value presence, independent of the reference value.
    if set(row.fields) != ROLES[row.kind]:
        raise ValueError("Eligibility differs from fixed type contract")
    present = all(states[arm] in VALID for states in row.fields.values())
    common = row.gates["combined"][arm]
    if type(common) is not bool:
        raise ValueError("Common gate not Boolean")
    return dict(none=True, common=common, presence=present,
                common_presence=common and present,
                common_presence_seven=common and (present or row.kind not in SEVEN))


def threshold(score, cutoff):
    return score is not None and math.isfinite(score) and score >= cutoff


def ranked(rows, eligible, arm, size, stable_hash):
    order = sorted((i for i, r in enumerate(rows) if eligible[i]
                    and r.scores[arm] is not None and math.isfinite(r.scores[arm])),
                   key=lambda i: (-rows[i].scores[arm], int(stable_hash(
                       f"ease-gate-confirm-v1/{rows[i].identity}/{rows[i].modality}/0")[:16], 16)))
    return (set(order[:size]) if len(order) >= size else None), len(order)


def self_test():
    from types import SimpleNamespace
    from hashlib import sha256
    def make(after, kind="esp_id"):
        return SimpleNamespace(kind=kind, identity="fixture", modality="scan",
                               fields={k: ("correct", v) for k, v in after.items()},
                               scores=(.9, .9), gates={"combined": (True, True)})
    valid = make(dict(id_number="wrong_value", dob="correct", expiry_date="correct"))
    absent = make(dict(id_number="wrong_value", dob="missing", expiry_date="correct"))
    assert masks(valid, 1)["common_presence"]
    assert not masks(absent, 1)["common_presence"]
    assert masks(absent, 0)["common_presence"]
    assert masks(make({"id_number": "correct"}, "grc_passport"), 1)["presence"]
    try:
        masks(make({"id_number": "correct"}), 1)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing role accepted")
    assert threshold(.9, .9) and not threshold(None, .9) and not threshold(float("nan"), .9)
    hash_fn = lambda text: sha256(text.encode()).hexdigest()
    assert ranked([valid], [False], 1, 1, hash_fn) == (None, 0)
    assert ranked([valid], [True], 1, 1, hash_fn) == ({0}, 1)
    print(json.dumps({"synthetic_checks": 8, "status": "PASS", "real_data": False}))


def replay():
    from pathlib import Path
    from research.evidence_contract.g13.confirmatory_run import committed_lock
    from research.evidence_contract.g13.confirmatory_analysis import load
    from research.evidence_contract.g13.gate_transfer import (
        ARMS, Bootstrap, component_summary, gate_analysis, stable_hash, stratify)
    spec, lock_hash = committed_lock()
    rows, execution = load(spec, lock_hash)
    archived = json.loads(Path("research/evidence_contract/g13/confirmatory_aggregate.json").read_bytes())
    if archived["preinference_lock_sha256"] != lock_hash or execution != archived["execution"]:
        raise ValueError("Lock or execution receipt mismatch")
    if len(rows) != 720 or len({r.identity for r in rows}) != 360:
        raise ValueError("Unexpected cohort size")
    current = component_summary(rows)
    for key in ("field", "capture", "document", "field_state_joint"):
        if current[key] != archived["rq1"][key]:
            raise ValueError("Original component result mismatch")
    strata = stratify(rows)
    source, target = (spec["thresholds"][arm]["cutoff"] for arm in ARMS)
    all_masks = [[masks(r, i) for r in rows] for i in (0, 1)]
    common = [(x["common"], y["common"]) for x, y in zip(*all_masks)]
    old = gate_analysis(rows, common, None, strata)
    transfer = [(threshold(r.scores[1], source), threshold(r.scores[1], target)) for r in rows]
    conf = gate_analysis(rows, transfer, None, strata, target_only=True)
    for got, expected in ((old, archived["rq3"]["fixed_gates"]["combined"]),
                          (conf, archived["rq3"]["confidence"]["target_only_transfer_vs_requalification"])):
        for key in ("joint", "movements", "accepted_error_composition"):
            if got[key] != expected[key]:
                raise ValueError("Original policy matrix mismatch")
    boot = Bootstrap(rows, draws=spec["primary"]["bootstrap_draws"])
    result = {}
    for name in MASKS:
        eligible = [[m[name] for m in arm] for arm in all_masks]
        def arm_decisions(cuts):
            return [tuple(eligible[i][j] and threshold(r.scores[i], cuts[i])
                          for i in (0, 1)) for j, r in enumerate(rows)]
        same = [(eligible[1][j] and a, eligible[1][j] and b)
                for j, (a, b) in enumerate(transfer)]
        gate = gate_analysis(rows, list(zip(*eligible)), boot, strata)
        same_gate = gate_analysis(rows, same, boot, strata, target_only=True)
        matched = {}
        for pct in BUDGETS:
            size = len(rows) * pct // 100
            selected = [ranked(rows, eligible[i], i, size, stable_hash) for i in (0, 1)]
            available = [x[1] for x in selected]
            if any(x[0] is None for x in selected):
                matched[str(pct)] = {"feasible": False, "required": size, "available": available}
                continue
            decisions = [tuple(j in selected[i][0] for i in (0, 1)) for j in range(len(rows))]
            point = gate_analysis(rows, decisions, None, strata)
            if name == "none":
                original = archived["rq3"]["matched_budgets"][str(pct)]
                if point["joint"] != original["joint"]:
                    raise ValueError("Original matched budget matrix mismatch")
            matched[str(pct)] = {"feasible": True, "required": size, "available": available,
                                 "point": point}
        result[name] = {
            "gate_only": gate, "same_target_cutoff_transfer_vs_requalified": same_gate,
            "reader_swap_fixed_source_cutoff": gate_analysis(rows, arm_decisions((source, source)), boot, strata),
            "reader_swap_reader_specific_cutoff": gate_analysis(rows, arm_decisions((source, target)), boot, strata),
            "matched_budget": matched}
    hidden = result["common_presence"]["gate_only"]["movements"]["stable_accept_correct_to_error"]
    if not 3 <= hidden <= 6:
        raise ValueError("Exact replay contradicts hidden-completeness bound")
    h = result["common"]["same_target_cutoff_transfer_vs_requalified"]["movements"]["resolved_harmful"]
    if not 11 <= h <= 22:
        raise ValueError("Exact replay contradicts stacked-gate bound")
    hf = result["presence"]["same_target_cutoff_transfer_vs_requalified"]["movements"]["resolved_harmful"]
    if not 0 <= hf <= 3:
        raise ValueError("Exact replay contradicts presence bound")
    print(json.dumps({"scope": "exploratory fixed-output cached analysis; no new inference",
                      "preinference_lock_sha256": lock_hash, "original_reconciled": True,
                      "capture_count": len(rows), "physical_ids": 360,
                      "fixed_roles_by_type": {k: sorted(v) for k, v in ROLES.items()},
                      "matched_budget_intervals": "not computed; infeasible budgets not filled",
                      "policies": result, "hidden_common_presence": hidden,
                      "stacked_marginal_errors": h, "presence_marginal_errors": hf},
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    self_test() if args.self_test else replay()
