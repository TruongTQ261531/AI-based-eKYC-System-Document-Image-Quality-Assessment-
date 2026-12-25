"""Nested, physical-ID development qualification of fixed-budget review rankings."""
from collections import Counter, defaultdict
import math
import time

import cv2
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

from .eac_mt_core import fixed_budget
from .eac_mt_pilot import INTERACTIONS, stable_hash


SEEDS = ("eac-mt-folds-v1", "eac-mt-folds-sensitivity-v1")
BUDGETS = (.10, .20, .30, .40, .50)
GRID = (("ridge", .05), ("ridge", .5), ("forest", 2), ("forest", 4))
FIXED = ("B0", "B1", "B2", "B3", "B4", "B5")
CONTROLS = FIXED + ("B6", "B7", "B8", "B9", "B10")
BASE_GROUPS = {
    "B6": ("standard/",),
    "B7": ("standard/", "literal/"),
    "B8": ("standard/", "role/"),
    "B9": ("standard/", "literal/", "role/", "generic/"),
    "B10": ("literal/", "role/", "generic/"),
}
FULL_GROUPS = (*BASE_GROUPS["B9"], "aligned/")
EXPERIMENTS = (
    ("B6", "features", BASE_GROUPS["B6"], None, GRID),
    ("B7", "features", BASE_GROUPS["B7"], None, GRID),
    ("B8", "features", BASE_GROUPS["B8"], None, GRID),
    ("B9", "features", BASE_GROUPS["B9"], None, GRID),
    ("B10", "features", BASE_GROUPS["B10"], None, GRID),
    ("full", "features", FULL_GROUPS, None, GRID),
    *(("drop_" + k, "features", FULL_GROUPS, k, GRID) for k in INTERACTIONS),
    ("role_label_shuffle", "shuffled", FULL_GROUPS, None, GRID),
    ("spatial_mrz_exclusion_B9", "isolated", BASE_GROUPS["B9"], None, GRID),
    ("spatial_mrz_exclusion_full", "isolated", FULL_GROUPS, None, GRID),
    ("B9_ridge_only", "features", BASE_GROUPS["B9"], None, GRID[:2]),
    ("full_ridge_only", "features", FULL_GROUPS, None, GRID[:2]),
    ("B9_forest_only", "features", BASE_GROUPS["B9"], None, GRID[2:]),
    ("full_forest_only", "features", FULL_GROUPS, None, GRID[2:]),
)


def make_folds(rows, seed):
    """Each historical type has five IDs across panels. Keep an ID in one bin."""
    strata = defaultdict(list)
    for i, row in enumerate(rows):
        strata[row["kind"]].append(i)
    assignment = np.full(len(rows), -1, dtype=int)
    for kind, members in strata.items():
        if len(members) != 5 or len({rows[i]["id"] for i in members}) != 5:
            raise ValueError("Expected five unique physical IDs per type")
        offset = int(stable_hash(seed + "/" + kind)[:8], 16) % 5
        ordered = sorted(members, key=lambda i: (rows[i]["panel"], stable_hash(seed + "/" + rows[i]["id"])))
        for j, index in enumerate(ordered):
            assignment[index] = (offset + j) % 5
    return assignment


def conventional(rows):
    fixed = {name: [] for name in (*FIXED, "selected_line2")}
    for r in rows:
        f = r["features"]
        status = sum(v for k, v in f.items() if k.startswith("standard/") and
                     k.rsplit("/", 1)[-1] in ("missing", "abstained", "malformed"))
        differences = sum(bool(v) for k, v in f.items() if k.endswith("_disagreement"))
        line2 = f["standard/line2_fail/max"]
        schema = f["standard/schema_fail/max"]
        for name, value in zip(
            fixed,
            (int(stable_hash("random/eac-mt-v1/" + r["id"])[:13], 16),
             f["standard/quality_fail/max"], f["standard/confidence_risk/max"],
             7 * schema + status + int(line2 is True), differences,
             int(f["standard/combined_fail/max"] or line2 is True),
             .5 if line2 is None else int(line2)),
        ):
            fixed[name].append(value)
    return {k: np.asarray(v, dtype=float) for k, v in fixed.items()}


def design_matrix(rows, spec):
    _, view, groups, omitted, _ = spec
    names = sorted(k for k in rows[0][view] if k.startswith(groups)
                   and (omitted is None or not k.endswith("/" + omitted) or not k.startswith("aligned/")))
    values = np.asarray([[r[view][k] for k in names] for r in rows], dtype=float)
    return values, names


def preprocess(train, target):
    mask = np.isfinite(train)
    counts = mask.sum(axis=0)
    sums = np.where(mask, train, 0).sum(axis=0)
    center = sums / np.maximum(counts, 1)
    sd = np.sqrt(np.where(mask, (train - center) ** 2, 0).sum(axis=0) / np.maximum(counts, 1))
    sd[sd < 1e-12] = 1

    def encode(array):
        missing = ~np.isfinite(array)
        scaled = np.where(missing, 0, (array - center) / sd)
        return np.column_stack((scaled, missing))

    return encode(train), encode(target)


def logistic(x, y, penalty, monotone=False):
    x = np.column_stack((np.ones(len(x)), x))
    weights = np.full(x.shape[1], penalty)
    weights[0] = 1e-3

    def objective(beta):
        pred = x @ beta
        loss = np.mean(np.logaddexp(0, pred) - y * pred) + .5 * np.sum(weights * beta ** 2)
        grad = x.T @ (expit(pred) - y) / len(y) + weights * beta
        return loss, grad

    bounds = [(None, None), (0, 4)] if monotone else None
    fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B", bounds=bounds)
    if not fit.success:
        raise RuntimeError("Development logistic fit did not converge")
    return fit.x


def raw_rank(train, expected, other, setting, seed):
    if np.all(expected == expected[0]):
        return np.full(len(other), logit((expected.sum() + .5) / (len(expected) + 1)))
    x, target = preprocess(train, other)
    family, param = setting
    if family == "ridge":
        beta = logistic(x, expected, param)
        return beta[0] + target @ beta[1:]
    cv2.setRNGSeed(seed)
    tree = cv2.ml.RTrees_create()
    tree.setMaxDepth(param)
    tree.setMinSampleCount(4)
    tree.setActiveVarCount(min(8, x.shape[1]))
    tree.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER, 96, 0))
    if not tree.train(x.astype(np.float32), cv2.ml.ROW_SAMPLE, expected.astype(np.int32)):
        raise RuntimeError("Development forest fit failed")
    votes = tree.getVotes(target.astype(np.float32), 0)
    pos, = np.flatnonzero(votes[0] == 1)
    return logit((votes[1:, pos] + .5) / (votes[1:].sum(axis=1) + 1))


def order(scores, ties):
    return np.lexsort((ties, -scores))


def calibrate(scores, labels, test):
    """A monotone Platt fit on a disjoint, never selected-on calibration bin."""
    beta = logistic(scores[:, None], labels, .1, monotone=True)
    return expit(beta[0] + beta[1] * test), float(beta[1])


def run_nested(rows, seed, matrices, fixed):
    folds = make_folds(rows, seed)
    y = np.asarray([r["error"] for r in rows], dtype=int)
    tie = np.asarray([stable_hash("review-tie-v1/" + r["id"]) for r in rows])
    scores = dict(fixed)
    scores.update({s[0]: np.zeros(len(rows)) for s in EXPERIMENTS})
    scores["strongest_selected_control"] = np.zeros(len(rows))
    tuning = []
    for outer in range(5):
        calibration_bin = (outer + 1) % 5
        calibration = folds == calibration_bin
        test = folds == outer
        train = ~(test | calibration)
        choice = {}
        for name, rank in fixed.items():
            if name not in CONTROLS:
                continue
            caught = 0
            for inner in (j for j in range(5) if j not in (outer, calibration_bin)):
                validation = folds == inner
                k = int(.30 * validation.sum())
                caught += int(y[validation][order(rank[validation], tie[validation])[:k]].sum())
            choice[name] = {"inner_caught": caught}
        predictions = {}
        for name, _, _, _, candidates in EXPERIMENTS:
            x = matrices[name]
            history = []
            for candidate in candidates:
                caught = 0
                for inner in (j for j in range(5) if j not in (outer, calibration_bin)):
                    validation = folds == inner
                    fitted = train & ~validation
                    k = int(.30 * validation.sum())
                    rank = raw_rank(x[fitted], y[fitted], x[validation], candidate, 901 + 5 * outer + inner)
                    caught += int(y[validation][order(rank, tie[validation])[:k]].sum())
                history.append(caught)
            winner = max(range(len(history)), key=history.__getitem__)
            chosen = candidates[winner]
            both = np.concatenate((x[calibration], x[test]))
            rank = raw_rank(x[train], y[train], both, chosen, 991 + outer)
            prediction, slope = calibrate(rank[:calibration.sum()], y[calibration], rank[calibration.sum():])
            scores[name][test] = prediction
            predictions[name] = prediction
            choice[name] = {"grid": {f"{method}/{value}": score for (method, value), score in zip(candidates, history)},
                            "chosen": list(chosen), "inner_caught": history[winner], "calibration_slope": slope}
        strongest = max(CONTROLS, key=lambda name: choice[name]["inner_caught"])
        if strongest in fixed:
            # Use a disjoint calibration bin also when the selected family is fixed.
            cal_rank, eval_rank = fixed[strongest][calibration], fixed[strongest][test]
            scale = max(float(cal_rank.std()), 1.0)
            mean = float(cal_rank.mean())
            prediction, slope = calibrate((cal_rank - mean) / scale, y[calibration], (eval_rank - mean) / scale)
            choice[strongest]["selected_calibration_slope"] = slope
        else:
            prediction = predictions[strongest]
        scores["strongest_selected_control"][test] = prediction
        tuning.append(dict(outer_fold=outer, calibration_fold=calibration_bin, fit_ids=int(train.sum()),
                           fitting_positive=int(y[train].sum()), calibration_ids=int(calibration.sum()),
                           calibration_positive=int(y[calibration].sum()), evaluation_ids=int(test.sum()),
                           evaluation_positive=int(y[test].sum()), choices=choice, strongest_selected=strongest,
                           evaluation_id_set_sha256=stable_hash("\n".join(sorted(r["id"] for r, keep in zip(rows, test) if keep)))))
    return scores, y, tie, tuning


def arm_matrices(rows):
    return {spec[0]: design_matrix(rows, spec)[0] for spec in EXPERIMENTS}


def tied_expected(scores, y, k):
    if not k:
        return 0.0
    cut = np.sort(scores)[-k]
    above, at = scores > cut, scores == cut
    return float(y[above].sum() + (k - above.sum()) * y[at].mean())


def aurc(scores, y):
    total = cumulative = kept = 0.0
    # Accepted coverage grows from the lowest-risk pairs toward the highest.
    for score in sorted(set(scores)):
        indices = scores == score
        count, mean_error = indices.sum(), y[indices].mean()
        for i in range(1, count + 1):
            total += (cumulative + i * mean_error) / (kept + i)
        cumulative += count * mean_error
        kept += count
    return total / len(y)


def evaluate(scores, y, ties, rows):
    estimates = {}
    for frac in BUDGETS:
        k = math.floor(frac * len(y))
        ids = order(scores, ties)[:k]
        item = fixed_budget(scores.tolist(), y.tolist(), ties.tolist(), k)
        estimates[str(frac)] = {**item, "accepted": len(y) - k, "unreviewed_errors": int(y.sum()) - item["caught"],
                                "review_precision": item["caught"] / k if k else None,
                                "expected_caught_uniform_cutoff_ties": tied_expected(scores, y, k),
                                "wrong_value_pairs_caught": sum(rows[i]["wrong"] for i in ids),
                                "eligible_nonvalue_pairs_caught": sum(rows[i]["nonvalue"] for i in ids),
                                "harmful_pairs_caught": sum(rows[i]["harmful"] for i in ids),
                                "accepted_wrong_value_pairs_caught": sum(rows[i]["wrong_accepted"] for i in ids)}
    return {"budgets": estimates, "pair_aurc": aurc(scores, y)}


def contrasts(candidate, baseline, y, ties, rows, draws=4000):
    k = math.floor(.30 * len(y))
    review, prior = [set(order(s, ties)[:k]) for s in (candidate, baseline)]
    gained, lost = review - prior, prior - review
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row["kind"]].append(i)
    rng = np.random.default_rng(45920)
    simulated = np.concatenate([rng.choice(ids, size=(draws, len(ids))) for ids in groups.values()], axis=1)
    effects, risks, tie_effects = [], [], []
    for idx in simulated:
        repeat_y = y[idx]
        if not repeat_y.sum():
            continue
        caught = [repeat_y[np.lexsort((np.arange(len(idx)), ties[idx], -s[idx]))[:k]].sum()
                  for s in (candidate, baseline)]
        change = int(caught[0] - caught[1])
        effects.append(change / repeat_y.sum())
        risks.append(-change / (len(idx) - k))
        tie_effects.append((tied_expected(candidate[idx], repeat_y, k) - tied_expected(baseline[idx], repeat_y, k))
                           / repeat_y.sum())
    add, drop = int(sum(y[i] for i in gained)), int(sum(y[i] for i in lost))
    return dict(
        added_error_pairs=add, lost_error_pairs=drop, review_membership_changes=len(gained),
        recall_difference=(add - drop) / y.sum(), accepted_risk_difference=(drop - add) / (len(y) - k),
        recall_difference_conditional_95=np.percentile(effects, [2.5, 97.5]).tolist(),
        accepted_risk_difference_conditional_95=np.percentile(risks, [2.5, 97.5]).tolist(),
        tie_randomized_recall_difference=(tied_expected(candidate, y, k)-tied_expected(baseline, y, k))/y.sum(),
        tie_randomized_recall_difference_conditional_95=np.percentile(tie_effects, [2.5, 97.5]).tolist(),
        changed_errors_by_type={kind: {"added": int(sum(y[i] for i in gained if rows[i]["kind"] == kind)),
                                      "lost": int(sum(y[i] for i in lost if rows[i]["kind"] == kind))}
                                for kind in groups},
        gained_wrong_values=sum(rows[i]["wrong"] for i in gained), lost_wrong_values=sum(rows[i]["wrong"] for i in lost),
        gained_nonvalues=sum(rows[i]["nonvalue"] for i in gained), lost_nonvalues=sum(rows[i]["nonvalue"] for i in lost),
        gained_harmful=sum(rows[i]["harmful"] for i in gained), lost_harmful=sum(rows[i]["harmful"] for i in lost),
        bootstrap_draws=len(effects),
    )


def arm_evaluation(rows):
    x, fixed = arm_matrices(rows), conventional(rows)
    record = {}
    for seed in SEEDS:
        started = time.perf_counter()
        scores, y, ties, tuning = run_nested(rows, seed, x, fixed)
        comparisons = (("full", "B9"), ("full", "strongest_selected_control"),
                       ("full_ridge_only", "B9_ridge_only"), ("full_forest_only", "B9_forest_only"),
                       ("spatial_mrz_exclusion_full", "spatial_mrz_exclusion_B9"))
        primary = {a + "_vs_" + b: contrasts(scores[a], scores[b], y, ties, rows) for a, b in comparisons}
        secondary = {}
        subsets = {
            "no_visible_nonvalue_pair": [i for i, r in enumerate(rows) if not r["visible_nonvalue"]],
            "both_common_gates_accepted": [i for i, r in enumerate(rows) if r["both_gate_accepted"]],
            "russian_internal_passport": [i for i, r in enumerate(rows) if r["kind"] == "rus_internalpassport"],
            "other_document_types": [i for i, r in enumerate(rows) if r["kind"] != "rus_internalpassport"],
            **{p: [i for i, r in enumerate(rows) if r["panel"] == p] for p in ("pilot20", "dev30")},
        }
        for key, idx in subsets.items():
            item = {"ids": len(idx), "errors": int(y[idx].sum())}
            n = math.floor(.3 * len(idx))
            if n:
                item.update({name: fixed_budget(scores[name][idx].tolist(), y[idx].tolist(),
                                              ties[idx].tolist(), n)
                             for name in ("B9", "full", "strongest_selected_control")})
            secondary[key] = item
        record[seed] = dict(
            model_tuning=tuning, seconds=time.perf_counter() - started,
            policies={name: evaluate(rank, y, ties, rows) for name, rank in scores.items()},
            contrasts=primary, secondary=secondary,
            random_expected_caught_30=float(y.sum() * math.floor(.3*len(y))/len(y)),
        )
    counts = Counter()
    for row in rows:
        for name in ("error", "wrong", "nonvalue", "harmful", "wrong_accepted", "visible_nonvalue", "both_gate_accepted"):
            counts[name] += row[name]
    return dict(physical_ids=len(rows), endpoints=dict(counts), runs=record,
                feature_set_sizes={k: v.shape[1] for k, v in x.items()})
