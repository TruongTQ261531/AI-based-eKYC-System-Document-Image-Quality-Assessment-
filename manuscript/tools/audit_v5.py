"""Verify locked sources, unchanged companion evidence, and numeric exports without OCR/bootstrapping."""
from pathlib import Path
import csv, hashlib, json, gzip, zipfile, math, re
R=Path(__file__).resolve().parent.parent.parent
P=Path(__file__).resolve().parent.parent; OLD=P/"audit/reference_snapshot"
A=R/"replication"
hashes={
"research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json":"4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a",
"research/evidence_contract/g13/confirmatory_aggregate.json":"b868c96cbf09c9e4373b512c21be1722fe7ccb8c964b2ad8645c5d5b54eb6838",
"research/evidence_contract/g13/confirmatory_lock.json":"e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e",
"research/evidence_contract/g13/extension/se_testing/se05_stacked_gate_bounds.json":"3a2b1a97318314609db9fde37bb0a08fc67b9642002b5e1eeca64a45558934b2",
"research/evidence_contract/g13/extension/se_testing/se10_validation.json":"ae15b7cb06fbc935e6bbae6c26d669416035870cd88fbe9e7441c4ea597e2800",
"replication/fixed_budget_bootstrap_results_v2.json":"e28c1c2b97df49499db6f9aabac7559b8fa7b5858642df4d7ba382d3cb987bb5",
"replication/deidentified_field_scores_v2.jsonl.gz":"e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc",
"replication/ease2027_rene_artifact_v2.zip":"64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9",
"replication/clean_room_receipt.json":"7d8270adbd4828c942d32436072b6c70797cd34787edfc937dbcfac5d8e8cfeb"}
for f,h in hashes.items():assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
csvpaths=sorted((OLD/"supplementary/csv").glob("*.csv"))
assert len(csvpaths)==11, "Reference snapshot must contain exactly 11 companion CSVs"
for f in csvpaths+[OLD/"generated/numbers.tex",OLD/"references.bib"]:
    assert f.read_bytes()==(P/f.relative_to(OLD)).read_bytes(),f.name
oldtex=(OLD/"supplementary/supplementary_results.tex").read_text()
newtex=(P/"supplementary/supplementary_results.tex").read_text()
a=re.findall(r"\\begin\{tabular\}.*?\\end\{tabular\}",oldtex,re.S); b=re.findall(r"\\begin\{tabular\}.*?\\end\{tabular\}",newtex,re.S)
assert len(a)==len(b)==12
for x,y in zip(a,b):
    assert x.replace(r"Separate marginal & FI-ID (P) & Alphanum. diff. & --$\to$0.455","Separate marginal & FI-ID (P) & Alphanum. diff. & n/a; 0.455")==y
with zipfile.ZipFile(A/"ease2027_rene_artifact_v2.zip") as z:
    for line in z.read("MANIFEST.sha256").decode().strip().splitlines():
        h,f=line.split(maxsplit=1); assert hashlib.sha256(z.read(f.strip())).hexdigest()==h
    assert z.read("data/fixed_budget_bootstrap_results_v2.json")== (A/"fixed_budget_bootstrap_results_v2.json").read_bytes()
    assert z.read("data/deidentified_field_scores_v2.jsonl.gz")== (A/"deidentified_field_scores_v2.jsonl.gz").read_bytes()
with gzip.open(A/"deidentified_field_scores_v2.jsonl.gz","rt") as f:
    rows=[json.loads(l) for l in f]
assert len(rows)==15720 and len(rows[0])==12
v=json.loads((A/"fixed_budget_bootstrap_results_v2.json").read_text())
suite={"m519_prosp":"M519-PROSP","m519_test":"M519-TEST","m20_conf_shared":"M20-SHARED","m20_conf_all":"M20-ALL1644"}
index={(suite[t["suite"]],p["source"],p["target"]):p for t in v["panels"] for p in t["pairs"]}
assert len(index)==40
co={"A1":"J-CODH T4 minus OLD CONF","A2":"J-CODH T2 minus OLD CONF","A3":"J-CODH T4 minus OLD H"}
def csvrows(name):return list(csv.DictReader((P/"supplementary/csv"/name).open()))
supported=csvrows("S7a_bootci_23_supported_10_20_30.csv"); checks=0; maxerr=0.
for row in supported:
    p=index[(row["suite"],row["src"],row["tgt"])]
    assert p["status"]=="cluster_support_ge_10"
    for a,b in [("n_dis","disagreements"),("n_ce","c_to_e"),("k_ce","positive_c_to_e_clusters"),("k_non","negative_clusters")]:
        assert int(row[a])==p[b]
    d=p["paired_delta_ci95"][co[row["contrast"]]]["delta_recall_at_"+row["budget_pct"]+"_pct"]
    for a,b in [("est_pp","estimate"),("ci95_lo_pp","ci95_low"),("ci95_hi_pp","ci95_high")]:
        e=abs(float(row[a])-100*d[b]);assert e<=.000050001,(row,a,e)
        maxerr=max(maxerr,e);checks+=1
assert len(supported)==23*3*3
supp=csvrows("S7b_17_suppressed_pairs.csv")
assert len(supp)==17
for row in supp:
    p=index[(row["suite"],row["src"],row["tgt"])]
    assert min(int(row["k_ce"]),int(row["k_non"]))<10 and p["status"]!="cluster_support_ge_10"
assert len(csvrows("S6_triage_39_pairs.csv"))==39
assert len(re.findall(r"\\bibitem", (P/"main.bbl").read_text()))==30
source=(P/"main.tex").read_text()
assert r"\documentclass[sigconf,review,anonymous]{acmart}" in source
assert "HTTP 403" not in source
receipt={"status":"LOCK_AND_EXPORT_PASS","locked_files":len(hashes),"locked_hashes":hashes,"unchanged_supplementary_csvs":len(csvpaths),"supplementary_tabular_blocks_checked":12,"supplementary_numeric_cells_preserved":True,"supplementary_missing_value_marker_clarified":True,"unchanged_numeric_macros":True,"unchanged_bibliography":True,"reviewer_zip_original":True,"zip_manifest":"PASS","field_export_rows":len(rows),"field_export_columns":len(rows[0]),"directed_pairs":40,"point_AP_rows":39,"supported_pairs":23,"suppressed_pairs":17,"verified_fixed_budget_csv_cells":checks,"max_csv_rounding_error_pp":maxerr,"new_OCR_inference_calls":0,"new_bootstrap_runs":0,"qualification":"Verifies bytes and exported values; not a new complete clean-room reanalysis or proof of every prose claim."}
(P/"audit/LOCK_AND_EXPORT_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps(receipt,indent=2))
