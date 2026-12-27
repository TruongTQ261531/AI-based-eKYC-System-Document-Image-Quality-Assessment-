"""Assemble the reviewer ZIP from allowlisted inputs. Run from any directory."""
import hashlib
import json
import math
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAPER = ROOT / "manuscript_v8"
ART = ROOT / "reviewer_artifact_v8"
EVIDENCE = HERE.parents[1]
ZIP = HERE / "reviewer_artifact_v8.zip"
files = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def put(name, data):
    if isinstance(data, str):
        data = data.encode()
    if re.search(rb"(?i)(?:/workspace/|/(?:users|home)/|[a-z]:\\users\\|github\.com/|@gmail\.com|truongtq|BEGIN PRIVATE KEY)", data):
        raise ValueError(f"check for identifying text in {name}")
    files[name] = data


def strict(name, raw):
    """Keep path-level reasons outside numeric trees to retain the original schema."""
    missing = {}
    def clean(value, path="", suppressed=False):
        if isinstance(value, dict):
            return {k: clean(v, path+"/"+k, value.get("underpowered_suppressed", False))
                    for k, v in value.items()}
        if isinstance(value, list):
            return [clean(v, path+"/"+str(i)) for i, v in enumerate(value)]
        if value is None or (isinstance(value, float) and not math.isfinite(value)):
            missing[path] = ("LOW_CLUSTER_SUPPORT" if suppressed else
                             "SOURCE_NULL" if value is None else
                             "SOURCE_UNDEFINED" if math.isnan(value) else "NONFINITE_THRESHOLD")
            return None
        return value
    obj = clean(json.loads(raw))
    path = "data/"+name+".json"
    put(path, json.dumps(obj, allow_nan=False, indent=2)+"\n")
    put("data/"+name+"_reasons.json", json.dumps(dict(source_sha256=sha(raw), null_reasons=missing),
                                                 allow_nan=False, indent=2)+"\n")
    return sha(files[path])


def assemble():
    v2 = ROOT/"replication/ease2027_rene_artifact_v2.zip"
    assert sha(v2.read_bytes()) == "64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9"
    with ZipFile(v2) as z:
        for name in ("data/deidentified_field_scores_v2.jsonl.gz", "data/fixed_budget_bootstrap_results_v2.json",
                     "scripts/reproduce_fixed_budget_from_deidentified.py", "src/codh_core.py",
                     "src/field_adapter.py", "tests/test_codh_core.py"):
            put(name, z.read(name))
        put("requirements.lock", "\n".join(line for line in z.read("requirements.txt").decode().splitlines()
                                           if "==" in line)+"\n")
        study = z.read("data/confirmatory_novelty_aggregate.json")
    replay = (EVIDENCE/"g13/extension/se_testing/se08r_aggregate.json").read_bytes()
    assert sha(replay) == "34cb7564a8ca1f20b2210e27e6039522688b520af5cd51e575a51a73397e6d29"
    study_sha = strict("confirmatory_novelty_aggregate", study)
    replay_sha = strict("se08r_aggregate", replay)
    source = (ROOT/"manuscript/tools/check_v6.py").read_text().split("def check():")[0]
    source = source[source.index("PANELS ="):].replace(sha(study), study_sha)
    source = source.replace("on every evaluated pair.", "on all 40 original comparisons.")
    put("scripts/transfer.py", 'import hashlib\nimport json\nfrom pathlib import Path\n'
        'SOURCE = Path(__file__).resolve().parents[1]/"data/confirmatory_novelty_aggregate.json"\n'+source.rstrip()+'\n')
    for stem in ("analysis","historical","power"):
        code = (EVIDENCE/"rene_followup"/(stem+".py")).read_text()
        put("scripts/"+stem+".py", code.replace("ROOT = HERE.parents[2]", "ROOT = HERE.parent")
            .replace("replication/", "data/"))
    for name in ("README.md", "environment.json", "smoke_test.py", "verify_claims.py", "reproduce_tables.py",
                 "reproduce_figures.py", "reproduce_statistics.py", "tests/test_replay.py"):
        put(name, (ART/name).read_bytes())
    put("artifact_coverage_matrix.csv", (HERE/"artifact_coverage_matrix.csv").read_bytes())
    for name in (
        "S1_baseline_m20_cap", "S1c_validation_replay", "S2_null_fixed_points",
        "S3_m519_prosp_all_signals", "S4_m20_studio_and_taxonomy", "S5a_cutoff_transfer_full",
        "S5b_cross_dataset_transfer", "S6_triage_39_pairs", "S7a_bootci_23_supported_10_20_30",
        "S7b_17_suppressed_pairs", "S8_forensic_6_plus_1", "S9_latency_breakdown",
        "S10_planning", "S11_historical", "S12_timing", "S13_review_yield", "S14_gated_confidence",
    ):
        path = PAPER/"supplementary/csv"/(name+".csv")
        put("reference/"+path.name, path.read_bytes())
    for name in ("tab1_suites", "tab2_transfer", "tab3_latency"):
        put("reference/"+name+".tex", (PAPER/"generated"/(name+".tex")).read_bytes())
    for sub, script, tables in [
        ("analysis","queue",["cost_effectiveness","regression_prioritization_comparison"]),
        ("controls","cheap_baselines",["cheap_baselines_contrasts","cheap_baselines_results",
         "extraction_sensitivity","failure_attribution_matrix","hidden_regression_sensitivity",
         "pixel_gate_confusion_matrix","query_accounting","semantic_sensitivity","taxonomy_sensitivity"])]:
        source = HERE.parent/sub
        put("scripts/"+script+".py", (source/(script+".py")).read_bytes())
        for table in tables:
            put("reference/"+table+".csv", (source/(table+".csv")).read_bytes())
    put("scripts/s8_proxy.py", (HERE.parent/"analysis/s8_proxy.py").read_bytes())
    put("tests/test_cheap_baselines.py", (HERE.parent/"controls/test_cheap_baselines.py").read_text()
        .replace("from cheap_baselines import", "from scripts.cheap_baselines import"))
    sensitivity = (HERE.parent/"analysis/sensitivity.py").read_text()
    sensitivity = sensitivity.replace('HERE.parents[3]', 'HERE.parent').replace(
        "replication/", "data/").replace("manuscript_v8/supplementary/csv/", "reference/")
    put("scripts/sensitivity.py", sensitivity)
    for name in ("studio_influence", "guard_boundary_results", "guard_confusion_matrix"):
        put("reference/"+name+".csv", (HERE.parent/"analysis"/(name+".csv")).read_bytes())
    figures = PAPER/"figures"
    code = (figures/"draw.py").read_text()
    assert sha(study) in code and sha(replay) in code
    code = code.replace(sha(study), study_sha).replace(sha(replay), replay_sha)
    code = code.replace('ROOT = HERE.parents[1]', 'ROOT = HERE.parent')
    code = code.replace("research/evidence_contract", "data").replace("supplementary/csv","reference")
    code = code.replace("g13/extension/se_testing/", "").replace("novelty_expansion/", "")
    put("figures/draw.py", code)
    for name in ("style", "workflow","ranking","forest","yield","ranking-values","forest-values",
                 "replay-values","yield-values"):
        put("figures/"+name+".tex", (figures/(name+".tex")).read_bytes())
    metadata = json.loads((figures/"asset_manifest.json").read_bytes())
    put("reference/pdf_hashes.json", json.dumps(metadata["figures"], indent=2)+"\n")


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    assemble()
    manifest = "".join(f"{sha(files[n])}  {n}\n" for n in sorted(files))
    put("MANIFEST.sha256", manifest)
    for name, data in files.items():
        path = ART/name
        path.parent.mkdir(exist_ok=True, parents=True)
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
    with ZipFile(ZIP, "w") as z:
        for name in sorted(files):
            info = ZipInfo("reviewer_artifact_v8/"+name)
            info.external_attr = 0o100644 << 16
            z.writestr(info, files[name], compress_type=ZIP_DEFLATED, compresslevel=9)
    print(len(files), "files", sha(ZIP.read_bytes()))


if __name__ == "__main__":
    main()
