"""G13.12 development prototype: role-competitive evidence features.

No correctness oracle, dataset access or training. Graph strengths are heuristic
support, not probabilities. None means unavailable, not a verified contradiction.
"""
from math import isfinite

FAMILIES = (("id_number", "personal_number"), ("dob", "expiry_date", "issue_date"))
TARGETS = ("id_number", "dob", "expiry_date")
ROLES = tuple(r for family in FAMILIES for r in family)


def _check(graph):
    if set(graph) != set(ROLES):
        raise ValueError("Explicit role availability required")
    for values in graph.values():
        if values is not None and any(not isinstance(v, str) or not v or
                not isinstance(w, (int, float)) or not isfinite(w) or not 0 < w <= 1
                for v, w in values.items()):
            raise ValueError("Invalid candidate graph")


def _rivals(role):
    return next(tuple(r for r in f if r != role) for f in FAMILIES if role in f)


def _value(pred):
    return pred.get("value") if pred.get("status") == "value" else None


def _gap(candidates, value):
    if candidates is None or value is None:
        return None
    return max(0.0, max((w for v, w in candidates.items() if v != value), default=0.0)
               - candidates.get(value, 0.0))


def local_features(graph, role, value):
    own = graph[role]
    rivals = [graph[r] for r in _rivals(role) if graph[r] is not None]
    return {
        "target_support": None if own is None or value is None else own.get(value, 0.0),
        "alternative_gap": _gap(own, value),
        "rival_gap": None if own is None or value is None or not rivals else
            max(0.0, max(g.get(value, 0.0) for g in rivals) - own.get(value, 0.0)),
        "candidate_count": None if own is None else len(own),
        "rival_anchors": len(rivals),
    }


def paired_role_features(first, second, predictions_a, predictions_b):
    """Symmetric pair features; local and generic features remain separate controls.

    Graph rows map canonical candidate values to positive support weights. None
    denotes no usable role anchor; {} denotes a present anchor with no candidate.
    The caller must verify physical-ID lineage before invoking this function.
    """
    _check(first)
    _check(second)
    result = {}
    for role in TARGETS:
        a, b = _value(predictions_a[role]), _value(predictions_b[role])
        x, y = first[role], second[role]
        row = {"first": local_features(first, role, a),
               "second": local_features(second, role, b),
               "agreement": None if a is None or b is None else a == b,
               "same_rival_gap": None, "shared_alternative_gap": None,
               "preference_reversal": None, "cross_support_first_in_second": None,
               "cross_support_second_in_first": None}
        if a is not None and b is not None and x is not None and y is not None:
            row["cross_support_first_in_second"] = y.get(a, 0.0)
            row["cross_support_second_in_first"] = x.get(b, 0.0)
            if a == b:
                rival_gaps = [min(first[q].get(a, 0.0) - x.get(a, 0.0),
                                  second[q].get(a, 0.0) - y.get(a, 0.0))
                              for q in _rivals(role)
                              if first[q] is not None and second[q] is not None]
                if rival_gaps:
                    row["same_rival_gap"] = max(0.0, max(rival_gaps))
                alts = (set(x) & set(y)) - {a}
                row["shared_alternative_gap"] = max(0.0, max((min(x[v] - x.get(a, 0.0),
                    y[v] - y.get(a, 0.0)) for v in alts), default=0.0))
            else:
                row["preference_reversal"] = max(0.0, min(x.get(a, 0.0) - x.get(b, 0.0),
                    y.get(b, 0.0) - y.get(a, 0.0)))
        result[role] = row
    return result


def fixed_budget(scores, errors, tie_keys, k):
    """Retrospective pair-level evaluation; never pass labels into risk scoring."""
    n = len(scores)
    if not (n == len(errors) == len(tie_keys) and 0 <= k <= n and
            len(set(tie_keys)) == n and all(isfinite(s) for s in scores) and
            all(e in (0, 1) for e in errors)):
        raise ValueError("Invalid fixed-budget inputs")
    order = sorted(range(n), key=lambda i: (-scores[i], tie_keys[i]))
    selected = set(order[:k])
    caught = sum(errors[i] for i in selected)
    total = sum(errors)
    return {"reviewed": k, "errors": total, "caught": caught,
            "recall": caught / total if total else None,
            "accepted_risk": (total - caught) / (n - k) if n > k else None}


def self_test():
    def graph(**kw):
        return {r: kw.get(r) for r in ROLES}
    def preds(v):
        return {r: {"status": "value", "value": v} if r == "id_number" else
                {"status": "missing"} for r in TARGETS}
    a = graph(id_number={"001": .2, "002": .9}, personal_number={"001": .8})
    b = graph(id_number={"001": .3, "002": .8}, personal_number={"001": .9})
    f = paired_role_features(a, b, preds("001"), preds("001"))["id_number"]
    assert f["agreement"] and abs(f["same_rival_gap"] - .6) < 1e-12
    assert abs(f["shared_alternative_gap"] - .5) < 1e-12
    rev = paired_role_features(b, a, preds("001"), preds("001"))["id_number"]
    assert rev["same_rival_gap"] == f["same_rival_gap"]
    assert rev["shared_alternative_gap"] == f["shared_alternative_gap"]
    c = graph(id_number={"001": .9}, personal_number={})
    d = graph(id_number={"002": .8}, personal_number={})
    assert paired_role_features(c, d, preds("001"), preds("002"))["id_number"]["preference_reversal"] == .8
    assert paired_role_features(a, graph(), preds("001"), preds("001"))["id_number"]["same_rival_gap"] is None
    assert paired_role_features(a, b, preds("002"), preds("002"))["id_number"]["same_rival_gap"] == 0
    assert fixed_budget([.9, .9, .1], [0, 1, 1], ["b", "a", "c"], 1)["caught"] == 1
    assert fixed_budget([.1], [0], ["a"], 0)["recall"] is None
    assert fixed_budget([.1], [1], ["a"], 1)["accepted_risk"] is None
    print("PASS: 8 synthetic assertions/groups; no empirical data used")


if __name__ == "__main__":
    self_test()
