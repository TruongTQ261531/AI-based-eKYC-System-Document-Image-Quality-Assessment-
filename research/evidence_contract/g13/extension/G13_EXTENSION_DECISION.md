# G13 extension — independent contract and omission-opportunity audit

**Decision:** `G14_NOT_REQUIRED` / `GO_EXPOSED_CACHE_DIAGNOSIS_ONLY` / `METHOD_NOVELTY_UNESTABLISHED` / `RESEARCH_SUBMISSION_HOLD_UNCHANGED`.

Pinned research branch snapshot: `4cbb7bcba29f59f080d165fe9f32f4d19e45343d`. Branch comparison returned identical. No repository write, fresh holdout access, new reader calls, downloads, training, new labels or human work.

## Source-grounded observations

- `qualification.py: operational_gates` requires the document number and only checks a date when its prediction status is neither `missing` nor `abstained`. This is the intentionally prediction-only baseline defined in `QUALIFICATION_PROTOCOL.md`, not an accidental defect. `pilot.py: schema` validates the independently supplied requirements. `score.py: normalize`/`judge` distinguish missing, abstained, malformed, wrong value and correct.
- `gate_transfer_aggregate.json`: target common gate accepts 85/100 captures, 13 harmful; 72 correct admissions. Source accepts 79/100, 13 harmful; 66 correct admissions. Seven type strata have three eligible fields on every capture. In both arms 12 omission-only harmful admissions occur within those strata; the one wrong-value accepted capture has no missing required field according to the type aggregate. Source Finland has one missing field in its two harmful captures, accounted for by its one omission-only capture. Target Finland has no missing field among its harmful captures.
- Conditional counterfactual: retain the original common gate and conjoin an independently configured all-three-role schema for those seven types, leaving the other three unchanged. Source: 79/13/66 accepted/harmful/correct -> 67/1/66. Target: 85/13/72 -> 73/1/72. This is an aggregate implication, not a replay, not equal coverage, and not a runtime document-type classification result. The seven type scopes are retrospectively verified; operational applicability must be independently established. Do not use per-document author eligibility to determine runtime admission.
- Target has 72 completely correct captures, one wrong field, zero malformed fields. Thus at most 73 captures can be complete over their scored eligible fields. At an 80-capture budget at least seven admissions are incomplete under that evaluation scope; even an oracle choosing captures cannot have fewer than eight erroneous admissions. At 90 accepts, the primary confidence ranking already attains the oracle count 18; the second split has 20. At 80 accepts the two rankings have 13 and 15 errors respectively, leaving at most 5 and 7 improvements by selection alone. These are descriptive finite-cohort ceilings, not predicted method gains.
- Cached incumbent OCR: on pilot20, 98/108 eligible field truths occur as exact standalone tokens, while 85 fields are correct. On dev30, 139/160 truths occur as exact standalone tokens, while 124 fields are correct. The overlap lower bound is (98-85)+(139-124)=28 erroneous fields with literal evidence, out of 59 errors. At most one of those errors is a wrong-value outcome, so at least 27 of the 58 nonvalue errors have literal evidence. Literal availability does NOT establish role binding or recoverability. The target-reader joint support among omissions is UNKNOWN and requires a development-cache join.

## Executed checks

`contract_opportunity_audit.py` default fixture mode: 250 synthetic states, 400 invalid-to-nonvalue status mutations; 24 reject-to-accept transitions with the prediction-only gate, zero with the independently fixed full contract. All four single date erasures from a complete valid record retain baseline admission; zero retain admission under the full contract. Exact logic selected from pinned files is embedded for this cloud check; `--repo` independently extracts the pinned functions with AST and re-reads safe development aggregates using `git show`. No actual OCR checkpoint was read in the cloud. `audit_result.json` contains the machine-readable receipt.

`dev_omission_probe.py --self-test`: PASS (five synthetic assertions). Both scripts compile. Real cache replay has NOT run because the cloud does not have the local G13 worktree, virtual environment and checkpoints. The probe requires the pinned clean G13 revision and reads only the two exposed panels. It checks per-capture input hash linkage and v6 manifest hash reference, regenerates frozen parser outputs, measures target/old/shared typed candidate sets without ground truth, scores their support only after generation, and replays the conditional completeness overlay. It outputs numeric aggregates only. Candidate counts are diagnostics, not a deployed recovery method. The raw `id_number` literal candidate set is intentionally permissive to measure literal availability; `target_typed` uses the existing clean-document-number rule. Date-role ambiguity, collisions and distractors remain unresolved.

## Scientific decision and exact next action

Do not revive G14's subsumed estimator or EAC-MT. Do not claim ordinary required-field validation, confidence ranking, constraint assignment, or cross-reader fusion as a novel algorithm. Reject-option classification already covers selective risk at coverage, and Glean/Blueprint cover constraint-based document extraction. The candidate problem now is **evidence-preserving repair of omissions after component replacement**, within a fixed single-capture pipeline and independently specified field contract. An algorithmic claim requires a non-subsumed mechanism and empirical incremental benefit beyond the existing adapter and conventional unique/role-constrained candidate recovery. Do not start method implementation until the target omission support is counted on the existing development cache. If support is absent or only ordinary constraints solve it, stop the method claim; preserve G13 and incorporate stronger baseline analysis subject to scientific review. If a material residual survives, isolate that single mechanism and assess novelty before any further experiment. Do not treat old/target OCR runs as free if a deployment policy would require both. No new human labels, no new data permission, no fresh holdout.

Local commands (existing G13 virtual environment; use `-B`; file paths as actually saved):

```
python -B contract_opportunity_audit.py --repo PATH_TO_PINNED_G13_WORKTREE
python -B dev_omission_probe.py --repo PATH_TO_PINNED_G13_WORKTREE
```

Required return: two numeric JSON receipts, any pin/cache/rights blockers, no raw tokens/values or manifests. Verify replay baseline 209/268 vs 215/268 and 79/85 admissions, 13/13 harms before interpreting new counts. If not reconciled, stop. No code change to G13, no inference, no fresh data, no new method branch.

## Primary sources

- Repo snapshot: https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/4cbb7bcba29f59f080d165fe9f32f4d19e45343d/research/evidence_contract/g13
- Safe development aggregate `gate_transfer_aggregate.json`, blob `2b469d09b85f0b61d7e0172c1c51c47dad79f60b`; `cached_recovery_aggregate.json`, blob `765d2172c1aa459e81da7ac34907d4ff3437a29f`; `dev_recovery_aggregate.json`, blob `ac589ca1e8e349c543b845808ef8d6112a360d28`.
- Franc et al., Optimal Strategies for Reject Option Classifiers, JMLR 2023: https://www.jmlr.org/beta/papers/v24/21-0048.html
- Glean: Structured Extractions from Templatic Documents: https://jameswendt.com/publications/2021_VLDB_Tata.pdf
- Blueprint: A Constraint-solving Approach for Document Extraction: https://www.vldb.org/pvldb/vol15/p3459-jindal.pdf
- ExtractConf preprint: https://arxiv.org/abs/2606.24420
- Example of ordinary ID extraction requiredness: https://documentation.jumio.ai/docs/references/capabilities/extraction

External sources were screened for the baseline/novelty boundary; no exhaustive full-text reduction of a future recovery mechanism is claimed. G13 confirmatory outcome remains frozen and is not repurposed as a new holdout.
