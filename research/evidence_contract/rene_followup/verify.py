"""Verify the execution plan and historical inputs against the phase-one commit."""
from hashlib import file_digest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify_plan():
    manifest = HERE/"SHA256SUMS"
    entries = manifest.read_text(encoding="utf-8").splitlines()
    root = HERE.parents[2]
    paths = set()
    for line in entries:
        expected, name = line.split("  ", 1)
        path = (root/name).resolve()
        if not path.is_relative_to(root) or path in paths:
            raise ValueError("Invalid manifest path")
        paths.add(path)
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Phase-one checksum mismatch for "+name)
    if not {HERE/"protocol.json", HERE/"PROTOCOL.md", *HERE.glob("*.py")} <= paths:
        raise ValueError("Incomplete execution manifest")
    return len(paths)


if __name__ == "__main__":
    print(f"Verified {verify_plan()} locked files.")
