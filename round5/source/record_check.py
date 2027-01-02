"""Read only two publisher text files. Do not follow redirects or handle access gates."""
import hashlib
import json
from urllib.request import build_opener, Request
from urllib.error import HTTPError
from access import BASE, RejectRedirect, Hold

PINS={"readme.txt":"4375e785d5ae381069696b760e91e395","license.txt":"5f5b0f281520e050c425aca82c53d1cc"}
for name,expected in PINS.items():
    out={"file":name,"expected_md5":expected,"verified":False}
    try:
        with build_opener(RejectRedirect).open(Request(BASE+name+"?download=1",headers={"Accept-Encoding":"identity"}),timeout=20) as r:
            out["http"]=r.status
            if r.status==200:
                data=r.read(131073)
                out["verified"]=len(data)<=131072 and hashlib.md5(data,usedforsecurity=False).hexdigest()==expected
                if out["verified"]:
                    out["sha256"]=hashlib.sha256(data).hexdigest()
    except HTTPError as e:
        out["http"]=e.code
        e.close()
    except (OSError,Hold) as e:
        out["error"]=type(e).__name__
    print(json.dumps(out))
