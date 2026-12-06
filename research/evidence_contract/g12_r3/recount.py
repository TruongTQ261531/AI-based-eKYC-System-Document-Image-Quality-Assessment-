"""Independent SQL recount of the two decisive development results."""
import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path("research/evidence_contract")
LOCAL = ROOT/"local/g12_r3"
CRITICAL = frozenset(("id_number","student_id","dob","expiry_date"))


def require(obtained, expected, context):
    if obtained != expected:
        raise ValueError(f"{context}: recount differs")


def recount():
    data = json.loads((LOCAL/"replay.json").read_bytes())
    result = json.loads((ROOT/"g12_r3/aggregate.json").read_bytes())
    panels = {
        "test":[r for r in data["rows"] if r["role"]=="test"],
        "two_column":[r for r in data["rows"] if r["layout"]=="two_column"],
        "portrait":[r for r in data["rows"] if r["layout"]=="portrait"],
    }
    for path,digest in result["input_hashes"].items():
        require(hashlib.sha256(Path(path).read_bytes()).hexdigest(),digest,path)
    switches = events = 0
    with sqlite3.connect(":memory:") as conn:
        conn.executescript("""
            create table field(uid text, doc text, condition text, name text, ocr int,
                               exact int, declared text, alt int, value text,
                               present int, spatial_diff int, primary key(uid,condition,name));
        """)
        for panel,rows in panels.items():
            conn.execute("delete from field")
            for row in rows:
                fields=[]
                for k,a in row["cells"].items():
                    coord=row["coordinate"][k.rsplit("/",1)[0]]["opposite"]
                    for name in row["schema"]:
                        fields.append((row["uid"],row["id"],k,name,a["ocr"].get(name),a["kie"].get(name),
                                       panel,coord.get(name),a["values"][name],int(name in a["present"]),
                                       int(name in a["disagreement"])))
                conn.executemany("insert into field values(?,?,?,?,?,?,?,?,?,?,?)",fields)
            outcomes = result["panels"][panel]
            for key,b in outcomes["condition"].items():
                ocr,kie,eligible = conn.execute(
                    "select sum(ocr),sum(exact),count(exact) from field where condition=?",[key]).fetchone()
                require((ocr,kie,eligible),(b["ocr"],b["kie"],b["eligible"]),key)
            for label,v in outcomes["switches"].items():
                _,a,b=label.split("|")
                g = conn.execute("""
                    select x.doc,x.name,x.exact,y.exact,x.present,x.value<>y.value,
                           x.spatial_diff or y.spatial_diff
                    from field x join field y using(uid,name) where x.condition=? and y.condition=?
                """, [a,b]).fetchall()
                ranked={}
                for doc,name,x,y,present,diff,change in g:
                    initial = ranked.setdefault(doc,[0,0,0,0,0,0,0])
                    regression = x==1 and y==0
                    if regression and not (present and diff):
                        raise ValueError("Found regression excluded by paired semantic diff")
                    initial[0] += int(regression)
                    initial[1] += int(regression and name in CRITICAL)
                    initial[2] += int(present and diff and name in CRITICAL)
                    initial[3] += int(present and diff)
                    initial[4] += int(present and diff and change and name in CRITICAL)
                    initial[5] += int(present and diff and change)
                    initial[6] += int(x==0 and y==1)
                require(sum(p[0] for p in ranked.values()),v["counts"]["lost"],label)
                require(sum(p[6] for p in ranked.values()),v["counts"]["gained"],label)
                require(sum(p[1] for p in ranked.values()),v["counts"]["critical"],label)
                events += sum(p[0] for p in ranked.values())
                for fraction in ("0.1","0.2","0.4"):
                    budget=v["budgets"][fraction]
                    for method in ("ordinary_paired","cross_layer"):
                        def rank(pair):
                            key,p=pair
                            c,d=p[2:4]
                            if method=="cross_layer":
                                c+=p[4]
                                d+=p[5]
                            return (c,d,hashlib.sha256(key.encode()).digest())
                        prefix=sorted(ranked.items(),key=rank,reverse=True)[:budget["documents"]]
                        observed=sum(p[1]>0 for _,p in prefix)
                        require(observed,budget["methods"][method]["critical_documents_found"],label+method)
                switches += 1
            for label,v in outcomes["mechanisms"].items():
                if not label.startswith("coordinate|"):
                    continue
                reader = label.split("|")[1]
                values = conn.execute("""
                    select count(*),sum(x.ocr=1 and y.ocr=1),sum(y.alt=1),
                           sum(x.alt=0),sum(x.alt=0 and y.alt=1)
                    from field x join field y using(uid,name)
                    where x.condition=? and y.condition=? and x.exact=1 and y.exact=0
                """, [reader+"/raw/spatial",reader+"/completion/spatial"]).fetchone()
                require(values,tuple(v[k] for k in
                         ("lost","lost_with_ocr_correct_both","restored","reproduced","both")),panel+reader)
    # A two-world counterexample: same predictions and finite candidate support,
    # opposite truth assignments. Output comparison bounds the location of loss;
    # it cannot decide which changed output regressed without a reference.
    def difference(truth):
        return int("old"==truth)-int("new"==truth)
    require({difference(t) for t in ("old","new")},{-1,1},"changed-value ambiguity")
    raw = (ROOT/"g12_r3/aggregate.json").read_bytes()
    return {"status":"PASS","panels":len(panels),"reconciled_switches":switches,
            "rank_prefix_comparisons":switches*3*2,"reconciled_coordinate_contrasts":4,
            "regression_occurrences_checked":events,"published_input_hashes":len(result["input_hashes"]),
            "aggregate_sha256":hashlib.sha256(raw).hexdigest(),"sqlite":sqlite3.sqlite_version}


if __name__=="__main__":
    print(json.dumps(recount(),indent=2))
