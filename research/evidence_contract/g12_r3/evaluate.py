"""Matched factorial contrasts and test-budget comparisons on historical V4 output."""
import hashlib
import json
import math
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

ROOT = Path("research/evidence_contract")
LOCAL = ROOT/"local/g12_r3"
READERS = ("rapid_v4", "rapid_latin_v5")
CRITICAL = {"id_number","student_id","dob","expiry_date"}
BUDGETS = (.10,.20,.40)
REPLICATES = 400


def changed(old, new):
    return {k for k,v in old["values"].items() if k in old["present"] and v!=new["values"][k]}


def outcomes(row, key):
    current = row["cells"][key]
    known = current["kie"]
    full = set(known)==set(row["schema"])
    result = Counter(images=1,ocr=sum(current["ocr"].values()),kie=sum(known.values()),
                     eligible=len(known),eligible_critical=len(known.keys() & CRITICAL),
                     correct_critical=sum(known[k] for k in known.keys() & CRITICAL),
                     complete_schema=int(full), strict_correct=int(full and all(known.values())),
                     incomplete_or_unknown=int(not full))
    for policy,review in {
        "confidence":current["confidence_review"],
        "critical_presence":current["critical_review"],
        "joint":current["confidence_review"] or current["schema_review"],
        **({"joint_coordinate":current["confidence_review"] or current["schema_review"] or
            row["coordinate"][key.rsplit("/",1)[0]]["changed_critical"]} if key.endswith("/spatial") else {}),
    }.items():
        result["review_"+policy] = int(review)
        result["wrong_accepted_"+policy] = int(not review and any(not v for v in known.values()))
        result["partial_accepted_"+policy] = int(not review and not full)
        result["wrong_critical_accepted_"+policy] = int(not review and any(
            k in CRITICAL and not v for k,v in known.items()))
    return result


def losses(row, left, right):
    old,new = (row["cells"][k] for k in (left,right))
    if old["kie"].keys()!=new["kie"].keys():
        raise ValueError("Changed eligibility across arms")
    lost = {k for k in old["kie"] if old["kie"][k] and not new["kie"][k]}
    gained = {k for k in old["kie"] if new["kie"][k] and not old["kie"][k]}
    window = changed(old,new)
    if lost-window:
        raise ValueError("Common exact scorer contradicted the semantic-diff bound")
    crit_window = window & CRITICAL
    disagreement = set(old["disagreement"]) | set(new["disagreement"])
    return {"id":row["id"],"layout":row["layout"],"capture":row["capture"],"lost":len(lost),
            "gained":len(gained),"critical":len(lost & CRITICAL),"window":len(window),
            "crit_window":len(crit_window),"exact_loss":int(set(old["kie"])==set(row["schema"]) and
                                  all(old["kie"].values()) and not all(new["kie"].values())),
            "ocr_improved":int(sum(new["ocr"].values())>sum(old["ocr"].values())),
            "ocr_worse":int(sum(new["ocr"].values())<sum(old["ocr"].values())),
            "semantic_worse":int(len(lost)>len(gained)),
            "rendered_review":int(new["confidence_review"]),
            "susceptible_critical":len(crit_window & disagreement),
            "susceptible_all":len(window & disagreement),
            "ocr_score":(int(old["ocr_text_fingerprint"]!=new["ocr_text_fingerprint"])+
                        max(0.,old["confidence"]-new["confidence"])),
            "uncertainty":1-new["confidence"], "wall":new["wall"]+new["extra_parser_wall"],
            "parser_wall":old["extra_parser_wall"]+new["extra_parser_wall"]}


def edge_list():
    for reader,parser in product(READERS,("baseline","spatial")):
        yield ("image",f"{reader}/raw/{parser}",f"{reader}/completion/{parser}")
    for view,parser in product(("raw","completion"),("baseline","spatial")):
        yield ("reader",f"{READERS[0]}/{view}/{parser}",f"{READERS[1]}/{view}/{parser}")
    for reader,view in product(READERS,("raw","completion")):
        yield ("parser",f"{reader}/{view}/baseline",f"{reader}/{view}/spatial")


def strata_risk(rows):
    counts = defaultdict(Counter)
    for r in rows:
        counts[str(r["layout"]),r["capture"]].update(n=1, positive=r["critical"]>0)
        counts[None,r["capture"]].update(n=1,positive=r["critical"]>0)
    def risk(r):
        capture = counts[None,r["capture"]]
        pool = (capture["positive"]+1)/(capture["n"]+2)
        subset = counts[str(r["layout"]),r["capture"]]
        return (subset["positive"]+4*pool)/(subset["n"]+4)
    return risk


def boot(values, seed):
    generator = random.Random(seed)
    n = len(values)
    if not n:
        return None
    ordered = sorted(sum(generator.choices(values,k=n))/n for _ in range(2000))
    return [round(ordered[49],8),round(ordered[1949],8)]


def assay(rows, historical):
    groups = defaultdict(list)
    for row in rows:
        groups[row["id"]].append(row)
    if any(len(g)!=4 for g in groups.values()):
        raise ValueError("Selection must purchase four captures per physical document")
    risk = strata_risk(historical)
    ranks = defaultdict(dict)
    for identity, g in groups.items():
        c = sum(r["crit_window"] for r in g)
        v = sum(r["window"] for r in g)
        uc = sum(r["susceptible_critical"] for r in g)
        uv = sum(r["susceptible_all"] for r in g)
        p = sum(risk(r) for r in g)
        conf = sum(r["uncertainty"] for r in g)
        ranks["ocr_only"][identity] = (sum(r["ocr_score"] for r in g),conf)
        ranks["confidence_review"][identity] = (conf,)
        ranks["kie_only"][identity] = (v,)
        ranks["ordinary_paired"][identity] = (c,v)
        ranks["worst_historical_slice"][identity] = (p,)
        ranks["historical_disagreement"][identity] = (
            sum(math.sqrt(risk(r))*r["crit_window"] for r in g),v)
        ranks["joint_component"][identity] = (c, sum(r["ocr_score"] for r in g),v)
        ranks["cross_layer"][identity] = (c+uc,v+uv)
    ids = sorted(groups)
    layout = {k: str(groups[k][0]["layout"]) for k in ids}
    totals = {k: (sum(r["lost"] for r in g),sum(r["critical"] for r in g),
                  int(any(r["critical"] for r in g)),int(any(r["lost"] for r in g)),
                  sum(r["wall"] for r in g)) for k,g in groups.items()}
    all_totals = [sum(items) for items in zip(*totals.values())]
    schedules = {}
    for method,scores in ranks.items():
        schedules[method] = [sorted(ids,key=lambda k:(scores[k],hashlib.sha256(k.encode()).digest()),reverse=True)]
    schedules["random"],schedules["stratified_random"] = [],[]
    for seed in range(REPLICATES):
        gen = random.Random(seed+1203)
        schedules["random"].append(gen.sample(ids,len(ids)))
        strata = defaultdict(list)
        for k in gen.sample(ids,len(ids)):
            strata[layout[k]].append(k)
        emitted = Counter()
        order = []
        while len(order)<len(ids):
            group = max((g for g in strata if emitted[g]<len(strata[g])),
                        key=lambda g:((len(order)+1)*len(strata[g])/len(ids)-emitted[g],g))
            order.append(strata[group][emitted[group]])
            emitted[group]+=1
        schedules["stratified_random"].append(order)
    budgets = {}
    for fraction in BUDGETS:
        budget = max(1,round(len(ids)*fraction))
        metrics = {}
        for method,orders in schedules.items():
            columns = zip(*(tuple(sum(totals[k][i] for k in order[:budget]) for i in range(5))
                            for order in orders))
            field,critical,documents,any_documents,cost = (sum(col)/len(orders) for col in columns)
            metrics[method] = {"regressed_fields_found":field,"critical_fields_found":critical,
                "critical_documents_found":documents,"regressed_documents_found":any_documents,
                "missed_critical_documents":all_totals[2]-documents,
                "tested_without_regression":budget-any_documents,
                "critical_document_recall":None if not all_totals[2] else documents/all_totals[2],
                "critical_fields_per_document_test":critical/budget,
                "estimated_selected_arm_seconds":round(cost,4)}
        budgets[str(fraction)] = {"documents":budget,"captures":4*budget,"methods":metrics}
    counts = Counter()
    for r in rows:
        counts.update({k:r[k] for k in ("lost","gained","critical","exact_loss","ocr_improved")})
        truth = r["lost"]>0
        for gate,alert in {"ocr_down":r["ocr_worse"],"kie_down":r["semantic_worse"],
                           "both_down":r["ocr_worse"] and r["semantic_worse"],
                           "confidence_review":r["rendered_review"]}.items():
            counts[gate+"_tp"] += int(truth and alert)
            counts[gate+"_fp"] += int(not truth and alert)
            counts[gate+"_fn"] += int(truth and not alert)
        counts["ocr_improved_kie_worse"] += int(r["ocr_improved"] and r["semantic_worse"])
        counts["ocr_not_worse_critical_lost"] += int(not r["ocr_worse"] and r["critical"]>0)
    # Critical upper bound uses only old and new canonical outputs. It gives a
    # screening certificate: no changed nonempty old value means loss impossible.
    total_suspects = sum(any(r["crit_window"] for r in g) for g in groups.values())
    return {"frame":len(ids),"condition_pairs":len(rows),"counts":dict(counts),
            "critical_documents":all_totals[2],"regressed_documents":all_totals[3],
            "critical_document_possible":total_suspects,"budgets":budgets}


def mechanisms(frame):
    stats = defaultdict(Counter)
    isolated = defaultdict(set)
    ordered = tuple(product(READERS,("raw","completion"),("baseline","spatial")))
    available = {state for state in ordered if "/".join(state) in frame[0]["cells"]}
    for r in frame:
        cell = {state:r["cells"]["/".join(state)]["kie"] for state in available}
        for state in ordered:
            if state not in available:
                continue
            for i,j in combinations(range(3),2):
                # Form each 2x2 only once, using the recorded forward orientation.
                if state[i]!=ordered[0][i] or state[j]!=ordered[0][j]:
                    continue
                x=list(state)
                x[i]=(READERS[-1],"completion","spatial")[i]
                y=list(state)
                y[j]=(READERS[-1],"completion","spatial")[j]
                both=list(x)
                both[j]=y[j]
                target = tuple(both)
                if target not in available:
                    continue
                squares = [cell[k] for k in (state,tuple(x),tuple(y),target)]
                interaction = "two_switch|" + "/".join(state)+"|"+str(i)+str(j)
                missed = {k for k in squares[0] if all(s[k] for s in squares[:3]) and not squares[3][k]}
                stats[interaction].update(fields=len(squares[0]), consecutive_pass_joint_loss=len(missed),
                                          critical_joint_loss=len(missed & CRITICAL))
                if missed:
                    isolated[interaction].add(r["id"])
        for reader in READERS:
            if (reader,"raw","spatial") not in available:
                continue
            name = "coordinate|"+reader
            raw=r["cells"][reader+"/raw/spatial"]
            rect=r["cells"][reader+"/completion/spatial"]
            a=r["coordinate"][reader+"/raw"]
            b=r["coordinate"][reader+"/completion"]
            lost={k for k in raw["kie"] if raw["kie"][k] and not rect["kie"][k]}
            restored={k for k in lost if b["opposite"][k]}
            reproduced={k for k in lost if not a["opposite"][k]}
            stats[name].update(eligible=len(raw["kie"]),raw_correct=sum(raw["kie"].values()),
                               completion_correct=sum(rect["kie"].values()),
                               raw_to_completion_frame_correct=sum(a["opposite"].values()),
                               completion_to_raw_frame_correct=sum(b["opposite"].values()),
                               lost=len(lost),lost_with_ocr_correct_both=sum(
                                   raw["ocr"][k] and rect["ocr"][k] for k in lost),
                               restored= len(restored),reproduced=len(reproduced),
                               both=len(restored & reproduced))
            for arm,data in ((raw,a),(rect,b)):
                for control,flags in data["controls"].items():
                    stats[name][control+"_field_flips"] += sum(flags[k]!=arm["kie"][k] for k in flags)
    return {k:{**v,**({"documents_with_joint_loss":len(isolated[k])} if k.startswith("two_switch") else {})}
            for k,v in sorted(stats.items())}


def run(payload):
    rows = payload["rows"]
    subsets = {"test":[r for r in rows if r["role"]=="test"],
               "two_column":[r for r in rows if r["layout"]=="two_column"],
               "portrait":[r for r in rows if r["layout"]=="portrait"]}
    history = [r for r in rows if r["role"] in ("development","calibration")]
    ids = [{r["id"] for r in ss} for ss in [history,*subsets.values()]]
    if any(ids[i]&ids[j] for i in range(len(ids)) for j in range(i)):
        raise ValueError("Shared document between panels")
    summaries = {}
    for panel,frame in subsets.items():
        keys = sorted(frame[0]["cells"].keys())
        sums = {}
        for key in keys:
            total = Counter()
            for row in frame:
                total.update(outcomes(row,key))
            sums[key] = dict(total)
        captures, layouts = defaultdict(Counter),defaultdict(Counter)
        for r in frame:
            for k in keys:
                captures[str(r["capture"])+"|"+k].update(outcomes(r,k))
                layouts[str(r["layout"])+"|"+k].update(outcomes(r,k))
        pair_results = {}
        for factor,a,b in edge_list():
            if a not in keys or b not in keys:
                continue
            hist = [losses(r,a,b) for r in history]
            label = factor+"|"+a+"|"+b
            pair_results[label] = assay([losses(r,a,b) for r in frame],hist)
        interactions = {}
        for reader in READERS:
            a,b,c,d = [f"{reader}/{m}/{p}" for m,p in product(("raw","completion"),("baseline","spatial"))]
            if a not in keys:
                continue
            groups = defaultdict(list)
            bbox = Counter()
            for r in frame:
                k = [r["cells"][name]["kie"] for name in (a,b,c,d)]
                n = len(k[0])
                if n:
                    interaction = (sum(k[3].values())-sum(k[2].values())-sum(k[1].values())+sum(k[0].values()))/n
                    groups[r["id"]].append(interaction)
                if reader in r["bbox"]:
                    cell=r["bbox"][reader]
                    bbox.update(ocr=sum(cell["ocr"].values()),kie=sum(cell["kie"].values()),eligible=len(cell["ocr"]))
            by_id = [sum(v)/len(v) for v in groups.values()]
            interactions[reader] = {"document_ids":len(by_id),"mean":sum(by_id)/len(by_id),
                                    "bootstrap_95_descriptive":boot(by_id,20261207),"bbox_baseline":dict(bbox)}
        summaries[panel] = {"condition":sums,"switches":pair_results,"captures":dict(captures),
                            "mechanisms":mechanisms(frame),
                            "layouts":dict(layouts),"factorial_interaction":interactions}
    return summaries


def main():
    start=time.perf_counter()
    data=json.loads((LOCAL/"replay.json").read_bytes())
    results=run(data)
    filename=ROOT/"g12_r3/aggregate.json"
    result = {"archive_replay":data["counts"],"runtime":data["runtime"],
              "replay_seconds":data["time_sec"],
              "aggregate_seconds":time.perf_counter()-start,
              "input_hashes":{k:v for k,v in data["input_hashes"].items()
                              if k.startswith("research/results/") or k.endswith(".py")},
              "private_input_manifest_sha256":hashlib.sha256(json.dumps(data["input_hashes"],
                                       sort_keys=True,ensure_ascii=True).encode()).hexdigest(),
              "panels":results}
    temp=filename.with_suffix(".partial")
    temp.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
    temp.replace(filename)
    print(json.dumps({k:len(v["switches"]) for k,v in results.items()}))


if __name__=="__main__":
    main()
