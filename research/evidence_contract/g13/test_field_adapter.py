"""Focused synthetic unit tests for the isolated G13 field binding adapter."""
import inspect
import unittest

from research.evidence_contract.g13.field_adapter import (
    adapt_predictions,
    extract_fields,
    parse_date_candidate,
)


def tok(text, x1, y1, x2, y2, confidence=0.95):
    return {
        "text": text,
        "box": [[x1, y1], [x2, y1], [x2, y2], [x1, y2]],
        "confidence": confidence,
    }


def make_td3_line2(doc9, nat="UTO", dob6="900512", sex="M", exp6="300512", personal="<<<<<<<<<<<<<<"):
    def cd(s):
        w = (7, 3, 1)
        tot = 0
        for i, ch in enumerate(s):
            v = 0 if ch == "<" else (ord(ch) - 48 if ch.isdigit() else ord(ch) - 55)
            tot += v * w[i % 3]
        return str(tot % 10)

    doc_cd = cd(doc9)
    dob_cd = cd(dob6)
    exp_cd = cd(exp6)
    p14 = (personal + "<" * 14)[:14]
    p_cd = cd(p14)
    body = f"{doc9}{doc_cd}{nat}{dob6}{dob_cd}{sex}{exp6}{exp_cd}{p14}{p_cd}"
    comp_cd = cd(body[0:10] + body[13:20] + body[21:43])
    line = body + comp_cd
    assert len(line) == 44
    return line


class TestFieldAdapter(unittest.TestCase):
    def test_multilingual_labels_and_bilingual_slash(self):
        tokens = [
            tok("Doguldugu tarix/Date of binth", 10, 10, 180, 28),
            tok("14.07.1991", 10, 34, 100, 52),
            tok("Doguldugu yer/Place of birth", 210, 10, 390, 28),
            tok("BAKU", 210, 34, 260, 52),
            tok("Etibarliq muddeti/Dare of expiry", 10, 70, 200, 88),
            tok("14.07.2031", 10, 94, 100, 112),
            tok("Pasportun nomresi/Passport No", 210, 70, 390, 88),
            tok("00123456", 210, 94, 290, 112),
        ]
        fields, statuses = extract_fields(tokens, mode="combined_strict")
        self.assertEqual(fields["dob"], "1991-07-14")
        self.assertEqual(fields["expiry_date"], "2031-07-14")
        self.assertEqual(fields["id_number"], "00123456")
        self.assertEqual(statuses, {"id_number": "value", "dob": "value", "expiry_date": "value"})

    def test_supported_date_formats_and_strict_validity(self):
        self.assertEqual(parse_date_candidate("31 12 2000", expanded=True), "2000-12-31")
        self.assertEqual(parse_date_candidate("05. 02. 1988", expanded=True), "1988-02-05")
        self.assertEqual(parse_date_candidate("19.11.2028.", expanded=True), "2028-11-19")
        self.assertEqual(parse_date_candidate("05. 02. 1988 -123A", expanded=True), "1988-02-05")
        self.assertEqual(parse_date_candidate("2024-02-29", expanded=True), "2024-02-29")
        # Invalid calendar date and short-year ambiguity must be rejected.
        self.assertIsNone(parse_date_candidate("29.02.2023", expanded=True))
        self.assertIsNone(parse_date_candidate("12.05.23", expanded=True))
        self.assertIsNone(parse_date_candidate("31 12 2000", expanded=False))

    def test_duplicate_identical_values_corroborate(self):
        tokens = [
            tok("DOKUMENDI NR", 10, 10, 120, 28),
            tok("AA0012345", 10, 34, 110, 52),
            tok("AA0012345", 250, 10, 350, 28),
        ]
        fields, statuses = extract_fields(tokens, mode="combined_domain")
        self.assertEqual(fields["id_number"], "AA0012345")
        self.assertEqual(statuses["id_number"], "value")

    def test_id_number_versus_personal_number_disambiguation(self):
        tokens = [
            tok("Personal No", 10, 10, 110, 28),
            tok("998877665", 10, 34, 110, 52),
            tok("Pases Nr./Passport No./Passeport", 150, 10, 350, 28),
            tok("LV0098765", 150, 34, 250, 52),
        ]
        fields, _ = extract_fields(tokens, mode="combined_strict")
        self.assertEqual(fields["id_number"], "LV0098765")

        # Without printed labels, slash/dash/11-digit personal codes must not leak into id_number.
        unlabelled = [
            tok("990101/1234", 10, 10, 110, 28),
            tok("880202-12345", 10, 40, 110, 58),
            tok("38802021234", 10, 70, 110, 88),
            tok("SK123456", 10, 100, 110, 118),
        ]
        fields2, _ = extract_fields(unlabelled, mode="combined_domain")
        self.assertEqual(fields2["id_number"], "SK123456")

    def test_dob_versus_issue_and_expiry_date(self):
        tokens = [
            tok("FECHA DE NACIMIENTO", 10, 10, 160, 28),
            tok("03 04 1985", 10, 34, 110, 52),
            tok("Date of issue", 10, 65, 120, 83),
            tok("10 06 2018", 10, 89, 110, 107),
            tok("VALIDO HASTA", 200, 10, 320, 28),
            tok("10 06 2028", 200, 34, 300, 52),
        ]
        fields, _ = extract_fields(tokens, mode="combined_strict")
        self.assertEqual(fields["dob"], "1985-04-03")
        self.assertEqual(fields["expiry_date"], "2028-06-10")

        # 3-date domain invariant when tiny printed headers are absent from OCR.
        unlabelled = [
            tok("03.04.1985", 10, 34, 110, 52),
            tok("10.06.2018", 10, 89, 110, 107),
            tok("10.06.2028", 200, 34, 300, 52),
        ]
        fields_dom, _ = extract_fields(unlabelled, mode="combined_domain")
        self.assertEqual(fields_dom["dob"], "1985-04-03")
        self.assertEqual(fields_dom["expiry_date"], "2028-06-10")

    def test_ambiguous_role_assignments_abstain(self):
        # Two distinct unlabelled 9-char ID candidates -> abstain rather than guess.
        tokens = [
            tok("AB1234567", 10, 10, 100, 28),
            tok("CD7654321", 10, 50, 100, 68),
            # Conflicting DOB inline labels -> abstain.
            tok("Date of birth: 01.01.1980", 10, 90, 200, 108),
            tok("Date of birth: 02.02.1981", 10, 120, 200, 138),
        ]
        fields, statuses = extract_fields(tokens, mode="combined_domain")
        self.assertNotIn("id_number", fields)
        self.assertNotIn("dob", fields)
        self.assertEqual(statuses["id_number"], "abstained")
        self.assertEqual(statuses["dob"], "abstained")
        self.assertEqual(statuses["expiry_date"], "missing")

    def test_missing_malformed_and_mrz_century_protection(self):
        # Valid TD3 MRZ gives id_number via check digit, but abstains on dates if no 4-digit visual date exists.
        l2 = make_td3_line2("00778899<", dob6="900512", exp6="300512")
        preds = adapt_predictions(
            [tok(l2, 10, 200, 450, 220)],
            {"id_number": {"kind": "identifier", "truth": "00778899"}, "dob": {"kind": "date", "truth": "1990-05-12"}},
            "aze_passport",
            mode="combined_strict",
        )
        self.assertEqual(preds["id_number"], {"status": "value", "value": "00778899"})
        self.assertEqual(preds["dob"], {"status": "missing"})

        # With visual 4-digit date matching YYMMDD, TD3 MRZ binds full ISO date.
        preds2 = adapt_predictions(
            [tok("12.05.1990", 10, 50, 100, 70), tok(l2, 10, 200, 450, 220)],
            {"id_number": {"kind": "identifier", "truth": "00778899"}, "dob": {"kind": "date", "truth": "1990-05-12"}},
            "aze_passport",
            mode="combined_strict",
        )
        self.assertEqual(preds2["dob"], {"status": "value", "value": "1990-05-12"})

    def test_no_gt_leakage_and_determinism(self):
        sig = inspect.signature(extract_fields)
        self.assertEqual(list(sig.parameters), ["tokens", "mode"])
        tokens = [
            tok("Date of birth", 10, 10, 110, 28),
            tok("14.07.1991", 10, 34, 100, 52),
            tok("Passport No", 150, 10, 250, 28),
            tok("00123456", 150, 34, 240, 52),
        ]
        r1 = extract_fields(tokens, mode="combined_domain")
        r2 = extract_fields(list(reversed(tokens)), mode="combined_domain")
        self.assertEqual(r1, r2)


if __name__ == "__main__":
    unittest.main()
