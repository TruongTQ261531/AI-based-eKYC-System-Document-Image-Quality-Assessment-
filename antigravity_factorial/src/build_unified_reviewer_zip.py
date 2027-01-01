"""Build a separate deterministic S1–S41, H1–H14, A1–A6 review candidate."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
R4 = ROOT / "round4"
BASE = ROOT / "manuscript_unified/artifact/reviewer_artifact_unified.zip"
BASE_HASH = "72c933b28b138bb84589bbd6f0a83bc2a4ca9bdb787c5c07f063a9f47605fb8b"
V11 = "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
SCORES = "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
EXTRAS = {"README.md":"REVIEW.md", "verify_unified.py":"verify_unified.py",
          "requirements.lock":"requirements.lock", "offline.py":"offline.py"}


def digest(b):
    return sha256(b).hexdigest()


def pack(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def payload():
    if digest(BASE.read_bytes()) != BASE_HASH:
        raise ValueError("unexpected legacy archive")
    items = {}
    with ZipFile(BASE) as base:
        for line in (R4/"allowlist.tsv").read_text().splitlines():
            origin, expected, p = line.split("\t")
            if origin not in ("checkout","legacy") or p in items or not (ROOT/p).resolve().is_relative_to(ROOT):
                raise ValueError(p)
            data = base.read(p) if origin == "legacy" else (ROOT/p).read_bytes()
            if digest(data) != expected:
                raise ValueError("frozen source changed: "+p)
            items[p] = data
    initial = items["round2/SHA256SUMS"]
    original = digest((ROOT/V11).read_bytes())
    if initial.count(f"{original}  {V11}\n".encode()) != 1:
        raise ValueError("unrecognized v11 source")
    with ZipFile(ROOT/V11) as z:
        score = z.read(SCORES)
    items[V11] = pack({SCORES: score})
    derived = digest(items[V11])
    items["round2/SOURCE_SHA256SUMS"] = initial
    items["round2/SHA256SUMS"] = initial.replace(original.encode(), derived.encode())
    provenance = dict(source=original, projected=derived, path=V11,
                      sole_member=SCORES, unchanged_member_sha256=digest(score),
                      legacy_unified=BASE_HASH)
    items["DERIVATION.json"] = (json.dumps(provenance, indent=2)+"\n").encode()
    for p, src in EXTRAS.items():
        items[p] = (R4/src).read_bytes()
    items["SHA256SUMS"] = "".join(f"{digest(data)}  {p}\n" for p,data in sorted(items.items())).encode()
    return items


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("destination", type=Path, help="external, new .zip file")
    out = ap.parse_args().destination.resolve()
    if out.suffix != ".zip" or out.is_relative_to(ROOT) or out.exists():
        ap.error("choose a new candidate outside the checkout")
    data = pack(payload())
    import sys
    sys.path.insert(0, str(R4))
    from check_release import audit
    audit(data, ROOT)
    with out.open("xb") as f:
        f.write(data)
    print(digest(data), out.name)


if __name__ == "__main__":
    main()
