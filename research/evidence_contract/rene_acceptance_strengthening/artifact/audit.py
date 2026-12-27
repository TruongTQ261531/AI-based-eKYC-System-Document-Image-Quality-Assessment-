"""Offline release checks on the actual ZIP and manuscript table inputs."""
import gzip
import json
import re
from pathlib import Path
from zipfile import ZipFile

from build import ART, HERE, PAPER, ZIP, sha


def reject(token):
    raise ValueError(token)


def audit():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    receipt = HERE/"artifact_verification_receipt.json"
    checked = json.loads(receipt.read_bytes(),parse_constant=reject)
    results = (HERE/"clean_room_results.json").read_bytes()
    run = json.loads(results,parse_constant=reject)
    assert checked["status"]==run["status"]=="PASS"
    assert checked["zip_sha256"]==run["zip_sha256"]==sha(ZIP.read_bytes())
    assert checked["clean_room_sha256"] == sha(results)
    assert all(step["exit_code"]==0 for step in run["steps"])
    assert checked["manifest_sha256"]==run["manifest_sha256"]==sha((ART/"MANIFEST.sha256").read_bytes())
    root = "reviewer_artifact_v8/"
    manifest = (ART/"MANIFEST.sha256").read_bytes()
    names = {s.split("  ",1)[1]: s.split("  ",1)[0] for s in manifest.decode().splitlines()}
    names["MANIFEST.sha256"] = sha(manifest)
    assert len(names)==run["zip_members"]==checked["zip_members"]
    with ZipFile(ZIP) as z:
        assert not z.comment
        assert sorted(z.namelist()) == sorted(root+n for n in names)
        for file,digest in names.items():
            assert re.fullmatch(r"[a-zA-Z0-9_/.-]+",file) and ".." not in file and not file.startswith("/")
            assert Path(file).suffix in {".md",".json",".csv",".gz",".tex",".lock",".py",".sha256"}
            entry = z.getinfo(root+file)
            assert not entry.extra and not entry.comment and entry.date_time==(1980,1,1,0,0,0)
            data = z.read(entry)
            assert sha(data) == digest and data == (ART/file).read_bytes(), file
            if file.endswith(".gz"):
                assert file=="data/deidentified_field_scores_v2.jsonl.gz"
                assert digest=="e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc"
                assert not (data[3] & 0x18)
                data = gzip.decompress(data)
                rows = [json.loads(line,parse_constant=reject) for line in data.splitlines()]
                assert len(rows)==15720
                keys = set("cluster_id field_id h_0q_pixel_gate h_opt_t2 h_opt_t4 in_m20_shared "
                           "is_correct native_conf null_exact_fp pred_equiv_group reader suite".split())
                for row in rows:
                    assert set(row)==keys
                    assert re.fullmatch(r"C\d{4}",row["cluster_id"]) and re.fullmatch(r"F\d{5}",row["field_id"])
            if file.endswith(".json"):
                json.loads(data,parse_constant=reject)
            assert not re.search(rb"(?i)(?:/workspace/|/(?:users|home)/|[a-z]:\\users\\|github\.com/|"
                                 rb"[\w.+-]{1,80}@[\w.-]+\.(?:com|edu|org)|truongtq|BEGIN PRIVATE KEY)", data), file
    for csv in (PAPER/"supplementary/csv").glob("S*.csv"):
        assert (ART/"reference"/csv.name).read_bytes()==csv.read_bytes(), csv.name
    for path in (ART/"reference").glob("tab*.tex"):
        assert path.read_bytes()==(PAPER/"generated"/path.name).read_bytes(), path.name
    for path in (ART/"figures").glob("*.tex"):
        assert path.read_bytes()==(PAPER/"figures"/path.name).read_bytes(),path.name
    for entry in json.loads((ART/"reference/pdf_hashes.json").read_bytes()):
        assert sha((PAPER/"figures"/entry["file"]).read_bytes())==entry["sha256"]
    for folder,script in (("analysis","queue.py"),("analysis","s8_proxy.py"),("controls","cheap_baselines.py")):
        assert (HERE.parent/folder/script).read_bytes()==(ART/"scripts"/script).read_bytes()
    for source in (ART/"reference").glob("*.csv"):
        if not source.name.startswith("S"):
            folder = "analysis" if source.stem in ("cost_effectiveness","regression_prioritization_comparison","studio_influence","guard_boundary_results","guard_confusion_matrix") else "controls"
            assert (HERE.parent/folder/source.name).read_bytes()==source.read_bytes(),source.name
    assert (HERE/"artifact_coverage_matrix.csv").read_bytes()==(ART/"artifact_coverage_matrix.csv").read_bytes()
    print(f"Checked {len(names)} archive files, manuscript references and de-identified score schema.")


if __name__=="__main__":
    audit()
