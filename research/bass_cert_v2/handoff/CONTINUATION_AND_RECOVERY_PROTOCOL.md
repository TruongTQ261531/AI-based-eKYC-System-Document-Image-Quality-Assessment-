# Continuation & Recovery Protocol (BASS-Cert V2)

- **State Machine (`research/bass_cert_v2/state/campaign_state.json`):** `PLANNED -> READY -> RUNNING -> VERIFYING -> (REPAIR REQUIRED -> READY) | COMPLETE`, with explicit non-completion halt states `{BLOCKED, QUOTA EXHAUSTED, RESOURCE UNAVAILABLE, SCIENTIFICALLY INFEASIBLE, USER STOPPED, INCOMPLETE}`.
- **Checkpoint Writer:** `python scripts/checkpoint_manager_v2.py --ws <WS> --status <STATE> --next "<NEXT_ACTION>"` maintains `<200`-line `research/bass_cert_v2/STATE_SUMMARY.md`.
- **Fast Verification / Stop-Hook Loop:** `python scripts/verify_acceptance_gates_v2.py --mode fast` (<5s, zero GPU inference) checks freeze integrity, provenance hashes, and anti-thrashing stall counter (`MAX_STALL=3`, `MAX_CONTINUES=30`, `ANTIGRAVITY_FORCE_STOP=1` escape hatch).
- **Full Final Acceptance Sign-Off:** `python scripts/verify_acceptance_gates_v2.py --mode full --strict --run-pytest` independently recomputes all metrics from `raw/ground_truth.jsonl` and `raw/predictions.jsonl`.
- **Cache Reuse Policy:** Shared prediction caches under `research/bass_cert_v2/local/` and `$BASS_CERT_CACHE_DIR\` prevent duplicate OCR/VLM inference across resumes or context compactions.
