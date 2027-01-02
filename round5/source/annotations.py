"""Authorized source-side use only. Read central directory and two JSON roles only."""
import binascii
import http.client
import io
import json
import re
import struct
import sys
import zipfile
import zlib
from access import Hold, Remote, probe, LIMIT

NAME=re.compile(r"dataset/(templates|video_frames)/annotations/[^/\\\x00-\x1f]+\.json")
MAX_JSON=512*1024


def directory(r):
    tail=probe(r)
    _,disk,other,count,n,size,offset,_=struct.unpack("<4s4H2IH",tail)
    end=r.total-22
    if disk or other or n!=count:
        raise Hold("multidisk")
    if offset==0xffffffff or size==0xffffffff or n==65535:
        flag,number,pos,volumes=struct.unpack("<4sIQI",r.get(end-20,20))
        if flag!=b"PK\x06\x07" or number or volumes!=1 or pos+56!=end-20:
            raise Hold("ZIP64 locator")
        sig,length,_,_,disk,other,count,n,size,offset=struct.unpack("<4sQ2H2I4Q",r.get(pos,56))
        if sig!=b"PK\x06\x06" or length!=44 or disk or other or count!=n:
            raise Hold("ZIP64 end")
        end=pos
    if not (0<n<=60000 and 46*n<=size<=16*1024**2 and offset+size==end):
        raise Hold("directory bounds")
    cd=b"".join(r.get(offset+i,min(size-i,LIMIT)) for i in range(0,size,LIMIT))
    # Parse a directory-only in-memory view at offset zero. Member offsets
    # still refer to the original archive, including ZIP64 extra fields.
    footer=struct.pack("<4s4H2IH",b"PK\x05\x06",0,0,n,n,size,0,0)
    with zipfile.ZipFile(io.BytesIO(cd+footer)) as view:
        entries=view.infolist()
    if len(entries)!=n or len({i.header_offset for i in entries})!=n:
        raise Hold("duplicate offsets or count mismatch")
    seen=set()
    allowed=[]
    order=sorted(entries,key=lambda e:e.header_offset)
    for j,i in enumerate(order):
        stop=order[j+1].header_offset if j+1<len(order) else offset
        if i.header_offset<0 or i.header_offset+30>stop:
            raise Hold("invalid offset")
        match=NAME.fullmatch(i.orig_filename)
        if not match:
            continue
        key=i.orig_filename.casefold()
        if key in seen or i.flag_bits & (1|32|64) or i.compress_type not in (0,8) or i.external_attr>>28 not in (0,8):
            raise Hold("unsafe or duplicate annotation")
        if not 0<i.file_size<=MAX_JSON or not 0<i.compress_size<=MAX_JSON:
            raise Hold("entry size")
        allowed.append((match[1],i,stop))
        seen.add(key)
    return allowed


def read_json(r,info,stop):
    pos=info.header_offset
    head=r.get(pos,30)
    sig,_,flags,fmt,_,_,_,_,_,nl,xl=struct.unpack("<4s5H3I2H",head)
    start=pos+30+nl+xl
    if (sig!=b"PK\x03\x04" or flags!=info.flag_bits or fmt!=info.compress_type or
            start+info.compress_size>stop or not 0<nl<=1024 or xl>4096):
        raise Hold("local header mismatch")
    path=r.get(pos+30,nl)
    if path!=info.filename.encode("utf8" if flags&2048 else "cp437"):
        raise Hold("local member name mismatch")
    raw=r.get(start,info.compress_size)
    if fmt==8:
        dec=zlib.decompressobj(-15)
        raw=dec.decompress(raw,info.file_size+1)
        if not dec.eof or dec.unused_data or dec.unconsumed_tail:
            raise Hold("deflate bounds")
    if len(raw)!=info.file_size or binascii.crc32(raw)!=info.CRC:
        raise Hold("CRC or length")
    obj=json.loads(raw.decode("utf-8-sig"))
    if not isinstance(obj,(list,dict)):
        raise Hold("unexpected annotation format")
    return obj


def scan(r):
    if getattr(r,"requests",0):
        raise Hold("new authorized session required")
    allowed=directory(r)
    if not r.etag:
        raise Hold("version continuity not established")
    counts=[0,0]
    for role,info,stop in allowed:
        read_json(r,info,stop)
        counts[int(role=="video_frames")]+=1
    if not all(counts):
        raise Hold("missing annotation group")
    # Member counts never stand in for distinct layouts, independent documents or frames.
    return counts


if __name__=="__main__":
    try:
        print(json.dumps(scan(Remote())))
    except Exception as e:
        print("HOLD",str(e) if isinstance(e,Hold) else type(e).__name__,file=sys.stderr)
        sys.exit(2)
