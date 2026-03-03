#!/usr/bin/env python3
"""Shared deduplication state for agent email skill deliveries."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path


def build_dedupe_key(session_id: str, message_text: str) -> str:
    digest = hashlib.sha256(message_text.encode("utf-8")).hexdigest()
    return f"{session_id}:{digest}"


def is_duplicate_message(session_id: str, message_text: str) -> bool:
    state = _read_state(_state_file(session_id))
    return build_dedupe_key(session_id, message_text) in state.get("seen", [])


def mark_seen_message(session_id: str, message_text: str) -> None:
    path = _state_file(session_id)
    state = _read_state(path)
    key = build_dedupe_key(session_id, message_text)
    seen = state.get("seen", [])
    if key in seen:
        return
    seen.append(key)
    state["seen"] = seen[-100:]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def _state_file(session_id: str) -> Path:
    state_dir = os.getenv("AGENT_NOTIFY_STATE_DIR", "").strip() or None
    root = Path(state_dir) if state_dir else Path(tempfile.gettempdir()) / "agent-email-notify"
    safe_session = hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:24]
    return root / f"agent-notify-{safe_session}.json"


def _read_state(path: Path) -> dict[str, list[str]]:
    if not path.exists():
        return {"seen": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"seen": []}
    if not isinstance(data, dict):
        return {"seen": []}
    seen = data.get("seen")
    if not isinstance(seen, list):
        return {"seen": []}
    return {"seen": [entry for entry in seen if isinstance(entry, str)]}
