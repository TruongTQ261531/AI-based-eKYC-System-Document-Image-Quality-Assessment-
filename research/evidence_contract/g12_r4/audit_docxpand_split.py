"""Recount published DocXPand split membership from labels preceding images."""
import codecs
import collections
import hashlib
import io
import json
import re
import sqlite3
import tarfile
import urllib.request
from pathlib import PurePosixPath

from probe_docxpand import CRITICAL, URL, geometry

LIMIT = 48 * 1024 * 1024
PREFIX = "f432abd6f9d458581ffa77f6637bb724099258ce59463a361722ab2152a1ef47"
RECORD = re.compile(r'\{\s*"_id"\s*:\s*"[^"]+"\s*,\s*"annotations"\s*:')
MEMBERS = {"DocXPand-25k.json":"all","DocXPand-25k_train.json":"train",
           "DocXPand-25k_val.json":"val","DocXPand-25k_validation.json":"val",
           "DocXPand-25k_valid.json":"val","DocXPand-25k_dev.json":"val",
           "DocXPand-25k_test.json":"test"}


def records(stream):
    decoder = json.JSONDecoder()
    utf8 = codecs.getincrementaldecoder("utf-8")()
    chunk = ""
    pending = False
    while True:
        block = stream.read(128*1024)
        data = utf8.decode(block,final=not block)
        if not block:
            if pending:
                raise ValueError("Last record incomplete")
            return
        chunk += data
        if len(chunk)>1024*1024:
            raise ValueError("An annotation record exceeds the auditing bound")
        pending = False
        while (match := RECORD.search(chunk)) is not None:
            try:
                row,end = decoder.raw_decode(chunk,match.start())
            except json.JSONDecodeError:
                chunk = chunk[match.start():]
                pending = True
                break
            yield row
            chunk = chunk[end:]
        else:
            chunk = chunk[-256:]


def stem(uid):
    root,sep,side = uid.rpartition("-")
    return (root,side) if sep and side in ("front","back") else (uid,"other")


def labels(stream):
    out = {}
    for row in records(stream):
        uid = row["_id"]
        ann, = row["annotations"]
        if uid in out or not ann.get("scene_image") or not ann.get("template"):
            raise ValueError("Ambiguous row or absent scene/template")
        root,side = stem(uid)
        template,label_side = stem(ann["template"])
        if side!=label_side:
            raise ValueError("Annotation template/record side disagrees")
        side_fields = ann["fields"].get(side,{})
        relevant = {}
        for key in CRITICAL:
            field = side_fields.get(key,{})
            value = field.get("value")
            if isinstance(value,str) and value.strip() and geometry(field.get("position"))=="inside":
                relevant[key] = hashlib.sha256(value.strip().encode()).hexdigest()
        out[uid] = (root,side,template,ann["scene_image"],relevant)
    return out


def remedies(rows, owner):
    with sqlite3.connect(":memory:") as db:
        db.execute("create table side(uid text primary key, doc text, scene text, split text)")
        db.executemany("insert into side values (?,?,?,?)", [
            (uid,entry[0],entry[3],owner[uid]) for uid,entry in rows.items()])
        sql = db.execute("""select min(split)||'+'||max(split),count(*) from side
            group by doc having count(distinct split)>1""").fetchall()
        recount = collections.Counter(pair for pair,count in sql if count==2)
        if any(n!=2 for _,n in sql):
            raise ValueError("Expected two side records per crossing group")
        direct_purge = dict(db.execute("""select split,count(*) from side where split!='test'
            and (doc in (select doc from side where split='test')
              or scene in (select scene from side where split='test')) group by split"""))
        test_groups,test_scene = db.execute(
            "select count(distinct doc),count(distinct scene) from side where split='test'").fetchone()
    adjacency = collections.defaultdict(list)
    for uid,(doc,_,_,scene,_) in rows.items():
        left,right=("doc",doc),("scene",scene)
        adjacency[left].append(right)
        adjacency[right].append(left)
    seen = set()
    sizes = []
    for vertex in adjacency:
        if vertex in seen:
            continue
        stack = [vertex]
        seen.add(vertex)
        edges = 0
        while stack:
            pivot=stack.pop()
            edges+=len(adjacency[pivot])
            for nbr in adjacency[pivot]:
                if nbr not in seen:
                    seen.add(nbr)
                    stack.append(nbr)
        sizes.append(edges//2)
    return {"sql_crossings":dict(recount),"fixed_test_rows_to_purge":direct_purge,
            "fixed_test_distinct_document_groups":test_groups,"fixed_test_distinct_scene_groups":test_scene,
            "components":len(sizes),"largest_components_by_row_count":sorted(sizes,reverse=True)[:8],
            "largest_component_exceeds_any_published_partition":max(sizes)>max(collections.Counter(owner.values()).values())}


def analyze(splits):
    all_rows = splits["all"]
    members = ("train","val","test")
    split_keys = {k:set(splits[k]) for k in members}
    counts = {key:len(all_rows) if key=="all" else len(splits[key]) for key in ("all",*members)}
    if counts!={"all":24994,"train":18153,"val":3395,"test":3446}:
        raise ValueError("Counts differ from paper section 4.1")
    owner = {}
    duplicate = set()
    mismatched = 0
    for key,uids in split_keys.items():
        for uid in uids:
            if uid in owner:
                duplicate.add(uid)
            owner[uid]=key
            mismatched += splits[key][uid]!=all_rows.get(uid)
    if duplicate or mismatched or set(owner)!=set(all_rows):
        raise ValueError("Split/all mismatch")
    groups = collections.defaultdict(list)
    scenes = collections.defaultdict(set)
    for uid,(doc,side,template,scene,keys) in all_rows.items():
        groups[doc].append((side,template,owner[uid],keys))
        scenes[scene].add(owner[uid])
    paired = {}
    singleton_count = 0
    exact_critical = {key:{"both_present":0,"same_literal":0} for key in CRITICAL}
    for key,group in groups.items():
        if len(group)==1:
            singleton_count+=1
            continue
        if len(group)!=2 or {r[0] for r in group}!={"front","back"} or group[0][1]!=group[1][1]:
            raise ValueError("Same stem does not bind one front/back pair of the same template")
        paired[key] = tuple(sorted(r[2] for r in group))
        if paired[key]==("test","train"):
            first,second = (entry[3] for entry in group)
            for field in first.keys() & second.keys():
                exact_critical[field]["both_present"]+=1
                exact_critical[field]["same_literal"]+=int(first[field]==second[field])
    crosses = collections.Counter("+".join(keys) for keys in paired.values() if keys[0]!=keys[1])
    alternatives = remedies(all_rows, owner)
    if alternatives["sql_crossings"]!=dict(crosses):
        raise ValueError("Independent SQL did not reproduce crossing counts")
    return {"sizes":counts,"all_join_covered":True,"row_ids_crossing":0,"metadata_disagreements":0,
            "scene_count":len(scenes),"scenes_crossing":sum(len(p)>1 for p in scenes.values()),
            "stems":len(groups),"singleton_stems":singleton_count,"validated_front_back_stems":len(paired),
            "stems_crossing":sum(crosses.values()),"crossed_pair_splits":dict(crosses),
            "crossed_stems_side_records":2*sum(crosses.values()),"ordinary_grouping":alternatives,
            "test_train_same_in_frame_literal_critical":exact_critical}


def main():
    request=urllib.request.Request(URL,headers={"Range":f"bytes=0-{LIMIT-1}","Accept-Encoding":"identity"})
    with urllib.request.urlopen(request,timeout=45) as response:
        if response.status!=206 or not response.headers.get("Content-Range","").startswith(f"bytes 0-{LIMIT-1}/"):
            raise ValueError("Range contract not honored")
        data=response.read(LIMIT)
    if len(data)!=LIMIT or hashlib.sha256(data).hexdigest()!=PREFIX:
        raise ValueError("Pinned compressed prefix mismatch")
    results = {}
    details = {}
    incomplete = None
    first_unmatched = None
    try:
        with tarfile.open(fileobj=io.BytesIO(data),mode="r|gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                name=PurePosixPath(member.name).name
                if name not in MEMBERS:
                    incomplete="Unmatched member before complete split"
                    first_unmatched = name if name.startswith("DocXPand-25k") and name.endswith(".json") else PurePosixPath(name).suffix
                    break
                tag=MEMBERS[name]
                if tag in results:
                    raise ValueError("Duplicate member")
                results[tag] = labels(archive.extractfile(member))
                details[name] = {"uncompressed_bytes":member.size, "rows":len(results[tag])}
                if set(results)=={"all","train","val","test"}:
                    break
    except (tarfile.ReadError, EOFError):
        incomplete="Archive prefix ended before all labels"
    receipt={"request_bytes":LIMIT,"archive_prefix_sha256":hashlib.sha256(data).hexdigest(),
             "members":details,"incomplete_reason":incomplete,"first_unmatched":first_unmatched}
    if set(results)=={"all","train","val","test"}:
        receipt.update(analyze(results))
    print(json.dumps(receipt,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
