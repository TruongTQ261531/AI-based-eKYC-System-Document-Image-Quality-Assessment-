"""Second encoding for the four exploratory G11 paired contrasts."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

import z3

ROOT = Path(__file__).resolve().parent
DEV = ROOT.parent / "local/g11_20261206/dev_02"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_hull(answers, dataset):
    verified = []
    for target, result in answers.items():
        metric, population = target.split("/")
        known_sum = known_eligible = 0
        unobserved = Counter()
        for truth, prediction in dataset:
            if prediction["states"] is None or (population == "eligible" and not truth["eligible"]):
                continue
            actual = prediction["states"]
            contribution = ((actual["d4_checked"][0] == "FAULT") - (actual["d4_asserted"][0] == "FAULT"))
            if metric == "far":
                contribution = -contribution
            if truth["masked"]:
                unobserved[contribution] += 1
            elif truth["fault"] == (metric == "sensitivity"):
                known_eligible += 1
                known_sum += contribution

        # Each count class can allocate any integer number of its masked rows to this truth stratum.
        solver = z3.Solver()
        solver.set(timeout=3000)
        variables = {score: z3.Int(f"selected_{score}") for score in unobserved}
        solver.add(*(z3.And(count >= 0, count <= unobserved[score]) for score, count in variables.items()))
        denominator = known_eligible + z3.Sum(list(variables.values()))
        numerator = known_sum + z3.Sum([score * count for score, count in variables.items()])

        if (known_eligible, unobserved.total()) != (result["known_denominator"], result["unknown_truth_count"]):
            raise ValueError(f"Archival denominator mismatch for {target}")
        if solver.check(denominator <= 0) != z3.unsat:
            raise ValueError(f"Definedness unresolved for {target}")
        for i, value in enumerate(result["paired_hull"]):
            bound = Fraction(value)
            objective = bound.denominator * numerator - bound.numerator * denominator
            if solver.check(objective == 0) != z3.sat:
                raise ValueError(f"Unattained endpoint for {target}")
            if solver.check(objective < 0 if i == 0 else objective > 0) != z3.unsat:
                raise ValueError(f"Non-sharp endpoint or unresolved query for {target}")
        verified.append(target)
    return verified


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    input_receipt = load(args.receipt)
    modes = load(ROOT.parent / "experiments/g11_20261206/config.json")["reader_modes"]
    dataset = list(zip(load(DEV / "truth.json"), load(DEV / "predictions.json"), strict=True))
    for truth, prediction in dataset:
        if truth["case"] != prediction["case"]:
            raise ValueError("Archived rows are not paired")
        profile = int(truth["profile"].rsplit("-", 1)[1])
        truth["masked"] = (profile + modes.index(truth["mode"])) % 3 == 0
    print(json.dumps({"verified": verify_hull(input_receipt["paired_dev_only"], dataset),
                      "solver": z3.get_version_string()}, indent=2))


if __name__ == "__main__":
    main()
