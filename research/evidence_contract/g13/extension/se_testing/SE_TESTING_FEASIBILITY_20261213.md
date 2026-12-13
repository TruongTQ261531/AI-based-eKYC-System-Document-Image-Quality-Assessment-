# Software-engineering feasibility: actual runner boundary faults
2026-12-13 · Reviewed b773a26984e3791fc188f638dfcbfcce76cb2a69. Owner requests science-only and SE/testing focus. **GO_SOFTWARE_TESTING_FEASIBILITY / HOLD_ALGORITHMIC_NOVELTY / CLOSE_LOCAL_OCR_RECOVERY.**

Do not revive G11 reference eligibility, G12 factorial/coordinate or prioritization, G13 EAC-MT, G14-A, Tesseract or RU-ID-v1. Independent experimental environment is not inherently an SE contribution: use software versions and interfaces as the subject of the experiment, not a new OCR leaderboard.

## Actual cloud experiment
Executed the exact historical capture_observation function bodies from confirmatory_run.py at 5a099dab82 (Git blob a6c094e271237afa79c4e98709eb001c0abdb988, 1507 characters, FNV1a 6181dd2d) and be7388750a (9798945d79be94ff81c49cfb9816643a39e0753e, 2096 characters, 4c9c5fc7); the latter blob is identical at current reviewed HEAD. Verified copied function fingerprints against connector source and executed both in Python/NumPy with deterministic geometry, OCR, parser and gate test doubles. Synthetic 3x3 zeros only. 14 cases x two versions = 28 runner invocations, no real model calls. The [wrapper](runner_boundary_probe.py) extracts exact pinned sources from Git; the equivalent core ran in cloud, git-show wrapper not separately executed locally.

| Fixture | Before | After |
|---|---|---|
| Clean | both records returned | same |
| Quality false (boolean) | both rejected by test-double gate | same |
| Quality RuntimeError | abort | both records retained, quality false |
| Geometry RuntimeError | abort | both failure records retained, zero OCR calls |
| First reader RuntimeError | both records retained | same, stage-prefixed failure |
| Parser ValueError | abort after first reader | first failure retained, second reader executes |
| Reader mutates shared pixels | deliberate integrity abort | same, intended |
| Quality response missing passed key | KeyError | KeyError |
| Quality passed string "false" | truthy conversion | truthy conversion |
| First reader missing confidence | KeyError before second reader | same |
| First reader NaN confidence | strict JSON serialization error | same |
| First reader confidence 2.0 | emits 2.0 | same |
| First reader confidence string | TypeError before second reader | same |
| Empty tokens | confidence 0; other reader retained | same |

Three injected exception paths improved by historical patch be7388750a; four malformed-return/serialization fixtures still interrupt execution, two invalid type/range fixtures still pass through coercion/aggregation. The deliberate image-integrity abort is NOT a defect. These are constructed boundary faults under stubs, not six naturally occurring bugs, not actual OCR model behavior, and not evidence of corrupt G13 results (archived run reports no execution failures). Test-double gate decisions are not actual eKYC acceptance. The existing test_confirmatory.py exercises the shared geometry exception explicitly; no claim of complete repository test coverage audit. Some malformed values may be prevented by the real upstream APIs, so reachability must be assessed before production fixes.

## Prior art and investment decision
EASE is empirical SE, including testing, quality and SE for AI. Contract-based model-based mutation testing already exists (Aichernig et al., Require, test, and trace IT, https://doi.org/10.1007/s10009-016-0444-z); MetaCDP already applies metamorphic testing to data pipelines (https://ieeexplore.ieee.org/abstract/document/10630976). Historical G12-R3 paired prioritization tied ordinary semantic diff on all 20 switches; standard two-way tests exposed interactions. G11 conventional typed baseline parity. Therefore neither fault injection, contract checking, metamorphic testing nor ordinary regression ranking is novel. Do not label this probe a new method. Standard strict payload validation and fail-closed error retention are mandatory baseline controls.

The next research question, only if supported by real software changes: can a change-aware testing procedure detect more cross-stage fault interactions or locate the failing stage with less testing cost than conventional contract checks, independent per-component tests and pairwise integration tests? Use independently specified interface semantics, actual historical versions/fixes and clearly labeled injected faults. Compare equal test budget, distinguish natural historical failures from artificial scenarios, count false alarms and equivalent mutants; evaluate held-out *fault families/version changes*, not more image transformations of the same IDs. Feasibility of this execution substrate is demonstrated; existence of a novel algorithm or sufficient independent fault families is NOT established. No new model/data needed for software runner fixtures. No new empirical stage or Codex task until inventory and comparison justify it; no modification of locked source or production. Preserve G13 confirmation, G09 RELEASE_PENDING and RESEARCH_SUBMISSION_HOLD, no paper or presentation.
