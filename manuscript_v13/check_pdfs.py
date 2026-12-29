"""Validate the two anonymous review PDFs after a LaTeX build (PyMuPDF and Poppler)."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import pymupdf as fitz

base = Path(__file__).resolve().parent


def inspect(stem, main):
    path = base/(stem+".pdf")
    log = path.with_suffix(".log").read_text(errors="replace")
    if main:
        assert path.with_suffix(".tex").read_text().startswith(r"\documentclass[sigconf,review,anonymous]{acmart}")
        blg = path.with_suffix(".blg").read_text()
        warnings=[x for x in blg.splitlines() if 'Warning--' in x]
        assert all('page numbers missing' in x and 'srinivasan2026riskblend' in x for x in warnings),warnings
        assert "used 42 entries" in blg and "error message" not in blg
    assert not re.search(r"undefined|Warning:|Missing character|Overfull \\hbox|^!", log, re.M)
    fonts = subprocess.check_output(["pdffonts",str(path)], text=True).splitlines()[2:]
    assert fonts and all(line.split()[-5]=="yes" for line in fonts)
    d = fitz.open(path)
    assert not any(d.metadata[k] for k in ("author","creator","producer")) and d.embfile_count()==0
    text = []
    private = re.compile(r"(?i)/workspace/|/home/|file:/|[a-z]:\\users\\|localhost|\?\?")
    for p in d:
        assert all(p.rect.contains(fitz.Rect(w[:4])) for w in p.get_text("words"))
        t = p.get_text()
        assert len(t)>100 and not private.search(t)
        assert not any(private.search(link.get("uri","")) for link in p.get_links())
        text.append(t)
    result = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=len(d),
                  fonts_embedded=len(fonts),author_field_blank=True,creator_field_blank=True,producer_field_blank=True,overfull_hboxes=0,
                  overfull_vbox_pt=re.findall(r"Overfull \\vbox \(([\d.]+)pt",log),
                  underfull_boxes=log.count("Underfull"),unresolved_citations=0)
    assert "PROSP" not in "".join(text)
    assert "M519-REUSE" in "".join(text)
    assert "S36" in "".join(text)
    if main:
        assert "Anonymous" in text[0]
        start = next(i+1 for i,t in enumerate(text) if "\nReferences\n" in t)
        assert 11<=len(d)<=12 and 10<=start<=11 and len(d)-start<2 and "[42]" in "".join(text)
        assert all("Figure "+str(i)+":" in "".join(text) for i in range(1,5))
        if start==11:
            assert not re.search("[a-z]{4}",text[start-1].split("References")[0].split("\n")[-2])
        assert any("figshare.com/s/b390ba15b1eb5ce78a17" in x.get("uri","") for page in d for x in page.get_links())
        result["references_begin"]=start
        result["bibtex_advisories"]=warnings
    else:
        assert all(f"S{i}" in "".join(text) for i in range(1,37)) and all(f"H{i}" in "".join(text) for i in range(1,15))
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = argparse.ArgumentParser()
    p.add_argument("--record", action="store_true")
    args = p.parse_args()
    receipt = dict(version=13, status="REVIEW_BUILD", submission_ready=False,
                   primary_cfp_checked=True,cfp_basis="Archived EASE 2027 RENE call, lines 324-372",
                   cfp_sha256="a2782dc29ccfb1c6dce2e24b36ed3507a26fd3dd6c14ea30224a6fa9d78cee60", paper=inspect("Ekyc",True),
                   supplement=inspect("supplementary/supplementary_results_ekyc",False))
    print(json.dumps(receipt,indent=2))
    if args.record:
        (base/"GATE_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n")
