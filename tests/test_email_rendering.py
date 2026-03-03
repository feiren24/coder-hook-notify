from __future__ import annotations

import unittest

import support  # noqa: F401
from template_utils import compose_subject, render_body, truncate_text


class EmailRenderingTest(unittest.TestCase):
    def test_truncate_text_marks_truncated_output(self) -> None:
        truncated = truncate_text("abcdefghij", 8)
        self.assertIn("[truncated]", truncated)

    def test_render_body_returns_final_response_only(self) -> None:
        body = render_body("Implemented the feature.\nTests pass.", max_body_chars=12000)

        self.assertEqual(body, "Implemented the feature.\nTests pass.")
        self.assertNotIn("Platform:", body)
        self.assertNotIn("Summary:", body)

    def test_compose_subject_uses_agent_name(self) -> None:
        subject = compose_subject("[Agent Notify] ", "Claude", "demo")
        self.assertEqual(subject, "[Agent Notify] [Claude] demo")


if __name__ == "__main__":
    unittest.main()
