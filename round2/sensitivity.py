"""Aggregate accounting, planning calculations and cluster sensitivity checks."""

from audit import BASE, ROOT, D, gzip, json, lines, np, read, write, zipfile
from ledger import table
from scipy.optimize import brentq
from scipy.stats import binom, fisher_exact, hypergeom, norm, t


def power(n, p, delta):
    # Two-sided exact conditional binomial rejection, averaged over discordances
    d = 2 * p + delta
    m, k = np.indices((n + 1, n + 1))
    reject = (k <= m) & (2 * binom.cdf(np.minimum(k, m - k), m, 0.5) < 0.05)
    return (binom.pmf(m, n, d) * binom.pmf(k, m, p / d) * reject).sum()


def margins():
    root = ROOT / "research/evidence_contract/g13"
    pol = read(root / "extension/se_testing/se08r_aggregate.json")["policies"]
    enrolled = read(root / "confirmatory_lock.json")["enrollment"]["ids_by_type"]
    assert len(enrolled) == 10 and set(enrolled.values()) == {36}
    rows = []
    for policy in ["none", "common", "common_presence"]:
        z = pol[policy]["same_target_cutoff_transfer_vs_requalified"]
        w = z["joint"]
        err = w["accept_error_to_reject_error"]
        good = w["accept_correct_to_reject_correct"]
        assert err + good == z["movements"]["admission_changed"]
        rows.append(
            {
                "policy": policy,
                "errors": err,
                "correct": good,
                "risk": err / (err + good),
                "correct_per_error": good / err,
            }
        )
        if policy == "none":
            bad = z["event_detail"]["marginal_error"]["by_type"]
            names = ["est_id", "rus_internalpassport"]
            a = sum(bad[g] for g in names)
            n = 2 * sum(enrolled[g] for g in names)
            typ = [[a, n - a], [err - a, 2 * sum(enrolled.values()) - n - err + a]]
    write("marginal", rows)
    m, o = table("mrz")[:2]
    fields = [[int(x["R"]), int(x["Q"]) - int(x["R"])] for x in [m, o]]
    out = []
    for name, z in [("posthoc_types", typ), ("mrz", fields)]:
        (a, b), (c, d) = z
        odds, p = fisher_exact(z)
        out.append(
            {
                "comparison": name,
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "OR": odds,
                "naive_fisher_p": format(p, ".9g"),
                "inference": "none_unclustered",
            }
        )
    write("descriptive_odds", out)
    N, n = [int(table("mrz")[5][key]) for key in ["Q", "R"]]
    k = round(N / 5)
    law = hypergeom(N, n, k)
    lo, hi = law.interval(0.95)
    write(
        "planning",
        [
            {
                "Q": N,
                "R": n,
                "k": k,
                "random_mean": law.mean(),
                "lo": lo,
                "hi": hi,
                "p01": p,
                "power20": power(n, p, 0.2),
                "mde80": brentq(lambda d, p=p: power(n, p, d) - 0.8, 0, 0.999 - 2 * p),
            }
            for p in [0.05, 0.12, 0.2]
        ],
    )


def icc(g, y):
    _, ix, s = np.unique(g, return_inverse=True, return_counts=True)
    G = len(s)
    n = len(y)
    mu = np.bincount(ix, weights=y) / s
    msb = s @ ((mu - y.mean()) ** 2) / (G - 1)
    msw = np.sum((y - mu[ix]) ** 2) / (n - G)
    n0 = (n - s @ s / n) / (G - 1)
    return {
        "n": n,
        "groups": G,
        "repeated": sum(s > 1),
        "events": sum(y),
        "n0": n0,
        "MSB": msb,
        "MSW": msw,
        "icc": (msb - msw) / (msb + (n0 - 1) * msw),
    }


def incidence():
    data = lines(D / "width.jsonl")[96:]
    meta = read(BASE / "doc_scores.json")
    out = []
    for name, a, b in [("SM", 2, 3), ("MS", 3, 2)]:
        y = np.array([int(x[2][a][2] and not x[2][b][2]) for x in data])
        for key in ["scene", "template"]:
            g = np.array([v[key] for v in meta])
            assert len(set(g)) == {"scene": 1568, "template": 9}[key]
            out.append(dict(direction=name, level=key, **icc(g, y)))
    write("incidence", out)


def roc():
    z = ROOT / "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
    with zipfile.ZipFile(z) as f:
        data = map(
            json.loads,
            gzip.decompress(
                f.read(
                    "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
                )
            ).splitlines(),
        )
        sub = [
            r
            for r in data
            if r["reader"] == "pp_v6" and r["suite"] == "M20-ALL" and r["in_m20_shared"]
        ]
    y = np.array([v["is_correct"] for v in sub], bool)
    groups, ix = np.unique([v["cluster_id"] for v in sub], return_inverse=True)
    I = len(groups)
    assert (len(y), I, sum(~y)) == (1492, 319, 18)

    def h(key):
        x = np.array([v[key] for v in sub])
        return (x[y, None] > x[~y]) + 0.5 * (x[y, None] == x[~y])

    mat = h("h_opt_t4") - h("native_conf")
    theta = mat.mean()

    def units(sel, axis):
        count = len(set(ix[sel]))
        val = (
            np.bincount(ix[sel], weights=mat.mean(axis) - theta, minlength=I)
            / sel.sum()
        )
        assert abs(val.sum()) < 1e-12
        return count, val

    P, u = units(y, 1)
    N, v = units(~y, 0)
    assert N == 14 and round(theta * 100, 2) == -22.73
    vp = P / (P - 1) * (u @ u)
    vn = N / (N - 1) * (v @ v)
    cross = 2 * I / (I - 1) * (u @ v)
    se = np.sqrt(vp + vn + cross)
    write(
        "roc",
        [
            {
                "n": len(y),
                "IDs": I,
                "correct_IDs": P,
                "error_IDs": N,
                "difference": theta,
                "v_pos": vp,
                "v_neg": vn,
                "cross": cross,
                "se": se,
                "stat": theta / se,
                "df": N - 1,
                "raw_t": 2 * t.sf(abs(theta / se), N - 1),
                "raw_z": 2 * norm.sf(abs(theta / se)),
            }
        ],
    )


if __name__ == "__main__":
    margins()
    incidence()
    roc()
