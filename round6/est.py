"""Read original synthetic positives in memory, excluding shared preview records."""
import hashlib,json,re,sys,tarfile
from pathlib import Path
from collections import Counter
import cv2
import numpy as np
from execute import engines,lock,measure,sha,HERE
from identity import valid,overlaps

REV="b1b8c7edf56a1cb35f3f001b06735e62b1643284"
PIN="bd4c6763707fba2bb64eb8d70b65916a5dcb31c7c7109796326cf412cf142ef6"


def profile(d):
    return tuple(d.get(k,{}).get("value") for k in
                 ("surname","given_name","surname_english","given_name_english","birthday"))


def decode(raw):
    return cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)


def preview(directory):
    import pyarrow.parquet as pq
    numbers,profiles,images=set(),set(),set()
    for f,pin in json.loads((HERE/"idspace_pins.json").read_bytes()).items():
        if not f.startswith("template/"):
            continue
        assert sha((directory/f).read_bytes())==pin
        for row in pq.read_table(directory/f).to_pylist():
            if row["category"]!="positive":
                continue
            d=json.loads(row["annotation"])
            assert d["fraud"]=="False"
            profiles.add(profile(d))
            numbers.update(d[k]["value"] for k in ("card_num","card_num1") if k in d)
            images.add(sha(decode(row["image"]["bytes"]).tobytes()))
    assert len(images)==100
    return numbers,profiles,images


def collect(path,directory,alphabet):
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==PIN
    numbers,profiles,images=preview(directory)
    with tarfile.open(path) as z:
        meta,files=[],{}
        for m in z:
            if not m.isfile():
                continue
            if Path(m.name).name=="EST_original_annotation.json":
                meta.append(json.load(z.extractfile(m)))
            if "positive" in m.name.split("/") and m.name.endswith(".png"):
                k=Path(m.name).name
                assert k not in files
                files[k]=m.name
        assert len(meta)==1 and set(files)==set(meta[0]) and len(files)==5979,(len(meta),len(files))
    annotations=meta[0]
    order=sorted(files,key=lambda k:sha(("R6-EST/"+k).encode()))
    skip=Counter()
    records=[]
    for start in range(0,len(order),120):
        batch=order[start:start+120]
        targets={files[k]:k for k in batch}
        with tarfile.open(path) as z:
            raw={targets[m.name]:z.extractfile(m).read() for m in z if m.name in targets}
        for k in batch:
            d=annotations[k]
            assert d["fraud"]=="False"
            card=d["card_num1"]["value"]
            person=profile(d)
            assert any(person) and card
            if card in numbers or person in profiles:
                skip["number_or_profile"]+=1
                continue
            im=decode(raw[k])
            h,w=im.shape[:2]
            image=sha(im.tobytes())
            if image in images:
                skip["image"]+=1
                continue
            face=d["face"]["bbox"]
            assert valid(face,w,h)
            pair=[]
            for field,role,pattern in [("card_num1","number",r"[A-Za-z0-9]+"),
                                       ("expire_date","expiry",r"[A-Za-z0-9 ./-]+")]:
                box=d[field]["bbox"]
                text=d[field]["value"]
                if (not valid(box,w,h) or overlaps(box,face) or not re.fullmatch(pattern,text)
                        or not set(text)<=alphabet):
                    break
                x,y,r,b=box
                pair.append((len(records)//2,"EST_"+role,text,im[y:b,x:r].copy()))
            if len(pair)!=2:
                skip["box_or_label"]+=1
                continue
            records.extend(pair)
            profiles.add(person)
            images.add(image)
            numbers.add(card)
            if len(records)==200:
                break
        if len(records)==200:
            break
    return records,dict(source="IDNet-2025-EST",revision=REV,sha256=PIN,documents=len(files),
                        exclusions=dict(skip),candidates_checked=len(records)//2+sum(skip.values()),
                        dependencies={f:sha((HERE/f).read_bytes()) for f in
                                      ("identity.py","idspace_pins.json","EST_PROTOCOL.md","ID_PROTOCOL.md")})


if __name__=="__main__":
    assert __debug__
    mode,path,preview_dir,cache,dest=sys.argv[1:]
    models,alphabet,pins=engines(Path(cache))
    records,meta=collect(Path(path),Path(preview_dir),alphabet)
    snapshot=lock(records,meta,pins,"est.py")
    ledger=Path(dest)/"lock.json"
    if mode=="lock":
        with ledger.open("x") as f:
            json.dump(snapshot,f,indent=2)
        print("LOCK",len(records),snapshot["counts"],snapshot["exclusions"])
    else:
        assert mode=="measure" and snapshot==json.loads(ledger.read_bytes())
        print("MATCH",sha(ledger.read_bytes()),flush=True)
        with (Path(dest)/"scores.jsonl").open("x") as stream:
            for i,row in enumerate(measure(records,models),1):
                print(json.dumps(row,allow_nan=False,separators=(",",":")),file=stream,flush=True)
        print("DONE",i)
