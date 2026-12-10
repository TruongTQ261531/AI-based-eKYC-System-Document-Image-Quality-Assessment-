import unittest

from research.evidence_contract.g13.eac_mt_graph import build_graph
from research.evidence_contract.g13.eac_mt_pilot import capture, pair_features


FRAME = "four_corner_warp"


def token(text, x, y, w=70):
    return dict(text=text, box=[[x, y], [x+w, y], [x+w, y+10], [x, y+10]], confidence=.9)


class GraphTest(unittest.TestCase):
    def test_role_competition_and_duplicate_evidence(self):
        docs = [token("Document Number", 0, 10), token("Personal Number", 0, 20),
                token("000007123", 73, 15), token("000007123", 75, 15), token("00009321", 74, 17)]
        a = build_graph(docs, FRAME)
        self.assertEqual(a, build_graph(docs[::-1], FRAME))
        self.assertEqual(set(a.strengths["id_number"]), {"000007123", "00009321"})
        self.assertIn("000007123", a.strengths["personal_number"])
        self.assertEqual(sum(e.role == "id_number" and e.value == "000007123" for e in a.edges), 2)
        self.assertTrue(all(0 < e.strength <= 1 for e in a.edges))

    def test_inline_date_and_far_candidate(self):
        a = build_graph([token("Date of Birth: 29.02.2000", 0, 0),
                         token("Date of Expiry", 0, 25), token("2027-04-02", 900, 300),
                         token("Date of Issue: 29.02.2001", 0, 40)], FRAME)
        self.assertEqual(a.strengths["dob"], {"2000-02-29": 1})
        self.assertEqual(a.strengths["expiry_date"], {})
        self.assertEqual(a.strengths["issue_date"], {})
        self.assertIsNone(a.strengths["id_number"])
        self.assertEqual(a.edges[0].kind, "inline")

    def test_ambiguous_and_frame_validation(self):
        a = build_graph([token("Date of birth / Date of expiry: 2000-12-01", 0, 0)], FRAME)
        self.assertEqual(len(a.ambiguous_headers), 1)
        self.assertIsNone(a.strengths["dob"])
        with self.assertRaisesRegex(ValueError, "frame"):
            build_graph([{**token("00001", 88, 20), "frame": "source"}], FRAME)

    def test_mrz_exclusion_and_unknown(self):
        rows = [token("Document Number: 001234567", 0, 0),
                token("P<AAA" + "<" * 39, 0, 50, 300),
                token("1234567890AAA0001010M2701010" + "<" * 16, 0, 63, 300),
                token("0005544", 70, 64)]
        a = build_graph(rows, FRAME, exclude_mrz=True)
        self.assertEqual(len(a.excluded_mrz_tokens), 3)
        self.assertEqual(a.strengths["id_number"], {"001234567": 1})
        self.assertIsNone(build_graph(rows[:1], FRAME, exclude_mrz=True).strengths["id_number"])

    def test_gt_independence_and_direction_invariance(self):
        raw = dict(tokens=[token("Document Number: 001234567", 0, 0),
                           token("0007777", 40, 40)], geometry=FRAME, seconds=.1)
        a = capture(raw, True)
        self.assertEqual(a, capture({**raw, "GT": {"id_number": "wrong"}, "document_type": "invented"}, True))
        b = capture({**raw, "tokens": [token("Document Number: 001234568", 0, 0)]}, False)
        self.assertEqual(pair_features(a, b)[:2], pair_features(b, a)[:2])
