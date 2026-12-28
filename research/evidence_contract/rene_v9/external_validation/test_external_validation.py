"""Artificial implementation fixtures only. No identity data or measured evidence."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import external_validation_runner as run
from plan_precision import scenario


class Reader:
    def __init__(self, text):
        self.text = text

    def text_rec(self, crops):
        return [(self.text, .9) for _ in crops], 0


class TestExternal(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(len(run.check_protocol()), 64)
        self.assertLess(scenario(303, 1)[-2], .8)
        self.assertGreaterEqual(scenario(304, 1)[-2], .8)

    def test_private(self):
        with self.assertRaises(ValueError):
            run.private(run.HERE)

    def test_duplicate(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            checks = {k: True for k in ["new_mobile_mock_source", "license_reviewed",
                      "ledger_complete", "crop_history_complete", "no_reference_reuse",
                      "sampling_audited", "near_duplicates_reviewed", "script_compatible",
                      "no_model_selection_exposure"]}
            (root/"independence.json").write_text(json.dumps(checks))
            image = np.zeros((32, 32, 3), dtype=np.uint8)
            (root/"prior_crops.sha256").write_text(run.crop_hash(image))
            with patch.object(run, "read_image", return_value=image), \
                    patch.object(run, "reference_crops", return_value=[image]):
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    run.check_population(root, [{}])
                (root/"prior_crops.sha256").write_text("a"*64)
                self.assertEqual(run.check_population(root, [{}]), 1)
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    run.check_population(root, [{}, {}])

    def test_aggregate(self):
        frame = dict(template="demo", fields=[dict(text="TEST0")])
        crop = np.zeros((32, 64, 3), dtype=np.uint8)
        with patch.object(run, "read_image", return_value=crop), \
                patch.object(run, "reference_crops", return_value=[crop]):
            result = run.evaluate(None, [frame], [Reader("TEST0"), Reader("TEST1")])
            self.assertEqual(result["triage"]["joint2"], 1.)
            self.assertEqual(result["triage"]["pixel"], 1.)
            self.assertNotIn("TEST", json.dumps(result))
            empty = run.evaluate(None, [frame], [Reader("TEST0"), Reader("TEST0")])
            self.assertNotIn("pixel", empty["triage"])


if __name__ == "__main__":
    unittest.main()
