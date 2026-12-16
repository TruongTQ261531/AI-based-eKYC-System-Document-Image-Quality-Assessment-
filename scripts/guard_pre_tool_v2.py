#!/usr/bin/env python3
"""
scripts/guard_pre_tool_v2.py
Antigravity PreToolUse Integrity Guard (V2):
- Parses official Antigravity protojson (`toolCall.name`, `toolCall.args`),
  portable snake_case (`tool_name`, `tool_input`), and fails CLOSED on malformed input.
- Protects verifier/guard/hooks unconditionally.
- Locks frozen protocol, splits, and raw GT ONLY AFTER atomic `protocol/freeze_manifest.json` exists.
"""
import json
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

SCRIPT_ROOT = Path(__file__).resolve().parent.parent

ALWAYS_LOCKED = [
    "scripts/verify_acceptance_gates_v2.py",
    "scripts/guard_pre_tool_v2.py",
    ".agents/hooks.json",
    "tests/test_verifier_adversarial_v2.py",
]

POST_FREEZE_LOCKED = [
    "research/bass_cert_v2/protocol/freeze_manifest.json",
    "research/bass_cert_v2/protocol/frozen_config.json",
    "research/bass_cert_v2/manifests/splits.json",
    "research/bass_cert_v2/raw/ground_truth.jsonl",
]

WRITE_TOOLS = {
    "write_file",
    "write_to_file",
    "edit_file",
    "replace_file_content",
    "multi_replace_file_content",
}

SHELL_MUTATORS = (">", "sed -i", "rm ", "mv ", "cp ", "tee ", "truncate ", "chmod ", "python", "perl", "ruby")


def emit(decision: str, reason: str = "") -> None:
    out: Dict[str, Any] = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out, ensure_ascii=False))


def resolve_root(payload: Dict[str, Any]) -> Path:
    ws = payload.get("workspacePaths")
    if isinstance(ws, list) and ws and isinstance(ws[0], str):
        p = Path(ws[0])
        if p.exists():
            return p
    return SCRIPT_ROOT


def extract_tool_call(payload: Dict[str, Any]) -> Tuple[str, Any]:
    tc = payload.get("toolCall")
    if isinstance(tc, dict):
        return str(tc.get("name", "")), tc.get("args", {})
    name = str(payload.get("tool_name", payload.get("toolName", "")))
    args = payload.get("tool_input", payload.get("toolArgs", {}))
    return name, args


def main() -> None:
    raw = sys.stdin.read().strip()
    if not raw:
        emit("deny", "SCHEMA_ERROR: empty PreToolUse stdin payload (fail-closed).")
        return
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("Payload is not a JSON object")
    except Exception as exc:
        emit("deny", f"SCHEMA_ERROR: malformed PreToolUse payload ({exc}); fail-closed.")
        return

    tool_name, tool_args = extract_tool_call(payload)
    if not tool_name:
        emit("deny", "SCHEMA_ERROR: missing toolCall.name (fail-closed).")
        return

    root = resolve_root(payload)
    freeze_active = (root / "research/bass_cert_v2/protocol/freeze_manifest.json").exists()
    locked_paths = list(ALWAYS_LOCKED) + (list(POST_FREEZE_LOCKED) if freeze_active else [])

    args_str = json.dumps(tool_args, ensure_ascii=False).replace("\\", "/")

    if tool_name in WRITE_TOOLS:
        for pat in locked_paths:
            if pat in args_str:
                emit("deny", f"INTEGRITY_LOCK: direct write to '{pat}' is blocked.")
                return

    if tool_name == "run_command":
        cmd = ""
        if isinstance(tool_args, dict):
            cmd = str(tool_args.get("CommandLine", tool_args.get("command", args_str)))
        else:
            cmd = args_str
        cmd_norm = cmd.replace("\\", "/")
        for pat in locked_paths:
            if pat in cmd_norm and any(op in cmd_norm for op in SHELL_MUTATORS):
                emit("deny", f"INTEGRITY_LOCK: shell mutation targeting '{pat}' is blocked.")
                return

    emit("allow")


if __name__ == "__main__":
    main()
