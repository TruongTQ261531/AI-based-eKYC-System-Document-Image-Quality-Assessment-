"""Cache-only paired gate qualification on the two frozen development panels."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json

import numpy as np

from .eval_cached_recovery import build_rows_for_mode
from .qualification import HERE, PANELS, ROOT, digest, observed_rows, records
from .run_dev_pilot import score_mode_rows
from .run_modular import LOCK, READER
from .score import MODALITIES, category, judge, rate


ARMS = ("rapid-v5", "pp-v6-medium")
GATES = ("quality", "schema", "combined", "td3_retrospective")
FOLD_SEEDS = ("gate-transfer-20261211-v1", "gate-transfer-20261211-sensitivity")
DRAW_COUNT = 6000


@dataclass(frozen=True)
class Capture:
    identity: str
    kind: str
    panel: str
    modality: str
    fields: dict
    field_relations: tuple
    scores: tuple
    gates: dict

    def errors(self):
        return tuple(any(states[i] != "correct" for states in self.fields.values()) for i in range(2))


def stable_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def join(before, after, panel):
    captures = []
    for a, b in zip(before, after, strict=True):
        if any(a[k] != b[k] for k in ("physical_document_id", "document_type", "fields")):
            raise ValueError("Different paired scoring rosters")
        for mode in MODALITIES:
            x, y = a[mode], b[mode]
            states = {k: tuple(judge(c["predictions"][k], spec) for c in (x, y))
                      for k, spec in a["fields"].items()}
            if x["gates"].keys() != y["gates"].keys():
                raise ValueError("Gate names differ between paired captures")
            captures.append(Capture(
                a["physical_document_id"], a["document_type"], panel, mode,
                {k: (v[0][0], v[1][0]) for k, v in states.items()},
                tuple(category(*v).replace("scan_", "before_").replace("photo_", "after_")
                      for v in states.values()),
                (x["confidence"], y["confidence"]),
                {k: (x["gates"][k], y["gates"][k]) for k in x["gates"]},
            ))
    return captures


class Bootstrap:
    """One common resample of whole physical IDs for all paired ratio estimates."""
    def __init__(self, rows, draws=DRAW_COUNT):
        ids = sorted({r.identity for r in rows})
        index = {doc: i for i, doc in enumerate(ids)}
        strata = defaultdict(set)
        for row in rows:
            strata[row.kind].add(index[row.identity])
        self.indices = np.asarray([index[r.identity] for r in rows])
        self.weights = np.zeros((draws, len(ids)), dtype=np.int16)
        rng = np.random.default_rng(20261211)
        for _, group in sorted(strata.items()):
            members = sorted(group)
            self.weights[:, members] = rng.multinomial(
                len(members), np.full(len(members), 1 / len(members)), size=draws)

    def paired(self, contributions):
        x = np.asarray(contributions, dtype=np.int32)
        clusters = np.zeros((self.weights.shape[1], 4), dtype=np.int32)
        np.add.at(clusters, self.indices, x)
        left, ld, right, rd = clusters.sum(axis=0)
        point = (float(right / rd - left / ld)) if ld and rd else None
        a, ad, b, bd = (self.weights @ clusters).T
        ok = (ad > 0) & (bd > 0)
        values = b[ok] / bd[ok] - a[ok] / ad[ok]
        return {"difference": point, "descriptive_95": np.percentile(values, [2.5, 97.5]).tolist()
                if len(values) else None, "valid_draws": int(ok.sum())}


def binary_transitions(events):
    counts = Counter(events)
    return {a + "_to_" + b: counts[(x, y)]
            for x, a in ((False, "correct"), (True, "error"))
            for y, b in ((False, "correct"), (True, "error"))}


def accuracy_from(table):
    total = sum(table.values())
    return {"before": rate(table["correct_to_correct"] + table["correct_to_error"], total),
            "after": rate(table["correct_to_correct"] + table["error_to_correct"], total),
            "regression_from_correct": rate(table["correct_to_error"],
                                            table["correct_to_correct"] + table["correct_to_error"]),
            "recovery_from_error": rate(table["error_to_correct"],
                                       table["error_to_correct"] + table["error_to_error"])}


def component_summary(rows, bootstrap=None):
    fields = [states for row in rows for states in row.fields.values()]
    exact = Counter(fields)
    field = binary_transitions(tuple(s != "correct" for s in pair) for pair in fields)
    capture = binary_transitions(row.errors() for row in rows)
    ids = defaultdict(list)
    for row in rows:
        ids[row.identity].append(row.errors())
    doc = binary_transitions(tuple(any(flags) for flags in zip(*captures)) for captures in ids.values())
    result = {
        "field": field, "field_accuracy": accuracy_from(field),
        "capture": capture, "all_eligible_fields_correct_by_capture": accuracy_from(capture),
        "document": doc, "all_eligible_fields_correct_by_physical_id": accuracy_from(doc),
        "field_state_joint": {f"{a}_to_{b}": n for (a, b), n in sorted(exact.items())},
        "field_state_before": dict(Counter(a for a, _ in fields)),
        "field_state_after": dict(Counter(b for _, b in fields)),
        "paired_field_relations": dict(Counter(f for r in rows for f in r.field_relations)),
        "field_roles": {},
    }
    for role in sorted({k for r in rows for k in r.fields}):
        table = binary_transitions(tuple(s != "correct" for s in r.fields[role]) for r in rows if role in r.fields)
        result["field_roles"][role] = {"transitions": table, **accuracy_from(table)}
    if bootstrap:
        field_values = [[sum(p[i] == "correct" for p in r.fields.values()) if j == 0 else len(r.fields)
                         for i in range(2) for j in range(2)] for r in rows]
        cap_values = [[not r.errors()[0], 1, not r.errors()[1], 1] for r in rows]
        doc_flags = {key: tuple(not any(flags) for flags in zip(*pairs)) for key, pairs in ids.items()}
        seen = set()
        doc_values = []
        for r in rows:
            if r.identity in seen:
                doc_values.append([0, 0, 0, 0])
            else:
                a, b = doc_flags[r.identity]
                doc_values.append([a, 1, b, 1])
                seen.add(r.identity)
        result["paired_accuracy_differences"] = {
            k: bootstrap.paired(v) for k, v in (("field", field_values), ("capture", cap_values), ("physical_id", doc_values))
        }
    return result


def gate_statistics(applicable, acceptances, errors):
    decisions = [(a, e) for ok, a, e in zip(applicable, acceptances, errors, strict=True) if ok]
    size = len(decisions)
    covered = sum(a for a, _ in decisions)
    bad = sum(e for _, e in decisions)
    harmed = sum(a and e for a, e in decisions)
    return dict(coverage=rate(covered, size), accepted_risk=rate(harmed, covered),
                error_conditioned_false_pass=rate(harmed, bad), harmful_prevalence=rate(harmed, size),
                unknown_or_outside_common_scope=len(applicable) - size)


def joint_gate(rows, decisions, *, target_only=False, bootstrap=None):
    """Common-scope joint table. Decisions are supplied independently of outcomes."""
    if len(rows) != len(decisions):
        raise ValueError("Gate decisions do not cover the scoring roster")
    errors = [(r.errors()[1], r.errors()[1]) if target_only else r.errors() for r in rows]
    applicability = tuple(a is not None and b is not None for a, b in decisions)
    summary = {label: gate_statistics(applicability, [d[i] for d in decisions], [e[i] for e in errors])
               for i, label in enumerate(("before", "after"))}
    joint, movements, categories = Counter(), Counter(), Counter()
    metrics = defaultdict(list)
    for r, d, e, valid in zip(rows, decisions, errors, applicability, strict=True):
        for name, denom in (("coverage", (1, 1)), ("accepted_risk", d),
                            ("error_conditioned_false_pass", e), ("harmful_prevalence", (1, 1))):
            metrics[name].append([int(bool(d[i] and (True if name == "coverage" else e[i]) and valid)) if j == 0
                                  else int(bool(denom[i] and valid)) for i in range(2) for j in range(2)])
        if not valid:
            continue
        labels = [("accept_" if a else "reject_") + ("error" if err else "correct") for a, err in zip(d, e)]
        joint["_to_".join(labels)] += 1
        movement_keys = {
            "admission_stable": d[0] == d[1],
            "admission_changed": d[0] != d[1],
            "stable_accept_correct_to_error": all(d) and e == (False, True),
            "stable_accept_error_to_correct": all(d) and e == (True, False),
            "admission_changed_correctness_stable": d[0] != d[1] and e[0] == e[1],
            "admission_changed_correctness_stable_error": d[0] != d[1] and all(e),
            "admission_and_correctness_changed": d[0] != d[1] and e[0] != e[1],
            "newly_accepted": not d[0] and d[1],
            "newly_rejected": d[0] and not d[1],
            "newly_harmful": not (d[0] and e[0]) and d[1] and e[1],
            "resolved_harmful": d[0] and e[0] and not (d[1] and e[1]),
            "persistent_harmful": all(d) and all(e),
            "capture_regression": e == (False, True),
            "capture_regression_passed_both": e == (False, True) and all(d),
            "capture_regression_passed_target": e == (False, True) and d[1],
        }
        movements.update({key: int(bool(value)) for key, value in movement_keys.items()})
        for states in r.fields.values():
            if states[0] == "correct" and states[1] != "correct" and not target_only:
                movements["field_regressions"] += 1
                movements["field_regressions_passed_both"] += all(d)
                movements["field_regressions_passed_target"] += d[1]
        for i, label in enumerate(("before", "after")):
            if d[i] and e[i]:
                states = [p[1 if target_only else i] for p in r.fields.values()]
                categories[label + ("/wrong_value_capture" if "wrong_value" in states else "/nonvalue_only_capture")] += 1
                categories.update(label + "/field_" + s for s in states if s != "correct")
    result = dict(summary, common_eligible=sum(applicability),
                  decision_availability=dict(before_available=sum(a is not None for a, _ in decisions),
                                             after_available=sum(b is not None for _, b in decisions)),
                  joint=dict(joint), movements=dict(movements), accepted_error_composition=dict(categories))
    if bootstrap:
        result["paired_differences"] = {k: bootstrap.paired(v) for k, v in metrics.items()}
    return result


def stratify(rows):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        for group in ("modality/" + r.modality, "type/" + r.kind, "panel/" + r.panel):
            groups[group].append(i)
    return dict(sorted(groups.items()))


def gate_analysis(rows, pairs, bootstrap, strata=None, *, target_only=False):
    result = joint_gate(rows, pairs, target_only=target_only, bootstrap=bootstrap)
    if strata is not None:
        result["strata"] = {group: joint_gate([rows[i] for i in idx], [pairs[i] for i in idx], target_only=target_only)
                            for group, idx in strata.items()}
    return result


def scan_photo(rows):
    pairs = defaultdict(dict)
    for r in rows:
        pairs[r.identity][r.modality] = r
    boot = Bootstrap(rows)
    output = {}
    for i, arm in enumerate(ARMS):
        paired_fields, docs, contributions = [], [], {}
        for identity, caps in pairs.items():
            scan, photo = (caps[m] for m in MODALITIES)
            if scan.fields.keys() != photo.fields.keys():
                raise ValueError("Field eligibility differs across modalities")
            states = [(scan.fields[k][i] != "correct", photo.fields[k][i] != "correct") for k in scan.fields]
            paired_fields.extend(states)
            docs.append((scan.errors()[i], photo.errors()[i]))
            contributions[identity] = [sum(not x for x, _ in states), len(states),
                                       sum(not y for _, y in states), len(states)]
        f, d = binary_transitions(paired_fields), binary_transitions(docs)
        output[arm] = dict(field=f, field_accuracy=accuracy_from(f), capture=d, capture_accuracy=accuracy_from(d),
                           accuracy_photo_minus_scan=boot.paired([
                               contributions[r.identity] if r.modality == "scan" else [0, 0, 0, 0] for r in rows]))
    return output


def fold_assignment(rows, seed):
    strata = defaultdict(set)
    for r in rows:
        strata[r.kind].add(r.identity)
    return {identity: i % 5 for kind in sorted(strata)
            for i, identity in enumerate(sorted(strata[kind], key=lambda p: stable_hash(seed + "/" + p)))}


def select_threshold(values, *, errors=None, min_accepted=20):
    """Select a whole-tie threshold on calibration scores, optionally using calibration GT."""
    if not values or (errors is not None and len(errors) != len(values)):
        raise ValueError("Invalid threshold calibration input")
    candidates = []
    for cutoff in sorted(set(values), reverse=True):
        selected = [j for j, score in enumerate(values) if score >= cutoff]
        harm = sum(errors[j] for j in selected) if errors is not None else None
        if errors is None or (len(selected) >= min_accepted and 10 * harm <= len(selected)):
            candidates.append((cutoff, len(selected), harm))
    if not candidates:
        return {"cutoff": None, "accepted": 0, "errors": 0}
    if errors is None:
        cutoff, n, harm = min(candidates, key=lambda c: (abs(5 * c[1] - 4 * len(values)), c[1]))
    else:
        cutoff, n, harm = max(candidates, key=lambda c: c[1])
    return {"cutoff": cutoff, "accepted": n, "errors": harm}


def accept(score, threshold):
    return threshold is not None and score >= threshold


def budget_indices(rows, indices, arm, percentage):
    def key(i):
        r = rows[i]
        return -r.scores[arm], stable_hash("gate-transfer-budget-v1/" + r.identity + "/" + r.modality)
    return set(sorted(indices, key=key)[:len(indices)*percentage//100])


def confidence_analysis(rows, bootstrap):
    if any(s is None or not np.isfinite(s) for r in rows for s in r.scores):
        raise ValueError("Native confidence missing in frozen observations")
    threshold = json.loads(LOCK.read_bytes())["review_thresholds"][READER]["fixed_completion"]
    report = {"archived_ranking_threshold": threshold, "score_scale": {},
              "archived_source_threshold_transfer": gate_analysis(
                  rows, [tuple(accept(s, threshold) for s in r.scores) for r in rows], bootstrap)}
    for i, arm in enumerate(ARMS):
        scores = [r.scores[i] for r in rows]
        report["score_scale"][arm] = dict(zip(("min", "p25", "median", "p75", "max"),
                                               np.percentile(scores, [0, 25, 50, 75, 100]).tolist()))
    folds_report = {}
    for seed in FOLD_SEEDS:
        assignment = fold_assignment(rows, seed)
        output = defaultdict(dict)
        folds = []
        for f in range(5):
            calibration = [r for r in rows if assignment[r.identity] != f]
            test = [i for i, r in enumerate(rows) if assignment[r.identity] == f]
            if len(calibration) != 80 or len(test) != 20:
                raise ValueError("Unexpected calibration or evaluation fold size")
            details = {"evaluation_id_set_sha256": stable_hash("\n".join(sorted({rows[i].identity for i in test}))),
                       "calibration_ids": 40, "evaluation_ids": 10, "thresholds": {}}
            for policy, labelled in (("quantile80", False), ("empirical_risk10", True)):
                rules = [select_threshold([r.scores[i] for r in calibration],
                                          errors=[r.errors()[i] for r in calibration] if labelled else None)
                         for i in range(2)]
                s, t = (x["cutoff"] for x in rules)
                details["thresholds"][policy] = dict(zip(ARMS, rules))
                for i in test:
                    x, y = rows[i].scores
                    output[policy + "/source_policy_transfer"][i] = (accept(x, s), accept(y, s))
                    output[policy + "/reader_specific"][i] = (accept(x, s), accept(y, t))
                    output[policy + "/target_requalification"][i] = (accept(y, s), accept(y, t))
            for pct in (50, 70, 80, 90):
                a, b = (budget_indices(rows, test, i, pct) for i in range(2))
                for i in test:
                    output[f"matched_budget/{pct}"][i] = (i in a, i in b)
            folds.append(details)
        policies = {key: gate_analysis(rows, [observed[i] for i in range(len(rows))], bootstrap,
                                       target_only=key.endswith("target_requalification"))
                    for key, observed in sorted(output.items())}
        folds_report[seed] = {"folds": folds, "policies": policies}
    report["cross_fitted"] = folds_report
    return report


def load_cache():
    full, kie = [], []
    lineage = {}
    published = json.loads((HERE / "qualification_modular_aggregate.json").read_bytes())
    eac = json.loads((HERE / "eac_mt_method_aggregate.json").read_bytes())
    for panel, (manifest, old, size, fingerprint) in PANELS.items():
        selection = records(panel)
        v6 = ROOT / "pp-v6-medium" / panel
        chains = [hashlib.sha256(), hashlib.sha256()]
        for i, rec in enumerate(selection):
            if digest(rec["image_path"]) != rec["sha256"]:
                raise ValueError("Observed image bytes differ from archived manifest")
            paths = (old / f"{i:03d}_predicted.json", v6 / f"{i:03d}.json")
            cached = [p.read_bytes() for p in paths]
            a, b = map(json.loads, cached)
            if a["mode"] != b["geometry"]:
                raise ValueError("Reader caches use different document-geometry paths")
            for chain, item in zip(chains, cached):
                chain.update(hashlib.sha256(item).digest())
        lineage[panel] = {"manifest_sha256": fingerprint, "verified_image_count": size, "raw_chains": {}}
        for arm, chain in zip(ARMS, chains):
            pin = chain.hexdigest()
            if pin != eac["evidence"][panel][arm]["raw_checkpoint_chain_sha256"]:
                raise ValueError("Archived reader cache chain changed")
            lineage[panel]["raw_chains"][arm] = pin
        reference, _, _ = observed_rows(ARMS[0], panel)
        target, _, _ = observed_rows(ARMS[1], panel)
        captures = join(reference, target, panel)
        data = component_summary(captures)
        for i, label in enumerate(("before", "after")):
            if data[f"field_state_{label}"] != {k: n for k, n in
                    published[panel][ARMS[i]]["single_capture_error_composition"].items() if n}:
                raise ValueError("Frozen field scorer composition differs")
        full.extend(captures)
        if panel == "pilot20":
            strict, domain = (build_rows_for_mode(selection, old, mode) for mode in ("combined_strict", "combined_domain"))
        else:
            strict, domain, oracle = (score_mode_rows(selection, old, arm, mode)[0] for arm, mode in
                                      (("predicted", "combined_strict"), ("predicted", "combined_domain"),
                                       ("oracle", "combined_domain")))
            geometry = join(domain, oracle, panel)
        kie.extend(join(strict, domain, panel))
    return full, kie, geometry, lineage, eac


def run():
    rows, kie, geometry, lineage, earlier = load_cache()
    bootstrap = Bootstrap(rows)
    strata = stratify(rows)
    rq1 = component_summary(rows, bootstrap)
    common = joint_gate(rows, [r.gates["combined"] for r in rows])
    if (len({r.identity for r in rows}), len(rows), sum(rq1["field"].values()),
        rq1["field_accuracy"]["before"]["n"], rq1["field_accuracy"]["after"]["n"],
        common["before"]["coverage"]["n"], common["after"]["coverage"]["n"],
        common["before"]["accepted_risk"]["n"], common["after"]["accepted_risk"]["n"],
        common["movements"]["newly_harmful"], common["movements"]["resolved_harmful"],
        common["before"]["error_conditioned_false_pass"]["d"],
        common["after"]["error_conditioned_false_pass"]["d"]) != (50, 100, 268, 209, 215, 79, 85, 13, 13, 2, 2, 34, 28):
        raise ValueError("Paired replay did not reconcile to the planning checkpoint")
    if any(a != b for a, b in (r.gates["quality"] for r in rows)):
        raise ValueError("Image-only gate differs on identical paired inputs")
    rq1["strata"] = {group: component_summary([rows[i] for i in idx]) for group, idx in strata.items()}
    rq1["scan_to_photo_within_each_reader"] = scan_photo(rows)
    archive_rank = {}
    for arm in ARMS:
        r = earlier["results"][arm]["runs"]["eac-mt-folds-v1"]
        archive_rank[arm] = {k: r["policies"][k]["budgets"]["0.3"] for k in ("B0", "B1", "B2", "B3", "B4", "B5", "B6")}
    secondary = {}
    for key, panel in (("strict_to_domain_kie", kie), ("predicted_to_author_quad_diagnostic", geometry)):
        b = Bootstrap(panel)
        secondary[key] = {"component": component_summary(panel, b),
                          "historical_strict_combined_gate": gate_analysis(panel, [r.gates["combined"] for r in panel], b),
                          "strata": {k: component_summary([panel[i] for i in idx]) for k, idx in stratify(panel).items()}}
    return {
        "scope": "Exposed development panels. Target minus source. Zero new reader calls and zero new models fitted.",
        "reconciliation": "PASS", "provenance": lineage, "rq1": rq1,
        "rq2": {k: gate_analysis(rows, [r.gates[k] for r in rows], bootstrap, strata) for k in GATES},
        "confidence": confidence_analysis(rows, bootstrap),
        "secondary_controlled_interventions": secondary,
        "existing_B6_pair_review_control": {"budget_reviewed": 15, "physical_ids": 50, "source_aggregate_sha256":
                                           digest(HERE / "eac_mt_method_aggregate.json"), "policies": archive_rank},
        "code_sha256": {name: digest(HERE / name) for name in (
            "gate_transfer.py", "GATE_TRANSFER_PROTOCOL_20261211.md", "qualification.py", "score.py", "field_adapter.py")},
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
