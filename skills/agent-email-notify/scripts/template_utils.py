#!/usr/bin/env python3
"""Helpers for notification subject lines and plain-text bodies."""

from __future__ import annotations

DEFAULT_MAX_BODY_CHARS = 12000


def truncate_text(text: str, max_chars: int) -> str:
    if max_chars <= 0 or len(text) <= max_chars:
        return text
    cutoff = max(0, max_chars - len("\n\n[truncated]"))
    return f"{text[:cutoff].rstrip()}\n\n[truncated]"


def compose_subject(prefix: str, agent_name: str, project_name: str) -> str:
    resolved_agent_name = agent_name.strip() or "agent"
    resolved_project_name = project_name.strip() or "unknown-project"
    return f"{prefix}[{resolved_agent_name}] {resolved_project_name}".strip()


def render_body(message_text: str, max_body_chars: int = DEFAULT_MAX_BODY_CHARS) -> str:
    return truncate_text(message_text, max_body_chars)
