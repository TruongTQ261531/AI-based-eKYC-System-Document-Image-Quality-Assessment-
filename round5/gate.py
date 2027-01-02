"""Local metadata adapter. No images or OCR. No source is authorized by this module."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import cv2
import numpy as np

HERE=Path(__file__).resolve().parent
RECEIPTS=("source_version","licence","aggregate_rights","crosswalk","orientation",
          "blind_read_A","blind_read_B","adjudication","crop_safety","reader_pins")


def need(test,code):
    if not test:
        raise ValueError(code)


def project(size,frame,quad,box):
    """Pixel-edge coordinates. Confirmed TL TR BR BL order is mandatory."""
    w,h=size
    fw,fh=frame
    left,top,right,bottom=box
    need(0<=left<right<=w and 0<=top<bottom<=h and fw>0 and fh>0,"rectangle")
    q=np.asarray(quad,np.float32)
    need(q.shape==(4,2) and np.isfinite(q).all() and (q>=0).all() and
         (q<=[fw,fh]).all() and cv2.isContourConvex(q) and cv2.contourArea(q,oriented=True)>1,"quad")
    src=np.float32([[0,0],[w,0],[w,h],[0,h]])
    matrix=cv2.getPerspectiveTransform(src,q)
    need(np.isfinite(matrix).all() and np.linalg.cond(matrix)<1e10,"unstable")
    rect=np.float32([[left,top],[right,top],[right,bottom],[left,bottom]])
    out=cv2.perspectiveTransform(rect[None],matrix)[0]
    need(cv2.contourArea(out,oriented=True)>1 and (out>=0).all() and (out<=[fw,fh]).all(),"projection")
    return out


def compatible(value,alphabet):
    return isinstance(value,str) and bool(re.fullmatch("[a-zA-Z0-9]+",value)) and set(value)<=alphabet


def draw(keys):
    """Keys are private integer layout, document, copy, device, capture tuples."""
    rank=lambda v: sha256(("R5.1/"+"/".join(map(str,v))).encode()).digest()
    groups=defaultdict(list)
    for row in keys:
        groups[row[:2]].append(row)
    return [x for key in sorted(groups,key=rank)[:100] for x in sorted(groups[key],key=rank)[:2]]


def audit(rows,alphabet,prior_layout,prior_doc):
    need(prior_layout and prior_doc,"unknown exposure")
    accepted=[]
    docs,owners,captures={},{},set()
    for r in rows:
        key=tuple(r[k] for k in ("layout","document","copy","device","capture"))
        need(all(type(x) is int and x>=0 for x in key),"ordinal")
        layout,doc,copy,device,cap=key
        need(cap not in captures and owners.setdefault(copy,doc)==doc and
             docs.setdefault(doc,layout)==layout,"duplicate or ambiguous lineage")
        captures.add(cap)
        need(doc not in prior_doc and layout not in prior_layout,"exposure")
        need(all(r.get(k) is True for k in ("synthetic","bona_fide","portrait_free","ordered",
               "independent_reference","blind_geometry","adjudicated","readable")),"unverified field")
        need(r["role"]=="document_number" and compatible(r["value"],alphabet),"role or vocabulary")
        project(r["size"],r["frame"],r["quad"],r["box"])
        accepted.append(key)
    need(accepted,"empty roster")
    return draw(accepted)


def ingest(manifest,pin,vocabulary):
    """Require separately reviewed manifest hash. Return counts only, never approval."""
    data=Path(manifest).read_bytes()
    need(sha256(data).hexdigest()==pin,"manifest")
    x=json.loads(data)
    for k in RECEIPTS:
        need(re.fullmatch("[a-f0-9]{64}",x["receipts"].get(k,"")),"receipt")
    need(x["receipts"]["blind_read_A"]!=x["receipts"]["blind_read_B"],"readers")
    vocab=Path(vocabulary).read_bytes()
    need(sha256(vocab).hexdigest()=="b5f2bfe2bdd9448429e3e82b51c789775d9b42f2403d082b00662eb77e401c5d","dictionary")
    subset=audit(x["fields"],set(vocab.decode().splitlines()),set(x["prior_layout"]),set(x["prior_doc"]))
    return [len({k[0] for k in subset}),len({k[1] for k in subset}),len(subset)]
