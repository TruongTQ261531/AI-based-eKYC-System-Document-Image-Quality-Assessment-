"""Strictly local, development-only verification and proposal lock. No OCR execution."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import subprocess

from . import runtime as rt
from .identifier_contract import ID, RU, policies

PIN = "074c876fec38825842b9015b228958794f79e71a"
# Additional intake hashes. These are not retrospective proof of byte identity.
CY = {"dev30":"7b96c77de6593276d03313430ef72eb25c679e7d43ff17e6b9647102012d918e",
      "pilot20":"4aa4ac35462d9d60dff184e280d0c600eec0ababe556e740a79d5d4705de3154"}
SEAL = "eed5b602aa96d85319eb182b0c4da06bc2a595a5815d21ed3928cde239ed8207"
q, check, read = rt.q, rt.check, rt.read
PRIVATE = rt.LOCAL / "identifier_v1"


def verify():
    base = "research/evidence_contract/g13"
    sub = base + "/extension/independent_ocr/"
    subprocess.run(["git","merge-base","--is-ancestor",PIN,"HEAD"],check=True)
    subprocess.run(["git","diff","--quiet",PIN,"--",base,
                    ":(exclude)" + sub + "**", "research/*.py"],check=True)
    subprocess.run(["git","diff","--quiet",PIN,"--",*[sub+n for n in (
        "runtime.py","tesseract_preflight.py","IDENTIFIER_CONTRACT_AUDIT_20261213.md",
        "identifier_contract_audit.cjs","spacing_aggregate.json","recovery_aggregate.json")]],check=True)
    subprocess.run(["git","check-ignore","-q",str(PRIVATE/"decisions.json")],check=True)
    seal = rt.LOCAL / "seal.json"
    check(q.digest(seal)==SEAL,"Runtime seal intake")
    archive = read(seal)
    check(archive["runtime"]==q.digest(rt.__file__),"Sealed source")
    chains = read(q.HERE/"eac_mt_method_aggregate.json")["evidence"]
    historical = read(q.HERE/"qualification_cyrillic_aggregate.json")
    modular = read(q.HERE/"qualification_modular_aggregate.json")
    all_views, rows, fps = [], [], set()
    pairs = defaultdict(set)
    for panel,n in rt.PANELS.items():
        path, rapid, count, pin = q.PANELS[panel]
        raw = path.read_bytes()
        check(sha256(raw).hexdigest()==pin and len(raw.splitlines())==count==n,"Manifest")
        roster = [rt.metadata(line) for line in raw.splitlines()]
        check(Counter(r["document_type"] for r in roster)=={t:n//10 for t in rt.TYPES},"Types")
        check(all(r["split_assignment"]==("development_pilot" if panel=="pilot20" else
                  "development_independent") for r in roster),"Split")
        pp, cy = (q.ROOT/name/panel for name in ("pp-v6-medium","cyrillic-fallback"))
        check(read(pp/"run.json")==modular[panel]["pp-v6-medium"]["frozen_run"] and
              read(cy/"run.json")==historical[panel]["config"],"Reader config")
        digests = [sha256() for _ in range(3)]
        extra = []
        for i,r in enumerate(roster):
            fp, kind, pid, mode = (r[k] for k in ("sha256","document_type","physical_document_id","capture_modality"))
            check(fp not in fps and q.digest(r["image_path"])==fp,"Input fingerprint")
            fps.add(fp)
            pairs[pid].add((panel,kind,mode))
            old, target = rapid/f"{i:03d}_predicted.json", pp/f"{i:03d}.json"
            for d,p in zip(digests,(old,target)):
                d.update(bytes.fromhex(q.digest(p)))
            a,b = read(old),read(target)
            check(fp==a["image_sha256"]==b["image_sha256"] and a["mode"]==b["geometry"],"OCR join")
            strong = archive["decisions"][len(rows)]
            check(strong["fp"]==fp,"Seal order")
            fields = strong["systems"]["extrema"]
            trigger = fields[ID]["status"] in rt.NONVALUE
            streams = {"pp":b["tokens"]}
            if trigger:
                file = cy/f"{i:03d}.json"
                digests[2].update(bytes.fromhex(q.digest(file)))
                aux = read(file)
                check(aux["image_sha256"]==fp,"Cyrillic fingerprint")
                extra.append(aux["seconds"])
                streams["cy"] = aux["tokens"]
            vs = {}
            for psm in rt.PSMS:
                for angle in rt.ANGLES if trigger else (0,):
                    name = f"{psm}_{angle}"
                    v = read(rt.LOCAL/"views"/panel/f"{i:03d}_{name}.json")
                    check((v["tag"]["input_hash"],v["tag"]["angle"],v["tag"]["psm"]) ==
                          (fp,angle,psm),"View join")
                    vs[name] = v
                    if kind==RU:
                        # The archived TSV line text is the exact same-line word join.
                        words = defaultdict(list)
                        for w in v["words"]:
                            words[w["line"]].append(w["text"])
                        check([t["text"] for t in v["lines"]]==[" ".join(s) for s in words.values()],
                              "Inconsistent OCR grouping")
                        streams[name] = v["lines"]
            all_views.append(vs)
            rows.append(dict(panel=panel, kind=kind, pid=pid, mode=mode, fp=fp, strong=fields,
                             quality=a.get("base_gates",a.get("gates"))["quality"],
                             historical=strong["gates"]["extrema"], streams=streams if kind==RU else {}))
        for arm,d in zip(("rapid-v5","pp-v6-medium"),digests):
            check(d.hexdigest()==chains[panel][arm]["raw_checkpoint_chain_sha256"],"OCR chain")
        check(digests[2].hexdigest()==CY[panel] and len(extra)==historical[panel]["extra_reader_calls"]
              and abs(sum(extra)-historical[panel]["extra_reader_seconds"])<1e-7,"Cyrillic chain")
    check(len(pairs)==50 and all(len(v)==2 and len({(p,k) for p,k,m in v})==1 and
          {m for p,k,m in v}=={"scan","photo"} for v in pairs.values()),"Pairing")
    check(len(rows)==len(archive["decisions"])==100 and sum(map(len,all_views))==260,"Size")
    check(sha256(json.dumps(all_views,sort_keys=True).encode()).hexdigest()==archive["views"],"View seal")
    return rows


def freeze():
    rows = verify()
    sealed = []
    for row in rows:
        outputs,gates,items,invalid = policies(row["kind"],row["strong"],row["historical"],
                                               row["quality"],row.pop("streams"))
        legacy = {k:q.operational_gates(z,row["quality"])["combined"] and
                  (row["kind"] not in rt.FULL_TYPES or q.schema(z,rt.REQ)) for k,z in outputs.items()}
        check(legacy["B0"]==row["historical"],"Legacy gate mismatch")
        if row["kind"]!=RU:
            check(all(outputs[k]==row["strong"] and gates[k]==legacy[k]==row["historical"]
                      for k in outputs),"Outside-scope change")
        sealed.append(dict(fp=row["fp"],outputs=outputs,gates=gates,legacy=legacy,
                           evidence=[vars(e) for e in items],invalid=invalid))
    rt.save(PRIVATE/"decisions.json",dict(source=q.digest(rt.HERE/"identifier_contract.py"),
                                          decisions=sealed))
    return rows,sealed


if __name__=="__main__":
    print("Verified and sealed",len(freeze()[0]),"captures before reference access")
