"""Read-only audit and exploratory paired replay of G11 synthetic development outputs."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import subprocess

EVIDENCE = Path(__file__).resolve().parent.parent
G11 = EVIDENCE / "experiments" / "g11_20261206"
ARMS = "d4_checked", "d4_asserted"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def ratio_hull(offset, denominator, unknown_contributions):
    """Sharp extrema over all subsets of uninformed labels with a common denominator."""
    ordered = sorted(unknown_contributions)
    low = min(Fraction(offset + value, denominator + k)
              for k, value in enumerate(accumulate(ordered, initial=0)) if denominator + k)
    high = max(Fraction(offset + value, denominator + k)
               for k, value in enumerate(accumulate(reversed(ordered), initial=0)) if denominator + k)
    return low, high


def replay(records, target_fault, restrict_to_eligible):
    known = [(pair, fault) for pair, fault, eligible, masked in records
             if not masked and (eligible or not restrict_to_eligible)]
    missing = [pair for pair, _, eligible, masked in records if masked and (eligible or not restrict_to_eligible)]
    known_positive = [pair for pair, fault in known if fault == target_fault]
    polarity = 1 if target_fault else -1
    scores = [tuple(polarity * alarm for alarm in pair) for pair in known_positive]
    masked_scores = [tuple(polarity * alarm for alarm in pair) for pair in missing]
    numerator = [sum(pair[arm] for pair in scores) for arm in range(2)]
    denominator = len(known_positive)
    if denominator == 0:
        raise ValueError("This archived analysis requires a positive known denominator")
    individual = [ratio_hull(numerator[i], denominator, [pair[i] for pair in masked_scores]) for i in range(2)]
    marginal = individual[0][0] - individual[1][1], individual[0][1] - individual[1][0]
    paired = ratio_hull(numerator[0] - numerator[1], denominator, [a - b for a, b in masked_scores])
    if not marginal[0] <= paired[0] <= paired[1] <= marginal[1]:
        raise AssertionError("Paired answer must lie inside marginal subtraction")
    return {"known_denominator": denominator, "unknown_truth_count": len(missing),
            "paired_hull": paired, "marginal_subtraction": marginal}


def step(path, dev_path=None):
    receipt = read(path / "receipt.json")
    if not all(sha(path / name) == value for name, value in receipt["raw_sha256"].items()):
        raise ValueError("Raw synthetic archive differs from its saved receipt")
    checker = ["node", str(G11 / "verify.mjs"), str(path)]
    if dev_path is not None:
        checker.append(str(dev_path))
    counted = json.loads(subprocess.check_output(checker, text=True))
    config = read(G11 / "config.json")
    truth = read(path / "truth.json")
    predictions = read(path / "predictions.json")
    records = []
    substitutions_wrong = native_disagreements = lmdx_disagreements = 0
    masked_target = {False: [[], []], True: [[], []]}
    for row, pred in zip(truth, predictions, strict=True):
        states = pred["states"]
        if states is None:
            continue
        a, b = [int(states[arm][0] == "FAULT") for arm in ARMS]
        checked = states[ARMS[0]][0]
        native_disagreements += checked != states["mrz_native"][0]
        lmdx_disagreements += checked != states["lmdx_segment"][0]
        substitutions_wrong += (row["scenario"] == "document_hidden_substitution"
                                and checked in ("FAULT", "NO_FAULT") and a != row["fault"])
        index = int(row["profile"].rsplit("-", 1)[1])
        masked = (index + config["reader_modes"].index(row["mode"])) % 3 == 0
        records.append(((a, b), row["fault"], row["eligible"], masked))
        positive, unknown_alarms = masked_target[row["fault"]]
        (unknown_alarms if masked else positive).append(a)
    counts = read(path / "aggregate.json")["methods"]
    checked = counts[ARMS[0]]
    alarms = [alarm for _, group in masked_target.values() for alarm in group]
    bounds = {metric: ratio_hull(sum(masked_target[fault][0]), len(masked_target[fault][0]), alarms)
              for metric, fault in (("far", False), ("sensitivity", True))}
    for metric, values in bounds.items():
        if [float(value) for value in values] != checked["missing_truth_sensitivity"][metric]:
            raise AssertionError((metric, values))
    subset = {method: counts[method]["counts"] for method in config["methods"]}
    accounting = {"recount": counted, "source_files_sha256": receipt["raw_sha256"],
                  "eligible": checked["counts"]["eligible"], "ineligible": checked["counts"]["ineligible"],
                  "faults": checked["counts"]["faults"], "nonfaults": checked["counts"]["nonfaults"],
                  "checked": checked["counts"], "asserted": subset[ARMS[1]], "methods": subset,
                  "native_disagreements": native_disagreements, "lmdx_disagreements": lmdx_disagreements,
                  "hidden_substitution_wrong_checked": substitutions_wrong, "checked_marginal_bounds": bounds,
                  "masked_truth": len(alarms)}
    return accounting, records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    if options.output.exists():
        parser.error("Use a new receipt filename")
    original = EVIDENCE / "local" / "g11_20261206"
    dev, records = step(original / "dev_02")
    final, _ = step(original / "final_01", original / "dev_02")
    checked = read(G11 / "receipt.json")
    if final["source_files_sha256"] != checked["raw_sha256"]:
        raise ValueError("Historical final archive has different provenance")
    p5_path = EVIDENCE / "execution/master_01/p5b_calibration_20261121/receipt.json"
    c2_path = EVIDENCE / "human_gate/receipts/g04_5_20261128/compatibility.json"
    p5 = read(p5_path)
    c2 = read(c2_path)
    result = {
        "scope": "REUSED_OUTPUT",
        "node": subprocess.check_output(["node", "--version"], text=True).strip(),
        "archived_final": final, "archived_dev": dev,
        "paired_dev_only": {f"{metric}/{population}": replay(records, bool(fault), population == "eligible")
                            for metric, fault in (("far", 0), ("sensitivity", 1))
                            for population in ("all_matched", "eligible")},
        "p5b": {"receipt_sha256": sha(p5_path), "phase_counts": p5["phase_counts"], "decision": p5["gates"]},
        "historical_compatibility": {"receipt_sha256": sha(c2_path), "enrolled": c2["enrolled"],
                                     "groups": c2["groups"], "scientific_eligible": c2["scientific_eligible_at_seal"],
                                     "real_d4_evaluations": c2["real_d4_evaluations"]},
    }
    with options.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, default=str)
        handle.write("\n")
    print(json.dumps(result["paired_dev_only"], indent=2, default=str))


if __name__ == "__main__":
    main()
