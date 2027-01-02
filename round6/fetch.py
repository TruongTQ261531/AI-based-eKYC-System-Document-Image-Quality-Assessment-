"""Optional acquisition. Never invoked by offline analysis."""
import hashlib,json,sys,subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent


def fetch(destination,cohort):
    folder=destination.resolve()
    if folder.is_relative_to(HERE.parent):
        raise ValueError("Use private storage outside the checkout")
    source=json.loads((HERE/"DATASET_MANIFEST.json").read_bytes())[cohort]
    for obj in source["files"]:
        path=folder/obj["local"]
        assert path.resolve().is_relative_to(folder)
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        if not path.exists():
            url=f'https://huggingface.co/datasets/{source["repository"]}/resolve/{source["revision"]}/{obj["remote"]}'
            with path.open('xb') as f:
                try:
                    subprocess.run(["curl","-fsSL","--proto","=https","--max-filesize",
                                    str(obj["bytes"]),url],stdout=f,check=True)
                except BaseException:
                    path.unlink()
                    raise
        with path.open('rb') as f:
            assert path.stat().st_size==obj["bytes"] and hashlib.file_digest(f,"sha256").hexdigest()==obj["sha256"]
    print("Verified",cohort,len(source["files"]))


if __name__=="__main__":
    import os
    os.umask(0o077)
    assert __debug__
    fetch(Path(sys.argv[1]),sys.argv[2])
