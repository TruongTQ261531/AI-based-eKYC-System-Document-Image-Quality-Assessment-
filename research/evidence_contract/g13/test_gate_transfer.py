import unittest

from research.evidence_contract.g13.gate_transfer import (
    Bootstrap, Capture, accept, budget_indices, component_summary, fold_assignment, joint_gate, select_threshold,
)


def capture(identity, old, new, modality="scan", scores=(.8, .8), kind="fixture"):
    return Capture(identity, kind, "test_panel", modality, {"id_number": (old, new)}, (), scores, {})


class GateTransferTests(unittest.TestCase):
    def test_joint_table_and_denominators(self):
        captures = [capture("a", "correct", "wrong_value"), capture("b", "missing", "correct"),
                    capture("c", "missing", "abstained"), capture("d", "correct", "correct"),
                    capture("e", "malformed", "wrong_value")]
        decisions = [(True, True), (True, True), (False, True), (True, False), (None, True)]
        report = joint_gate(captures, decisions, bootstrap=Bootstrap(captures, 20))
        after = report["after"]
        self.assertEqual(report["common_eligible"], 4)
        self.assertEqual([after[k]["d"] for k in ("coverage", "accepted_risk",
                         "error_conditioned_false_pass", "harmful_prevalence")], [4, 3, 2, 4])
        self.assertEqual(after["accepted_risk"]["n"], 2)
        self.assertEqual(report["movements"]["admission_changed_correctness_stable"], 2)
        self.assertEqual(report["movements"]["stable_accept_correct_to_error"], 1)
        self.assertEqual(report["movements"]["newly_harmful"], 2)
        self.assertEqual(report["movements"]["resolved_harmful"], 1)
        self.assertEqual(report["joint"]["accept_correct_to_accept_error"], 1)
        self.assertAlmostEqual(report["paired_differences"]["harmful_prevalence"]["difference"], .25)

    def test_requalification_uses_same_target_outcomes(self):
        rows = [capture("a", "correct", "wrong_value"), capture("b", "abstained", "correct")]
        a = joint_gate(rows, [(True, False), (False, True)], target_only=True)
        self.assertEqual(a["movements"]["admission_and_correctness_changed"], 0)
        self.assertEqual(a["movements"]["resolved_harmful"], 1)
        self.assertEqual(a["before"]["error_conditioned_false_pass"]["n"], 1)
        self.assertEqual(a["after"]["error_conditioned_false_pass"]["n"], 0)

    def test_threshold_tie_and_empty_feasible_set(self):
        values = [.9, .8, .8, .7, .6]
        self.assertEqual(select_threshold(values), {"cutoff": .7, "accepted": 4, "errors": None})
        self.assertEqual(select_threshold(values, errors=[0, 0, 0, 1, 0], min_accepted=1)["accepted"], 3)
        self.assertIsNone(select_threshold(values, errors=[1] * 5, min_accepted=1)["cutoff"])
        self.assertFalse(accept(.9, None))
        self.assertTrue(accept(.8, .8))

    def test_budget_and_folds_ignore_outcome(self):
        rows = [capture(str(i), "missing", "correct", m) for i in range(5) for m in ("scan", "photo")]
        altered = [capture(r.identity, "correct", "missing", r.modality) for r in rows]
        folds = fold_assignment(rows, "fixed")
        self.assertEqual(set(folds.values()), set(range(5)))
        self.assertEqual(folds, fold_assignment(altered, "fixed"))
        self.assertEqual(budget_indices(rows, range(10), 0, 80), budget_indices(altered, range(10), 0, 80))
        self.assertEqual(len(budget_indices(rows, range(10), 0, 80)), 8)

    def test_document_level_keeps_both_captures(self):
        rows = [capture("a", "correct", "correct"), capture("a", "missing", "correct", "photo"),
                capture("b", "correct", "correct"), capture("b", "correct", "wrong_value", "photo")]
        stats = component_summary(rows, Bootstrap(rows, 20))
        self.assertEqual(stats["document"]["error_to_correct"], 1)
        self.assertEqual(stats["document"]["correct_to_error"], 1)
        self.assertEqual(stats["paired_accuracy_differences"]["physical_id"]["difference"], 0)
