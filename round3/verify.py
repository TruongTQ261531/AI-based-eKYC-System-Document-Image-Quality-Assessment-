"""Verify inputs, new tables and PDFs without running prior experiments."""

import argparse
import importlib.util
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from project import project
from render import render
from validate import (
    HERE,
    ROOT,
    allocation,
    compare,
    cycle,
    diagnostic,
    errors,
    full_replay,
    lolo,
    manifest,
    read,
    ref,
    source,
)


def papers():
    main = ROOT / "manuscript_unified"
    supp = main / "supplementary"
    assert render() == (supp / "round3.tex").read_text()
    # Reuse only the static PDF inspection. No prior analysis scripts are invoked.
    spec = importlib.util.spec_from_file_location(
        "pdfchecks", ROOT / "round2/verify.py"
    )
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    checks.check_manifest()
    assert (
        (main / "Ekyc.tex")
        .read_text()
        .startswith(r"\documentclass[sigconf,review,anonymous]{acmart}")
    )
    for pdf, n, tokens in [
        (
            main / "Ekyc.pdf",
            12,
            [
                "1,319",
                "1,135",
                "10.53",
                "15.15",
                "0.0886",
                "0.0212",
                "139.5",
                "58.55",
                "72.90",
                "26/40",
                "25/40",
            ],
        ),
        (
            supp / "supplementary_results_ekyc.pdf",
            66,
            [
                "0.1438",
                "0.0886",
                "0.0212",
                "0.0412",
                "72.90",
                "58.55",
                "139.5",
                "13/14",
                "28/26",
                "15/23",
                "26/25",
                "48.4",
            ],
        ),
    ]:
        checks.inspect(pdf, n)
        pages = (
            subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True)
            .rstrip()
            .split("\f")
        )
        section = pages[:10] if n == 12 else pages[61:64]
        if n == 66:
            assert "S42." in pages[64]
            assert "S43." in pages[65]
            assert all("S41" in p for p in section)
        for token in tokens:
            assert token in "".join(section), token
    print("PASS paper 10+2, supplement 66, S40/S41, anonymous URL and metadata")


def checks():
    df = source()
    compare(allocation(df), ref["phase1B_s33c_allocation_reversal"])
    for k, i, f in [("S_to_M", 3, 68), ("M_to_S", 4, 68), ("v5_to_M", 2, 101)]:
        compare(lolo(df, i, f), ref["phase1B_leave_one_layout_out"][k])
        if i == 2:
            continue
        for key, d in zip(["k50", "pct20"], diagnostic(df[~df.seen], i, 20270302 + i)):
            compare(d, read(HERE / "out/tails.json")[f"boot_{k}_{key}"])
    print(
        "PASS 27 deletions, S33c, independent purge resampling,",
        len(cycle(df)),
        "fusion rows and",
        errors(),
    )


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inputs", type=Path, help="directory of the five original pinned CSVs"
    )
    parser.add_argument(
        "--static", action="store_true", help="hash and paper checks only"
    )
    args = parser.parse_args()
    assert not (args.inputs and args.static)
    manifest(HERE, HERE / "SHA256SUMS")
    papers()
    if args.static:
        return
    if args.inputs:
        full_replay(args.inputs)
    else:
        print(
            "Rebuilding all five CSVs from the checkout and checking original SHA-256 pins."
        )
        with TemporaryDirectory() as temp:
            project(Path(temp))
            full_replay(Path(temp))
    checks()


if __name__ == "__main__":
    main()
