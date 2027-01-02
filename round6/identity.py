"""IDSpace official previews only. Discard nonpositive rows before decoding."""
from collections import Counter
from pathlib import Path
import json,re
import numpy as np
import cv2
from cord import sha

HERE=Path(__file__).resolve().parent
REV="e3db462f3ba99475fab124f7342fe9b8f458282d"


def overlaps(a,b):
    return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])


def valid(box,w,h):
    return isinstance(box,list) and len(box)==4 and all(type(i)==int for i in box) and (
        0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h and min(box[2]-box[0],box[3]-box[1])>=2)


def collect(path,alphabet):
    import pyarrow.parquet as pq
    pins=json.loads((HERE/"idspace_pins.json").read_bytes())
    prior=set(json.loads((HERE.parent/"reviewer_artifact_v12/images.json").read_bytes()))
    prior.update(json.loads(row)["image_sha256"] for row in
                 (HERE.parent/"antigravity_factorial/data/p0_factorial_records.jsonl").read_text().splitlines())
    files,images,numbers,people=set(),set(),set(),set()
    results=[]
    skip=Counter()
    evidence=Counter()
    for f,pin in sorted(pins.items(),reverse=True):
        assert sha((path/f).read_bytes())==pin
        mode=f.split('/')[0]
        # Metadata-only checks on scan and mobile.
        if mode!='template':
            cols=["category","annotation","country"]
            for row in pq.read_table(path/f,columns=cols).to_pylist():
                if mode=="mobile":
                    evidence["mobile"]+=1
                    evidence["mobile_labeled"]+=int(bool(row["annotation"]))
                elif row["category"]=="positive":
                    d=json.loads(row["annotation"])
                    evidence["positive_scans"]+=1
                    original=Path(d["input_file_path"]).name
                    evidence["exact_scan_links"]+=int((row["country"],original) in files)
            continue
        table=pq.read_table(path/f)
        for row in table.to_pylist():
            if row["category"]!="positive":
                skip["nonpositive_template"]+=1
                continue
            d=json.loads(row["annotation"])
            assert row["source"]=="template" and d["fraud"]=="False"
            country=row["country"]
            assert country==Path(f).stem
            key=(country,Path(row["filename"]).name)
            assert key not in files
            files.add(key)
            raw=row["image"]["bytes"]
            assert sha(raw) not in prior
            im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
            h,w=im.shape[:2]
            image=sha(im.tobytes())
            assert image not in images
            images.add(image)
            card="card_num" if "card_num" in d else "card_num1"
            if card not in d:
                skip["no_number_role"]+=1
                continue
            number=d[card]["value"]
            identity=tuple(d.get(k,{}).get("value") for k in
                           ("surname","given_name","surname_english","given_name_english","birthday"))
            assert number and number not in numbers and any(identity) and identity not in people
            numbers.add(number)
            people.add(identity)
            faces=[v["bbox"] for k,v in d.items() if k=="face" or k.startswith("ghostimg")]
            assert faces and all(valid(b,w,h) for b in faces)
            for k,role in [(card,"number"),("expire_date","expiry")]:
                spec=d.get(k,{})
                text=spec.get("value","")
                pattern=r"[A-Za-z0-9]+" if role=="number" else r"[A-Za-z0-9 ./-]+"
                if not re.fullmatch(pattern,text) or not set(text)<=alphabet:
                    skip["missing_or_unsupported"]+=1
                    continue
                box=spec.get("bbox")
                if not valid(box,w,h) or any(overlaps(box,b) for b in faces):
                    skip["unsafe_box"]+=1
                    continue
                x,y,r,b=box
                results.append((len(files)-1,country+"_"+role,text,im[y:b,x:r].copy()))
    assert len(files)==100 and evidence["mobile"]==100 and evidence["positive_scans"]==100
    return results,dict(source="IDSpace-template-preview",revision=REV,sha256=pins,
                        documents=len(files),exclusions=dict(skip),other_modes=dict(evidence),
                        unique_card_values=len(numbers),unique_synthetic_profiles=len(people),
                        earlier_image_hashes_checked=len(prior))
