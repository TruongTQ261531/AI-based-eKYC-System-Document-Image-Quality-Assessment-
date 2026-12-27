"""Extract the sealed ZIP in a fresh directory and run a new isolated installation."""
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZIP = HERE/"reviewer_artifact_v8.zip"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    result = dict(zip_sha256=sha(ZIP), python=platform.python_version(),
                  platform=platform.system()+" "+platform.machine(),
                  steps=[], inference_calls=0)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(root)
        pkg = root/"reviewer_artifact_v8"
        manifest = pkg/"MANIFEST.sha256"
        listed = {line.split("  ",1)[1] for line in manifest.read_text().splitlines()}
        actual = {p.relative_to(pkg).as_posix() for p in pkg.rglob("*") if p.is_file()}
        if actual != listed | {manifest.name}:
            raise ValueError("Manifest membership mismatch")
        result.update(manifest_sha256=sha(manifest),zip_members=len(actual))
        env = dict(os.environ, PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
                   OPENBLAS_NUM_THREADS="1",PIP_DISABLE_PIP_VERSION_CHECK="1")
        env.pop("PYTHONPATH",None)
        py = root/"env/bin/python"
        subprocess.run([sys.executable,"-m","venv",root/"env"],cwd=root,check=True,env=env)
        def run(*args):
            print(*args,flush=True)
            start = time.monotonic()
            ret = subprocess.run([py,*args],cwd=pkg,env=env,stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,text=True)
            if ret.returncode:
                print(ret.stdout)
                ret.check_returncode()
            result["steps"].append(dict(args=args,exit_code=ret.returncode,
                                        elapsed_seconds=round(time.monotonic()-start,2)))
            if "install" not in args:
                result["steps"][-1]["stdout"] = ret.stdout.strip().splitlines()
        run("-m","pip","install","-r","requirements.lock")
        env["PIP_NO_INDEX"]="1"
        run("-m","pip","check")
        run("-m","pip","freeze")
        run("smoke_test.py")
        run("reproduce_figures.py","--exact")
        run("reproduce_statistics.py")
        run("verify_claims.py")
        result["output_sha256"] = {p.relative_to(pkg).as_posix():sha(p)
                                   for p in sorted((pkg/"results").rglob("*")) if p.is_file()}
    if sha(ZIP)!=result["zip_sha256"]:
        raise ValueError("Archive changed during verification")
    result["status"]="PASS"
    (HERE/"clean_room_results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    receipt = {k:result[k] for k in ("status","zip_sha256","manifest_sha256","zip_members","inference_calls")}
    receipt["clean_room_sha256"] = sha(HERE/"clean_room_results.json")
    (HERE/"artifact_verification_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(receipt)


if __name__=="__main__":
    main()
