# SMTP Configuration

Required environment variables:

- `AGENT_NOTIFY_SMTP_HOST`
- `AGENT_NOTIFY_FROM`
- `AGENT_NOTIFY_TO`

Optional environment variables:

- `AGENT_NOTIFY_SMTP_PORT`
- `AGENT_NOTIFY_SMTP_SECURITY`
- `AGENT_NOTIFY_SMTP_USERNAME`
- `AGENT_NOTIFY_SMTP_PASSWORD`
- `AGENT_NOTIFY_SUBJECT_PREFIX`
- `AGENT_NOTIFY_MAX_BODY_CHARS`
- `AGENT_NOTIFY_STATE_DIR`
- `AGENT_NOTIFY_DEBUG`
- `AGENT_NOTIFY_STRICT`

Security values:

- `starttls` default port `587`
- `ssl` default port `465`
- `none` default port `25`

Rules:

- `AGENT_NOTIFY_SMTP_USERNAME` and `AGENT_NOTIFY_SMTP_PASSWORD` must be set together.
- `AGENT_NOTIFY_TO` accepts a comma-separated list of recipients.
- `AGENT_NOTIFY_STRICT=1` makes delivery failures block the normal final response.
