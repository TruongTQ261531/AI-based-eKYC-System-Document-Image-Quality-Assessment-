"""Validate the two anonymous review PDFs after a LaTeX build (PyMuPDF and Poppler)."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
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
    info = subprocess.check_output(["pdfinfo",str(path)], text=True)
    assert not re.search(r"^(Author|Creator|Producer):[ \t]*\S",info,re.M)
    poppler=subprocess.check_output(["pdftotext","-layout",str(path),"-"],text=True)
    assert "??" not in poppler and "M519-"+"PROSP" not in poppler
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
    full_text = " ".join(" ".join(text).split())
    if main:
        assert "all 36 test identifiers shared by S21 and S23" in full_text
        assert full_text.index("OpenAI ChatGPT and Codex")<full_text.index("4.1 Replacement")
        assert 'private refit' not in full_text.lower() and 'original study' not in full_text.lower()
        assert "Anonymous" in text[0]
        start = next(i+1 for i,t in enumerate(text) if "\nReferences\n" in t)
        assert 11<=len(d)<=12 and 10<=start<=11 and len(d)-start<2 and "[42]" in "".join(text)
        assert all("Figure "+str(i)+":" in "".join(text) for i in range(1,5))
        if start==11:
            assert not re.search("[a-z]{4}",text[start-1].split("References")[0].split("\n")[-2])
        record="https://figshare.com/s/b390ba15b1eb5ce78a17"
        riskblend="https://arxiv.org/abs/2608.27704"
        for uri in (record,riskblend,"https://github.com/PaddlePaddle/PaddleOCR",
                    "https://github.com/QuickSign/docxpand/releases/tag/v1.0.0","https://arxiv.org/abs/2407.20662"):
            pages=[p.number for p in d if uri in text[p.number]]
            assert len(pages)==1,uri
            page=d[pages[0]]
            targets=[link["from"] for link in page.get_links() if link.get("uri")==uri]
            assert any(rect.intersects(word) for rect in targets for word in page.search_for(uri)),uri
        assert record in text[9] and sum(t.count("2608.27704") for t in text)==1
        refs=" ".join(" ".join(text[start-1:]).split())
        assert all(value in refs for value in ("Jun Wan","177–188","474–485","Amit Kalita",
            "Namith Nishal Raphael","Yubo Zhang","Yanjun Ma","10.1109/CVPR46437.2021.01407","arXiv:2407.20662"))
        for doi in ('10.1109/TSE.2024.3350019','10.1145/3213846.3229503',
                    '10.1109/ICSE43902.2021.00046','10.1145/3533767.3534375'):
            assert doi in refs.replace(" ",""),doi
        assert "10.36548/jiip.2026.4.014" in refs and "1620–1644" in refs
        assert "OpenAI ChatGPT and Codex" in full_text and "GPT-6" not in full_text and "IDNet" not in full_text
        assert "Table 4: Batch CPU seconds per field on 750 M519-REUSE fields." in full_text
        assert "10.1002/stvr.430" in refs and "(2012), 67–120." in refs
        assert not any(w[4]=="[" for w in d[-1].get_text("words"))
        assert all(n in refs for n in ("Lerouge","Betmont","Bres","Stepankevich","Bergès"))
        # Check the actual float, even if the build host places it on an adjacent page.
        table_page,=[p for p in d if "Table 3: Cutoff transfer" in text[p.number]]
        words=table_page.get_text("words")
        note=next(w for w in words if w[4]=="Note.")
        header=next(w for w in words if w[4]=="Population")
        assert note[1]>header[1] and abs(note[0]-header[0])<1.0
        rules=[x["rect"] for x in table_page.get_drawings() if x["rect"].width>300 and
               x["rect"].height<2 and header[1]<x["rect"].y1<note[1]]
        gap=note[1]-max(r.y1 for r in rules)
        assert gap>2,gap
        result["table3_note_gap_pt"]=round(gap,2)
        result.update(figshare_visible_and_clickable_page=10,transfer_table_page=table_page.number+1,
                      transfer_note_left_aligned=True,riskblend_link_verified=True)
        result["references_begin"]=start
        result["bibtex_advisories"]=warnings
    else:
        assert "Two human annotators independently" in full_text
        assert "36/36 test identifiers" in full_text and "character error rate 0.00" in full_text
        assert "Both returns matched the ordered SHA-256 digest" in full_text
        assert "35/36" in full_text and "1,521 pairs" in full_text
        assert "S34_geometry.csv" in full_text and "S31_width.csv" in full_text
        result["s21_s23_aggregate_present"] = True
        assert all(q in text[0] for q in ("RQ1","RQ2","RQ3"))
        headings=[27,28,30,31,34,36]
        for i in headings:
            assert len(re.findall(rf"^\s*S{i}\. ",poppler,re.M))==1
            assert not re.search(rf"^\s*[$]{i}\. ",poppler,re.M)
            assert sum(bool(re.search(rf"^S{i}\. ",t,re.M)) for t in text)==1
            assert not any(re.search(rf"^\${i}\. ",t,re.M) for t in text)
        result["verified_section_prefixes"]=headings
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
    sys.path.insert(0,str(base.parent/'revision13'))
    from pdf_audit import verify
    receipt['verified_table_rows']=verify()
    print(json.dumps(receipt,indent=2))
    if args.record:
        (base/"GATE_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n")
