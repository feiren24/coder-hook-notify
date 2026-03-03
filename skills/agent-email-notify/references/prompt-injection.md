# Prompt Injection Guidance

Use prompt rules to decide when `agent-email-notify` should be triggered. The prompt should describe the trigger condition only. The skill itself owns the detailed workflow.

## CLAUDE.md Example

```md
Use the installed skill `agent-email-notify` whenever the user, session rules, or project rules require the final response to be sent by email.
```

## Session Prompt Example

```text
For this session, send every final response by email using the installed `agent-email-notify` skill.
```

## System Prompt Example

```text
When a workflow requires emailing the final response, use the installed `agent-email-notify` skill. The skill defines the delivery steps.
```

## Guidance

- Keep prompt rules declarative.
- Do not duplicate the skill's shell commands in the prompt.
- Let the skill decide how to run its bundled scripts.
- If the user disables email delivery for a turn or session, the agent should skip the skill.
