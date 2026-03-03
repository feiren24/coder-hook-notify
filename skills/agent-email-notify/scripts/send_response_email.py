#!/usr/bin/env python3
"""Direct-send entrypoint for the reusable agent email skill."""

from __future__ import annotations

import argparse
from pathlib import Path

from delivery_state import is_duplicate_message, mark_seen_message
from email_skill_core import (
    deliver_notification,
    log_error,
    notification_from_skill_input,
    strict_mode_enabled,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Send a final response email from a prepared message file."
    )
    parser.add_argument("--message-file", required=True, help="Path to a UTF-8 text file.")
    parser.add_argument("--agent-name", default="", help="Agent name for the email subject.")
    parser.add_argument("--project-dir", default="", help="Project directory for the email body.")
    parser.add_argument("--project-name", default="", help="Override project name.")
    parser.add_argument("--session-id", default="", help="Override session id.")
    parser.add_argument("--semantics", default="", help="Override delivery semantics label.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    message_path = Path(args.message_file)
    try:
        message_text = message_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        log_error(f"agent-email-notify send failed: {exc}")
        return 1 if strict_mode_enabled() else 0

    context = notification_from_skill_input(
        message_text=message_text,
        agent_name=args.agent_name,
        project_dir=args.project_dir,
        project_name=args.project_name,
        session_id=args.session_id,
        semantics=args.semantics,
    )

    if not context.message_text.strip():
        return 0

    if is_duplicate_message(context.session_id, context.message_text):
        return 0

    result = deliver_notification(context)
    if result.delivered:
        mark_seen_message(context.session_id, context.message_text)
        return 0

    if result.error:
        log_error(f"agent-email-notify delivery skipped: {result.error}")
    return 1 if strict_mode_enabled() else 0


if __name__ == "__main__":
    raise SystemExit(main())
