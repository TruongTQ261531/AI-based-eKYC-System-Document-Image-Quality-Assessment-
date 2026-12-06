"""Development-only audit of versioned public archives. No model or judge execution."""
import ast
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "local/g12_r2"
META = ("doc_id", "doc_type", "question", "answer", "evidence_pages", "evidence_sources", "answer_format")
PROMPT = ("doc_id", "question")
NATIVE = (*PROMPT, "answer", "answer_format")
UNANSWERABLE = "Not answerable"


def keyed(row, fields):
    return tuple(row[field] for field in fields)


def index(rows, fields):
    groups = defaultdict(list)
    for row in rows:
        groups[keyed(row, fields)].append(row)
    return groups


def num(value):
    return round(float(value), 9)


def transport(target, arms, fields, require_metadata):
    """Condition on replayability for unique matching entries only."""
    maps = [index(rows, fields) for rows in [target, *arms]]
    known, margin = 0, Fraction()
    for key, rows in maps[0].items():
        matches = [rows, *(m.get(key, []) for m in maps[1:])]
        if any(len(group) != 1 for group in matches):
            continue
        if require_metadata and len({keyed(group[0], META) for group in matches}) != 1:
            continue
        known += 1
        margin += matches[1][0]["score"] - matches[2][0]["score"]
    n = len(target)
    unknown = n - known
    return {"n": n, "known": known, "unknown": unknown,
            "known_score_sum_A_minus_B": num(margin),
            "conditional_gap_pp": [num(100 * (margin + k) / n) for k in (-unknown, unknown)]}


def revisions(data, arms):
    target = data["new"]
    old_counts = Counter(keyed(row, META) for row in data["old"])
    old_index, new_index = [index(rows, PROMPT) for rows in [data["old"], target]]
    common = old_index.keys() & new_index.keys()
    singles = [k for k in common if len(old_index[k]) == len(new_index[k]) == 1]
    return {
        "old_metadata_multiset_equals_archives": [
            old_counts == Counter(keyed(row, META) for row in rows) for rows in arms],
        "old_only_keys": len(old_index.keys() - new_index.keys()),
        "new_only_keys": len(new_index.keys() - old_index.keys()),
        "common_singleton_key_metadata_differences": {
            f: sum(old_index[k][0][f] != new_index[k][0][f] for k in singles) for f in META},
        "targets": {version: {
            "strict": transport(data[version], arms, PROMPT, True),
            "native_score_dependencies": transport(data[version], arms, NATIVE, False)}
            for version in ("first", "middle", "new")}}


def observed(rows):
    scores = [row["score"] for row in rows]
    if not scores or any(s < 0 or s > 1 for s in scores):
        raise ValueError("Expected bounded published per-row scores")
    return sum(scores) / len(scores)


@lru_cache(maxsize=None)
def no_answer_score(pred):
    """Pinned None branch restricted to the single gold 'Not answerable'."""
    normalized = re.sub(r"\s*\([^)]*\)", "", str(pred).lower().strip()).strip()
    normalized = re.sub(r"""^['"]|['"]$""", "", normalized).strip().lstrip("$").strip().rstrip("%").strip()
    gold = UNANSWERABLE.lower()
    if 2*min(len(gold), len(normalized)) <= max(len(gold), len(normalized)):
        return Fraction()
    previous = list(range(len(gold) + 1))
    for pos, symbol in enumerate(normalized, 1):
        distance = [pos]
        for col, expected in enumerate(gold, 1):
            distance.append(min(distance[-1]+1, previous[col]+1, previous[col-1]+(symbol != expected)))
        previous = distance
    value = 1 - Fraction(previous[-1], max(len(gold), len(normalized)))
    return value if value > Fraction(1, 2) else Fraction()


def archive_challenge(target_rows, arms):
    old = index(target_rows, PROMPT)
    paired = [index(rows, PROMPT) for rows in arms]
    changed = []
    known = Fraction()
    kept = 0
    for key, group in old.items():
        matches = [m.get(key, []) for m in paired]
        if len(group) != 1 or any(len(rs) != 1 for rs in matches):
            continue
        target = group[0]
        a, b = (rows[0] for rows in matches)
        if keyed(a, META) != keyed(b, META):
            raise ValueError("Inconsistent archive binding")
        current = [a["score"], b["score"]]
        if keyed(target, NATIVE) == keyed(a, NATIVE):
            old_scores = current
        else:
            if (target["answer"], target["answer_format"]) != (UNANSWERABLE, "None"):
                raise ValueError("Unexpected reference edit")
            old_scores = [no_answer_score(r["pred"]) for r in (a, b)]
            changed.append((key[0], current, old_scores))
        known += old_scores[0] - old_scores[1]
        kept += 1
    n = len(target_rows)
    missing = n-kept
    return {"changed_gold_rows": len(changed), "changed_documents": len({r[0] for r in changed}),
            "changed_rows_middle_score_sums": [num(sum(r[1][i] for r in changed)) for i in (0, 1)],
            "changed_rows_target_gold_score_sums": [num(sum(r[2][i] for r in changed)) for i in (0, 1)],
            "unique_prompt_rescore_known": kept, "unknown_including_duplicate": missing,
            "target_conditional_gap_pp": [num(100*(known+k)/n) for k in (-missing, missing)]}


def ratio_extreme(base_sum, n, values, upper):
    # For each number included, choose its largest/smallest possible score sum.
    values = sorted(values, reverse=upper)
    candidates = [base_sum / n]
    total = base_sum
    for added, value in enumerate(values, 1):
        total += value
        candidates.append(total / (n+added))
    return (max if upper else min)(candidates)


def all_pairs(data):
    names = ("a", "b", "tele", "nemotron")
    inputs = [index(data[k], NATIVE) for k in names]
    if any(len(rs)!=1 for mapping in inputs for rs in mapping.values()):
        raise ValueError("Nonunique binding")
    duplicate_key, = [k for k,v in index(data["old"], PROMPT).items() if len(v)>1]
    core, optional, outside = [], [], []
    unmatched = []
    for r in data["old"]:
        key = keyed(r, NATIVE)
        if keyed(r, PROMPT)==duplicate_key:
            continue  # the source-established answerable input, both archived trials
        neg = r["answer"]==UNANSWERABLE
        has_page = bool(ast.literal_eval(r["evidence_pages"]))
        if any(key not in m for m in inputs):
            unmatched.append((neg, has_page))
            continue
        scores = [no_answer_score(m[key][0]["pred"]) for m in inputs]
        if neg == has_page:
            optional.append(scores)
        elif neg:
            core.append(scores)
        else:
            outside.append(scores)
    if any(neg or not pages for neg, pages in unmatched):
        raise ValueError("Unmatched row can affect the current stratum")
    results = {}
    for left, right in combinations(range(len(names)), 2):
        def differences(rows):
            return [row[left]-row[right] for row in rows]
        fixed, uncertain, excluded = map(differences, (core, optional, outside))
        total = sum(fixed)
        lo,hi = [ratio_extreme(total, len(core), uncertain, upper) for upper in (False,True)]
        # At a zero margin, a positive denominator cannot affect the sign.
        # First spend every optional choice against the lead for free. Each
        # further change either removes a supporting row or adds an opposing one.
        edits = 0
        if lo>0 or hi<0:
            sign = 1 if lo>0 else -1
            remaining = sign*total + sum(min(0,sign*v) for v in uncertain)
            losses = [sign*v for v in fixed if sign*v>0] + [-sign*v for v in excluded if sign*v<0]
            for loss in sorted(losses, reverse=True):
                remaining -= loss
                edits += 1
                if remaining<=0:
                    break
            if remaining>0 or edits>=len(core):
                raise ValueError("No established edit witness with a nonempty denominator")
        results[names[left]+"-"+names[right]] = {
            "conditional_gap_pp": [num(100*lo),num(100*hi)], "extra_membership_edits_to_erase_sign": edits}
    return {"fixed_unanswerable": len(core), "optional": len(optional), "matched_fixed_answerable": len(outside),
            "source_bound_rows_excluded": 2, "unmatched_fixed_answerable": len(unmatched), "pairs": results}


def hf_release(data, arms):
    import duckdb
    table = duckdb.read_parquet(str(CACHE/"current.parquet"))
    rows = [dict(zip(table.columns, values)) for values in table.fetchall()]
    needed = Counter(keyed(r,META) for r in rows)
    distances = {}
    for name in ("first","middle","new","a","b","tele","nemotron"):
        other = Counter(keyed(r,META) for r in data[name])
        distances[name] = {"hf_only": sum((needed-other).values()), "other_only": sum((other-needed).values())}
    names = ("a","b","tele","nemotron")
    maps = [index(data[k],PROMPT) for k in names]
    dup, = [key for key,items in index(data["old"],PROMPT).items() if len(items)>1]
    check_duplicate = [r for r in rows if keyed(r,PROMPT)==dup]
    if len(check_duplicate)!=2 or {r["answer"] for r in check_duplicate}!={"46%",UNANSWERABLE}:
        raise ValueError("Revisit the independently inspected collision")
    entries = []
    cells = Counter()
    for key,group in index(rows,PROMPT).items():
        for r in group:
            pages = len(ast.literal_eval(r["evidence_pages"]))
            negative = r["answer"]==UNANSWERABLE
            cells[negative,min(pages,2)] += 1
            if key==dup or (not negative and pages):
                continue
            optional = negative == bool(pages)
            spans = []
            for mapping in maps:
                hits = mapping.get(key,[])
                if len(hits)==len(group)==1:
                    value = no_answer_score(hits[0]["pred"])
                    spans.append((value,value))
                else:
                    spans.append((Fraction(),Fraction(1)))
            entries.append((optional,spans))
    pairs = {}
    fixed_n = sum(not opt for opt,_ in entries)
    for l,r in combinations(range(4),2):
        bounds = []
        for upper in (False,True):
            fixed, optional = [],[]
            for is_optional, spans in entries:
                gap = spans[l][int(upper)]-spans[r][int(not upper)]
                (optional if is_optional else fixed).append(gap)
            bounds.append(num(100*ratio_extreme(sum(fixed),fixed_n,optional,upper)))
        pairs[names[l]+"-"+names[r]] = bounds
    return {"duckdb": duckdb.__version__, "rows": len(rows), "multiset_distance": distances,
            "cells": {"answerable":[cells[False,i] for i in range(3)],
                      "unanswerable":[cells[True,i] for i in range(3)]},
            "gpt_acc_cache_replay": archive_challenge(rows,arms),
            "source_checked_core": fixed_n, "optional": len(entries)-fixed_n,
            "unobserved_core_predictions_by_arm": [sum(not opt and s[i][0]!=s[i][1] for opt,s in entries)
                                                    for i in range(4)],
            "conditional_unanswerable_gap_pp": pairs}


def strata(arms):
    maps = [index(rows, META) for rows in arms]
    if maps[0].keys() != maps[1].keys() or any(len(rs) != 1 for m in maps for rs in m.values()):
        raise ValueError("Expected a bijection on complete annotation tuples")
    cells = defaultdict(list)
    for key, (a,) in maps[0].items():
        b, = maps[1][key]
        pages = ast.literal_eval(a["evidence_pages"])
        if not isinstance(pages, list) or any(type(p) is not int for p in pages):
            raise ValueError("Invalid evidence-page list")
        cells[(a["answer"] == UNANSWERABLE, min(len(pages), 2))].append((a, b))
    unknown = cells[False, 0] + cells[True, 1] + cells[True, 2]
    if any(abs(float(no_answer_score(r["pred"]) - r["score"])) > 1e-12
           for rows in arms for r in rows if r["answer"] == UNANSWERABLE):
        raise ValueError("Reimplemented abstention scorer disagrees on archived rows")
    expected_if_unanswerable = [no_answer_score(a["pred"])-no_answer_score(b["pred"]) for a,b in unknown]
    contrast = {}
    for cat, baseline, native in (
        ("single", cells[False,1], cells[False,1]+cells[True,1]),
        ("cross", cells[False,2], cells[False,0]+cells[False,2]),
        ("unanswerable", cells[True,0], cells[True,0]+cells[True,1]+cells[True,2]),
    ):
        def gap(rows):
            return sum(a["score"]-b["score"] for a,b in rows)
        total = gap(baseline)
        n = len(baseline)
        unrestricted = [num(100*ratio_extreme(total, n, [s]*len(unknown), s>0)) for s in (-1,1)]
        if cat == "unanswerable":
            lower = upper = expected_if_unanswerable
        else:
            # Any common deterministic scorer gives equal scores to identical predictions.
            upper = [int(a["pred"] != b["pred"]) for a,b in unknown]
            lower = [-v for v in upper]
        contrast[cat] = {"native_n": len(native), "native_gap_pp": num(100*gap(native)/len(native)),
                         "consistent_n": n, "consistent_gap_pp": num(100*total/n),
                         "unrestricted_gap_pp": unrestricted,
                         "common_scorer_gap_pp": [num(100*ratio_extreme(total,n,lower,False)),
                                                   num(100*ratio_extreme(total,n,upper,True))]}
    return {"cells": {k: [len(cells[neg,i]) for i in range(3)] for k,neg in
                     [("answerable",False),("unanswerable",True)]},
            "unknown_rows": len(unknown), "unknown_identical_predictions": sum(
                a["pred"] == b["pred"] for a,b in unknown), "contrasts_A_minus_B": contrast}


def collision(data):
    """Use the sole conflicting question; never export its text or row records."""
    groups = index(data["new"], PROMPT)
    collisions = [k for k, rows in groups.items() if len(rows) > 1]
    if len(collisions) != 1:
        raise ValueError("Source inspection binds exactly one collision")
    key, = collisions
    results = {}
    for name in ("a", "b", "tele", "nemotron"):
        rows = data[name]
        pair = index(rows, PROMPT)[key]
        if len(pair) != 2 or {r["answer_format"] for r in pair} != {"Float", "None"}:
            raise ValueError("Expected numeric and unanswerable records")
        answerable, disputed = sorted(pair, key=lambda r: r["answer_format"])
        if (answerable["answer"], answerable["evidence_pages"], disputed["answer"],
                disputed["evidence_pages"]) != ("46%", "[97]", UNANSWERABLE, "[]"):
            raise ValueError("Evidence changed; revisit the source")
        # On these observed integer predictions 46 and 54, the upstream Float
        # tolerance and percentage handling coincide with exact comparison to 46.
        predictions = [r["pred"] for r in (answerable, disputed)]
        if set(predictions) - {"46", "54"}:
            raise ValueError("Recheck numeric scoring for a new prediction")
        fixed = [int(p == "46") for p in predictions]
        out = {"rows": len(rows), "source_consistent_scores": fixed,
               "exact_abstentions": sum(r["pred"] == UNANSWERABLE for r in rows),
               "other_case_or_outer_space_abstentions": sum(
                   str(r["pred"]).strip().lower() == UNANSWERABLE.lower()
                   and r["pred"] != UNANSWERABLE for r in rows)}
        if "score" in disputed:
            n = len(rows)
            original = observed(rows)
            out.update(archived_pair_scores=[num(r["score"]) for r in (answerable, disputed)],
                       archived_acc_pct=num(100 * original),
                       keep_both_rescore_pct=num(100 * (original + (fixed[1]-disputed["score"]) / n)),
                       delete_disputed_pct=num(100 * (n * original - disputed["score"]) / (n-1)))
        results[name] = out
    return results


@lru_cache(maxsize=None)
def exact_p(discordant, gap):
    if not discordant:
        return Fraction(1)
    tail = sum(comb(discordant, i) for i in range((discordant - abs(gap)) // 2 + 1))
    return min(Fraction(1), Fraction(2 * tail, 2**discordant))


def limits(n, a, b):
    # One free joint count: neither marginal identifies the overlap.
    return abs(a-b), min(a+b, 2*n-a-b)


def paired_range(n, gap, lo, hi):
    ps = [exact_p(d, gap) for d in range(lo, hi+1, 2)]
    thresholds = {p < Fraction(1, 20) for p in ps}
    return {"n": n, "A_minus_B": gap, "discordant_min_max": [lo, hi],
            "admissible_discordant_totals": len(ps),
            "p_min_max": [float(min(ps)), float(max(ps))],
            "nominal_005": "DEPENDS_ON_PAIRING" if len(thresholds) > 1 else
            ("ALL_REJECT" if True in thresholds else "NONE_REJECT")}


def disclosure(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = {r["Model"]: r for r in csv.DictReader(handle)}
    sizes = {"Text Recognition": 300, "Scene Text-Centric VQA": 200, "Doc-Oriented VQA": 200,
             "KIE": 200, "HMER": 100}  # OCRBench v7 Appendix A, table 5
    scored = {}
    low_sum = high_sum = 0
    for task, n in sizes.items():
        a, b = [int(rows[name][task]) for name in ("Gemini", "GPT4V")]
        lo, hi = limits(n, a, b)
        scored[task] = paired_range(n, a-b, lo, hi)
        low_sum += lo
        high_sum += hi
    a, b = [int(rows[name]["Final Score"]) for name in ("Gemini", "GPT4V")]
    for name in ("Gemini", "GPT4V"):
        if sum(int(rows[name][task]) for task in sizes) != int(rows[name]["Final Score"]):
            raise ValueError("Leaderboard total mismatch")
    n = sum(sizes.values())
    scored["total_margins_only"] = paired_range(n, a-b, *limits(n, a, b))
    scored["total_with_task_margins"] = paired_range(n, a-b, low_sum, high_sum)
    return scored


def main():
    with (HERE/"sources.tsv").open(encoding="utf-8", newline="") as f:
        files = [row["file"] for row in csv.DictReader(f, delimiter="\t")]
    hashes = {name: hashlib.sha256((CACHE/name).read_bytes()).hexdigest() for name in files}
    data = {name: json.loads((CACHE/name).read_bytes(), parse_float=Fraction)
            for name in files if name != "board" and not name.endswith((".pdf", ".parquet"))}
    arms = [data["a"], data["b"]]
    inventories = [{row["path"]: row.get("lfs", {}).get("oid", row["oid"]) for row in data[v]}
                   for v in ("docs_early", "docs_sep", "docs_current")]
    needed = {"documents/"+row["doc_id"] for v in ("first","middle","new") for row in data[v]}
    receipt = {"sha256": hashes, "archive_names": {"a": "GPT-4.1", "b": "GPT-4o",
               "tele": "TeleMM2.0", "nemotron": "NVIDIA Nemotron 3.5 Super VL"},
               "public_pdf_inventory": {"matching_snapshots": inventories[0] == inventories[1] == inventories[2],
                   "documents": len(needed), "missing_paths": [len(needed-m.keys()) for m in inventories],
                   "witness_matches_lfs": inventories[-1]["documents/PRE_2022.09.29_NSL-politics_REPORT.pdf"]
                                         == hashes["benchmark.pdf"]},
               "revisions": revisions(data, arms), "early_replay": archive_challenge(data["first"], arms),
               "evidence_strata": strata(arms), "source_checked_all_pairs": all_pairs(data),
               "collision": collision(data),
               "ocrbench_disclosure": disclosure(CACHE/"board"), "hf_release": hf_release(data, arms)}
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
