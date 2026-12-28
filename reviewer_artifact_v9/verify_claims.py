"""Cross-check arithmetic, suppression and selected manuscript claims."""
import hashlib
import json
import math
from reproduce_tables import ROOT, REF, DATA, OUT, rows, PANELS
from scripts.reproduce_fixed_budget_from_deidentified import load_export


def strict(path):
    def reject(token):
        raise ValueError(token)
    return json.loads(path.read_bytes(),parse_constant=reject)


def verify_manifest(root=ROOT):
    for line in (root/"MANIFEST.sha256").read_text().splitlines():
        digest, path = line.split("  ",1)
        if hashlib.sha256((root/path).read_bytes()).hexdigest() != digest:
            raise ValueError("SHA-256 mismatch in "+path)
        if path.endswith(".json"):
            strict(root/path)


def movements(policy):
    transitions = [(k.split("_to_"),v) for k,v in policy["joint"].items()]
    assert sum(n for _,n in transitions) == 720
    changed = sum(n for (a,b),n in transitions if a.split("_")[0]!=b.split("_")[0])
    harmful = sum(n for (a,b),n in transitions if a!="accept_error" and b=="accept_error")
    hidden = policy["joint"]["accept_correct_to_accept_error"]
    m = policy["movements"]
    assert (changed,harmful,hidden) == (m["admission_changed"],m["newly_harmful"],m["stable_accept_correct_to_error"])
    return changed,harmful,hidden


def verify():
    verify_manifest()
    groups, count, _ = load_export()
    assert count == 15720
    panels = strict(DATA/"fixed_budget_bootstrap_results_v2.json")["panels"]
    suites = (REF/"tab1_suites.tex").read_text()
    for name, panel, key in zip(PANELS,panels,("M519-PROSP","M519-TEST","M20-ALL","M20-ALL"),strict=True):
        items = [r["rapid_v4"] for r in groups[key] if name!="M20-SHARED" or r["rapid_v4"]["in_m20_shared"]]
        n, k = len(items),len({r["cluster_id"] for r in items})
        assert (n,k) == (panel["field_count"],panel["cluster_count"])
        unit = "crops" if name.startswith("M20") else "fields"
        assert f"{name} & {n:,} {unit} & {k} " in suites
    legacy = rows("S1")
    for r in legacy[:3]:
        assert sum(int(r["col"+str(i)]) for i in range(1,5)) == int(r["total"])
    assert (legacy[0]["col2"],legacy[0]["col3"]) == ("13","78")
    policies = strict(DATA/"se08r_aggregate.json")["policies"]["common_presence"]
    assert movements(policies["gate_only"]) == (47,9,6)
    assert movements(policies["reader_swap_reader_specific_cutoff"]) == (102,8,5)
    cases = [r for r in rows("S8") if r["case"].startswith("Hidden")]
    assert len(cases)==6 and all(float(r["v6_h"])>=float(r["v5_h"]) for r in cases)
    assert [sum(int(r[key]) for r in rows("S2")) for key in ("flat","fp")] == [134,137]
    assert all(float(r["OUR_hybrid_stream_t4_auroc"])>float(r["B2_native_conf_auroc"]) for r in rows("S3"))
    a3 = [r for r in rows("S7a") if r["contrast"] == "A3" and r["budget_pct"]=="20"]
    assert len(a3)==23 and len(rows("S7b"))==17
    for suite,n in zip(PANELS[:2],(7,6)):
        mobile = [r for r in a3 if r["suite"]==suite]
        assert len(mobile)==n and all(float(r["ci95_lo_pp"])<=0 for r in mobile)
    guard = rows("S11")
    assert len(guard)==80 and sum(r["conf_decision"]!=r["h_decision"] for r in guard)==7
    assert all(r["conf_decision"]==r["h_decision"] for r in guard if r["original"]=="True")
    latency = (REF/"tab3_latency.tex").read_text()
    for r in rows("S9"):
        name = r["engine"].replace(" v5.5","")
        assert f"{name} & {float(r['base_s_f']):.3f} & {float(r['t4_tot_s_f']):.3f} & {float(r['ratio']):.1f}" in latency
    times = rows("S12")
    assert len(times)==6
    for r in times:
        base = next(float(x["mean_ms"]) for x in times if x["reader"]==r["reader"] and x["mode"]=="Base")
        mean = float(r["mean_ms"])
        for metric,v in zip(("ratio_of_means","added_mean_ms","overhead_percent"),(mean/base,mean-base,100*(mean/base-1))):
            assert math.isclose(float(r[metric]),v,rel_tol=1e-12,abs_tol=1e-12)
    print("Verified manifest, JSON, score schema, populations, transitions, ranking, guard and timing claims.")


if __name__=="__main__":
    verify()


def reject_constant(token):
    raise ValueError(token)


def verify_panel_schema():
    import gzip
    schema = strict(ROOT/'score_schema.json')
    roster = strict(ROOT/'populations.json')
    with gzip.open(next(DATA.glob('*.gz'))) as f:
        records = [json.loads(line,parse_constant=lambda x: reject_constant(x)) for line in f]
    keys = set()
    for row in records:
        assert sorted(row)==schema['required']
        assert row['reader'] in schema['readers']
        assert all(row[k] in (0,1) for k in schema['binary'])
        key = tuple(row[k] for k in schema['primary_key'])
        assert key not in keys
        keys.add(key)
    for name, expected in roster.items():
        subset=[x for x in records if x['suite']==name or name=='M20-SHARED' and x['in_m20_shared']]
        ids=sorted(set(x['field_id']+' '+x['cluster_id'] for x in subset))
        assert len(subset)==expected['rows']==len(ids)*len(schema['readers'])
        assert len(ids)==expected['fields']
        assert len(set(x['cluster_id'] for x in subset))==expected['clusters']
        assert hashlib.sha256('\n'.join(ids).encode()).hexdigest()==expected['roster_sha256']


if __name__=='__main__':
    verify_panel_schema()
