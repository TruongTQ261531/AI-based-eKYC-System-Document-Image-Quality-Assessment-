"""Offline checks of S43. No image reader, model or network access required."""
import csv
import json
import re
import subprocess
import unittest
from pathlib import Path
import numpy as np
import cord,identity,report as r

HERE=r.HERE
ROOT=HERE.parent
DATA=HERE/"data"
NAMES=["cord","idnet","idspace"]


def expanded(y,score,k):
    """Direct test oracle, independent of cumulative weighted ranking."""
    pairs=sorted(zip(score,y),reverse=True)
    if not k:
        return 0.
    edge=pairs[k-1][0]
    above=[b for a,b in pairs if a>edge]
    tied=[b for a,b in pairs if a==edge]
    return sum(above)+(k-len(above))*sum(tied)/len(tied)


def pages(p):
    return subprocess.check_output(["pdftotext","-layout",p,"-"],text=True).rstrip().split("\f")


class External(unittest.TestCase):
    def test_boxes(self):
        image=np.zeros((9,20,3),np.uint8)
        good=[[0,0],[18,0],[18,5],[0,5]]
        self.assertEqual(cord.crop(image,good).shape,(5,18,3))
        for q in (good[::-1],good[:3],[[-1,1]]+good[1:],[good[0]]*4):
            self.assertIsNone(cord.crop(image,q))
        self.assertTrue(identity.valid([0,0,20,9],20,9))
        self.assertFalse(identity.valid([3,3,21,6],20,9))
        self.assertTrue(identity.overlaps([3,0,7,3],[5,2,9,6]))
        self.assertFalse(identity.overlaps([3,0,7,3],[7,2,9,6]))
        self.assertNotIn("menu.nm",cord.ROLES)

    def test_pins(self):
        models=json.loads((ROOT/"antigravity_delta/data/models.json").read_bytes())
        files=json.loads((HERE/"DATASET_MANIFEST.json").read_bytes())
        self.assertEqual(sorted(files),NAMES)
        self.assertEqual(sum(len(x["files"]) for x in files.values()),23)
        prev=ROOT/"reviewer_artifact_v12"
        for name in NAMES:
            path=DATA/name/"lock.json"
            lock=json.loads(path.read_bytes())
            logs=(HERE/"logs"/(name+".log")).read_text().splitlines()
            self.assertIn("MATCH "+cord.sha(path.read_bytes()),logs)
            self.assertEqual(logs[-1],f'DONE {lock["eligible"]}')
            self.assertEqual(files[name]["revision"],lock["revision"])
            self.assertEqual(files[name]["license"],"CC-BY-4.0")
            incoming=files[name]["files"]
            if name=="idspace":
                self.assertEqual({x["local"][4:]:x["sha256"] for x in incoming},lock["sha256"])
                self.assertEqual(lock["sha256"],json.loads((HERE/"idspace_pins.json").read_bytes()))
                self.assertTrue(logs[0].startswith(cord.sha((HERE/"ID_PROTOCOL.md").read_bytes())))
            else:
                self.assertEqual(incoming[0]["sha256"],lock["sha256"])
            for k,pin in {**lock["code"],**lock.get("dependencies",{})}.items():
                f={"run.py":prev/"run.py","codh_core.py":prev/"src/codh_core.py"}.get(k,HERE/k)
                self.assertEqual(cord.sha(f.read_bytes()),pin,k)
            for m in ("S","M"):
                for k,v in lock["models"][m].items():
                    self.assertEqual(models[m][k],v)
            self.assertEqual([lock[k] for k in ("threads","batch","width","height")],[1,1,320,48])

    def test_roster_and_counts(self):
        for name,expected in zip(NAMES,[(100,897,39,6,31,2,27,8,3,3,2),
                                          (100,200,0,0,0,0,0,0,0,0,0),
                                          (90,180,17,7,5,5,41,3,0,1,0)]):
            rows=r.evidence(name)
            x=r.stats(rows)
            self.assertEqual(tuple(x[k] for k in "documents fields changes regressions recoveries both_wrong same_wrong budget old joint shared".split()),expected)
            self.assertEqual(x['small_extra']+x['medium_extra'],26*x['changes'])
            self.assertEqual(x['same_wrong']+x['same_correct']+x['changes'],len(rows))
            for row in rows:
                self.assertEqual(len(row),14)
                self.assertTrue(all(v is None or type(v) in (int,float) for v in row[:1]+row[2:]))
                if name=="cord":
                    self.assertIn(row[1],cord.GROUPS)
                else:
                    self.assertRegex(row[1],r"^[A-Z]{3}_(expiry|number)$")
            if name!="cord":
                self.assertEqual(len(set(tuple(a[:2]) for a in rows)),len(rows))

    def test_tie_and_zero(self):
        x=np.array([.8,.8,.8,.3])
        np.testing.assert_allclose(r.weight(x,2),[2/3,2/3,2/3,0])
        self.assertFalse(r.weight(x,0).any())
        self.assertIsNone(r.stats(r.evidence("idnet"))["old_pct"])
        self.assertEqual(r.uncertainty(r.evidence("idnet"),False,9)["pct20"]["undefined"],9)

    def test_bootstrap(self):
        for name,nested in (("cord",False),("idspace",True)):
            rows=r.evidence(name)
            y,c,j=r.queued(rows)
            weights,index=r.draws(rows,nested,80)
            self.assertTrue(np.all(weights.sum(axis=1)==len(index)))
            w=weights[:,[index[a[0]] for a in rows if a[2]]]
            k=np.rint(w.sum(axis=1)/5).astype(int)
            for score in (c,j):
                oracle=[expanded(np.repeat(y,m),np.repeat(score,m),b) for m,b in zip(w,k)]
                np.testing.assert_allclose(r.ranked(w,y,score,k),oracle)

    def test_exact_replay(self):
        for path,body in r.generate(NAMES).items():
            self.assertEqual(body,(HERE/path).read_text())
        x=json.loads((HERE/"CLUSTER_ANALYSIS.json").read_bytes())["results"]
        self.assertIsNone(x["cord"]["doc_resampling"]["pct20"]["interval_pp"])
        self.assertEqual(x["idspace"]["layout_document"]["pct20"]["valid"],9510)
        self.assertEqual(x["cord"]["event_histogram"],{"0":98,"1":1,"5":1})
        old=json.loads((ROOT/"round5/CLUSTER_DEPENDENCE.json").read_bytes())["results"]
        for cohort,counts in [("doc_SM",[338,83,68,48,32]),("fact_SM_C00",[47,8,9,6,6])]:
            self.assertEqual([old[cohort][k] for k in ("Q","R","k","old","joint")],counts)

    def test_papers(self):
        m=ROOT/"manuscript_unified"
        main=pages(m/"Ekyc.pdf")
        supp=pages(m/"supplementary/supplementary_results_ekyc.pdf")
        self.assertEqual((len(main),len(supp)),(12,66))
        self.assertIn("References",main[10])
        for t in ("S43","3/6","0/7","1/7","897","IDNet","https://figshare.com/s/b390ba15b1eb5ce78a17"):
            self.assertIn(t,main[9])
        self.assertIn("S42.",supp[64])
        s=" ".join(supp[-1].replace("−","-").split())
        for t in ("S43.","CORD v2 897 39 6 31 2 27 8 1 2 1 50.00% 50.00%",
                  "IDSpace 180 17 7 5 5 41 3 0 0 1 0.00% 14.29%",
                  "IDNet EST 200 0 0 0 0 0 0 0 0 0","8,602","9,510","-57.14","+12.50"):
            self.assertIn(t,s)
        for name in NAMES:
            x=r.stats(r.evidence(name))
            for field in ("base_wall","base_cpu","probe_wall","probe_cpu"):
                self.assertIn(format(x[field],".2f"),s)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    unittest.main(verbosity=2)
