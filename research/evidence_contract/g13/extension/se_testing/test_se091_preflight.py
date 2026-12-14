"""Synthetic inventory checks. No model or dataset access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import se091_preflight as audit


class InventoryTest(unittest.TestCase):
    def test_manifest_aliases_and_unknown_rows(self):
        universe = {audit.pid("est_id", f"{i:02}.jpg") for i in range(6)}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "lineage.json").write_text(json.dumps([
                {"physical_instance": "midv2020/est_id/00", "historical_exposure": "EXPOSURE_UNKNOWN"},
                {"physical_instance": "midv2020/est_id/01", "historical_exposure": "EXPOSED_CONFIRMED"},
            ]))
            (root / "sample.json").write_text(json.dumps([{"code": "est_id", "filename": "02.jpg"}]))
            (root / "log.csv").write_text("midv2020/est_id/03,midv2020/est_id/050")
            (root / "est_id").mkdir()
            (root / "est_id" / "04.jpg").touch()
            ids, info = audit.inventory([root], universe)
            self.assertEqual(ids, {audit.pid("est_id", f"{i:02}.jpg") for i in range(1, 5)})
            self.assertEqual(info["counts"]["exposure_tables"], 1)
        self.assertEqual(audit.keys(rb"scan\\est_id\\04.jpg"), {"midv2020/est_id/04"})

    def test_cached_ranges(self):
        self.assertEqual(audit.overlaps(512, 20, 0, 512), 0)
        self.assertEqual(audit.overlaps(512, 20, 0, 513), 1)
        self.assertEqual(audit.overlaps(512, 20, 520, 600), 12)
        self.assertEqual(audit.overlaps(512, 20, 0, 600), 20)

    def test_short_stratum_cannot_be_refilled(self):
        plan = [r for r in audit.PLAN["planning"]["types"] if r["included"]]
        meta = {"scan": {r["type"]: [f"{i:02}.jpg" for i in range(100)] for r in plan}}
        prior, dev, pilot, roster, replaced = sets = [set() for _ in range(5)]
        for r in plan:
            k = r["type"]
            ids = [audit.pid(k, f) for f in meta["scan"][k]]
            pilot.update(ids[:2])
            dev.update(ids[2:5])
            prior.update(ids[:2] + ids[5:100 - r["old_frame"]])
            roster.update(ids[100 - r["old_frame"]:100 - r["remaining_ceiling"]])
        replaced.add("midv2020/lva_passport/60")
        cache = {"scan": {"midv2020/lva_passport/61", "midv2020/lva_passport/62",
                          "midv2020/lva_passport/63", "midv2020/lva_passport/64"}, "photo": set()}
        with patch.object(audit, "eligible", return_value=True):
            report = audit.capacity(meta, sets, set.union(*sets), cache, cache)
        self.assertGreater(report["totals"]["no_cached_bytes"], 324)
        self.assertEqual(report["stratified_max_excluding_any_cache"], 323)
        self.assertEqual(report["by_type"]["lva_passport"]["no_cached_bytes"], 35)
