"""Official CORD v2 test. Raw inputs and readings stay private."""
import hashlib, json, re
from collections import Counter
from pathlib import Path
import cv2
import numpy as np

PIN="51c65f1788faff392abe2a0b55b023eb23e9be551c509138eaa3a832514224e7"
REV="7f0115a4b758a71d6473b8d085751692da2fef98"
GROUPS={"quantity":"menu.cnt menu.sub.cnt total.menuqty_cnt total.menutype_cnt",
        "item":"menu.price menu.unitprice menu.sub.price menu.itemsubtotal menu.discountprice",
        "settlement":"sub_total.subtotal_price sub_total.discount_price sub_total.service_price sub_total.tax_price total.total_price total.cashprice total.changeprice"}
ROLES={role:group for group,roles in GROUPS.items() for role in roles.split()}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def crop(im,points):
    q=np.asarray(points,np.float32)
    h,w=im.shape[:2]
    if q.shape!=(4,2) or not np.isfinite(q).all() or (q<0).any() or (q>[w,h]).any():
        return None
    if not cv2.isContourConvex(q) or cv2.contourArea(q,oriented=True)<=1:
        return None
    sides=np.linalg.norm(q-np.roll(q,1,axis=0),axis=1)
    x,y=round(max(sides[1::2])),round(max(sides[::2]))
    if min(x,y)<2:
        return None
    m=cv2.getPerspectiveTransform(q,np.float32([[0,0],[x-1,0],[x-1,y-1],[0,y-1]]))
    return cv2.warpPerspective(im,m,(x,y),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def collect(path,alphabet):
    import pyarrow.parquet as pq
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==PIN
    table=pq.read_table(path)
    assert table.column_names==["image","ground_truth"] and len(table)==100
    ids,photos,seen=set(),set(),set()
    stats=Counter()
    records=[]
    for doc,row in enumerate(table.to_pylist()):
        gt=json.loads(row["ground_truth"])
        meta=gt["meta"]
        assert meta["split"]=="test" and meta["image_id"] not in ids
        ids.add(meta["image_id"])
        im=cv2.imdecode(np.frombuffer(row["image"]["bytes"],np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
        assert im.shape[:2]==tuple(meta["image_size"][k] for k in ("height","width"))
        image_digest=sha(im.tobytes())
        assert image_digest not in photos
        photos.add(image_digest)
        for line in gt["valid_line"]:
            group=ROLES.get(line["category"])
            for word in line["words"]:
                s=word["text"]
                if not group:
                    stats["other_role"]+=1
                    continue
                if word["is_key"]!=0:
                    stats["key"]+=1
                    continue
                if not re.fullmatch(r"[0-9]+(?:[.,][0-9]+)*",s) or not set(s)<=alphabet:
                    stats["format_or_vocab"]+=1
                    continue
                q=[[word["quad"][k+str(i)] for k in "xy"] for i in range(1,5)]
                view=crop(im,q)
                if view is None:
                    stats["geometry"]+=1
                    continue
                mark=(doc,json.dumps(q))
                if mark in seen:
                    stats["duplicate_box"]+=1
                    continue
                seen.add(mark)
                records.append((doc,group,s,view))
    return records,dict(source="CORD-v2",revision=REV,sha256=PIN,documents=len(ids),
                        exclusions=dict(stats),categories=GROUPS)
