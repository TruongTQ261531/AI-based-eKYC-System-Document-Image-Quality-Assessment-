"""Offline reproduction of round 2 from the checkout, no OCR or network."""

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MAIN = ROOT / "manuscript_unified"
SUPP = MAIN / "supplementary"
URL = "https://figshare.com/s/b390ba15b1eb5ce78a17"


def check_manifest():
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        with (ROOT / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == expected, name


def inspect(path, n):
    def command(*args):
        return subprocess.check_output(args, text=True)

    info = command("pdfinfo", path)
    assert not re.search(r"^Author:[ \t]*\S", info, re.MULTILINE)
    pages = command("pdftotext", "-layout", path, "-").rstrip().split("\f")
    assert len(pages) == n
    text = "\n".join(pages)
    assert not re.search(
        r"\?\?|/workspace/|/home/|[A-Z]:\\Users\\|M519-PROSP|6 of 10 planned|6/10 Same-Session",
        text,
        re.IGNORECASE,
    )
    if n == 12:
        assert [i for i, page in enumerate(pages, 1) if "References" in page] == [11]
        assert URL in pages[9] and URL in command("pdfinfo", "-url", path)
        assert not re.search(r"\b(Cloud|INCOMPLETE|G4|P1)\b|to 13\.1", text, re.IGNORECASE)
        for token in [
            "718/1,045",
            "6/83",
            "20/77",
            "20.51",
            "13.89",
            "8/10",
            "863.6",
            "450.9",
            "12.80",
        ]:
            assert token in text, token
    else:
        assert "S42." in pages[64]
        assert "S43." in pages[65]
        assert "8/10 Same-Session" in text
        assert all("S40" in page for page in pages[58:61])
        for token in [
            "39/15/14",
            "25/24/19",
            "20.51",
            "13.89",
            "0.0211",
            "0.0087",
            "718 of 1,045",
        ]:
            assert token in text, token


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    check_manifest()
    for script in ["audit", "ledger", "sensitivity", "partial", "test_audit"]:
        subprocess.run([sys.executable, "-B", HERE / (script + ".py")], check=True)
    check_manifest()
    generated = subprocess.check_output(
        [sys.executable, "-B", HERE / "render.py"], text=True
    )
    assert generated == (SUPP / "round2.tex").read_text()
    assert (
        (MAIN / "Ekyc.tex")
        .read_text()
        .startswith(r"\documentclass[sigconf,review,anonymous]{acmart}")
    )
    inspect(MAIN / "Ekyc.pdf", 12)
    inspect(SUPP / "supplementary_results_ekyc.pdf", 66)
    print(
        "PASS cache replay, tables, S40, paper layout, anonymous URL and PDF metadata"
    )


if __name__ == "__main__":
    main()
