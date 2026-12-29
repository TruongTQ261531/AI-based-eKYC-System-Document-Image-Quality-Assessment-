"""Validate the two anonymous review PDFs after a LaTeX build (PyMuPDF and Poppler)."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import fitz

base = Path(__file__).resolve().parent


def inspect(stem, main):
    path = base/(stem+".pdf")
    log = path.with_suffix(".log").read_text(errors="replace")
    if main:
        blg = path.with_suffix(".blg").read_text()
        assert all(x.endswith(("in cho2026gbv","in feng2020deepgini")) and "page numbers missing" in x for x in blg.splitlines() if "Warning--" in x) and "used 37 entries" in blg
    log = log.replace(r"Package balance Warning: You have called \balance in second column", "balance advisory")
    assert not re.search(r"undefined|Warning:|Missing character|Overfull \\hbox|^!", log, re.M)
    fonts = subprocess.check_output(["pdffonts",str(path)], text=True).splitlines()[2:]
    assert fonts and all(line.split()[-5]=="yes" for line in fonts)
    d = fitz.open(path)
    assert not d.metadata["author"] and d.embfile_count()==0
    text = []
    private = re.compile(r"(?i)truongtq261531|/workspace/|/home/|file:/|[a-z]:\\users\\|localhost|\?\?")
    for p in d:
        assert all(p.rect.contains(fitz.Rect(w[:4])) for w in p.get_text("words"))
        t = p.get_text()
        assert len(t)>100 and not private.search(t)
        assert not any(private.search(link.get("uri","")) for link in p.get_links())
        text.append(t)
    result = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=len(d),
                  fonts_embedded=len(fonts),author_field_blank=True,
                  overfull_vbox_pt=re.findall(r"Overfull \\vbox \(([\d.]+)pt",log),
                  underfull_boxes=log.count("Underfull"),unresolved_citations=0)
    assert "PROSP" not in "".join(text)
    assert "M519-REUSE" in "".join(text)
    assert "S29" in "".join(text)
    if main:
        assert "Anonymous" in text[0]
        start = next(i+1 for i,t in enumerate(text) if "\nReferences\n" in t)
        assert len(d)<=12 and start<=10 and "[37]" in "".join(text)
        assert all("Figure "+str(i)+":" in "".join(text) for i in range(1,5))
        result["references_begin"]=start
    else:
        assert all(f"S{i}" in "".join(text) for i in range(1,30)) and all(f"H{i}" in "".join(text) for i in range(1,15))
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = argparse.ArgumentParser()
    p.add_argument("--record", action="store_true")
    args = p.parse_args()
    receipt = dict(version=12, status="REVIEW_BUILD", submission_ready=False,
                   primary_cfp_checked=True,cfp_basis="v10 archived call", paper=inspect("main",True),
                   supplement=inspect("supplementary/supplementary_results",False))
    print(json.dumps(receipt,indent=2))
    if args.record:
        (base/"GATE_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n")
