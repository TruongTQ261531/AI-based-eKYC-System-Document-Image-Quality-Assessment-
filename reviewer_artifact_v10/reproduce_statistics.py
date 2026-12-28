"""Replay v2, planning, retrospective guard, queue costs and cheap controls."""
import json
import math
from reproduce_tables import controls
from reproduce_tables import ROOT, DATA, REF, OUT, interval_tables, write
from scripts import reproduce_fixed_budget_from_deidentified as fixed
from scripts import analysis, historical, power, queue, cheap_baselines


def compare(path):
    expected = (REF/path.name).read_text().splitlines()
    actual = path.read_text().splitlines()
    assert len(actual)==len(expected),path.name
    for i,(row,ref) in enumerate(zip(actual,expected),1):
        if row != ref:
            for x,y in zip(row.split(","),ref.split(","),strict=True):
                if x != y:
                    assert math.isclose(float(x),float(y),abs_tol=1e-10,rel_tol=1e-10),(path.name,i,x,y)


def main():
    OUT.mkdir(exist_ok=True)
    result = fixed.compute_from_export()
    state = dict(keys_checked=0,numeric_cells=0,max_abs_difference=0.)
    fixed.compare_tree(result,json.loads(fixed.EXPECTED.read_bytes()),state=state)
    interval_tables(result)
    print("40 queues, 5000 draws each", json.dumps(state,allow_nan=False),flush=True)
    report = power.report()
    write("S10",[row.values() for row in report["sensitivity"]])
    (OUT/"power.json").write_text(analysis.dumps(report))
    write("S11",[row.values() for row in historical.screen()])
    print("Verified planning and historical guard.",flush=True)
    from scripts import sensitivity
    sensitivity.main(OUT)
    for name in ("studio_influence","guard_boundary_results","guard_confusion_matrix"):
        compare(OUT/(name+".csv"))
    print("Verified studio influence and retrospective guard intervals.",flush=True)
    queue.report(DATA,OUT)
    for name in ("regression_prioritization_comparison","cost_effectiveness"):
        compare(OUT/(name+".csv"))
    agg = json.loads((DATA/"confirmatory_novelty_aggregate.json").read_bytes())
    tables = cheap_baselines.analyse(agg,cheap_baselines.fields(fixed.EXPORT))
    cheap_baselines.save(tables,OUT)
    controls(OUT)
    for name in tables:
        compare(OUT/(name+".csv"))
    print("Verified",len(tables),"control and sensitivity tables.")


if __name__=="__main__":
    main()
