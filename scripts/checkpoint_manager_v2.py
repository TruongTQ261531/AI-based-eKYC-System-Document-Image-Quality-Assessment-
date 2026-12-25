#!/usr/bin/env python3
"""scripts/checkpoint_manager_v2.py — Deterministic state machine & <200-line STATE_SUMMARY.md writer."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "research" / "bass_cert_v2"
VALID_STATES = {
    "PLANNED", "READY", "RUNNING", "VERIFYING", "REPAIR REQUIRED", "COMPLETE",
    "BLOCKED", "QUOTA EXHAUSTED", "RESOURCE UNAVAILABLE",
    "SCIENTIFICALLY INFEASIBLE", "USER STOPPED", "INCOMPLETE",
}


def update_checkpoint(workstream: str, status: str, next_action: str, blocker: str = "") -> None:
    if status not in VALID_STATES:
        raise ValueError(f"Invalid status: {status}")
    state_dir = BASE / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / "campaign_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {"history": []}
    now = datetime.now(timezone.utc).isoformat()
    data.update({
        "updated_utc": now,
        "active_workstream": workstream,
        "status": status,
        "next_action": next_action,
        "blocker": blocker,
    })
    data["history"] = (data.get("history", []) + [{"utc": now, "ws": workstream, "status": status}])[-30:]
    state_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# BASS-Cert V2 Rolling State Summary (<200 lines)",
        f"- Updated (UTC): `{now}`",
        f"- Active Workstream: `{workstream}`",
        f"- Campaign Status: `{status}`",
        f"- Next Action: {next_action}",
        f"- Blocker: {blocker or 'None'}",
        "- Resume Command: `python scripts/verify_acceptance_gates_v2.py --mode fast && type research\\bass_cert_v2\\STATE_SUMMARY.md`",
        "",
        "## Recent Transitions",
    ] + [f"- `{h['utc']}` | `{h['ws']}` -> `{h['status']}`" for h in data["history"][-10:]]
    (BASE / "STATE_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ws", required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--next", required=True)
    p.add_argument("--blocker", default="")
    a = p.parse_args()
    update_checkpoint(a.ws, a.status, a.next, a.blocker)
