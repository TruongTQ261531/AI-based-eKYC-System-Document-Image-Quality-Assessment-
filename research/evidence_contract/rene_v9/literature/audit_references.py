"""Map v9 manuscript citations to reviewed source notes. No live lookups."""
from collections import Counter
from pathlib import Path
import csv
import re

HERE = Path(__file__).resolve().parent
M = HERE.parents[3] / "manuscript_v9"


def read(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, fields, data):
    with (HERE / name).open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(data)


def main():
    bib = (M/"references.bib").read_text(encoding="utf-8")
    fields = {key: dict(re.findall(r"^\s*(\w+)\s*=\s*\{(.*?)\},?$", body, re.M))
              for key, body in re.findall(r"@\w+\{(\w+),(.*?)\n\}", bib, re.S)}
    notes = {n["key"]: n for n in read("source_notes.csv")}
    bbl = (M/"main.bbl").read_text(encoding="utf-8")
    order = re.findall(r"\\bibitem\[.*?\]%\s*\{(\w+)\}", bbl, re.S)
    if len(order) != len(fields) or len(fields) != bib.count("@") or set(order) != fields.keys() or fields.keys() != notes.keys():
        raise ValueError("Bibliography, citation notes and .bbl must agree")
    sources = {r["requested_url"]: r for r in read("source_reachability.csv")}
    for attribute in ["title", "doi", "url"]:
        values = [f[attribute].lower() for f in fields.values() if attribute in f]
        if len(values) != len(set(values)):
            raise ValueError("duplicate " + attribute)
    citations = []
    for i, line in enumerate((M/"main.tex").read_text(encoding="utf-8").splitlines(), 1):
        for group in re.findall(r"\\cite\w*\{([^{}]+)\}", re.split(r"(?<!\\)%", line)[0]):
            for key in map(str.strip, group.split(",")):
                n = notes[key]
                citations.append([key, order.index(key)+1, i, n["claim"], n["scope"], n["status"]])
    if {r[0] for r in citations} != fields.keys():
        raise ValueError("Unexpected citation coverage")
    audit = []
    for index, key in enumerate(order, 1):
        f, n = fields[key], notes[key]
        doi = f.get("doi", "")
        if doi and not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
            raise ValueError("DOI syntax " + key)
        if "arxiv.org" in f.get("url", "") and f["url"].split("/")[-1] not in f["howpublished"]:
            raise ValueError("preprint version " + key)
        source = n["source"]
        if source and n["access"] != "HISTORICAL_RECORD" and sources[source]["status"] != "200":
            raise ValueError("untraceable supporting record " + key)
        audit.append([key, index, f["title"], f["author"], f["year"],
                      f.get("booktitle", f.get("journal", f.get("howpublished"))),
                      f.get("volume", ""), f.get("number", ""), f.get("pages", f.get("articleno", "")),
                      doi, f.get("url", "https://doi.org/"+doi if doi else ""),
                      n["status"], n["access"], source, n["scope"],
                      " ".join(str(c[2]) for c in citations if c[0] == key)])
    write("reference_audit_v9.csv",
          "bib_key bbl_number title_as_cited authors_in_order_as_cited year venue_or_status volume issue "
          "pages_or_article doi url verification_status access external_evidence claim_support_and_limits main_tex_lines", audit)
    write("citation_claim_mapping.csv",
          "bib_key bbl_number main_tex_line claim_scope support_and_limits status", citations)
    print(len(audit), "references,", len(citations), "uses", dict(Counter(n["status"] for n in notes.values())))
    print("Access outcomes", Counter(r["status"] for r in sources.values()))


if __name__ == "__main__":
    main()
