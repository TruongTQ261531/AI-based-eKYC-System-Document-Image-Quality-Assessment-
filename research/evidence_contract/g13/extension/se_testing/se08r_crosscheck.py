"""Independent check of all SE.08-R admission matrices against cached outputs."""
from collections import Counter
from hashlib import sha256
import json
import math
from statistics import mean

from ... import confirmatory_run as locked
from ...confirmatory_acquire import refs_for
from ...score import judge, normalize
from .se08r_cached_replay import ROLES, SEVEN, BUDGETS, MASKS
from .se08r_verify import OUT, require

SAME = "same_target_cutoff_transfer_vs_requalified"
FIXED = "reader_swap_fixed_source_cutoff"
SPECIFIC = "reader_swap_reader_specific_cutoff"


def crosscheck(data):
    spec, pin = locked.committed_lock()
    require(pin == data["preinference_lock_sha256"], "Audit lock mismatch")
    roster = locked.validate_roster(spec)
    arms = locked.ARMS
    source, target = [spec["thresholds"][a]["cutoff"] for a in arms]
    eligible = {k:[set(),set()] for k in MASKS}
    thresholds = [set(),set(),set()]
    keys = [{},{}]
    cache = []
    for i, rec in enumerate(roster):
        saved = locked.checkpoint(locked.PRIVATE/"observations"/f"{i:03d}.json",
                                  locked.expected_checkpoint(i,rec,pin))
        observations = [saved["readers"][a] for a in arms]
        cache.append(observations)
        kind = rec["document_type"]
        for a, item in enumerate(observations):
            pred = item["predictions"]
            # No reference values or correctness states in this validity check.
            present = all(pred[k]["status"] == "value" and normalize(pred[k]["value"], {
                "kind":"identifier" if k == "id_number" else "date"}) is not None for k in ROLES[kind])
            gates = locked.operational_gates(pred, item["gates"]["quality"])
            require(gates == item["gates"], "Historical gate mismatch")
            common = gates["combined"]
            flags = [True, common, present, common and present, common and (kind not in SEVEN or present)]
            for k, passed in zip(MASKS, flags, strict=True):
                if passed:
                    eligible[k][a].add(i)
            score = item["confidence"]
            require(score == (mean(t["confidence"] for t in item["tokens"]) if item["tokens"] else 0.0)
                    and math.isfinite(score), "Confidence mismatch")
            salt = f"ease-gate-confirm-v1/{rec['physical_document_id']}/{rec['capture_modality']}/0"
            keys[a][i] = (-score, sha256(salt.encode()).digest()[:8])
            if score >= source:
                thresholds[a].add(i)
            if a == 1 and score >= target:
                thresholds[2].add(i)

    errors = [set(),set()]
    failures = {}
    for i,rec in enumerate(roster):
        specs = refs_for(rec["document_type"], rec["fields"])
        require(set(specs)==ROLES[rec["document_type"]], "Scope")
        for a, item in enumerate(cache[i]):
            states = {k:judge(item["predictions"][k],s)[0] for k,s in specs.items()}
            if any(v!="correct" for v in states.values()):
                errors[a].add(i)
                failures[i,a] = {k:v for k,v in states.items() if v!="correct"}

    def matrix(left, right, x, y):
        def label(ok, bad):
            return ("accept_" if ok else "reject_")+("error" if bad else "correct")
        return Counter(label(i in left,i in x)+"_to_"+label(i in right,i in y) for i in range(len(roster)))

    out = {}
    fixed_count = budget_count = infeasible = 0
    for k, (a,b) in eligible.items():
        policy = data["policies"][k]
        src, transfer, requal = a & thresholds[0], b & thresholds[1], b & thresholds[2]
        for label, left, right in (("gate_only",a,b),(SAME,transfer,requal),
                                   (FIXED,src,transfer),(SPECIFIC,src,requal)):
            joint = matrix(left,right,errors[int(label==SAME)],errors[1])
            require(joint==policy[label]["joint"], "Fixed matrix mismatch")
            fixed_count += 1
        for pct in BUDGETS:
            p = policy["matched_budget"][str(pct)]
            n = len(roster)*pct//100
            require(p["available"]==[len(a),len(b)] and p["required"]==n, "Workload capacity")
            if min(len(a),len(b)) < n:
                require(not p["feasible"] and "point" not in p,"Infeasible budget filled")
                infeasible += 1
                continue
            chosen = [set(sorted(pool,key=index.__getitem__)[:n]) for pool,index in zip((a,b),keys)]
            require(p["feasible"] and p["point"]["joint"]==matrix(*chosen,*errors),"Budget mismatch")
            budget_count += 1
        hidden = (a & b & errors[1]) - errors[0]
        marginal = (transfer - requal) & errors[1]
        newly = (b & errors[1]) - (a & errors[0])
        out[k] = dict(hidden_target_field_roles=dict(Counter(role for i in hidden for role in failures[i,1])),
                      marginal_target_field_roles=dict(Counter(role for i in marginal for role in failures[i,1])),
                      hidden_and_marginal=len(hidden & marginal),
                      hidden_still_admitted_requalified=len(hidden & requal),
                      new_errors_from_changed_admission=len(newly - hidden),
                      hidden_outside_spanish=sum(roster[i]["document_type"]!="esp_id" for i in hidden),
                      marginal_outside_floor_types=sum(roster[i]["document_type"] not in
                          ("est_id","rus_internalpassport") for i in marginal))
    return dict(joint_tables=fixed_count, matched_tables=budget_count, infeasible=infeasible,
                prediction_only_masks_checked=2*len(roster), overlap=out)


if __name__ == "__main__":
    results = crosscheck(json.loads((OUT/"cached.json").read_bytes()))
    (OUT/"crosscheck.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    print(json.dumps(results,indent=2))
