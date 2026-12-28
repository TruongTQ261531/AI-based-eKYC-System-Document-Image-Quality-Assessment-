"""Post-hoc disagreement audit. Read only published scalar scores and aggregate checks."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np

CALLS = dict(random=0, old_conf=0, new_risk=0, j_conf=0, diff_conf=0,
             old_h_opt=13, j_codh_t2_fast=14, j_codh_t4=26)
BUDGETS = (10, 20, 30)
SEED = 20261215
DRAWS = 5000
PANELS = (("M519-PROSP", "m519_prosp", ""), ("M519-TEST", "m519", ""),
          ("M20-SHARED", "m20", ""), ("M20-ALL1644", "m20", "_all_1644"))


def load(data):
    file = data / "deidentified_field_scores_v2.jsonl.gz"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == (
        "e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc")
    fields = {}
    with gzip.open(file, "rt", encoding="utf-8") as stream:
        for line in stream:
            r = json.loads(line)
            panel = fields.setdefault(r["suite"], {})
            panel.setdefault(r["field_id"], {})[r["reader"]] = r
    assert sum(len(group) for group in fields.values()) == 3144
    return fields, json.loads((data/"confirmatory_novelty_aggregate.json").read_bytes())


def rank(score):
    order = np.argsort(-score, kind="stable")
    values = score[order]
    return order, np.r_[0, np.flatnonzero(np.diff(values))+1]


def ap(y, ranking):
    """Exact expected AP under a uniform permutation within each tied block."""
    order, starts = ranking
    pos = np.add.reduceat(y[order], starts)
    n = np.diff(np.r_[starts, len(y)])
    before = np.cumsum(pos)-pos
    slope = (pos-1)/np.maximum(n-1, 1)
    offset = np.arange(len(y))-np.repeat(starts, n)
    expected = np.repeat(pos/n, n)*(np.repeat(before+1, n)+np.repeat(slope, n)*offset)
    return (expected/np.arange(1, len(y)+1)).sum()/y.sum()


def recall(y, rankings, weights):
    """Rows of weights are paired bootstrap draws. Whole tied blocks share their yield."""
    n = weights.sum(1)
    positives = weights @ y
    good = positives > 0
    k = np.maximum(1, np.rint(n[good, None]*np.array(BUDGETS)/100)).astype(int)
    result = {}
    for strategy, (order, starts) in rankings.items():
        w = weights[good][:, order]
        size = np.add.reduceat(w, starts, axis=1)
        events = np.add.reduceat(w*y[order], starts, axis=1)
        end = size.cumsum(1)
        hits = events.cumsum(1)
        rows = np.arange(len(size))[:, None]
        group = np.stack([(end >= col[:, None]).argmax(1) for col in k.T], axis=1)
        unused = end[rows, group]-k
        kept = hits[rows, group]-unused*events[rows, group]/size[rows, group]
        result[strategy] = kept / positives[good, None]
    return result


def evaluate(records, pair):
    a, b = pair["src"], pair["tgt"]
    queue = [r for r in records if r[a]["pred_equiv_group"] != r[b]["pred_equiv_group"]]
    def col(engine, name):
        return np.array([r[engine][name] for r in queue])
    old, new = col(a, "native_conf"), col(b, "native_conf")
    h = col(a, "h_opt_t4")
    scores = dict(random=np.zeros(len(queue)), old_conf=old, new_risk=1-new,
                  j_conf=old*(1-new), diff_conf=old-new, old_h_opt=h,
                  j_codh_t2_fast=col(a, "h_opt_t2")*(1-col(b, "h_opt_t2")),
                  j_codh_t4=h*(1-col(b, "h_opt_t4")))
    rankings = {s: rank(x) for s, x in scores.items()}
    y = col(a, "is_correct")*(1-col(b, "is_correct"))
    assert (len(queue), y.sum()) == (pair["n_disagreements"], pair["n_ce"])
    clusters, ids = np.unique(col(a, "cluster_id"), return_inverse=True)
    support = min(len(np.unique(ids[y == z])) for z in [0, 1])
    points = recall(y, rankings, np.ones((1, len(y)), dtype=int))
    precision = {s: ap(y, r) for s, r in rankings.items()}
    for name in rankings:
        if name in ("random", "new_risk"):
            continue
        locked = pair["metrics"][name]
        assert abs(precision[name]-locked["pr_auc"]) < 1e-8, (name, precision[name], locked["pr_auc"])
        assert np.allclose(points[name][0], [locked[f"r{i}"] for i in BUDGETS], atol=1e-8, rtol=0)
    samples = {}
    if support >= 10:
        rng = np.random.default_rng(SEED)
        m = len(clusters)
        batches = []
        for start in range(0, DRAWS, 200):
            draws = rng.integers(0, m, size=(min(200, DRAWS-start), m))
            counts = np.stack([np.bincount(row, minlength=m) for row in draws])
            batches.append(recall(y, rankings, counts[:, ids]))
        samples = {s: np.vstack([batch[s] for batch in batches]) for s in rankings}
    return support, points, precision, samples


def report(data, out):
    fields, agg = load(data)
    out.mkdir(exist_ok=True, parents=True)
    comparison, costs = [], []
    for suite, source, suffix in PANELS:
        records = list(fields["M20-ALL" if source == "m20" else suite].values())
        if suite == "M20-SHARED":
            records = [r for r in records if r["rapid_v4"]["in_m20_shared"]]
        for p in agg[source]["h4_regression_triage"+suffix]["full_observable_3way_queue"]:
            if p.get("status") == "too_sparse":
                assert p["n_ce"] == 1
                continue
            support, points, precision, samples = evaluate(records, p)
            n, e = p["n_disagreements"], p["n_ce"]
            for i, pct in enumerate(BUDGETS):
                k = max(1, round(pct/100*n))
                for name, cost in CALLS.items():
                    base = dict(suite=suite, src=p["src"], tgt=p["tgt"], family=p["pair_type"],
                                regime=p["capability_regime"], disagreements=n, regressions=e,
                                budget_pct=pct, reviews=k, strategy=name)
                    value = points[name][0, i]
                    ci = {}
                    for ref in ("old_conf", "old_h_opt"):
                        ci["delta_pp_vs_"+ref] = (value-points[ref][0, i])*100
                        bounds = ["", ""]
                        if samples:
                            diff = samples[name][:, i]-samples[ref][:, i]
                            bounds = np.percentile(diff*100, [2.5, 97.5])
                        ci["lo_vs_"+ref], ci["hi_vs_"+ref] = bounds
                    comparison.append(dict(**base, min_support=support, expected_ap=precision[name],
                                           recall=value, precision=value*e/k, lift=value*n/k,
                                           valid_draws=len(samples[name]) if samples else 0, **ci))
                    gain = e*(value-points["old_conf"][0, i])
                    costs.append(dict(**base, expected_hits=e*value, missed=e*(1-value),
                                      extra_calls_max_per_field=cost, extra_calls_max_queue=n*cost,
                                      gain_vs_old_conf=gain, gain_vs_old_h=e*(value-points["old_h_opt"][0, i]),
                                      max_calls_per_gain_vs_old_conf=n*cost/gain if gain > 1e-8 else ""))
    assert len(comparison) == 39*3*8
    assert sum(r["valid_draws"] > 0 for r in comparison) == 23*3*8
    for name, rows in (("regression_prioritization_comparison", comparison), ("cost_effectiveness", costs)):
        with (out/(name+".csv")).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: f"{v:.8f}" if isinstance(v, (float, np.floating)) else v
                                 for k, v in row.items()})
    print("39 eligible queues, 23 paired bootstrap comparisons, 936 rows per report.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report(args.data, args.out)
