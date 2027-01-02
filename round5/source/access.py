"""Single non-following bounded Range probe. Never read a non-206 response body."""
import http.client
import re
import sys
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

class RejectRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise Hold("redirect refused")


BASE = "https://zenodo.org/records/18775324/files/"
ARCHIVE = BASE + "dataset.zip?download=1"
LIMIT = 4*1024**2


class Hold(Exception):
    pass


class Remote:
    def __init__(self):
        self.total = None
        self.etag = None
        self.requests = self.read_bytes = 0
        self.status = None

    def get(self,start,amount):
        if not 0 < amount <= LIMIT or self.read_bytes+amount > 96*1024**2 or self.requests>=36000:
            raise Hold("budget")
        if start is None:
            if self.requests or amount!=22:
                raise Hold("unexpected tail request")
            spec = "-22"
        else:
            if self.total is None or start < 0 or start+amount>self.total:
                raise Hold("out of bounds")
            spec = f"{start}-{start+amount-1}"
        res=None
        try:
            self.requests+=1
            headers={"Range":"bytes="+spec,"Accept-Encoding":"identity"}
            if self.etag:
                headers["If-Match"]=self.etag
            try:
                res=build_opener(RejectRedirect).open(Request(ARCHIVE,headers=headers),timeout=25)
            except HTTPError as e:
                self.status=e.code
                e.close()
                raise Hold("HTTP range unavailable") from None
            self.status=res.status
            if res.status!=206:
                raise Hold("HTTP range unavailable")
            m=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",res.getheader("Content-Range",""))
            if not m or res.getheader("Content-Encoding","identity")!="identity":
                raise Hold("invalid response encoding or range")
            lo,hi,total=map(int,m.groups())
            if not (12_000_000_000<=total<=14_000_000_000 and
                    lo==(total-amount if start is None else start) and hi==lo+amount-1 and hi<total
                    and res.getheader("Content-Length")==str(amount) and not res.getheader("Transfer-Encoding")):
                raise Hold("range mismatch")
            if self.total is not None and self.total!=total:
                raise Hold("changed length")
            tag=res.getheader("ETag")
            if self.etag and tag!=self.etag:
                raise Hold("changed ETag")
            self.total=total
            if tag and not tag.startswith("W/"):
                self.etag=tag
            body=res.read(amount)
            self.read_bytes+=len(body)
            if len(body)!=amount:
                raise Hold("truncated response")
            return body
        finally:
            if res is not None:
                res.close()


def probe(remote):
    tail=remote.get(None,22)
    if tail[:4]!=b"PK\x05\x06" or tail[20:]!=b"\0\0":
        raise Hold("unsupported end record")
    return tail


if __name__=="__main__":
    obj=Remote()
    try:
        probe(obj)
        outcome="PASS range probe only"
    except (Hold,OSError,http.client.HTTPException) as e:
        outcome=str(e) if isinstance(e,Hold) else type(e).__name__
    print(json.dumps(dict(url=ARCHIVE,status=obj.status,range_requested="bytes=-22",
          requests=obj.requests,body_bytes_consumed=obj.read_bytes,outcome=outcome)))
    sys.exit(0 if outcome.startswith("PASS") else 2)
