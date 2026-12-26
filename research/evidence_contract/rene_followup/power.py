"""P1 design sensitivity from a frozen pilot. No new OCR or post-hoc achieved power."""
import argparse
import gzip
import json
import math
from statistics import NormalDist

from .analysis import ROOT, B, SEED, PRIMARY, diagnostics, digest, export, require, triage

SCORES = ROOT / "replication/deidentified_field_scores_v2.jsonl.gz"
BASE = ROOT / "replication/fixed_budget_bootstrap_results_v2.json"
NORMAL = NormalDist()


def pilot():
    require(digest(SCORES) == "e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc",
            "wrong field score archive")
    require(digest(BASE) == "e28c1c2b97df49499db6f9aabac7559b8fa7b5858642df4d7ba382d3cb987bb5",
            "wrong baseline")
    fields = {}
    with gzip.open(SCORES, "rt", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if item["suite"] == "M519-PROSP":
                group = fields.setdefault(item["field_id"], {})
                require(item["reader"] not in group, "duplicate reader")
                group[item["reader"]] = item
    require(len(fields) == 750, "pilot size")
    def compare(a, b):
        require(a["cluster_id"] == b["cluster_id"], "mispaired field")
        return dict(cluster=a["cluster_id"], old_ok=a["is_correct"], new_ok=b["is_correct"],
                    diff=a["pred_equiv_group"] != b["pred_equiv_group"],
                    old_h=a["h_opt_t4"], new_h=b["h_opt_t4"],
                    old_conf=a["native_conf"], new_conf=b["native_conf"])
    paired = [compare(v["rapid_v5"], v["pp_v6"]) for v in fields.values()]
    stats = triage(paired)
    pane = next(p for p in json.loads(BASE.read_bytes())["panels"] if p["suite"] == "m519_prosp")
    ref = next(r for r in pane["pairs"] if (r["source"], r["target"]) == ("rapid_v5", "pp_v6"))
    for name, label in [("joint", "J-CODH T4"), ("incumbent", "OLD H"), ("confidence", "OLD CONF")]:
        require(abs(stats[name]-ref["fixed_budget_recall"][label]["recall_at_20_pct"]) < 1e-10,
                "failed historical recall parity")
    require(stats["regressions"] == ref["c_to_e"] and stats["disagreements"] == ref["disagreements"]
            and stats["positive_templates"] == ref["positive_c_to_e_clusters"], "pilot support mismatch")
    return stats, diagnostics(paired, "historical_v5_v6")


def power_at(k, scale, effect):
    z = NORMAL.inv_cdf(.975)
    shift = effect*math.sqrt(k)/scale
    return NORMAL.cdf(-z-shift) + NORMAL.cdf(shift-z)


def plan(stats):
    """Normal approximation under SE(K)=pilot SE * sqrt(K0/K) * scale factor."""
    rows = []
    for factor in (1., 1.25, 1.5):
        scale = stats["se_pp"]*math.sqrt(stats["templates"])*factor
        require(scale > 0, "cannot extrapolate zero variation")
        for effect in (5, 10, 15):
            for target in (.8, .9):
                lo, hi = 0, 1
                while power_at(hi, scale, effect) < target:
                    hi *= 2
                while hi-lo > 1:
                    mid = (hi+lo)//2
                    if power_at(mid, scale, effect) >= target:
                        hi = mid
                    else:
                        lo = mid
                rows.append(dict(se_multiplier=factor, effect_pp=effect, power=target,
                                 templates=hi, approx_fields=math.ceil(hi*stats["fields"]/stats["templates"]),
                                 expected_regressions=round(hi*stats["regressions"]/stats["templates"], 2)))
    return rows


def report():
    stats, historic = pilot()
    rows = plan(stats)
    selected = next(x for x in rows if x["se_multiplier"] == 1 and x["effect_pp"] == 10
                    and x["power"] == .8)
    return dict(endpoint=PRIMARY, alpha_two_sided=.05, seed=SEED, bootstrap=B, pilot=stats,
                historical_guard=historic, planning_scenario=selected, sensitivity=rows,
                assumptions="Independent new templates with pilot-like fields and variability. "
                "Normal approximation for planning only. No guarantee of percentile CI power.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    data = report()
    export(parser.parse_args().out, "power", data["sensitivity"], data)
    print(data["planning_scenario"])
