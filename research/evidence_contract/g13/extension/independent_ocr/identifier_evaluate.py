"""Literal replay and fail-closed RU-ID-v1 comparison on the same sealed decisions."""
from collections import Counter, defaultdict
from itertools import chain
import json
import re

from . import identifier_contract as c
from .identifier_cache import freeze, rt, q, check
from ...score import judge, normalize

ARMS = ("B0", "B1", "B2", "B3")


def reference_form(spec):
    text = normalize(spec["truth"], spec)
    return c.form(text)


def canonical_judge(pred, spec):
    """None means the reference is outside v1. It must never count as an error."""
    ref = c.canonical(normalize(spec["truth"], spec))
    if ref is None:
        return None
    if pred["status"] != "value":
        return judge(pred, spec)[0]
    value = c.canonical(pred["value"])
    if value is None:
        return "malformed"
    return judge({"status":"value","value":value}, dict(spec,truth=ref))[0]


def outcome(row, d, specs, arm, typed):
    fields = d["outputs"][arm]
    states = {}
    for role,spec in specs.items():
        if typed and row["kind"] == c.RU and role == c.ID:
            states[role] = canonical_judge(fields[role], spec)
        else:
            states[role] = judge(fields[role], spec)[0]
    gate = d["gates"][arm] if typed else d["legacy"][arm]
    return states,gate


def measure(group, arm, typed):
    """Use B1 for a typed contrast, B0 for literal history. Never mix endpoints."""
    parent = "B1" if typed else "B0"
    counts = Counter()
    ids = defaultdict(set)
    pairs = defaultdict(list)
    for row, d, specs in group:
        pid = row["pid"]
        states, admit = outcome(row,d,specs,arm,typed)
        prior, was = outcome(row,d,specs,parent,typed)
        def track(key, value):
            counts[key] += int(value)
            if value:
                ids[key].add(pid)
        track("admitted", admit)
        track("changed_predictions", d["outputs"][arm] != d["outputs"][parent])
        track("changed_gates", admit != was)
        track("number_emitted", d["outputs"][arm][c.ID]["status"]=="value")
        track("dob_emitted", d["outputs"][arm][c.DOB]["status"]=="value")
        counts["eligible"] += len(states)
        counts["unsupported_refs"] += list(states.values()).count(None)
        for k,s in states.items():
            if s is None:
                continue
            track("scored", True)
            track("correct_fields", s=="correct")
            track("wrong_values", s=="wrong_value")
            track("invalid_emissions", s=="malformed")
            track("correct_numbers", k==c.ID and s=="correct")
            track("additional_correct_fields", s=="correct" and prior[k]!="correct")
            track("regressed_fields", s!="correct" and prior[k]=="correct")
            track("new_wrong_values", s=="wrong_value" and prior[k]!="wrong_value")
        if None in states.values():
            track("incomplete_reference_scope",True)
            continue
        good = all(x=="correct" for x in states.values())
        before = all(x=="correct" for x in prior.values())
        pairs[pid].append(good)
        track("complete",good)
        track("recovered",good and not before)
        track("correct_admissions",good and admit)
        track("harmful",not good and admit)
        track("new_correct_admissions",good and admit and not (before and was))
        track("new_harmful",not good and admit and not (was and not before))
    counts["both_correct_ids"] = sum(len(v)==2 and all(v) for v in pairs.values())
    counts["captures_scored_in_full"] = sum(map(len,pairs.values()))
    counts["full_endpoint_available"] = int(not counts["unsupported_refs"])
    counts["full_correct_fields"] = counts["correct_fields"] if not counts["unsupported_refs"] else None
    counts["full_complete"] = counts["complete"] if not counts["unsupported_refs"] else None
    for key in ("complete","recovered","correct_admissions","harmful","new_correct_admissions","new_harmful"):
        counts.setdefault(key,0)
    counts["admissions_without_full_reference"] = (counts["admitted"] - counts["correct_admissions"]
                                                      - counts["harmful"])
    return {**counts, **{k+"_ids":len(ids[k]) for k in ("admitted","complete","recovered","harmful",
            "correct_admissions","additional_correct_fields","new_wrong_values","new_correct_admissions","new_harmful")}}


def support(group):
    counts = Counter()
    readers = defaultdict(Counter)
    valid_ids = defaultdict(set)
    for r,d,specs in group:
        if r["kind"] != c.RU:
            continue
        spec = specs[c.ID]
        counts[reference_form(spec)] += 1
        text = normalize(spec["truth"],spec)
        counts["two_four_spaces_two_four_spaces_six"] += bool(
            re.fullmatch(r"[0-9]{2} {4}[0-9]{2} {4}[0-9]{6}",text))
        items = [c.Evidence(**item) for item in d["evidence"]]
        for role in (c.ID,c.DOB):
            _,reason = c.resolve(items,role)
            counts[role+"_"+reason] += 1
        for key in ("pp","cy","tess","union"):
            def source(name):
                return key=="union" or key==name or (key=="tess" and name not in ("pp","cy"))
            batch = [e for e in items if source(e.source)]
            z = readers[key]
            z["rejected_number_like_segments"] += sum(n for name,n in d["invalid"].items() if source(name))
            numbers = [e for e in batch if e.role==c.ID]
            z["valid_number_observations"] += len(numbers)
            z["captures_with_valid_format"] += bool(numbers)
            if numbers:
                valid_ids[key].add(r["pid"])
            z["captures_exact_number"] += any(judge(q.mapped_field(c.ID,e.literal),spec)[0]=="correct"
                                               for e in numbers)
            if reference_form(spec)!="invalid":
                z["canonical_comparable"] += 1
                z["captures_canonical_match"] += any(canonical_judge(q.mapped_field(c.ID,e.literal),spec)
                                                     =="correct" for e in numbers)
            z["captures_matching_date_literal"] += any(
                e.role==c.DOB and judge(q.mapped_field(c.DOB,e.literal),specs[c.DOB])[0]=="correct" for e in batch)
            for role in (c.ID,c.DOB):
                z[role+"_binding_observations"] += sum(
                    e.role==role and e.binding in ("inline","geometry") for e in batch)
    for name, z in readers.items():
        z["valid_format_ids"] = len(valid_ids[name])
        z.setdefault("canonical_comparable",0)
        if not z["canonical_comparable"]:
            z["captures_canonical_match"] = None
    return dict(form_counts={k:counts[k] for k in (*c.FORMS,"invalid")},
                diagnostics=dict(counts), observations=dict(readers))


def summarize(group):
    result = dict(captures=len(group), physical_ids=len({r["pid"] for r,d,s in group}))
    result["legacy_literal"] = {a:measure(group,a,False) for a in ARMS}
    result["RU-ID-v1"] = {a:measure(group,a,True) for a in ARMS[1:]}
    if any(r["kind"]==c.RU for r,d,s in group):
        result["russian"] = support(group)
    return result


def run():
    rows, decisions = freeze()
    # First access to scoring references. All gates and evidence are already sealed.
    refs = chain.from_iterable(q.records(panel) for panel in rt.PANELS)
    groups = defaultdict(list)
    for row,d,ref in zip(rows,decisions,refs,strict=True):
        check(row["fp"]==ref["sha256"] and row["kind"]==ref["document_type"], "Reference join")
        specs,_ = q.dev_refs(ref)
        if row["kind"]==c.RU:
            check(set(specs)=={c.ID,c.DOB},"Unexpected required roles")
        for name in ("all",row["panel"],row["kind"],row["mode"],
                     row["panel"]+"/"+row["kind"]):
            groups[name].append((row,d,specs))
    groups["other"] = [x for x in groups["all"] if x[0]["kind"]!=c.RU]
    report = {k:summarize(v) for k,v in groups.items()}
    all_data = report["all"]
    historic = all_data["legacy_literal"]["B0"]
    check(tuple(historic[k] for k in ("eligible","correct_fields","complete","correct_admissions","harmful"))
          == (268,237,82,82,1), "Historical reconciliation")
    counts = all_data["russian"]["form_counts"]
    check(sum(counts.values())==10 and report["other"]["captures"]==90,"Type contract")
    check(all(report["other"]["legacy_literal"]["B0"]==entry
              for entry in report["other"]["RU-ID-v1"].values()),"Other types changed")
    unchanged = sum(all(d["outputs"][a]==d["outputs"]["B1"] and d["gates"][a]==d["gates"]["B1"]
                        for a in ("B2","B3")) for d in decisions)
    check(all(not x["admissions_without_full_reference"] for x in all_data["RU-ID-v1"].values()),
          "Admission has an unsupported reference")
    report["validation"] = dict(hold=int(counts["invalid"]>0), unchanged_vs_B1=unchanged,
                                non_russian_verified=90, new_ocr_calls=0)
    return report


if __name__=="__main__":
    result = run()
    out = rt.HERE/"identifier_contract_aggregate.json"
    payload = json.dumps(result,sort_keys=True,allow_nan=False,indent=2)
    payload = re.sub(r"\{[^{}]*\}",lambda m:json.dumps(json.loads(m[0]),sort_keys=True),payload)
    data = (payload+"\n").encode()
    if out.exists():
        check(out.read_bytes()==data,"Aggregate differs")
    else:
        with out.open("xb") as f:
            f.write(data)
    print(result["validation"])
    print(result["all"]["russian"])
