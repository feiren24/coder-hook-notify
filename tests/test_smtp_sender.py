from __future__ import annotations

import os
import unittest
from unittest import mock

import support  # noqa: F401
from mailer import MailConfig, MailConfigError, send_text_email
from email_skill_core import notification_from_skill_input
from template_utils import compose_subject, render_body


class FakeSMTP:
    instances = []

    def __init__(self, host: str, port: int, timeout: int, context=None) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self.context = context
        self.debug_level = 0
        self.started_tls = False
        self.logged_in = None
        self.sent = None
        FakeSMTP.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def set_debuglevel(self, level: int) -> None:
        self.debug_level = level

    def ehlo(self) -> None:
        return None

    def starttls(self, context=None) -> None:
        self.started_tls = True
        self.context = context

    def login(self, username: str, password: str) -> None:
        self.logged_in = (username, password)

    def send_message(self, message) -> None:
        self.sent = message


class MailerTest(unittest.TestCase):
    def setUp(self) -> None:
        FakeSMTP.instances.clear()

    def test_mail_config_from_env_uses_defaults(self) -> None:
        env = {
            "AGENT_NOTIFY_SMTP_HOST": "smtp.example.com",
            "AGENT_NOTIFY_FROM": "bot@example.com",
            "AGENT_NOTIFY_TO": "user@example.com,ops@example.com",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            config = MailConfig.from_env()

        self.assertEqual(config.port, 587)
        self.assertEqual(config.security, "starttls")
        self.assertEqual(config.recipients, ("user@example.com", "ops@example.com"))

    def test_mail_config_requires_username_and_password_together(self) -> None:
        env = {
            "AGENT_NOTIFY_SMTP_HOST": "smtp.example.com",
            "AGENT_NOTIFY_FROM": "bot@example.com",
            "AGENT_NOTIFY_TO": "user@example.com",
            "AGENT_NOTIFY_SMTP_USERNAME": "bot",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            with self.assertRaises(MailConfigError):
                MailConfig.from_env()

    @mock.patch("mailer.smtplib.SMTP", FakeSMTP)
    def test_send_text_email_uses_starttls_and_login(self) -> None:
        env = {
            "AGENT_NOTIFY_SMTP_HOST": "smtp.example.com",
            "AGENT_NOTIFY_FROM": "bot@example.com",
            "AGENT_NOTIFY_TO": "user@example.com",
            "AGENT_NOTIFY_SMTP_USERNAME": "bot",
            "AGENT_NOTIFY_SMTP_PASSWORD": "secret",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            config = MailConfig.from_env()
            context = notification_from_skill_input(
                "Implemented the feature.\nTests pass.",
                agent_name="Claude",
                project_dir="/tmp/demo-project",
            )
            send_text_email(
                config,
                compose_subject(config.subject_prefix, context.agent_name, context.project_name),
                render_body(context.message_text, config.max_body_chars),
            )

        client = FakeSMTP.instances[0]
        self.assertTrue(client.started_tls)
        self.assertEqual(client.logged_in, ("bot", "secret"))
        self.assertEqual(client.sent["Subject"], "[Agent Notify] [Claude] demo-project")


if __name__ == "__main__":
    unittest.main()
