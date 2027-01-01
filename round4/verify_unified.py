"""Run in an extracted review candidate, with assertions enabled."""
import hashlib
import os
import re
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent
CORE = """audit_s21_human/check_agreement revision13/window_check doc45/report
revision13/tests revision13/stats13 revision13/baselines revision13/diagnostics
revision13/temperature revision13/sensitivity revision13/live_checks revision13/release_tests
revision13/refit revision13/release_stats revision13/probe_analysis reviewer_artifact_v12/verify""".split()


def integrity():
    rows = [x.split("  ", 1) for x in (ROOT/"SHA256SUMS").read_text().splitlines()]
    files = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
    assert len(rows) == len(files)-1 and {p for _,p in rows} == files - {"SHA256SUMS"}
    for h, p in rows:
        assert not (ROOT/p).is_symlink() and hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == h, p
    print("PASS manifest and exact file set",len(rows),flush=True)


def replay(work):
    def run(*args, incomplete=False):
        print("python -B", *args, flush=True)
        result = subprocess.run([sys.executable,"-B",*args],cwd=work,stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,text=True)
        print(re.sub(r"/tmp/(?:tmp[\w-]+/)*", "<temp>/", result.stdout.strip()),flush=True)
        if incomplete:
            assert result.returncode == 1 and result.stdout.strip().endswith("No completed ten-block run is present.")
            print("PASS rejection of incomplete G4. Round 2 checks 8/10. S35 primary.")
        else:
            result.check_returncode()
    for name in CORE:
        run(name+".py")
    run("antigravity_delta/g4/test_report.py")
    run("antigravity_delta/g4/report.py",incomplete=True)
    for folder in ["antigravity_delta","antigravity_factorial"]:
        run("-m","pytest","-p","no:cacheprovider","-q",folder+"/tests")
    run("round2/verify.py")
    run("round3/test_validation.py")
    run("round3/verify.py")


if __name__ == "__main__":
    if not __debug__ or sys.version_info[:2] != (3,12):
        raise RuntimeError("use CPython 3.12 without -O")
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    integrity()
    with tempfile.TemporaryDirectory() as tmp:
        replay(shutil.copytree(ROOT,Path(tmp)/"review"))
    integrity()
    print("PASS full offline score replay. No OCR, acquisition or CPU benchmark.")
