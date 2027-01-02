"""All fixtures use dummy bytes, no real annotations or images."""
import io
import struct
import unittest
import zipfile
from unittest.mock import Mock,patch
from access import Hold,Remote,probe
from annotations import scan


class Memory:
    def __init__(self,force64=False):
        f=io.BytesIO()
        with zipfile.ZipFile(f,"w",compression=zipfile.ZIP_DEFLATED) as z:
            for group in ("templates","video_frames","photos"):
                z.writestr("dataset/"+group+"/annotations/example.json",b'{"unit": 1}' if group!="photos" else b"forbidden")
            z.writestr("dataset/templates/images/ignored.bin",b"forbidden")
        raw=f.getvalue()
        with zipfile.ZipFile(f) as z:
            self.block=(z.infolist()[2].header_offset,z.start_dir)
        if force64:
            head,tail=raw[:-22],raw[-22:]
            _,_,_,n,_,size,pos,_=struct.unpack("<4s4H2IH",tail)
            raw=head+struct.pack("<4sQ2H2I4Q",b"PK\x06\x06",44,45,45,0,0,n,n,size,pos)
            raw+=struct.pack("<4sIQI",b"PK\x06\x07",0,len(head),1)
            raw+=tail[:16]+b"\xff"*4+tail[-2:]
        self.data=raw
        self.total=len(raw)
        self.etag="mock"

    def get(self,start,size):
        if start is None:
            start=self.total-size
        assert start>=self.block[1] or start+size<=self.block[0]
        return self.data[start:start+size]


class Gate(unittest.TestCase):
    def test_classic(self):
        self.assertEqual(scan(Memory()),[1,1])

    def test_zip64(self):
        self.assertEqual(scan(Memory(True)),[1,1])

    def test_change(self):
        m=Memory()
        m.etag=None
        with self.assertRaises(Hold):
            scan(m)

    def test_local_header_forgery(self):
        m=Memory()
        m.data=m.data.replace(b"example.json",b"unknown.json",1)
        with self.assertRaises(Hold):
            scan(m)

    def test_no_full_or_invalid_range(self):
        for code in (200,302,403,416,206):
            with patch("access.build_opener") as build:
                res=build.return_value.open.return_value
                res.status=code
                res.getheader.return_value="bad"
                with self.assertRaises(Hold):
                    probe(Remote())
                res.read.assert_not_called()

    def test_bounded(self):
        with patch("access.build_opener") as build:
            res=build.return_value.open.return_value
            res.status=206
            res.getheader.side_effect={"Content-Length":"22","Content-Range":"bytes 12599999978-12599999999/12600000000"}.get
            res.read.return_value=b"PK\x05\x06"+bytes(18)
            self.assertEqual(len(probe(Remote())),22)
            res.read.assert_called_once_with(22)


if __name__=="__main__":
    unittest.main(verbosity=2)
