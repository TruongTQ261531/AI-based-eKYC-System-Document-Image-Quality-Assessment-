"""Independent recount for the release-bound claims, including all membership subsets."""
import argparse
import ast
import csv
import hashlib
import json
import re
import sqlite3
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import isclose
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "local/g12_r2"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def fetch_or_check(pins, fetch):
    with (HERE/"sources.tsv").open(encoding="utf-8", newline="") as f:
        sources = {r["file"]: r["url"] for r in csv.DictReader(f, delimiter="\t")}
    check(sources.keys() == pins.keys(), "manifest mismatch")
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url in sources.items():
        path = CACHE/name
        if fetch and not path.exists():
            with urlopen(url, timeout=45) as response:
                data = response.read()
            check(hashlib.sha256(data).hexdigest() == pins[name], "upstream hash changed: "+name)
            pending = path.with_suffix(path.suffix+".partial")
            pending.write_bytes(data)
            pending.replace(path)
        check(hashlib.sha256(path.read_bytes()).hexdigest() == pins[name], "cache hash: "+name)


def verify_transport(data, receipt):
    conn = sqlite3.connect(":memory:")
    try:
        for name, rows in data.items():
            conn.execute(f"create table {name}(doc,q,gold,fmt,meta,score real)")
            conn.executemany(f"insert into {name} values(?,?,?,?,?,?)", [
                (r["doc_id"],r["question"],r["answer"],r["answer_format"],
                 json.dumps([r[k] for k in ("doc_type","answer","answer_format","evidence_pages","evidence_sources")]),
                 r.get("score")) for r in rows])
        for target, comparisons in receipt["revisions"]["targets"].items():
            for kind, expected in comparisons.items():
                fields = "doc,q" if kind=="strict" else "doc,q,gold,fmt"
                ctes = [f"{k} as (select * from {t} group by {fields} having count(*)=1)"
                        for k,t in (("x",target),("y","a"),("z","b"))]
                where = " where x.meta=y.meta and y.meta=z.meta" if kind=="strict" else ""
                n, score = conn.execute("with "+",".join(ctes)+
                    f" select count(*),sum(y.score-z.score) from x join y using({fields}) join z using({fields})"+where).fetchone()
                check(n==expected["known"] and abs(score-expected["known_score_sum_A_minus_B"])<1e-8, "SQL cohort")
    finally:
        conn.close()


@lru_cache(maxsize=None)
def abstention(raw):
    gold = "not answerable"
    pred = re.sub(r"\s*\([^)]*\)", "", str(raw).strip().lower()).strip()
    pred = re.sub(r"""^['"]|['"]$""", "", pred).strip().lstrip("$").strip().rstrip("%").strip()
    length = max(len(pred), len(gold))
    if 2*min(len(pred),len(gold)) <= length:
        return Fraction()

    @lru_cache(maxsize=None)
    def distance(i,j):
        if not i or not j:
            return i+j
        return min(distance(i-1,j)+1, distance(i,j-1)+1,
                   distance(i-1,j-1)+(pred[i-1]!=gold[j-1]))
    edits = distance(len(pred),len(gold))
    return Fraction(length-edits,length) if 2*edits<length else Fraction()


def verify_pairs(data, receipt):
    def bind(row):
        return tuple(row[k] for k in ("doc_id","question","answer","answer_format"))
    names = ("a","b","tele","nemotron")
    datasets = [{bind(r):r for r in data[name]} for name in names]
    common = set.intersection(*(set(m) for m in datasets))
    duplicates = {}
    for row in data["middle"]:
        duplicates.setdefault(bind(row)[:2], []).append(row)
    conflicts = {key for key, rows in duplicates.items() if len(rows)>1}
    sentinel = "Not answerable"
    for left,right in combinations(range(4),2):
        core,optional,outside = [],[],[]
        for key in common:
            if key[:2] in conflicts:
                continue
            r = datasets[left][key]
            # Use July evidence metadata regardless of output archive.
            july = datasets[0][key]
            has_pages = bool(ast.literal_eval(july["evidence_pages"]))
            negative = july["answer"]==sentinel
            value = abstention(r["pred"])-abstention(datasets[right][key]["pred"])
            if has_pages==negative:
                optional.append(value)
            elif negative:
                core.append(value)
            else:
                outside.append(value)
        # Reachable (subset size, sum) from every binary include/exclude choice.
        states = {(0, Fraction())}
        for value in optional:
            states |= {(n+1,v+value) for n,v in states}
        base = sum(core)
        bounds = [(base+v)/(len(core)+n) for n,v in states]
        pair = names[left]+"-"+names[right]
        exp = receipt["source_checked_all_pairs"]["pairs"][pair]
        check(all(abs(float(v)*100-w)<1e-8 for v,w in zip((min(bounds),max(bounds)),exp["conditional_gap_pp"])), pair)
        # All six observed margins are negative. Check the claimed k both from
        # below and by a feasible k-edit witness in this matched-frame model.
        gain = sorted([x for x in outside if x>0]+[-x for x in core if x<0],reverse=True)
        optimistic = base+max(v for n,v in states)
        k=exp["extra_membership_edits_to_erase_sign"]
        check(0<k<len(core) and optimistic+sum(gain[:k-1])<0<=optimistic+sum(gain[:k]), pair+" edit radius")
    return len(list(combinations(names,2)))


def verify_subsets(data, receipt):
    def ident(r):
        return tuple(r[k] for k in ("doc_id","question","answer","evidence_pages","answer_format"))
    b = {ident(r): r for r in data["b"]}
    check(len(b)==len(data["b"]), "ambiguous full row")
    delta = []
    unequal = []
    baseline = []
    for r in data["a"]:
        other = b[ident(r)]
        pages = ast.literal_eval(r["evidence_pages"])
        neg = r["answer"]=="Not answerable"
        if neg and not pages:
            baseline.append(r["score"] - other["score"])
        if neg == bool(pages):
            delta.append(float(abstention(r["pred"]) - abstention(other["pred"])))
            unequal.append(r["pred"] != other["pred"])
    n, margin = len(baseline), sum(baseline)
    size, shift, free = 0, 0, 0
    prev = 0
    lo = hi = id_lo = id_hi = margin/n
    for i in range(1, 1<<len(delta)):
        mask = i ^ (i>>1)
        flip = mask ^ prev
        bit = flip.bit_length()-1
        sign = 1 if mask & flip else -1
        size += sign
        shift += sign * delta[bit]
        free += sign * unequal[bit]
        score = (margin+shift)/(n+size)
        lo, hi = min(lo,score), max(hi,score)
        id_lo = min(id_lo, (margin-free)/(n+size))
        id_hi = max(id_hi, (margin+free)/(n+size))
        prev = mask
    expected = receipt["evidence_strata"]["contrasts_A_minus_B"]["unanswerable"]["common_scorer_gap_pp"]
    check(max(abs(a*100-b) for a,b in zip((lo,hi),expected))<1e-8, "membership enumeration")
    return {"memberships": 1<<len(delta), "equality_only_gap_pp": [round(id_lo*100,9),round(id_hi*100,9)]}


def verify_board(receipt):
    with (CACHE/"board").open(encoding="utf-8-sig", newline="") as f:
        board = {r["Model"]:r for r in csv.DictReader(f)}
    def enumerate_cells(n,a,b):
        return {a+b-2*t for t in range(n+1) if min(t,a-t,b-t,n-a-b+t)>=0}
    fields = ("Text Recognition","Scene Text-Centric VQA","Doc-Oriented VQA","KIE","HMER")
    sums = {0}
    for field,n in zip(fields,(300,200,200,200,100)):
        counts = enumerate_cells(n,int(board["Gemini"][field]),int(board["GPT4V"][field]))
        sums = {v+c for v in sums for c in counts}
    gap = int(board["Gemini"]["Final Score"])-int(board["GPT4V"]["Final Score"])
    # Independent binomial probabilities from Pascal's recurrence.
    probs = [1.0]
    ps = []
    for d in range(max(sums)+1):
        if d in sums:
            ps.append(min(1.0,2*sum(probs[:(d-abs(gap))//2+1])))
        probs = [(x+y)/2 for x,y in zip([0.0]+probs, probs+[0.0])]
    exp = receipt["ocrbench_disclosure"]["total_with_task_margins"]
    check(len(sums)==exp["admissible_discordant_totals"],"stratified support")
    check(all(isclose(a,b,abs_tol=1e-12) for a,b in zip([min(ps),max(ps)],exp["p_min_max"])), "exact test")
    return len(sums)


def verify_hf(data, result):
    import duckdb
    con = duckdb.connect()
    path = str(CACHE/"current.parquet")
    counts = con.execute("select count(*), count(distinct (doc_id,question)) from read_parquet(?)", [path]).fetchone()
    check(counts==(1091,1090), "HF row/input count")
    # Resolve only unique document/question pairs, with no reference fields in the join.
    rows = con.execute("""select doc_id,question,answer,evidence_pages from read_parquet(?)
        qualify count(*) over (partition by doc_id,question)=1""", [path]).fetchall()
    con.close()
    names = ("a","b","tele","nemotron")
    output = []
    for name in names:
        arm = {}
        for item in data[name]:
            key = item["doc_id"],item["question"]
            arm[key] = abstention(item["pred"]) if key not in arm else None
        output.append(arm)
    expected = result["hf_release"]["conditional_unanswerable_gap_pp"]
    for i,j in combinations(range(4),2):
        core_n = 0
        lower = upper = 0
        choices = []
        for doc,q,answer,pages in rows:
            negative = answer=="Not answerable"
            has_pages = bool(ast.literal_eval(pages))
            if not negative and has_pages:
                continue
            a,b = output[i].get((doc,q)),output[j].get((doc,q))
            lo = (0 if a is None else a)-(1 if b is None else b)
            hi = (1 if a is None else a)-(0 if b is None else b)
            if negative and not has_pages:
                lower += lo
                upper += hi
                core_n += 1
            else:
                choices.append((lo,hi))
        # DP over subset size, keeping the least and greatest attainable sums.
        levels = [(lower,upper)]
        for lo,hi in choices:
            inc = [(x+lo,y+hi) for x,y in levels]
            levels = [levels[0]]+[(min(a,c),max(b,d)) for (a,b),(c,d) in zip(levels[1:],inc)]+[inc[-1]]
        bounds = [min(v[0]/(core_n+k) for k,v in enumerate(levels)),
                  max(v[1]/(core_n+k) for k,v in enumerate(levels))]
        check(all(abs(float(v)*100-w)<1e-8 for v,w in zip(bounds,expected[names[i]+"-"+names[j]])),
              "HF release pair")
    return len(expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="fetch missing pinned public inputs into the local cache")
    args = parser.parse_args()
    result = json.loads((HERE/"result.json").read_bytes())
    fetch_or_check(result["sha256"], args.fetch)
    data = {k:json.loads((CACHE/k).read_bytes()) for k in ("first","middle","new","a","b","tele","nemotron")}
    verify_transport(data,result)
    checked = verify_subsets(data,result)
    checked.update(source_checked_pairs=verify_pairs(data,result), hf_pairs=verify_hf(data,result),
                   sql_joins=6, pooled_discordance_totals=verify_board(result),
                   verified_input_hashes=len(result["sha256"]), python=sys.version.split()[0])
    print(json.dumps(checked, indent=2))


if __name__ == "__main__":
    main()
