import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image

from research.evidence_contract.g13 import confirmatory_indexed
from research.evidence_contract.g13.confirmatory_acquire import encode
from research.evidence_contract.g13.confirmatory_analysis import analyze, decision, primary
from research.evidence_contract.g13.confirmatory_run import capture_observation, checkpoint
from research.evidence_contract.g13.gate_transfer import ARMS, GATES, Bootstrap, Capture


def cohort():
    captures = []
    for i in range(10):
        for modality in ("scan", "photo"):
            error = "missing" if i % 2 == 0 else "correct"
            captures.append(Capture(str(i), "type-a" if i < 5 else "type-b", "fixture", modality,
                                    {"id_number": (error, error)}, (), (.80 + i/100, .80 + i/100),
                                    {k: (True, True) for k in GATES}))
    return captures


class ConfirmatoryTests(unittest.TestCase):
    def test_primary_is_signed_on_identical_target_results(self):
        rows = cohort()
        a = np.asarray([r.scores[1] >= .81 for r in rows])
        b = np.asarray([r.scores[1] >= .85 for r in rows])
        boot = Bootstrap(rows, 40)
        result = primary(rows, a, b, boot, .02)
        self.assertEqual(result["estimate"], .2)
        self.assertEqual(result["only_source_transfer"]["erroneous"], 4)
        self.assertEqual(result["only_source_transfer"]["correct"], 4)
        self.assertEqual(result["only_source_transfer"]["error_fraction"]["rate"], .5)
        self.assertAlmostEqual(result["coverage_difference"]["difference"], .4)
        reverse = primary(rows, b, a, boot, .02)
        self.assertEqual(reverse["estimate"], -.2)
        self.assertEqual(reverse["only_target_requalified"]["erroneous"], 4)

    def test_zero_events_report_a_bound(self):
        rows = cohort()
        mask = np.asarray([True] * len(rows))
        result = primary(rows, mask, mask, Bootstrap(rows, 30), .02)
        self.assertGreater(result["any_id_event_one_sided_95_upper_if_zero"], 0)
        self.assertFalse(result["positive_practical_effect_excluded"])

    def test_complete_analysis_and_reranking_on_matching_readers(self):
        spec = {"thresholds": {ARMS[0]: {"cutoff": .81}, ARMS[1]: {"cutoff": .85},
                               "archived_source_cutoff": .84},
                "primary": {"bootstrap_draws": 30, "margin": .02}}
        result = analyze(cohort(), spec)
        self.assertEqual(result["rq2_primary"]["estimate"], .2)
        matching = result["rq3"]["matched_budgets"]["80"]
        self.assertEqual(matching["after"]["coverage"]["n"], 16)
        self.assertEqual(matching["paired_accepted_risk_bootstrap_95"], [0.0, 0.0])
        json.dumps(result, allow_nan=False)
        self.assertFalse(decision(None, .5))
        self.assertTrue(decision(.5, .5))

    def test_rejects_tampered_checkpoint(self):
        import hashlib

        expected = {"lock_sha256": "lock", "capture_index": 0, "image_sha256": "image"}
        payload = {"geometry": {"view_sha256": "view"}, "readers": {a: {"view_sha256": "view"} for a in ARMS}}
        envelope = {"observation": payload, "provenance": expected,
                    "payload_sha256": hashlib.sha256(encode(payload)).hexdigest()}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "000.json"
            path.write_bytes(encode(envelope))
            self.assertEqual(checkpoint(path, expected), payload)
            payload["geometry"]["view_sha256"] = "changed"
            path.write_bytes(encode(envelope))
            with self.assertRaisesRegex(ValueError, "payload mismatch"):
                checkpoint(path, expected)

    def test_index_and_verified_member_reads(self):
        image_file = io.BytesIO()
        Image.new("RGB", (4, 5)).save(image_file, format="JPEG")
        data = image_file.getvalue()
        buffer = io.BytesIO()
        with tarfile.open(mode="w", fileobj=buffer, format=tarfile.USTAR_FORMAT) as tar:
            directory = tarfile.TarInfo("images/fixture")
            directory.type = tarfile.DIRTYPE
            tar.addfile(directory)
            member = tarfile.TarInfo("images/fixture/01.jpg")
            member.size = len(data)
            tar.addfile(member, io.BytesIO(data))
        raw = buffer.getvalue()
        key = "fixture", "01.jpg"
        table = {"01.jpg": {"size": len(data)}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(confirmatory_indexed, "PRIVATE", Path(tmp)):
            with patch.object(confirmatory_indexed, "bounded", side_effect=lambda k, o, n: raw[o:o+n]):
                idx = confirmatory_indexed.checked_index("scan", "fixture", table, 0)
                self.assertEqual(confirmatory_indexed.fetch_member("scan", key, idx[key]), (data, (4, 5)))
                with self.assertRaisesRegex(ValueError, "verified member header"):
                    confirmatory_indexed.fetch_member("scan", ("fixture", "02.jpg"), idx[key])

    def test_shared_geometry_failure_keeps_capture_and_excludes_confidence_admission(self):
        engine = Mock()
        engine.locate.side_effect = RuntimeError("fixture")
        quality = Mock()
        quality.run.return_value = {"passed": True}
        data = capture_observation(engine, quality, np.zeros((3, 3, 3), dtype=np.uint8))
        self.assertEqual(data["geometry"]["mode"], "failed")
        for record in data["readers"].values():
            self.assertEqual(record["failure"], "geometry/RuntimeError")
            self.assertIsNone(record["confidence"])
            self.assertTrue(all(p["status"] == "missing" for p in record["predictions"].values()))
        engine.ocr.assert_not_called()


if __name__ == "__main__":
    unittest.main()
