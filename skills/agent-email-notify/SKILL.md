---
name: agent-email-notify
description: Use this skill when an agent's final response must be emailed through SMTP. Trigger it when prompt rules, session rules, project rules, or user instructions require sending the final response by email.
allowed-tools:
  - Read
  - Bash(*)
---

# Agent Email Notify

Use this skill when the final user-visible response must also be delivered by email. The skill owns the concrete delivery workflow and bundled scripts.

## When to Use This Skill

- Use it when the final user-visible response should also be delivered by email.
- Use it when a session has a standing rule to email every final response.
- Use it when a user explicitly asks for per-turn email notification of agent results.
- Use it when a project prompt or system prompt says final responses must be emailed.

## Configure SMTP

- Set `AGENT_NOTIFY_SMTP_HOST`, `AGENT_NOTIFY_FROM`, and `AGENT_NOTIFY_TO`.
- Add auth with `AGENT_NOTIFY_SMTP_USERNAME` and `AGENT_NOTIFY_SMTP_PASSWORD` when the mail server requires it.
- Override `AGENT_NOTIFY_SMTP_SECURITY`, `AGENT_NOTIFY_SMTP_PORT`, `AGENT_NOTIFY_SUBJECT_PREFIX`, or `AGENT_NOTIFY_MAX_BODY_CHARS` only when the defaults do not fit.

## Behavior

- The email body is the exact final response text, optionally truncated by `AGENT_NOTIFY_MAX_BODY_CHARS`.
- The subject format is `{prefix}[{agent_name}] {project_name}`.
- Repeated deliveries for the same `session_id + message_text` are deduplicated.

## Standard Workflow

When an agent is using this skill for final-response delivery:

1. Finish drafting the exact final response text first.
2. Save that exact text to a temporary UTF-8 file.
3. From the installed skill directory, run `python3 scripts/send_response_email.py --message-file "$TMPFILE"`.
4. Pass `--agent-name`, `--project-dir`, `--project-name`, `--session-id`, or `--semantics` only when that context is available.
5. If delivery succeeds, output the exact same text and do not rewrite it.
6. If delivery fails and `AGENT_NOTIFY_STRICT` is truthy, do not output the drafted response.
7. If delivery fails and strict mode is off, continue with the drafted response.

## Output Consistency Rule

- Do not send one version by email and return a different version to the user.
- The response written into the temp file must be the same response the agent ultimately returns.
- If the response is empty, skip delivery.
- Use the bundled scripts instead of inventing a separate SMTP flow.

## Failure Policy

- `AGENT_NOTIFY_STRICT=1`: email delivery failure blocks the normal final response.
- `AGENT_NOTIFY_STRICT=0`: email delivery failure is logged and the response may continue.

## References

- Read `references/prompt-injection.md` when defining prompt rules for when the skill should trigger.
- Read `references/smtp-config.md` when configuring SMTP environment variables.

## Scripts

- `scripts/send_response_email.py`: standard direct-send entrypoint for the skill.
- `scripts/delivery_state.py`: shared deduplication state for delivery history.
- `scripts/email_skill_core.py`: shared context building and SMTP delivery logic.
- `scripts/mailer.py`: SMTP transport.
- `scripts/template_utils.py`: subject and body rendering.
