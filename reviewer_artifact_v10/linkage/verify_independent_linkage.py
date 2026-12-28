"""Replay released score signatures. Private ID verification is a distinct, gated mode."""
import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = ("v5_h", "v6_h", "v5_tok_conf", "v6_tok_conf")
ARMS = ("rapid_v5", "pp_v6")


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pair(path):
    scores = defaultdict(dict)
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for row in map(json.loads, f):
            if row["suite"] == "M20-ALL" and row["reader"] in ARMS:
                field = scores[row["field_id"]]
                if row["reader"] in field:
                    raise ValueError("Duplicate field-reader pair")
                field[row["reader"]] = row
    out = {True: {}, False: {}}
    for key, v in scores.items():
        a, b = (v[r] for r in ARMS)
        if any(a[k] != b[k] for k in ("cluster_id", "in_m20_shared")):
            raise ValueError("Different field memberships across arms")
        out[b["in_m20_shared"]][key] = a, b
    return out


def signature(vals, cols, digits):
    # All candidates first undergo S8 export rounding. Then coarsen both sides identically.
    return tuple(round(round(vals[k], 4), digits) for k in cols)


def profile(pair):
    a, b = pair
    return dict(zip(COLUMNS, [r[k] for k in ("h_opt_t4", "native_conf") for r in pair]))


def outcome(pair):
    a, b = pair
    return (int(a["is_correct"] and not b["is_correct"]), int(b["h_opt_t4"] < a["h_opt_t4"]))


def allocations(options, pairs):
    """Count every injection from cases to distinct fields, by (# regressions, # drops)."""
    possible = defaultdict(list)
    for i, choices in enumerate(options):
        for key in choices:
            possible[key].append(1 << i)
    ways = Counter({(0, 0, 0): 1})
    for key, cases in possible.items():
        reg, drop = outcome(pairs[key])
        previous = list(ways.items())
        for (mask, n, d), count in previous:
            for bit in cases:
                if not mask & bit:
                    ways[mask | bit, n + reg, d + drop] += count
    return {(n, d): c for (m, n, d), c in ways.items() if m == (1 << len(options)) - 1}


def assess(cases, pairs, group, cols, digits):
    index = defaultdict(list)
    for key, values in pairs.items():
        index[signature(profile(values), cols, digits)].append(key)
    collisions = [len(ids) for ids in index.values() if len(ids) > 1]
    options = [index[signature({k: float(r[k]) for k in cols}, cols, digits)] for r in cases]
    distribution = allocations(options, pairs)
    if not distribution:
        raise ValueError("No injective match for released profiles")
    reg, drop = zip(*distribution)
    counts = [len(row) for row in options]
    return dict(group=group, digits=digits, scores="+".join(cols), pool=len(pairs),
                collision_groups=len(collisions), colliding_fields=sum(collisions),
                matched_once=counts.count(1), ambiguous=sum(n > 1 for n in counts),
                missing=counts.count(0), candidates="|".join(map(str, counts)),
                injective_maps=sum(distribution.values()), reg_min=min(reg), reg_max=max(reg),
                drop_min=min(drop), drop_max=max(drop)), options


def analyze(artifact, output):
    with (artifact / "reference/S8_forensic_6_plus_1.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    pools = pair(artifact / "data/deidentified_field_scores_v2.jsonl.gz")
    sensitivity, result, checks, report = [], [], [], {}
    for shared, pairs in pools.items():
        name = "hidden" if shared else "marginal"
        cases = [r for r in rows if (r["box_owner"] == "shared") == shared]
        scores = tuple(k for k in COLUMNS if all(r[k] != "null" for r in cases))
        strategies = [scores, tuple(k for k in scores if k.endswith("conf"))]
        strategies.extend(tuple(k for k in scores if k != omit) for omit in scores)
        for d in (4, 3, 2):
            for cols in dict.fromkeys(strategies):
                stat, options = assess(cases, pairs, name, cols, d)
                sensitivity.append(stat)
                if d != 4 or cols != scores:
                    continue
                report[name] = stat
                for case, ids in zip(cases, options, strict=True):
                    checks.append(dict(case=case["case"], status="PROXY_ONLY", independent_candidates=None,
                                       proxy_candidates=len(ids), pool_size=len(pairs)))
                    if len(ids) != 1:
                        continue
                    a, b = pairs[ids[0]]
                    state = lambda r: "C" if r["is_correct"] else "E"
                    result.append(dict(case=case["case"], linkage="PROXY_ONLY",
                                       application="C->E" if shared else "transfer-only error",
                                       application_mechanism=case["mechanism"],
                                       application_case_only=case["mechanism"] == "case_only",
                                       application_box=case["box_owner"], crop=state(a)+"->"+state(b),
                                       crop_predictions_equal=a["pred_equiv_group"] == b["pred_equiv_group"],
                                       crop_h_change=b["h_opt_t4"]-a["h_opt_t4"],
                                       crop_h_decrease=outcome((a, b))[1]))
    report.update(status="PROXY_ONLY", evidence="RETROSPECTIVE_SENSITIVITY",
                  independent_links=0, independent_ambiguities=None,
                  missing_independent_keys=len(rows))
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "linkage_cardinality.csv", checks)
    write_csv(output / "linkage_comparison.csv", result)
    write_csv(output / "linkage_sensitivity.csv", sensitivity)
    (output / "linkage_summary.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--private", type=Path, help="Private directory with frozen crosswalk and outcomes")
    parser.add_argument("--receipt", help="Trusted SHA256 of previously frozen private manifest")
    args = parser.parse_args()
    if args.private:
        from build_private_crosswalk import verify
        print(json.dumps(verify(args.private, args.receipt), indent=2))
    else:
        analyze(args.artifact or HERE.parents[3] / "reviewer_artifact_v8", args.output)
