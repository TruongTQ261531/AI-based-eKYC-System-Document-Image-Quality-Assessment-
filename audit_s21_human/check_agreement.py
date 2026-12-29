"""Check the reported aggregate offline, or recompute it from private inputs."""
import argparse
import hashlib
import json
from pathlib import Path

from compute_iaa import compare, load

HERE = Path(__file__).resolve().parent
TEST = range(12, 48)
TEST_SHA256 = "37e3664baa6e3ff9d240c04de10641ea3f9d75dc0d40055eda8db7abe4b244a5"


def digest(values):
    return hashlib.sha256("".join(v + "\n" for v in values).encode("utf-8")).hexdigest()


def check_archive(cache):
    fields = (cache / "labels").read_text(encoding="utf-8").split()
    pins = HERE.parent / "reviewer_artifact_v12/image_check/pins.json"
    rows = [" ".join(fields[i:i+3]) for i in range(0, len(fields), 3)]
    if len(fields) != 48 or digest(rows) != json.loads(pins.read_bytes())["labels"]:
        raise ValueError("Wrong historical reference")
    if digest(fields[TEST.start:]) != TEST_SHA256:
        raise ValueError("Unexpected test subset")


def matches(values, order):
    if (len(values) != len(TEST) or not isinstance(order, list)
            or any(type(i) is not int for i in order) or sorted(order) != list(TEST)):
        raise ValueError("Need the original permutation of 36 test rows")
    return digest(v for _, v in sorted(zip(order, values))) == TEST_SHA256


def recompute(folder):
    a, b = [load(folder / f"annotator_{k}.csv") for k in "AB"]
    order = json.loads((folder / "private_order.json").read_bytes())
    return {"n": len(a), "A_to_B": compare(a, b),
            "A_reference_exact_all": matches(a, order),
            "B_reference_exact_all": matches(b, order)}


def published():
    result = json.loads((HERE / "agreement.json").read_bytes())
    if (result["n"] != len(TEST)
            or result["A_to_B"] != dict(exact=1., kappa=1., cer=0., different=0)
            or result["A_reference_exact_all"] is not True
            or result["B_reference_exact_all"] is not True):
        raise ValueError("Aggregate differs from the published S36 result")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache", type=Path, help="Private folder containing historical labels")
    cli.add_argument("--forms", type=Path, help="Private folder containing both CSVs and their order")
    args = cli.parse_args()
    if args.cache:
        check_archive(args.cache)
        print("Verified historical digest and 36-row test digest.")
    if args.forms:
        actual = recompute(args.forms)
        print(json.dumps(actual, indent=2))
        if actual != published():
            raise SystemExit("New returns differ from the reported aggregate.")
    else:
        published()
        print("Checked published aggregate only. Private responses were not read.")
