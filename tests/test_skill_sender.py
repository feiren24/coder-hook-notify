from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401
import send_response_email
from email_skill_core import DeliveryResult


class SkillSenderTest(unittest.TestCase):
    def test_main_sends_message_from_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            message_path = os.path.join(tmpdir, "message.txt")
            with open(message_path, "w", encoding="utf-8") as handle:
                handle.write("Final response from Claude.")

            env = {"AGENT_NOTIFY_STATE_DIR": tmpdir}
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch.object(
                    send_response_email,
                    "deliver_notification",
                    return_value=DeliveryResult(attempted=True, delivered=True),
                ) as deliver:
                    exit_code = send_response_email.main(
                        [
                            "--message-file",
                            message_path,
                            "--agent-name",
                            "Claude",
                            "--project-dir",
                            "/tmp/demo-project",
                            "--session-id",
                            "session-123",
                        ]
                    )

            self.assertEqual(exit_code, 0)
            self.assertEqual(deliver.call_count, 1)
            context = deliver.call_args.args[0]
            self.assertEqual(context.project_name, "demo-project")
            self.assertEqual(context.agent_name, "Claude")
            self.assertEqual(context.session_id, "session-123")
            self.assertEqual(context.message_text, "Final response from Claude.")

    def test_main_defaults_session_id_to_unknown_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            message_path = os.path.join(tmpdir, "message.txt")
            with open(message_path, "w", encoding="utf-8") as handle:
                handle.write("Final response without session.")

            env = {"AGENT_NOTIFY_STATE_DIR": tmpdir}
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch.object(
                    send_response_email,
                    "deliver_notification",
                    return_value=DeliveryResult(attempted=True, delivered=True),
                ) as deliver:
                    exit_code = send_response_email.main(["--message-file", message_path])

            self.assertEqual(exit_code, 0)
            context = deliver.call_args.args[0]
            self.assertEqual(context.session_id, "unknown-session")

    def test_main_skips_duplicate_message(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            message_path = os.path.join(tmpdir, "message.txt")
            with open(message_path, "w", encoding="utf-8") as handle:
                handle.write("Duplicate response.")

            env = {
                "AGENT_NOTIFY_STATE_DIR": tmpdir,
            }
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch.object(
                    send_response_email,
                    "deliver_notification",
                    return_value=DeliveryResult(attempted=True, delivered=True),
                ) as deliver:
                    self.assertEqual(
                        send_response_email.main(
                            ["--message-file", message_path, "--session-id", "duplicate-session"]
                        ),
                        0,
                    )
                    self.assertEqual(
                        send_response_email.main(
                            ["--message-file", message_path, "--session-id", "duplicate-session"]
                        ),
                        0,
                    )

            self.assertEqual(deliver.call_count, 1)

    def test_main_returns_failure_in_strict_mode_when_delivery_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            message_path = os.path.join(tmpdir, "message.txt")
            with open(message_path, "w", encoding="utf-8") as handle:
                handle.write("Final response that cannot be delivered.")

            env = {
                "AGENT_NOTIFY_STATE_DIR": tmpdir,
                "AGENT_NOTIFY_STRICT": "1",
                "AGENT_NOTIFY_SMTP_HOST": "smtp.example.com",
                "AGENT_NOTIFY_FROM": "bot@example.com",
                "AGENT_NOTIFY_TO": "user@example.com",
            }
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch.object(
                    send_response_email,
                    "deliver_notification",
                    return_value=DeliveryResult(
                        attempted=True,
                        delivered=False,
                        error="smtp down",
                    ),
                ):
                    exit_code = send_response_email.main(
                        ["--message-file", message_path, "--session-id", "strict-session"]
                    )

            self.assertEqual(exit_code, 1)

    def test_main_returns_zero_in_non_strict_mode_when_delivery_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            message_path = os.path.join(tmpdir, "message.txt")
            with open(message_path, "w", encoding="utf-8") as handle:
                handle.write("Final response that can continue.")

            env = {
                "AGENT_NOTIFY_STATE_DIR": tmpdir,
            }
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch.object(
                    send_response_email,
                    "deliver_notification",
                    return_value=DeliveryResult(
                        attempted=True,
                        delivered=False,
                        error="smtp down",
                    ),
                ):
                    exit_code = send_response_email.main(["--message-file", message_path])

            self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
