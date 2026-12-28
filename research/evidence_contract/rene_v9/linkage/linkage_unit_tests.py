"""Synthetic checks and a historical regression test after computation."""
import unittest
from pathlib import Path
import tempfile
import json
from build_private_crosswalk import keys
from verify_independent_linkage import allocations, analyze


class TestLinkage(unittest.TestCase):
    def setUp(self):
        self.design = dict(ids_by_type={"x":1}, captures=2, eligible_fields=2)
        self.roster = [dict(physical_document_id="p", document_type="x", capture_modality=m)
                       for m in ("photo","scan")]
        def identity(i):
            return dict(physical_id="p",document_type="x",modality=self.roster[i]["capture_modality"],
                        capture_idx=i,split="conf")
        self.meta = dict(sha_matches=2, capture_meta=[dict(**identity(i), eligible_roles=["id"])
                                                     for i in range(2)],
                         field_records=[dict(**identity(0), role="id", fidx=0, box_owner="shared")])

    def test_missing_and_shared(self):
        links = keys(self.roster, self.meta, self.design)
        self.assertEqual([r["crop_id"] for r in links], [0, 0, None, None])

    def test_ambiguous_and_duplicate(self):
        rows = self.meta["field_records"]
        rows.append(dict(rows[0], fidx=1, box_owner="pp-v6_only"))
        self.assertEqual(keys(self.roster, self.meta, self.design)[1]["linkage_status"], "AMBIGUOUS")
        rows[1]["fidx"] = 0
        with self.assertRaises(ValueError):
            keys(self.roster, self.meta, self.design)

    def test_conflict(self):
        self.meta["field_records"][0]["modality"] = "scan"
        with self.assertRaises(ValueError):
            keys(self.roster, self.meta, self.design)

    def test_injective(self):
        one = dict(is_correct=1,h_opt_t4=.9)
        zero = dict(is_correct=0,h_opt_t4=.1)
        pairs = {"a":(one,zero), "b":(zero,one), "c":(one,one)}
        self.assertEqual(allocations(["ab","bc"],pairs), {(1,1):2,(0,0):1})
        self.assertEqual(allocations(["a","a"],pairs), {})

    def test_archive(self):
        here = Path(__file__).resolve().parent
        artifact = next(p for p in [here.parent, *[r/"reviewer_artifact_v8" for r in here.parents]]
                        if (p/"reference/S8_forensic_6_plus_1.csv").is_file())
        with tempfile.TemporaryDirectory() as tmp:
            analyze(artifact, Path(tmp))
            result = json.loads((Path(tmp)/"linkage_summary.json").read_bytes())
        self.assertEqual(result["hidden"]["matched_once"], 6)
        self.assertEqual(result["hidden"]["reg_min"], 4)
        self.assertEqual(result["hidden"]["drop_max"], 0)
        self.assertEqual(result["independent_links"], 0)


if __name__ == "__main__":
    unittest.main()
