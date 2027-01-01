"""Independent file, provenance, privacy and publication checks. No builder imports."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import re
import subprocess
import sys
import pymupdf

HERE = Path(__file__).resolve().parent
V11 = "research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip"
FIELD = "reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz"
BASE = "manuscript_unified/artifact/reviewer_artifact_unified.zip"
PDFS = {"manuscript_unified/Ekyc.pdf":12,
        "manuscript_unified/supplementary/supplementary_results_ekyc.pdf":64}
TOKENS = re.compile(r"truongtq|truong[ _.-]+t[ _.-]*q|261531@|github\.com/truong|file://"
                    r"|/(?:workspace|home|Users|mnt/data|tmp|opt)/[\w.-]|[A-Za-z]:[\\/](?:Users|Documents|Windows)"
                    r"|BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[a-z0-9]{30,}|github_pat_|AKIA[A-Z0-9]{16}"
                    r"|\b[\w.+-]+@[\w-]+\.(?:com|org|edu|net|vn|dev|io|ac|gov)\b", re.I)
TEXT = set(".bib .csv .json .jsonl .lock .log .md .py .sha256 .tex .txt".split())
EXTRAS = {"README.md":"REVIEW.md", "requirements.lock":"requirements.lock",
          "verify_unified.py":"verify_unified.py","offline.py":"offline.py"}


def h(b):
    return sha256(b).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def textcheck(s, name):
    require(not TOKENS.search(s) and "\0" not in s, "blocked string in "+name)


def pdf(name, b):
    with pymupdf.open(stream=b,filetype="pdf") as doc:
        require(not doc.metadata["author"] and not doc.is_encrypted and not doc.embfile_count(),name)
        textcheck(str(doc.metadata)+doc.get_xml_metadata(),name)
        require(doc.page_count == PDFS.get(name,1),name)
        for p in doc:
            textcheck(p.get_text().replace("\0","")+str(p.get_links()),name)
            require(not p.get_images() and not list(p.annots()),"image or annotation "+name)
            require(all(x["kind"] in (1,2,4) for x in p.get_links()), "unsafe link "+name)
    if name in PDFS:
        txt = subprocess.check_output(["pdftotext","-","-"],input=b).decode()
        textcheck(txt,name)
        pages = txt.rstrip().split("\f")
        require(len(pages)==PDFS[name] and "??" not in txt and "M519-PROSP" not in txt,name)
        if len(pages)==12:
            refs = re.findall(r"^\[(\d+)\] ", "\n".join(pages[10:]),re.M)
            require(sorted(map(int,refs))==list(range(1,62)) and "References" in pages[10],str(refs))
            require("https://figshare.com/s/b390ba15b1eb5ce78a17" in pages[9],name)
            print("PASS body 1-10, references 1-61 on pages 11-12, Figshare preserved")
        else:
            require(all(x in txt for x in ("S40.", "S41.", "A6.", "8/10")),name)
        print("PASS PDF",name, len(pages),h(b))


def unpack(b, counts, level=0):
    require(level<=1,"unexpected nested archive")
    out = {}
    with ZipFile(BytesIO(b)) as z:
        require(not z.comment and len({p.casefold() for p in z.namelist()})==len(z.infolist()),"duplicate or comment")
        require(sum(i.file_size for i in z.infolist())<300_000_000,"size")
        for i in z.infolist():
            n = i.filename
            textcheck(n,n)
            require(re.fullmatch(r"[A-Za-z0-9._+/-]+",n) and not {"",".",".."} & set(n.split("/"))
                    and not i.comment and i.external_attr >> 28 in (0,8),n)
            x = out[n] = z.read(i)
            ext = Path(n).suffix.lower()
            counts[level,ext]+=1
            if ext==".zip":
                nested = unpack(x,counts,level+1)
                if n==V11:
                    require(set(nested)=={FIELD},n)
                else:
                    require(n=="reviewer_artifact_v12/historical.zip" and
                            h(x)=="d9b14dc7564accc878a297351a00e359abf22e6f737d5568080e5ae62019f429",n)
            elif ext==".pdf":
                pdf(n,x)
            elif ext==".gz":
                require(n==FIELD and x[3]==0,n)
                data=gzip.decompress(x).decode()
                textcheck(data,n)
                lines=data.splitlines()
                require(len(lines)==15720,n)
                for line in lines:
                    r=json.loads(line)
                    require(set(r)==set("cluster_id field_id h_0q_pixel_gate h_opt_t2 h_opt_t4 in_m20_shared is_correct native_conf null_exact_fp pred_equiv_group reader suite".split()),n)
                    require(re.fullmatch("F[0-9]+",r["field_id"]) and re.fullmatch("C[0-9]+",r["cluster_id"]),n)
                    require(all(isinstance(v,(int,float)) for k,v in r.items() if k not in {"cluster_id","field_id","reader","suite"}),n)
            else:
                require(ext in TEXT or Path(n).name in ("SHA256SUMS","SOURCE_SHA256SUMS"),n)
                s=x.decode("utf-8-sig")
                textcheck(s,n)
                if ext in (".json",".jsonl"):
                    require(not re.search(r'"(?:truth|pred|text|filename|prediction|raw_text|transcription|password|secret|email|phone|id_number)"\s*:\s*"',s,re.I),n)
    return out


def audit(b, root):
    counts=Counter()
    files=unpack(b,counts)
    pins={}
    for line in (HERE/"allowlist.tsv").read_text().splitlines():
        source, expected, p=line.split("\t")
        require(p not in pins,p)
        pins[p]=expected
        if source=="checkout":
            require(h((root/p).read_bytes())==expected,p)
    pins["round2/SOURCE_SHA256SUMS"]=pins.pop("round2/SHA256SUMS")
    for p,src in EXTRAS.items():
        pins[p]=h((HERE/src).read_bytes())
    for p,d in pins.items():
        require(h(files[p])==d,p)
    require(set(files)==set(pins)|{V11,"SHA256SUMS","DERIVATION.json","round2/SHA256SUMS"},"unexpected files")
    manifest=files.pop("SHA256SUMS").decode().splitlines()
    require(manifest==[h(files[p])+"  "+p for p in sorted(files)],"manifest")
    old=h((root/V11).read_bytes())
    with ZipFile(root/V11) as a, ZipFile(BytesIO(files[V11])) as proj:
        original=a.read(FIELD)
        require(proj.read(FIELD)==original,"score projection")
    info=json.loads(files["DERIVATION.json"])
    require(info==dict(source=old,path=V11,projected=h(files[V11]),sole_member=FIELD,
                       unchanged_member_sha256=h(original),legacy_unified=h((root/BASE).read_bytes())),"provenance")
    src=files["round2/SOURCE_SHA256SUMS"]
    require(src.count(old.encode())==1 and src.replace(old.encode(),h(files[V11]).encode())==files["round2/SHA256SUMS"],"projection digest")
    print("PASS exact allowlist, source pins, single v11 member (15720 rows), original and projected digests")
    print("PASS archive privacy scan",len(files)+1,"members,",sum(v for (k,_),v in counts.items() if k),
          "nested,",counts[0,".pdf"],"PDFs,",counts[1,".gz"],"gzip streams")
    print("SHA256",h(b))


if __name__=="__main__":
    audit(Path(sys.argv[1]).read_bytes(),HERE.parent)
