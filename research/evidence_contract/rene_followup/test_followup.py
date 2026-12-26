"""No private images, weights or network access required."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

from .analysis import HERE, guard, recall, triage
from .cohort import PROTOCOL, audit, seal, verify, fingerprint
from .historical import screen
from .power import report
from .run import main, prepare, private, save_results
from .runtime import benchmark, detect, evaluate, matches, predict


class Reader:
    def __init__(self, text, boxes=()):
        self.boxes = boxes
        self.text = text
        self.n = 0

    def text_rec(self, images):
        self.n += len(images)
        return [(self.text, .9)] * len(images), 0

    def text_det(self, image):
        return np.array(self.boxes, dtype=np.float32), 0

    def get_crop_img_list(self, image, boxes):
        return [image for _ in boxes]


class Statistics(unittest.TestCase):
    def test_ties(self):
        np.testing.assert_allclose(recall(np.ones(5), np.array([1, 0, 1, 0, 0]),
                                          np.array([[1]*5, [2, 1, 1, 0, 1]])), [.2, .2])

    def test_empty(self):
        self.assertEqual(triage([])["inference"], "insufficient_support")

    def test_few_clusters(self):
        rows = [dict(cluster="t", diff=True, old_ok=True, new_ok=False, old_h=.5,
                     new_h=.5, old_conf=.9)] * 50
        self.assertNotIn("ci95_pp", triage(rows))

    def test_guard_boundary(self):
        self.assertEqual(guard(5, -.02), "TN")
        self.assertEqual(guard(5.0001, -.02), "FN")
        self.assertEqual(guard(4, -.021), "FP")
        self.assertEqual(guard(6, -.021), "TP")

    def test_power_parity(self):
        p = report()
        self.assertEqual(p["pilot"]["regressions"], 12)
        self.assertEqual(p["pilot"]["valid_draws"], 5000)
        self.assertAlmostEqual(p["pilot"]["delta_pp"], 100/12)
        self.assertEqual(len(p["sensitivity"]), 18)
        self.assertEqual(p["planning_scenario"]["templates"], PROTOCOL["planning_templates"])
        self.assertEqual(p["planning_scenario"]["approx_fields"], PROTOCOL["planning_fields"])
        self.assertEqual(p["planning_scenario"]["effect_pp"], PROTOCOL["planning_effect_pp"])

    def test_screen(self):
        rows = screen()
        self.assertEqual(len(rows), 80)
        self.assertEqual(sum(x["near"] for x in rows if x["original"]), 0)
        self.assertEqual(sum(x["near"] for x in rows), 3)

    def test_real_detector_smoke(self):
        from rapidocr_onnxruntime import RapidOCR
        e = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=1, rec_batch_num=1)
        img = np.full((240, 420, 3), 255, np.uint8)
        cv2.putText(img, "ABC123", (45, 120), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        boxes, outputs = detect(img, [e, e])
        self.assertGreater(len(boxes), 0)
        self.assertEqual(outputs[0], outputs[1])
        self.assertTrue(any(t == "ABC123" for t, _, _ in outputs[0]))

    def test_call_counts_and_null_gate(self):
        for step, expected in ((0, 1), (2, 8), (4, 14)):
            r = Reader("stable")
            out = predict(r, [np.full((20, 80, 3), 15, np.uint8)], step)
            self.assertEqual(r.n, expected)
            self.assertEqual(out[0][2], 0. if step else None)


class PrivateStudy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)
        self.study = dict(scope="new_templates", authorized_mock_data=True, history_complete=True)
        self.put("study.json", self.study)
        (self.p/"provenance.md").write_text("synthetic test only")
        self.box = [[10, 10], [130, 10], [130, 40], [10, 40]]
        self.frame = dict(frame="f", clip="c", document="d", template="t", image="frame.png",
                          card=[[0, 0], [319, 0], [319, 199], [0, 199]],
                          fields=[dict(text="CASE123", origin="official", independent=True,
                                       key="id", quad=self.box)])
        for i, name in enumerate(("frames", "history")):
            r = self.frame if not i else dict(frame="x", clip="y", document="z",
                                               template="u", image="prev.png")
            cv2.imwrite(str(self.p/r["image"]), np.full((200, 320, 3), i, np.uint8))
            self.put(name+".source.jsonl", r)
            prepare(self.p, name)
        self.history = json.loads((self.p/"history.jsonl").read_bytes())
        self.row = json.loads((self.p/"frames.jsonl").read_bytes())

    def put(self, name, data):
        (self.p/name).write_text(json.dumps(data), encoding="utf-8")

    def test_history_collision(self):
        for k in ("template", "document", "clip", "frame", "sha256", "pixels"):
            with self.subTest(k=k):
                self.put("history.jsonl", {**self.history, k: self.row[k]})
                with self.assertRaisesRegex(ValueError, "prior exposure"):
                    audit(self.p)

    def test_conditional_scope(self):
        self.put("study.json", dict(self.study, scope="new_documents"))
        self.put("history.jsonl", dict(self.history, template="t"))
        self.assertEqual(audit(self.p)[1]["scope"], "new_documents")

    def test_missing_history(self):
        (self.p/"history.jsonl").write_bytes(b"")
        with self.assertRaises(ValueError):
            audit(self.p)

    def test_clip_reuse(self):
        path = self.p/"frames.jsonl"
        extra = dict(self.row, frame="alt", pixels="a"*64, sha256="b"*64)
        path.write_text(json.dumps(self.row)+"\n"+json.dumps(extra))
        with self.assertRaisesRegex(ValueError, "one clip"):
            audit(self.p)

    def test_duplicate(self):
        path = self.p/"frames.jsonl"
        path.write_bytes(path.read_bytes()*2)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            audit(self.p)

    def test_reference(self):
        self.row["fields"][0]["independent"] = False
        self.put("frames.jsonl", self.row)
        with self.assertRaises(ValueError):
            audit(self.p)

    def test_mutation(self):
        (self.p/"frame.png").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "changed frame"):
            audit(self.p)

    def test_lock(self):
        file = self.p/"lock.json"
        data = audit(self.p)[1]
        token = seal(file, data)
        verify(file, token, data)
        with self.assertRaises(FileExistsError):
            seal(file, data)
        with self.assertRaises(ValueError):
            verify(file, token, dict(data, fields=100))
        with self.assertRaises(ValueError):
            verify(file, "wrong", data)
        with self.assertRaises(ValueError):
            private(HERE)

    def test_matching(self):
        self.assertEqual(len(matches(self.frame["fields"]*2, [self.box])), 1)
        self.assertEqual(matches(self.frame["fields"], [np.array(self.box)+100]), {})

    def test_detector_miss(self):
        data = evaluate(self.p, [self.row], [Reader("CASE123"), Reader("CASE124")])
        self.assertEqual(data["missed"], 1)
        self.assertEqual(data["runtime"]["n"], 1)
        self.assertEqual(data["runtime"]["old_correct"], 0)
        self.assertEqual(data["reference"]["regressions"], 1)
        self.assertEqual(data["near_status"], "no_near_cases")

    def test_export(self):
        frames, info = audit(self.p)
        readers = [Reader("CASE123", [self.box]), Reader("CASE124")]
        with patch.dict(PROTOCOL, benchmark_repeats=1, benchmark_warmup=1):
            timing = benchmark(self.p, frames, readers)
        self.assertEqual(len(timing["samples"]), 6)
        results = evaluate(self.p, frames, readers)
        self.assertEqual(results["matched"], 1)
        self.assertEqual(results["runtime"]["stable_or_increased"], 1)
        self.assertEqual(len(results["guard"]), 9)
        out = self.p/"results"
        info.update(versions={}, python="test", opencv="test")
        save_results(out, info, "test", timing, results)
        self.assertEqual(len(list(out.iterdir())), 9)
        for f in out.iterdir():
            text = f.read_text(encoding="utf-8")
            for token in ("frame.png", "CASE123", "CASE124", "NaN", "Infinity"):
                self.assertNotIn(token, text)
        self.assertEqual(json.loads((out/"results.json").read_bytes())["planning_status"], "exploratory")

    def test_missing_assets(self):
        with self.assertRaises(FileNotFoundError):
            fingerprint(self.p, self.p)

    def test_cli_mocked_private_assets(self):
        def fake_info(root, assets):
            frames, info = audit(root)
            return frames, dict(info, python="test", opencv="test", versions={})
        work = self.p/"local"
        args = ["--input", str(self.p), "--assets", str(self.p), "--work", str(work)]
        readers = [Reader("CASE123", [self.box]), Reader("CASE124")]
        module = main.__module__
        with patch(module+".fingerprint", fake_info), patch(module+".engines", return_value=readers):
            with patch("sys.argv", ["run", "lock", *args]):
                main()
            import hashlib
            token = hashlib.sha256((work/"lock.json").read_bytes()).hexdigest()
            with patch("sys.argv", ["run", "run", *args, "--receipt", token]):
                main()
                self.assertEqual(len(json.loads((work/"COMPLETE.json").read_bytes())), 9)
                with self.assertRaises(FileExistsError):
                    main()

    def test_timing_only(self):
        self.put("study.json", dict(scope="timing_only", authorized_mock_data=True))
        del self.row["fields"][0]["text"]
        self.put("frames.jsonl", self.row)
        self.assertEqual(audit(self.p)[1]["scope"], "timing_only")


if __name__ == "__main__":
    unittest.main()
