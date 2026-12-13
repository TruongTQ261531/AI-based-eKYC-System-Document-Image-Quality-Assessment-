"""Authored geometry and literal checks. No private data or OCR required."""
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image

from . import runtime as rt, evaluate as ev, oracle


def view(lines):
    return {"words":[{"text":t,"line":i} for i,line in enumerate(lines) for t in line]}


class TestRecovery(unittest.TestCase):
    def test_reference_free_trigger_policy(self):
        z = {k:{"status":"missing"} for k in rt.q.ROLES}
        r = dict(frozen=z, strong=z, trigger=False, fp="x", quality=True, kind="est_id")
        vs = {f"{p}_0":dict(words=[],lines=[],tag=dict(psm=p,angle=0)) for p in rt.PSMS}
        with patch.object(rt.q,"dev_refs",side_effect=AssertionError):
            output = rt.propose(r,vs)
        self.assertEqual(len(output["systems"]),22)
        self.assertFalse(any(output["gates"].values()))

    def test_approved_statuses(self):
        v = {"status":"value","value":"ABC"}
        for s in ("missing","abstained","malformed","value"):
            field = {"status":s}
            if s=="value":
                field["value"]="DEF"
            actual = rt.overlay({"k":field},{"k":v})["k"]
            self.assertEqual(actual,v if s in ("missing","abstained") else field)

    def test_geometry(self):
        self.assertEqual(rt.smoke.self_test(),12)
        quad = np.float32([[1,1],[11,1],[11,41],[1,41]])
        im = oracle.crop(Image.new("RGB",(50,50)),quad)
        self.assertEqual(im.size,(72,216))

    def test_geometry_join(self):
        rec = dict(fields=[dict(author_key="number",quad=[[1,1],[11,1],[11,41],[1,41]])],
                   quad=[[0,0],[49,0],[49,49],[0,49]],displayed_dimensions=[50,50],
                   template_dimensions=[50,50])
        item = dict(regions=[dict(shape_attributes=dict(x=1,y=1,width=10,height=40),
                                  region_attributes=dict(field_name="number",orientation="90"))])
        self.assertEqual(oracle.geometry(rec,item)[1],270)
        rec["fields"][0]["quad"][0][0] = -1
        self.assertIsNone(oracle.geometry(rec,item)[0])

    def test_literal_boundary_and_zero(self):
        spec = dict(kind="identifier",truth="00123 4567")
        hits = lambda lines: ev.supported(view(lines),ev.ID,spec)
        self.assertTrue(hits([["A","00123","4567","B"]])["multi"])
        self.assertFalse(hits([["00123"],["4567"]])["relaxed"])
        self.assertFalse(hits([["123","4567"]])["span"])
        self.assertFalse(hits([["001234567"]])["span"])
        self.assertTrue(hits([["001234567"]])["relaxed"])

    def test_date(self):
        self.assertTrue(ev.supported(view([["01.02.1990"]]), "dob",
                                     dict(kind="date",truth="1990-02-01"))["word"])

    def test_selection(self):
        a,b,c = (dict(lines=[dict(confidence=x)]) for x in (.1,.7,.7))
        self.assertIs(rt.select([a,b,c]),b)

    def test_grouping(self):
        head="level page_num block_num par_num line_num left top width height conf text"
        data="\n".join(s.replace(" ","\t") for s in (head,"5 1 1 1 1 0 1 4 2 90 A",
                                                    "5 1 1 1 1 6 1 2 2 70 B","5 1 2 1 1 1 5 2 4 90 C"))
        output=rt.group(data)
        self.assertEqual([w["line"] for w in output["words"]],[0,0,1])
        self.assertEqual(output["lines"][0]["text"],"A B")
        self.assertEqual(output["lines"][0]["box"][2],[8,3])
        self.assertAlmostEqual(output["lines"][0]["confidence"],.8)

    def test_counts(self):
        z = ev.Totals()
        for flag in (True,False,True):
            z.event("recovered",flag,1)
        self.assertEqual(z.out(),dict(recovered=2,recovered_ids=1))
