"""SE.10 bounded, cache-only semantic validity audit; aggregate stdout only."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

PIN = "e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e"
CHAIN = "837a93f678036a809ed1d892c490700809ac26867843868e04ef9b77ba3a8de6"
BASE = Path("research/evidence_contract/g13")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def relation(truth, value):
    # Diagnostic lexical classes, NOT a revised scorer or semantic equivalence rule.
    a, b = (unicodedata.normalize("NFC", x).strip(" \t\r\n") for x in (truth, value))
    if a == b:
        return "exact_equal"
    if not all(re.fullmatch(r"[A-Za-z0-9 \t\r\n-]+", x) for x in (a, b)):
        return "unsupported_representation"
    def compact(x):
        return re.sub(r"[ \t\r\n-]", "", x)
    u, v = compact(a), compact(b)
    if not u or not v:
        return "unsupported_representation"
    if a.upper() == b.upper():
        return "case_only"
    if u == v:
        return "space_hyphen_only"
    if u.upper() == v.upper():
        return "case_and_separator_only"
    # No O/0, I/1, zero stripping, digit reorder, or fuzzy matching.
    da, db = (re.sub(r"[^0-9]", "", x) for x in (u, v))
    return "different_digit_sequence" if da != db else "different_alphanumeric_sequence_same_digits"

def literal_support(tokens, literal):
    # Exact bounded same-token span only; no cross-token joins or oracle geometry.
    if not literal:
        return False
    pattern = r"(?<![A-Za-z0-9])" + re.escape(literal) + r"(?![A-Za-z0-9])"
    return any(re.search(pattern, unicodedata.normalize("NFC", t["text"])) is not None for t in tokens)

def self_test():
    pairs = [
        ("AB0123", "AB0123", "exact_equal"),
        ("AB0123", "ab0123", "case_only"),
        ("AB-0123", "AB0123", "space_hyphen_only"),
        ("AB 0123", "ab0123", "case_and_separator_only"),
        ("AB0123", "AB123", "different_digit_sequence"),
        ("AB0123", "ABO123", "different_digit_sequence"),
        ("AB0123", "AC0123", "different_alphanumeric_sequence_same_digits"),
        ("AB12", "A1B2", "different_alphanumeric_sequence_same_digits"),
        ("AB0123", "AB012.3", "unsupported_representation"),
    ]
    for a,b,c in pairs:
        require(relation(a,b) == c, "Lexical synthetic mismatch")
    require(literal_support([{"text":"NO: AB0123"}],"AB0123"), "Expected literal support")
    require(not literal_support([{"text":"XAB0123"}],"AB0123"), "Boundary mismatch")
    require(not literal_support([{"text":"AB"},{"text":"0123"}],"AB0123"), "Cross-token join")
    return {"synthetic_checks_passed": 12}

def audit():
    from ... import confirmatory_run as locked
    from ...confirmatory_acquire import refs_for
    from ...score import judge, normalize
    from ...field_adapter import extract_fields
    from ...qualification import mapped_field, ROLES as OUTPUT_ROLES
    from .se08r_cached_replay import ROLES
    from .se08r_verify import provenance
    p = provenance()
    require(p["lock_sha256"] == PIN and p["checkpoint_chain_at_replay"] == CHAIN,
            "Original lock or SE08R checkpoint chain mismatch")
    spec, pin = locked.committed_lock()
    roster = locked.validate_roster(spec)
    cut0, cut1 = [spec["thresholds"][a]["cutoff"] for a in locked.ARMS]
    counts = {"hidden": Counter(), "marginal": Counter()}
    supports = {"hidden": Counter(), "marginal": Counter()}
    groups = {"hidden": set(), "marginal": set()}
    event_indices = {"hidden": set(), "marginal": set()}
    type_counts = {"hidden": Counter(), "marginal": Counter()}
    modalities = {"hidden": Counter(), "marginal": Counter()}
    joint = {"gate": Counter(), "same": Counter(), "specific": Counter()}
    target_requal_hidden = 0
    both_cutoff_hidden = 0
    replayed = 0
    def label(admit, error):
        return ("accept_" if admit else "reject_") + ("error" if error else "correct")
    for i, row in enumerate(roster):
        item = locked.checkpoint(locked.PRIVATE/"observations"/f"{i:03d}.json",
                                 locked.expected_checkpoint(i,row,pin))
        arms = [item["readers"][a] for a in locked.ARMS]
        kind = row["document_type"]
        refs = refs_for(kind,row["fields"])
        require(set(refs)==ROLES[kind], "Role scope changed")
        # Presence reconstructed from predictions independently of reference values.
        strong = []
        for a in arms:
            pred = a["predictions"]
            gates = locked.operational_gates(pred, a["gates"]["quality"])
            require(gates==a["gates"], "Gate mismatch")
            presence = all(pred[k]["status"]=="value" and normalize(pred[k]["value"],
                {"kind":"identifier" if k=="id_number" else "date"}) is not None for k in ROLES[kind])
            strong.append(gates["combined"] and presence)
        errors = [{k:judge(a["predictions"][k],v)[0] for k,v in refs.items()} for a in arms]
        bad = [any(x!="correct" for x in e.values()) for e in errors]
        old_accept = strong[0] and arms[0]["confidence"] is not None and arms[0]["confidence"]>=cut0
        transfer = strong[1] and arms[1]["confidence"] is not None and arms[1]["confidence"]>=cut0
        requal = strong[1] and arms[1]["confidence"] is not None and arms[1]["confidence"]>=cut1
        for key,left,right,x,y in (("gate",*strong,*bad),("same",transfer,requal,bad[1],bad[1]),
                                    ("specific",old_accept,requal,*bad)):
            joint[key][label(left,x)+"_to_"+label(right,y)] += 1
        hidden = all(strong) and not bad[0] and bad[1]
        marginal = transfer and not requal and bad[1]
        require(not (hidden and marginal), "Unexpected overlap")
        if not (hidden or marginal):
            continue
        group = "hidden" if hidden else "marginal"
        require({k:v for k,v in errors[1].items() if v!="correct"}=={"id_number":"wrong_value"},
                "Unexpected target failure role")
        if hidden:
            target_requal_hidden += int(requal)
            both_cutoff_hidden += int(old_accept and requal)
        # Same frozen adapter and mapped_field as the confirmatory runner, no OCR.
        for a in arms:
            require(a["failure"] is None, "Selected case has reader failure")
            values, states = extract_fields(a["tokens"],mode=locked.CONFIG["kie"])
            reconstructed = {k:mapped_field(k,values.get(k),states.get(k,"missing")) for k in OUTPUT_ROLES}
            require(reconstructed==a["predictions"], "Frozen adapter replay mismatch")
            replayed += 1
        reference = normalize(refs["id_number"]["truth"],refs["id_number"])
        status, prediction = judge(arms[1]["predictions"]["id_number"],refs["id_number"])
        require(status=="wrong_value" and prediction is not None, "Scorer mismatch")
        rel = relation(reference,prediction)
        require(rel!="exact_equal", "Literal class inconsistent with scorer")
        counts[group][rel] += 1
        t = arms[1]["tokens"]
        rs, ps = literal_support(t,reference), literal_support(t,prediction)
        supports[group]["both" if rs and ps else "reference_only" if rs else "prediction_only" if ps else "neither"] += 1
        groups[group].add(row["physical_document_id"])
        event_indices[group].add(i)
        type_counts[group][kind] += 1
        modalities[group][row["capture_modality"]] += 1
    archive = json.loads((BASE/"extension/se_testing/se08r_aggregate.json").read_bytes())["policies"]["common_presence"]
    for k,n in (("gate","gate_only"),("same","same_target_cutoff_transfer_vs_requalified"),
                ("specific","reader_swap_reader_specific_cutoff")):
        require(joint[k]==Counter(archive[n]["joint"]), "Archived matrix mismatch")
    require([len(event_indices[x]) for x in ("hidden","marginal")]==[6,1] and len(groups["hidden"])==4
            and target_requal_hidden==6 and both_cutoff_hidden==5 and replayed==14, "Event reconciliation")
    require(type_counts["hidden"]=={"esp_id":5,"fin_id":1} and modalities["hidden"]=={"photo":4,"scan":2},
            "Hidden partition mismatch")
    return {"scope":"posthoc lexical and cached-token diagnostic; not semantic equivalence or causal attribution",
            "lock_sha256":PIN,"checkpoint_chain":CHAIN,"checked_captures":len(roster),
            "verified_matrices":3,"adapter_replays":replayed,"new_inference_calls":0,
            "hidden_still_target_requalified":target_requal_hidden,"hidden_both_cutoffs":both_cutoff_hidden,
            "events":{k:{"captures":len(event_indices[k]),"physical_ids":len(groups[k]),
                       "lexical_relation":dict(counts[k]),"target_token_literal_support":dict(supports[k])}
                      for k in ("hidden","marginal")}}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    print(json.dumps(self_test() if args.self_test else audit(),indent=2,sort_keys=True))
