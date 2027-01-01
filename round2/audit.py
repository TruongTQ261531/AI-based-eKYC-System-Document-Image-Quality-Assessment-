"""Cache-only review. Run with Python 3.12 and NumPy 2.4.6."""

import csv
import gzip
import json
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out"
D = ROOT / "antigravity_delta/data"
F = ROOT / "antigravity_factorial/data"
V = ROOT / "revision13"
BASE = ROOT / "reviewer_artifact_v12/results"
SEED = 20270301
B = 10000


def read(p):
    return json.loads(p.read_bytes())


def lines(p):
    return [json.loads(l) for l in p.read_bytes().splitlines()]


def write(name, rows):
    with (OUT / (name + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(
                {
                    k: round(float(v), 9) if isinstance(v, (float, np.floating)) else v
                    for k, v in r.items()
                }
            )


def descriptive():
    ext = lines(D / "extended.jsonl")
    assert len(ext) == 1559 and len({x[1] for x in ext}) == 366
    allrows = [
        (l, g, t, a, b, q)
        for l, g, fields in ext
        for t, bad, *s in fields
        if not bad
        for a, b, q in [s]
    ]
    assert len(allrows) == 3722 and all(a == b or q for l, g, t, a, b, q in allrows)
    rows = []
    for layout in ["all"] + sorted({r[0] for r in allrows}):
        for field, codes in [
            ("MRZ", [3]),
            ("nonMRZ", [0, 1, 2]),
            ("number", [0]),
            ("birth", [1]),
            ("expiry", [2]),
            ("all", range(4)),
        ]:
            sub = [
                (g, a, b, q)
                for l, g, t, a, b, q in allrows
                if (layout == "all" or l == layout) and t in codes
            ]
            Q = sum(q for g, a, b, q in sub)
            E = [g for g, a, b, q in sub if a and not b]
            R = len(E)
            fixes = sum(b * (1 - a) for g, a, b, q in sub)
            rows.append(
                {
                    "side": layout,
                    "field": field,
                    "n": len(sub),
                    "Q": Q,
                    "R": R,
                    "F": fixes,
                    "D": Q - R - fixes,
                    "event_scenes": len(set(E)),
                    "rate": R / Q if Q else None,
                }
            )
    assert [(x["Q"], x["R"]) for x in rows[:6]] == [
        (718, 3),
        (327, 21),
        (239, 14),
        (40, 6),
        (48, 1),
        (1045, 24),
    ]
    assert rows[5]["event_scenes"] == 24
    write("mrz", rows)
    dims = read(HERE / "dimensions.json")
    data = lines(D / "width.jsonl")[96:]
    assert len(dims) == len(data) == 1800
    widths = []
    for i, (x, (j, w, h)) in enumerate(zip(data, dims)):
        assert i == j and (48 * w < 480 * h) == x[1]
        widths.append(0 if 48 * w <= 320 * h else 1 if 48 * w < 480 * h else 2)
    cuts = read(D / "impact.json")["Doc"]["width"]
    flat = []
    for cat, band in enumerate(["<=320", "(320,480)", ">=480"]):
        for k, model in enumerate(["v4", "v5", "Small", "Medium"]):
            cut = cuts[k]["cut"]
            s = [x[2][k] for x, b in zip(data, widths) if b == cat]
            flip = sum(x[0] for x in s)
            flat.append(
                {
                    "band": band,
                    "model": model,
                    "n": len(s),
                    "string_flips": flip,
                    "stable": len(s) - flip,
                    "stable_T4_shift": sum(
                        not x[0] and abs(x[5] - x[7]) > 1e-7 for x in s
                    ),
                    "switches": sum((x[4] >= cut) != (x[6] >= cut) for x in s),
                }
            )
    for k in range(4):
        for a, b in [
            ("string_flips", "raw"),
            ("stable_T4_shift", "stable_shift"),
            ("switches", "flips"),
        ]:
            assert sum(r[a] for r in flat[k::4]) == cuts[k][b]
    write("width_bands", flat)


def queues():
    z = ROOT / "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
    with zipfile.ZipFile(z) as f:
        mob = [
            json.loads(l)
            for l in gzip.decompress(
                f.read(
                    "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
                )
            ).splitlines()
        ]
    assert len(mob) == 15720
    for label, panel in [("reuse", "M519-PROSP")]:
        for a, b, t in [("rapid_v4", "rapid_v5", "45"), ("rapid_v5", "pp_v6", "5M")]:
            x, y = [
                {
                    v["field_id"]: v
                    for v in mob
                    if v["reader"] == k and v["suite"] == panel
                }
                for k in [a, b]
            ]
            assert x.keys() == y.keys() and len(x) == 750
            rows = []
            for i in sorted(x):
                u, v = x[i], y[i]
                assert u["cluster_id"] == v["cluster_id"]
                if u["pred_equiv_group"] != v["pred_equiv_group"]:
                    rows.append(
                        [
                            0,
                            u["is_correct"],
                            v["is_correct"],
                            u["native_conf"],
                            v["native_conf"],
                            u["h_opt_t4"],
                            v["h_opt_t4"],
                            np.nan,
                            np.nan,
                            u["h_opt_t2"] * (1 - v["h_opt_t2"]),
                            u["h_opt_t2"],
                        ]
                    )
            yield label + "_" + t, 0, rows
    data = lines(D / "width.jsonl")[96:]
    test = read(V / "test.json")
    doc = read(BASE / "doc_scores.json")
    groups = read(V / "scene_groups.json")[1]
    assert len(data) == len(test) == len(groups) == len(doc) == 1800
    scene = {g: i for i, g in enumerate(sorted(set(groups)))}
    assert (
        len(scene)
        == len({x["scene"] for x in doc})
        == len(set(zip(groups, [x["scene"] for x in doc])))
        == 1568
    )
    for i, (w, t, d) in enumerate(zip(data, test, doc)):
        assert i == t["i"] == d["unit"] and w[3][0][:3] == [
            int(p[0]) for p in t["pairs"]
        ]
        for r, e in zip(w[2], t["r"], strict=True):
            assert (
                r[2] == e["ok"]
                and abs(r[4] - e["conf"]) < 2e-6
                and ("t4" not in e or abs(r[5] - e["t4"]) < 1e-7)
            )
    for a, b, t, j in [
        (0, 1, "45", 0),
        (1, 2, "5S", 1),
        (1, 3, "5M", 2),
        (2, 3, "SM", 3),
        (3, 2, "MS", 3),
    ]:
        rows = []
        for w, g, r in zip(data, groups, test):
            u, v = w[2][a], w[2][b]
            if w[3][0][j]:
                rows.append(
                    [
                        scene[g],
                        u[2],
                        v[2],
                        u[4],
                        v[4],
                        u[5],
                        v[5],
                        r["r"][a]["entropy"],
                        np.nan,
                        np.nan,
                    ]
                )
            else:
                assert u[2] == v[2]
        yield "doc_" + t, 1568, rows
    fact = lines(F / "p0_factorial_records.jsonl")
    ids = {x: i for i, x in enumerate(sorted({r["physical_id"] for r in fact}))}
    assert len(ids) == 33 and set(Counter(r["physical_id"] for r in fact).values()) == {
        6
    }
    for t, old in [("SM", "small"), ("5M", "v5")]:
        for c in ["C00", "C01", "C10", "C11"]:
            rows = []
            for r in fact:
                x = r["conditions"][c]
                u, v = x["readers"][old], x["readers"]["medium"]
                pair = x["pairs"][old + "_to_medium"]
                assert pair["regression"] == u["ok"] * (1 - v["ok"])
                if pair["disagree"]:
                    rows.append(
                        [
                            ids[r["physical_id"]],
                            u["ok"],
                            v["ok"],
                            u["conf"],
                            v["conf"],
                            u["t4"],
                            v["t4"],
                            u["entropy"],
                            u["ocr_calls_extra"] + v["ocr_calls_extra"],
                            u["t2"] * (1 - v["t2"]),
                        ]
                    )
            yield "fact_" + t + "_" + c, 33, rows


def take(w, x, k, inclusive=False, strict=False):
    # Integer copies of each sampled row. Allocate the last tied group uniformly.
    ix = np.argsort(-x, kind="stable")
    z = w[:, ix]
    k = np.asarray(k)[:, None]
    before = np.cumsum(z, axis=1) - z
    if strict:
        chosen = np.minimum(z, np.maximum(k - before, 0))
    else:
        starts = np.r_[0, 1 + np.flatnonzero(np.diff(x[ix]))]
        size = np.add.reduceat(z, starts, axis=1)
        num = k - before[:, starts]
        f = (num > 0) if inclusive else np.clip(num / np.maximum(1, size), 0, 1)
        chosen = z * np.repeat(f, np.diff(np.r_[starts, len(ix)]), axis=1)
    return chosen[:, np.argsort(ix)]


def compute(arr, mult, k):
    _g, a, b, c, d, t, u, e, _q, t2 = arr[:, :10].T
    R = a * (1 - b)
    F = (1 - a) * b
    assert not (a * b).any()
    j = t * (1 - u)
    half = (mult.sum(1) + 1) // 2
    gate = take(mult, c, half, strict=True)
    short = take(mult, c, 2 * k, inclusive=True)
    chosen = {
        "J_CONF": take(mult, c * (1 - d), k),
        "OldConf": take(mult, c, k),
        "JointT4": take(mult, j, k),
        "Gate50": take(gate, j, k),
        "S19c": take(short, j, k),
    }
    if len(k) == 1:
        for name, x in [("Drop", c - d), ("LowEnt", -e), ("JointT2", t2)]:
            if np.isfinite(x).all():
                chosen[name] = take(mult, x, k)
    return R, F, chosen, gate, short


def bootstrap(name, ng, arr, k, draws):
    g = arr[:, 0].astype(int)
    stats = {}
    for i in range(0, len(draws), 200):
        w = draws[i : i + 200, g]
        n = w.sum(1)
        for mode, ks in [
            ("fixed", np.full_like(n, k)),
            ("pct20", np.maximum(1, np.rint(0.2 * n).astype(int))),
        ]:
            r, _, sel, _gate, _ = compute(arr, w, ks)
            events = w @ r
            ok = (events > 0) & (n >= ks) & ((n + 1) // 2 >= ks)
            for method, m in [
                ("Gate50", "OldConf"),
                ("Gate50", "JointT4"),
                ("Gate50", "S19c"),
                ("J_CONF", "OldConf"),
                ("J_CONF", "JointT4"),
            ]:
                dx = (sel[method] - sel[m]) @ r
                stats.setdefault((mode, method, m), []).extend(
                    (100 * dx[ok] / events[ok]).tolist()
                )
    result = []
    events = len(set(g[r == 1]))
    for (mode, method, m), samples in stats.items():
        lo, hi = np.quantile(samples, [0.025, 0.975])
        result.append(
            {
                "queue": name,
                "budget": mode,
                "method": method,
                "vs": m,
                "clusters": ng,
                "event_clusters": events,
                "valid": len(samples),
                "invalid": B - len(samples),
                "lo_pp": lo,
                "hi_pp": hi,
                "use": "exploratory" if events >= 10 else "sparse_diagnostic_only",
            }
        )
    return result


def main():
    import itertools

    OUT.mkdir(exist_ok=True)
    descriptive()
    draws = {
        n: np.random.default_rng(SEED + n)
        .multinomial(n, np.full(n, 1 / n), size=B)
        .astype(np.int32)
        for n in (1568, 33)
    }
    metrics = []
    pairs = []
    boot = []
    gates = []
    for name, ng, rows in queues():
        arr = np.asarray(rows, float)
        n = len(arr)
        k = round(n / 5)
        r, f, sel, half, short = compute(arr, np.ones((1, n), int), np.array([k]))
        if name.startswith("reuse"):
            for key, col in [("OldH_T2", 10), ("OldH_T4", 5)]:
                sel[key] = take(np.ones((1, n), int), arr[:, col], np.array([k]))
        R = int(r.sum())
        d = 1 - r - f
        assert (d >= 0).all() and R > 0
        c = arr[:, 3]
        m = (n + 1) // 2
        th = np.sort(-c)[m - 1]
        cut_tie = int((-c <= th).sum() > m)
        gates.append(
            {
                "queue": name,
                "Q": n,
                "R": R,
                "F": int(sum(f)),
                "D": int(sum(d)),
                "k": k,
                "kept": m,
                "dropped": int(R - half[0] @ r),
                "drop_pct": 100 * (R - half[0] @ r) / R,
                "screen_split": cut_tie,
                "s19c_kept": int(short.sum()),
                "s19c_dropped": int(R - short[0] @ r),
            }
        )
        cost = arr[:, 8]
        observed = np.isfinite(cost).all()
        if not observed:
            cost = np.full(n, 26)
        calls = {
            "OldH_T2": 7 * n,
            "OldH_T4": 13 * n,
            "Gate50": half[0] @ cost,
            "S19c": short[0] @ cost,
            "JointT4": sum(cost),
            "JointT2": 14 * n,
        }
        scores = {}
        for key, val in sel.items():
            w = val[0]
            assert np.isclose(w.sum(), k)
            hit = float(w @ r)
            incr = hit - sel["OldConf"][0] @ r
            reads = int(calls.get(key, 0))
            src = (
                "none"
                if not reads
                else ("cached_sum" if observed and key != "JointT2" else "ceiling")
            )
            scores[key] = hit
            metrics.append(
                {
                    "queue": name,
                    "method": key,
                    "Q": n,
                    "R": R,
                    "k": k,
                    "hits": hit,
                    "missed": R - hit,
                    "recall": hit / R,
                    "precision": hit / k,
                    "F_slots": w @ f,
                    "D_slots": w @ d,
                    "split_tie": int(np.any((w > 0) & (w < 1))),
                    "extra_calls": reads,
                    "kind": src,
                    "calls_per_hit": reads / hit if hit else None,
                    "calls_per_net_gain": reads / incr if incr > 0 else None,
                }
            )
        for a, b in itertools.combinations(sel, 2):
            x, y = sel[a][0], sel[b][0]
            both = (x * y) @ r
            assert np.isclose((x - y) @ r, (y - x) @ (f + d))
            pairs.append(
                {
                    "queue": name,
                    "A": a,
                    "B": b,
                    "k": k,
                    "R": R,
                    "both": both,
                    "A_only": x @ r - both,
                    "B_only": y @ r - both,
                    "neither": (1 - x) @ (r * (1 - y)),
                    "A_minus_B": (x - y) @ r,
                    "recall_pp": 100 * ((x - y) @ r) / R,
                    "F_B_minus_A": (y - x) @ f,
                    "D_B_minus_A": (y - x) @ d,
                }
            )
        if name in ("doc_SM", "doc_MS") or name.startswith("fact_") or name == "doc_5M":
            boot.extend(bootstrap(name, ng, arr, k, draws[ng]))
        print(
            name,
            n,
            R,
            k,
            "gate drops",
            gates[-1]["dropped"],
            "hits",
            scores,
            flush=True,
        )
    assert len(gates) == 15
    write("queues", gates)
    write("methods", metrics)
    write("overlap", pairs)
    write("bootstrap", boot)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
