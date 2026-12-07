"""G13.10-E/F aggregate signal, baseline, and sample-sizing analysis on G13.10-D."""
from collections import Counter
import json
from pathlib import Path

from .planning import expected_wilson_width, mcnemar_power
from .run_dev_pilot import dev_refs, score_mode_rows
from .score import judge

DEV_ROOT = Path("research/evidence_contract/local/g13/dev_panel")
MANIFEST = DEV_ROOT / "dev_captures.jsonl"
RUN_DIR = DEV_ROOT / "dev_modular_15a73ae74a63"


def risk_at_coverages(curve, targets=(0.2, 1/3, 0.5, 2/3, 0.8, 1.0)):
    out = {}
    for t in targets:
        pt = next((p for p in curve if p["coverage"] >= t - 1e-9), curve[-1])
        out[f"{t:.2f}"] = {"accepted": pt["accepted"], "coverage": pt["coverage"], "harmful": pt["harmful"], "risk": pt["risk"]}
    return out


def aurc(curve):
    # Stepwise area under risk-coverage curve (captures weighted)
    prev_cov = 0.0
    area = 0.0
    for pt in curve:
        dc = pt["coverage"] - prev_cov
        area += dc * pt["risk"]
        prev_cov = pt["coverage"]
    return area


def main():
    records = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    agg = json.loads(Path("research/evidence_contract/g13/dev_recovery_aggregate.json").read_text(encoding="utf-8-sig"))

    # Load scored rows for predicted_combined_domain and oracle_combined_domain
    pred_rows, _, _, _ = score_mode_rows(records, RUN_DIR, "predicted", "combined_domain")
    orac_rows, _, _, _ = score_mode_rows(records, RUN_DIR, "oracle", "combined_domain")

    # Document-level paired capture error counts & gate blind spots
    doc_pairs = Counter()
    gate_blind_spots_on_regressions = Counter()
    fail_breakdown = Counter()
    for row in pred_rows:
        s_err = any(judge(row["scan"]["predictions"][f], sp)[0] != "correct" for f, sp in row["fields"].items())
        p_err = any(judge(row["photo"]["predictions"][f], sp)[0] != "correct" for f, sp in row["fields"].items())
        doc_pairs[(s_err, p_err)] += 1
        if not s_err and p_err:
            for gname, gval in row["photo"]["gates"].items():
                if gval is True:
                    gate_blind_spots_on_regressions[gname] += 1
        for mod in ("scan", "photo"):
            for f, sp in row["fields"].items():
                st, _ = judge(row[mod]["predictions"][f], sp)
                if st != "correct":
                    fail_breakdown[(row["document_type"], mod, f, st)] += 1

    # Risk-coverage analysis for predicted_combined_domain and oracle_combined_domain
    rc_pred = agg["arms"]["predicted_combined_domain"]["capture_risk_coverage"]
    rc_orac = agg["arms"]["oracle_combined_domain"]["capture_risk_coverage"]

    # Check wrong_value events (type/modality/role only, zero PII)
    wrong_events = []
    for label, rows in (("predicted", pred_rows), ("oracle", orac_rows)):
        for row in rows:
            for mod in ("scan", "photo"):
                for f, sp in row["fields"].items():
                    st, _ = judge(row[mod]["predictions"][f], sp)
                    if st == "wrong_value":
                        wrong_events.append({
                            "arm": label,
                            "type": row["document_type"],
                            "modality": mod,
                            "role": f,
                            "gates": row[mod]["gates"],
                        })

    # Statistical sizing sensitivity grounded in observed G13.10-D rates (778 untouched IDs available)
    # Observed doc-level scan-ok/photo-err = doc_pairs[(False, True)] / 30, photo-ok/scan-err = doc_pairs[(True, False)] / 30
    n_ids = len(pred_rows)
    f_obs = doc_pairs[(False, True)] / n_ids
    r_obs = doc_pairs[(True, False)] / n_ids
    harm_schema_obs = agg["arms"]["predicted_combined_domain"]["capture_gates"]["schema"]["capture_harmful_pass_prevalence"]["rate"]
    harm_conf_obs = agg["arms"]["predicted_combined_domain"]["capture_gates"]["confidence"]["capture_harmful_pass_prevalence"]["rate"]
    sizing = []
    for n in (200, 384, 600, 778):
        sizing.append({
            "ids": n,
            "mcnemar_power_at_observed_doc_discordance": mcnemar_power(n, f_obs, r_obs),
            "wilson_width_pp_at_observed_schema_harm": 100 * expected_wilson_width(n, max(harm_schema_obs, 1 / 60)),
            "wilson_width_pp_at_observed_conf_harm": 100 * expected_wilson_width(n, harm_conf_obs),
            "wilson_width_pp_at_1pct_benchmark": 100 * expected_wilson_width(n, 0.01),
        })

    print(json.dumps({
        "doc_level_error_pairs_scan_err_photo_err": {str(k): v for k, v in sorted(doc_pairs.items())},
        "observed_doc_discordance_rates": {"scan_ok_photo_err": f_obs, "scan_err_photo_ok": r_obs},
        "photo_gate_blind_spots_on_scan_ok_photo_err_ids": dict(gate_blind_spots_on_regressions),
        "wrong_value_events": wrong_events,
        "fail_breakdown": {str(k): v for k, v in sorted(fail_breakdown.items())},
        "risk_coverage_predicted_domain": {
            "aurc": aurc(rc_pred),
            "at_targets": risk_at_coverages(rc_pred),
        },
        "risk_coverage_oracle_domain": {
            "aurc": aurc(rc_orac),
            "at_targets": risk_at_coverages(rc_orac),
        },
        "sizing_given_observed_rates_max_778_untouched": sizing,
    }, indent=2))


if __name__ == "__main__":
    main()
