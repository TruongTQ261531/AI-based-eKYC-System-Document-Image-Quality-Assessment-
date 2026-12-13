"""Score only a sealed set of runtime proposals. Numeric aggregate output."""
from collections import Counter, defaultdict
from itertools import groupby
import json
from statistics import median
import sys

from ...score import judge
from . import runtime as rt

ID = "id_number"


def supported(view, role, spec):
    """Only contiguous spans of observed words from one TSV line.

    Literal spelling is preserved, including interword spaces. Compact/casefold
    matches are diagnostic only. Apply the frozen date parser to full spans.
    """
    exact, relaxed = set(), set()
    truth = "".join(spec["truth"].split()).casefold()
    for _, block in groupby(view["words"], lambda w: w["line"]):
        words = [w["text"] for w in block]
        for i in range(len(words)):
            for j in range(i+1, len(words)+1):
                text = " ".join(words[i:j])
                compact = "".join(text.split()).casefold()
                if not truth.startswith(compact) and role == ID:
                    break
                if role != ID and len(text) > 40:
                    break
                field = rt.q.mapped_field(role, text)
                level = "word" if j == i+1 else "multi"
                if judge(field, spec)[0] == "correct":
                    exact.add(level)
                if compact == truth:
                    relaxed.add(level)
    return dict(word="word" in exact, multi="multi" in exact,
                span=bool(exact), relaxed=bool(relaxed or exact))


def score(specs, pred):
    return {k: judge(pred[k], spec)[0] for k,spec in specs.items()}


def cost(views):
    seconds = [v["seconds"] for v in views]
    return dict(calls=len(seconds), failures=sum(v["status"] != 0 for v in views),
                empty=sum(not v["words"] for v in views), total_seconds=sum(seconds),
                median_seconds=median(seconds) if seconds else None)


class Totals:
    def __init__(self):
        self.c = Counter()
        self.ids = defaultdict(set)

    def event(self, key, flag, identity):
        self.c[key] += int(flag)
        group = self.ids[key]
        if flag:
            group.add(identity)

    def out(self):
        return {**self.c, **{k+"_ids":len(s) for k,s in self.ids.items()}}


def evaluate(rows, views, decisions, refs):
    tables = defaultdict(lambda: defaultdict(Totals))
    literal = defaultdict(lambda: defaultdict(Totals))
    rotation = defaultdict(Counter)
    exact_ids, bound_ids, deployed_ids = set(), set(), set()
    by_id = defaultdict(lambda: defaultdict(list))
    strata = Counter()
    for row, vs, d, rec in zip(rows, views, decisions, refs, strict=True):
        rt.check(rec["sha256"] == row["fp"] == d["fp"], "Reference join")
        specs, _ = rt.q.dev_refs(rec)
        pid, trigger = row["identity"], row["trigger"]
        keys = ("all", row["kind"], row["panel"], row["modality"]) + (("trigger",) if trigger else ())
        for k in keys:
            strata[k] += 1
        systems, gates = d["systems"], d["gates"]
        outcomes = {name: score(specs, z) for name,z in systems.items()}
        good = {name: all(s == "correct" for s in states.values()) for name,states in outcomes.items()}
        for name, states in outcomes.items():
            parent = "extrema" if name.startswith("extrema_") else "frozen"
            ok, accept = good[name], gates[name]
            by_id[name][pid].append(ok)
            fills = [k for k in specs if systems[name][k] != systems[parent][k]]
            overlay = not name.startswith("raw_")
            if overlay:
                rt.check(all(systems[parent][k]["status"] in rt.NONVALUE for k in fills), "Overwrite")
            for key in keys:
                total = tables[key][name]
                total.c.update(dict(fields=len(states), correct_fields=list(states.values()).count("correct"),
                                    wrong_values=list(states.values()).count("wrong_value"),
                                    omissions=sum(s in rt.NONVALUE for s in states.values()),
                                    accepted=int(accept), correct_admissions=int(ok and accept)))
                total.event("harmful", accept and not ok, pid)
                total.event("complete", ok, pid)
                total.event("correct_number", states.get(ID) == "correct", pid)
                total.event("wrong_number", states.get(ID) == "wrong_value", pid)
                total.event("number_omitted", states.get(ID) in rt.NONVALUE, pid)
                total.event("new_harmful", accept and not ok and not (gates[parent] and not good[parent]), pid)
                total.event("new_correct", accept and ok and not (gates[parent] and good[parent]), pid)
                total.event("recovered", ok and not good[parent], pid)
                total.event("regressed", good[parent] and not ok, pid)
                if overlay:
                    total.c.update(dict(correct_fills=sum(states[k]=="correct" for k in fills),
                                        incorrect_fills=sum(states[k]!="correct" for k in fills),
                                        unscored_fills=sum(systems[name][k] != systems[parent][k]
                                                           for k in rt.q.ROLES if k not in specs)))
        if not trigger:
            continue
        rt.check(ID in specs, "Unscored trigger")
        for p, angle in d["chosen"].items():
            rotation[p][str(angle)] += 1
        signals = {}
        for view_name, v in vs.items():
            flags = {}
            bindings = {u: score(specs, rt.cy.fields(v[u])) for u in ("words","lines")}
            for role, spec in specs.items():
                hits = supported(v, role, spec)
                flags.update({role+"_"+k: b for k,b in hits.items()})
                for unit, bound in bindings.items():
                    flags[role+"_"+unit+"_correct"] = bound[role] == "correct"
                    flags[role+"_"+unit+"_wrong"] = bound[role] == "wrong_value"
                    flags[role+"_"+unit+"_missed_span"] = hits["span"] and bound[role] != "correct"
            signals[view_name] = flags
        all_views = list(signals.values())
        for p, angle in d["chosen"].items():
            signals[p+"_selected"] = signals[f"{p}_{angle}"]
        signals["any"] = {k:any(v[k] for v in all_views) for k in all_views[0]}
        for view_name, flags in signals.items():
            flags = dict(flags)
            flags["number_bound"] = flags[ID+"_words_correct"] or flags[ID+"_lines_correct"]
            flags["number_span_unbound"] = flags[ID+"_span"] and not flags["number_bound"]
            if view_name == "any":
                bound = any(outcomes[n].get(ID)=="correct" for n in systems if n.startswith("extrema_"))
                if flags[ID+"_span"]:
                    exact_ids.add(pid)
                if flags["number_bound"]:
                    bound_ids.add(pid)
                if bound:
                    deployed_ids.add(pid)
                flags["number_span_missed_runtime"] = flags[ID+"_span"] and not bound
                flags["number_any_bound_missed_runtime"] = flags["number_bound"] and not bound
                flags["number_span_only_after_rotation"] = flags[ID+"_span"] and not any(
                    signals[p+"_0"][ID+"_span"] for p in ("6","11"))
            flags["number_relaxed_only"] = flags[ID+"_relaxed"] and not flags[ID+"_span"]
            for key in keys:
                t = literal[key][view_name]
                for k,b in flags.items():
                    t.event(k,b,pid)
                for role in specs:
                    t.c[role+"_eligible"] += 1
    stats = {k:{name:t.out() for name,t in tab.items()} for k,tab in tables.items()}
    for name,pairs in by_id.items():
        base = by_id["extrema" if name.startswith("extrema_") else "frozen"]
        stats["all"][name]["both_correct_ids"] = sum(all(pair) for pair in pairs.values())
        stats["all"][name]["new_both_correct_ids"] = sum(all(pair) and not all(base[i]) for i,pair in pairs.items())
    f, e = (stats["all"][k] for k in ("frozen","extrema"))
    rt.check((f["fields"],f["correct_fields"],f["omissions"],f["number_omitted"],f["correct_admissions"],
              f["harmful"],e["correct_fields"],e["correct_admissions"],e["harmful"]) ==
             (268,215,52,15,72,1,237,82,1), "Development baseline mismatch")
    select = {k:{n:t.out() for n,t in tab.items()} for k,tab in literal.items() if k != "trigger"}
    calls = defaultdict(list)
    for row, vs in zip(rows, views):
        for view_name, v in vs.items():
            for key in ("all",row["panel"],row["kind"],row["modality"]):
                calls[key].append(v)
            calls[view_name].append(v)
            if row["trigger"]:
                calls["trigger_"+view_name].append(v)
    screening = dict(exact_number_span_ids=len(exact_ids), any_view_role_correct_ids=len(bound_ids),
                     exact_span_no_view_binds_ids=len(exact_ids-bound_ids),
                     exact_span_no_runtime_binds_ids=len(exact_ids-deployed_ids))
    return dict(screening=screening, captures=strata, systems=stats, triggered_literal=select, selected_angles=rotation,
                costs={k:cost(vs) for k,vs in calls.items()})


def main():
    rows, views, decisions = rt.execute(replay=True)
    refs = [r for panel in rt.PANELS for r in rt.q.records(panel)]
    result = evaluate(rows, views, decisions, refs)
    from .oracle import diagnostic
    result["oracle"] = diagnostic(rows, refs, views, replay="--check" in sys.argv)
    path = rt.HERE / "recovery_aggregate.json"
    rt.check("--check" not in sys.argv or path.exists(), "No aggregate")
    def numeric(obj):
        return all(numeric(v) for v in obj.values()) if isinstance(obj,dict) else type(obj) in (int,float)
    rt.check(numeric(result), "Non-numeric evidence")
    # One metric group per line, with stable keys for byte replay.
    payload = json.dumps(result, sort_keys=True, allow_nan=False, indent=2)
    import re
    payload = re.sub(r"\{[^{}]*\}", lambda m: json.dumps(json.loads(m[0]), sort_keys=True), payload)
    data = (payload+"\n").encode()
    if path.exists():
        rt.check(path.read_bytes() == data, "Replay mismatch")
    else:
        with path.open("xb") as f:
            f.write(data)
    print("Verified", path.name, len(data))


if __name__ == "__main__":
    main()
