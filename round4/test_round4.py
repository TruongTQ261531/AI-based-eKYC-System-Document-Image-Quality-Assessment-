"""Fixtures test software only. They never count as pilot evidence."""
from collections import Counter
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_release as release
import pilot


def zipbytes(pairs):
    out=BytesIO()
    with ZipFile(out,"w") as z:
        for name,value in pairs:
            z.writestr(name,value)
    return out.getvalue()


class Release(unittest.TestCase):
    def reject(self,items):
        with self.assertRaises(ValueError):
            release.unpack(zipbytes(items),Counter())

    def test_traversal(self):
        self.reject([("../unsafe.py",b"")])

    def test_case_collision(self):
        self.reject([("A.py",b""),("a.py",b"")])

    def test_forbidden_payload(self):
        for name in ["photo.jpg","model.onnx","binary.exe","key.pem"]:
            self.reject([(name,b"")])

    def test_nested_host(self):
        self.reject([(release.V11,zipbytes([("check.txt",b"/home/private")]))])

    def test_ocr_text(self):
        self.reject([("row.json",b'{"prediction":"test"}')])

    def test_integrity(self):
        import verify_unified as verifier
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d, patch.object(verifier,"ROOT",Path(d)):
            f=Path(d)/"data.csv"
            f.write_text("0")
            (Path(d)/"SHA256SUMS").write_text(release.h(b"0")+"  data.csv\n")
            verifier.integrity()
            f.write_text("1")
            with self.assertRaises(AssertionError):
                verifier.integrity()


class Pilot(unittest.TestCase):
    def test_explicit_hold(self):
        self.assertEqual(pilot.check_lock(),2)

    def test_draw(self):
        x=[(1,2,3,1,1),(1,2,3,1,2),(1,2,3,2,3)]
        self.assertEqual(pilot.draw(x),pilot.draw(reversed(x)))
        self.assertEqual(len(pilot.draw(x)),2)
        for bad in [(1,2,3,1,1),(2,2,3,2,4),(1,2,3,3,4)]:
            with self.assertRaises(ValueError):
                pilot.draw(x+[bad])

    def test_uniform_boundary(self):
        self.assertEqual(pilot.hits(np.array([1,0,1]),np.array([1.,.4,.4]),2),1.5)

    def test_zero_events(self):
        x=[[0,1,0,0,0,0,0]]
        self.assertEqual(pilot.summarize(x,draws=3)[3],[[[0,0,0,0.,0.,None],3,None],[None,3,None]])

    def test_invalid(self):
        for row in ([1,1,0,1,0,0,1],[1,1,1,1,0,np.nan,1],[1,1,1,1,2,0,0]):
            with self.assertRaises(ValueError):
                pilot.summarize([row],draws=3)

    def test_fixed_and_cluster(self):
        rows=[[i//40,i//2,1,i%2,i%2,1-i%2,0] for i in range(80)]
        result=pilot.summarize(rows,draws=12)
        self.assertEqual(result, pilot.summarize(rows,draws=12))
        self.assertEqual(result[:3],[2,40,80])
        self.assertEqual(result[3][0],[[80,40,16,16.,0.,40.],0,[40.,40.]])
        self.assertEqual(result[3][1][0],[80,40,68,40.,28.,30.])


if __name__=="__main__":
    unittest.main(verbosity=2)
