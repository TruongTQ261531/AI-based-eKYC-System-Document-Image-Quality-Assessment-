"""Trace the specified method subset at each budget without counting extra sensitivities."""

from audit import OUT, Counter, D, F, csv, read, write


def table(name):
    with (OUT / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def main():
    cached = {(r["queue"], r["method"]): r for r in table("methods")}
    doc = {
        (r["pair"], r["method"]): r
        for r in read(D / "queues.json")
        if r["mask"] == "full"
    }
    alloc = read(F / "s33c_budget_allocation.json")["pairs"]["v5->Medium"]
    specs = {
        "reuse_45": "OldH_T2 OldH_T4 JointT2 JointT4",
        "reuse_5M": "JointT2 JointT4",
        "doc_45": "Gini GRC5 JointT4",
        "doc_5S": "RiskBlend JointT2 JointT4",
        "doc_5M": "LowEnt JointT2 JointT4",
        "doc_5M_99pool": "LowEnt JointT4",
        "doc_5M_99layout": "LowEnt JointT4",
    }
    for q in table("queues")[5:]:
        specs[q["queue"]] = "J_CONF JointT4 Gate50"
    aliases = {
        "OldConf": "conf",
        "LowEnt": "entropy",
        "JointT4": "joint_t4",
        "JointT2": "joint_t2",
        "Gini": "gini",
        "RiskBlend": "fusion",
        "GRC5": "joint_geo",
    }
    ledger = []
    for i, (name, methods) in enumerate(specs.items(), 1):
        for method in ["OldConf"] + methods.split():
            if "_99" in name:
                z = (
                    alloc["per_layout_s33c"]
                    if name.endswith("layout")
                    else alloc["pooled"]["pooled_matched_s33c_k"]
                )
                n, r, k = alloc["changes"], alloc["regressions"], z["k"]
                hits = z["hits"][aliases[method]]
                source = "s33c_budget_allocation.json"
            elif name in ["doc_45", "doc_5S", "doc_5M"]:
                z = doc[name[4:], aliases[method]]
                n, r, k, hits = z["n"], z["events"], z["k"], z["hits"]
                source = "queues.json"
            else:
                z = cached[name, method]
                n, r, k, hits = int(z["Q"]), int(z["R"]), int(z["k"]), float(z["hits"])
                source = "methods.csv"
            if (name, method) in cached:
                assert abs(hits - float(cached[name, method]["hits"])) < 1e-8
            if method == "OldConf":
                ref = hits
            diff = hits - ref
            limit = {
                "OldH_T2": 7,
                "OldH_T4": 13,
                "JointT2": 14,
                "JointT4": 26,
                "GRC5": 10,
                "Gate50": 26,
            }.get(method, 0)
            cap = limit * ((n + 1) // 2 if method == "Gate50" else n)
            logged = name.startswith("fact_") and cap > 0
            calls = int(z["extra_calls"]) if logged else cap
            assert calls <= cap
            ledger.append(
                {
                    "row": i,
                    "queue": name,
                    "Q": n,
                    "R": r,
                    "k": k,
                    "method": method,
                    "hits": hits,
                    "missed": r - hits,
                    "recall": hits / r,
                    "precision": hits / k,
                    "OldConf": ref,
                    "delta": diff,
                    "pp": 100 * diff / r,
                    "comparison": "reference"
                    if method == "OldConf"
                    else "equal"
                    if diff == 0
                    else "higher"
                    if diff > 0
                    else "lower",
                    "ceiling": cap,
                    "calls": calls,
                    "basis": "cached_sum" if logged else "ceiling" if cap else "none",
                    "calls_per_hit": calls / hits if hits and calls else None,
                    "calls_per_extra": calls / diff if diff > 0 and calls else None,
                    "source": source,
                }
            )
    paid = [x for x in ledger if x["calls"]]
    assert len(specs) == 17 and len(paid) == 34
    print(len(ledger), len(paid), Counter(r["comparison"] for r in paid))
    write("ledger", ledger)
    write("paid", paid)


if __name__ == "__main__":
    main()
