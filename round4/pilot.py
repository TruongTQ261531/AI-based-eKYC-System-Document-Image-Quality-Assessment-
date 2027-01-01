"""Offline eligibility audit and locked scoring primitives. No image or network IO."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20270401
REQUIRED = (
    "version_and_processing_rights", "test_roster_100", "face_free_bona_fide_crops",
    "layout_document_copy_device_capture_map", "disjoint_document_and_layout_audit",
    "double_read_coordinates_and_truth", "blind_adjudication_and_exclusions",
    "pinned_reader_preflight", "signed_pre_ocr_draw",
)


def check_lock():
    for line in (HERE/"PILOT.sha256").read_text().splitlines():
        pin, path = line.split("  ")
        if sha256((HERE.parent/path).read_bytes()).hexdigest()!=pin:
            raise ValueError("protocol drift")
    with (HERE/"sources.csv").open() as f:
        screen = list(csv.DictReader(f))
    if len(screen)!=6 or screen[0]["source"]!="FantasyID" or screen[0]["decision"]!="HOLD":
        raise ValueError("new review required")
    # Never self-authorize from a folder, flags or arbitrary credentials.
    print("HOLD FantasyID. No authorized receipt. No OCR. Missing evidence:")
    print(*REQUIRED,sep="\n")
    return 2


def draw(rows):
    """Already admitted private ordinals (layout, original, copy, device, capture)."""
    choices, parents, seen = {}, {}, set()
    for row in rows:
        if len(row)!=5 or any(type(x) is not int or x<0 for x in row):
            raise ValueError("invalid ordinal")
        layout, doc, copy, device, capture = row
        if capture in seen or device not in (1,2) or parents.setdefault(doc,layout)!=layout:
            raise ValueError("ambiguous lineage")
        seen.add(capture)
        priority=sha256(f"R4.1/{SEED}/{layout}/{doc}/{copy}/{device}/{capture}".encode()).digest()
        key=(layout,doc,device)
        if key not in choices or priority<choices[key][0]:
            choices[key]=(priority,row)
    return [choices[k][1] for k in sorted(choices)]


def hits(y, score, k):
    if k==0:
        return 0.
    edge=np.partition(score,-k)[-k]
    higher=score>edge
    tie=score==edge
    return float(y[higher].sum()+y[tie].sum()*(k-higher.sum())/tie.sum())


def estimate(rows, fixed=False):
    # Include agreements in the cluster population before filtering.
    q=rows[rows[:,2]==1]
    k=68 if fixed else round(len(q)/5)
    r=int(q[:,3].sum())
    if k>len(q):
        return None
    a=hits(q[:,3],q[:,4],k)
    b=hits(q[:,3],q[:,5]*(1-q[:,6]),k)
    return [len(q),r,k,a,b,100*(a-b)/r if r else None]


def summarize(data, *, draws=10000):
    """Numeric columns: layout, doc, disagreement, regression, S conf, S T4, M T4."""
    x=np.asarray(data,dtype=float)
    if x.ndim!=2 or x.shape[1]!=7 or not len(x) or not np.isfinite(x).all():
        raise ValueError("incomplete data")
    if (x<0).any() or (x[:,2:]>1).any() or (x[:,:4]%1).any() or (x[:,3]>x[:,2]).any():
        raise ValueError("invalid flags or score")
    tree=defaultdict(lambda:defaultdict(list))
    parent={}
    for i,(layout,doc,*_) in enumerate(x):
        if parent.setdefault(doc,layout)!=layout:
            raise ValueError("document crosses layouts")
        tree[layout][doc].append(i)
    clusters=[list(d.values()) for d in tree.values()]
    rng=np.random.default_rng(SEED)
    point=[estimate(x,f) for f in (False,True)]
    boot=[[],[]]
    for _ in range(draws):
        idx=[]
        for i in rng.integers(len(clusters),size=len(clusters)):
            docs=clusters[i]
            for j in rng.integers(len(docs),size=len(docs)):
                idx.extend(docs[j])
        sample=x[idx]
        for f in (0,1):
            v=estimate(sample,f)
            if v and v[-1] is not None:
                boot[f].append(v[-1])
    result=[]
    for est,values in zip(point,boot,strict=True):
        valid=est and est[-1] is not None and len(tree)>1 and len(values)>=.95*draws
        ci=np.percentile(values,[2.5,97.5]).tolist() if valid else None
        result.append([est,draws-len(values),ci])
    return [len(tree),len(parent),len(x),result]


if __name__=="__main__":
    raise SystemExit(check_lock())
