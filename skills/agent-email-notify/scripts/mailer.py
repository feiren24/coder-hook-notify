#!/usr/bin/env python3
"""SMTP transport helpers for agent notifications."""

from __future__ import annotations

import os
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage


class MailConfigError(ValueError):
    """Raised when SMTP environment configuration is incomplete or invalid."""


@dataclass(frozen=True)
class MailConfig:
    host: str
    port: int
    security: str
    username: str | None
    password: str | None
    sender: str
    recipients: tuple[str, ...]
    subject_prefix: str
    max_body_chars: int
    debug: bool
    strict: bool
    state_dir: str | None

    @classmethod
    def from_env(cls) -> "MailConfig":
        security = (os.getenv("AGENT_NOTIFY_SMTP_SECURITY") or "starttls").strip().lower()
        if security not in {"starttls", "ssl", "none"}:
            raise MailConfigError(
                "AGENT_NOTIFY_SMTP_SECURITY must be one of: starttls, ssl, none"
            )

        port = os.getenv("AGENT_NOTIFY_SMTP_PORT")
        if port:
            try:
                parsed_port = int(port)
            except ValueError as exc:
                raise MailConfigError("AGENT_NOTIFY_SMTP_PORT must be an integer") from exc
        else:
            parsed_port = {"starttls": 587, "ssl": 465, "none": 25}[security]

        username = _clean_optional(os.getenv("AGENT_NOTIFY_SMTP_USERNAME"))
        password = _clean_optional(os.getenv("AGENT_NOTIFY_SMTP_PASSWORD"))
        if bool(username) != bool(password):
            raise MailConfigError(
                "AGENT_NOTIFY_SMTP_USERNAME and AGENT_NOTIFY_SMTP_PASSWORD must be set together"
            )

        host = _require_env("AGENT_NOTIFY_SMTP_HOST")
        sender = _require_env("AGENT_NOTIFY_FROM")
        recipients_raw = _require_env("AGENT_NOTIFY_TO")
        recipients = tuple(
            entry.strip() for entry in recipients_raw.split(",") if entry.strip()
        )
        if not recipients:
            raise MailConfigError("AGENT_NOTIFY_TO must include at least one recipient")

        max_body_raw = os.getenv("AGENT_NOTIFY_MAX_BODY_CHARS")
        if max_body_raw:
            try:
                max_body_chars = int(max_body_raw)
            except ValueError as exc:
                raise MailConfigError(
                    "AGENT_NOTIFY_MAX_BODY_CHARS must be an integer"
                ) from exc
        else:
            max_body_chars = 12000

        return cls(
            host=host,
            port=parsed_port,
            security=security,
            username=username,
            password=password,
            sender=sender,
            recipients=recipients,
            subject_prefix=os.getenv("AGENT_NOTIFY_SUBJECT_PREFIX", "[Agent Notify] "),
            max_body_chars=max_body_chars,
            debug=_env_flag("AGENT_NOTIFY_DEBUG"),
            strict=_env_flag("AGENT_NOTIFY_STRICT"),
            state_dir=_clean_optional(os.getenv("AGENT_NOTIFY_STATE_DIR")),
        )


def send_text_email(config: MailConfig, subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"] = config.sender
    message["To"] = ", ".join(config.recipients)
    message["Subject"] = subject
    message.set_content(body)

    ssl_context = ssl.create_default_context()
    client_cls = smtplib.SMTP_SSL if config.security == "ssl" else smtplib.SMTP
    client_kwargs = {"host": config.host, "port": config.port, "timeout": 30}
    if config.security == "ssl":
        client_kwargs["context"] = ssl_context

    with client_cls(**client_kwargs) as client:
        if config.debug and hasattr(client, "set_debuglevel"):
            client.set_debuglevel(1)
        client.ehlo()
        if config.security == "starttls":
            client.starttls(context=ssl_context)
            client.ehlo()
        if config.username and config.password:
            client.login(config.username, config.password)
        client.send_message(message)


def _require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise MailConfigError(f"{name} is required")
    return value


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _env_flag(name: str) -> bool:
    value = os.getenv(name, "")
    return value.strip().lower() in {"1", "true", "yes", "on"}
