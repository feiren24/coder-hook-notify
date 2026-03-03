#!/usr/bin/env python3
"""Shared context building and delivery workflow for the agent email skill."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from mailer import MailConfig, MailConfigError, send_text_email
from template_utils import compose_subject, render_body


@dataclass(frozen=True)
class NotificationContext:
    agent_name: str
    delivery_semantics: str
    project_dir: str
    project_name: str
    session_id: str
    message_text: str
    timestamp_utc: str


@dataclass(frozen=True)
class DeliveryResult:
    attempted: bool
    delivered: bool
    error: str | None = None


def notification_from_skill_input(
    message_text: str,
    agent_name: str = "",
    project_dir: str = "",
    project_name: str = "",
    session_id: str = "",
    semantics: str = "",
) -> NotificationContext:
    resolved_project_dir = project_dir.strip() or os.getcwd()
    resolved_project_name = project_name.strip() or _project_name_from_dir(resolved_project_dir)
    resolved_session_id = session_id.strip() or "unknown-session"
    resolved_agent_name = agent_name.strip() or "agent"
    resolved_semantics = semantics.strip() or "final response"

    return NotificationContext(
        agent_name=resolved_agent_name,
        delivery_semantics=resolved_semantics,
        project_dir=resolved_project_dir,
        project_name=resolved_project_name,
        session_id=resolved_session_id,
        message_text=message_text,
        timestamp_utc=_timestamp_now(),
    )


def deliver_notification(context: NotificationContext) -> DeliveryResult:
    try:
        config = MailConfig.from_env()
    except MailConfigError as exc:
        return DeliveryResult(attempted=False, delivered=False, error=str(exc))

    subject = compose_subject(config.subject_prefix, context.agent_name, context.project_name)
    body = render_body(context.message_text, max_body_chars=config.max_body_chars)
    try:
        send_text_email(config, subject, body)
    except Exception as exc:  # pragma: no cover - network and server failures are external
        return DeliveryResult(attempted=True, delivered=False, error=str(exc))

    return DeliveryResult(attempted=True, delivered=True, error=None)


def strict_mode_enabled() -> bool:
    try:
        return MailConfig.from_env().strict
    except MailConfigError:
        return os.getenv("AGENT_NOTIFY_STRICT", "").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }


def debug_enabled() -> bool:
    return os.getenv("AGENT_NOTIFY_DEBUG", "").strip().lower() in {"1", "true", "yes", "on"}


def log_error(message: str) -> None:
    sys.stderr.write(f"{message}\n")


def _project_name_from_dir(project_dir: str) -> str:
    name = Path(project_dir).name.strip()
    return name or "unknown-project"


def _timestamp_now() -> str:
    return datetime.now(timezone.utc).isoformat()
