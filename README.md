

# Agent Email Notify

`agent-email-notify` 是一个可复用的 SMTP 邮件通知 Skill，用于在 AI Agent（如 Claude Code、OpenAI Codex 等）完成最终回复后，自动通过邮件发送该回复内容。

## Skill 用途

在日常使用 AI Agent 编码时，你可能遇到以下场景：

- **长时间运行的任务**：Agent 执行耗时较长的任务（如大规模重构、CI 构建），你不想一直盯着终端等结果。
- **异步工作流**：你把任务交给 Agent 后去做其他事情，希望完成后能收到邮件通知。
- **团队协作**：需要将 Agent 的输出结果自动发送给团队成员审阅。
- **审计与记录**：需要保留 Agent 每次回复的邮件记录，便于后续追溯。

本 Skill 解决的核心问题：**让 Agent 的最终回复自动通过 SMTP 邮件发送出去**，无需手动复制粘贴。

### 核心特性

- 自动将 Agent 的最终回复作为邮件正文发送
- 支持 STARTTLS / SSL / 明文三种 SMTP 安全模式
- 基于 `session_id + message_text` 的去重机制，防止重复发送
- 支持严格模式（邮件发送失败则阻断回复输出）
- 邮件正文可配置最大字符数截断
- 兼容 Claude Code 和 OpenAI Codex 等多种 Agent

## Skill 安装

### 前置条件

- Python 3.8+
- 一个可用的 SMTP 邮箱账号（如 Gmail、QQ 邮箱、企业邮箱等）

### 第一步：复制 Skill 文件

将 `skills/agent-email-notify` 目录复制到你的 Agent 的 Skills 目录下。

**Claude Code 安装：**

```bash
mkdir -p ~/.claude/skills
rsync -a /path/to/coder-hook-notify/skills/agent-email-notify/ ~/.claude/skills/agent-email-notify/
```

**OpenAI Codex 安装：**

```bash
mkdir -p ~/.codex/skills
rsync -a /path/to/coder-hook-notify/skills/agent-email-notify/ ~/.codex/skills/agent-email-notify/
```

> 请将 `/path/to/coder-hook-notify` 替换为本仓库的实际路径。

### 第二步：配置 SMTP 环境变量

在你的 Shell 配置文件（如 `~/.zshrc`、`~/.bashrc`）或 `.env` 文件中设置以下环境变量：

**必需变量：**

| 变量名 | 说明 | 示例 |
|---|---|---|
| `AGENT_NOTIFY_SMTP_HOST` | SMTP 服务器地址 | `smtp.gmail.com` |
| `AGENT_NOTIFY_FROM` | 发件人邮箱 | `you@gmail.com` |
| `AGENT_NOTIFY_SMTP_PORT` | SMTP 端口 | 根据安全模式自动选择 |
| `AGENT_NOTIFY_SMTP_SECURITY` | 安全模式：`starttls` / `ssl` / `none` | `starttls` |
| `AGENT_NOTIFY_SMTP_USERNAME` | SMTP 用户名 | — |
| `AGENT_NOTIFY_SMTP_PASSWORD` | SMTP 授权密码 | — |
| `AGENT_NOTIFY_TO` | 收件人邮箱（多个用逗号分隔） | `team@example.com` |

**可选变量：**

| 变量名 | 说明 | 默认值 |
|---|---|---|
| `AGENT_NOTIFY_SUBJECT_PREFIX` | 邮件主题前缀 | — |
| `AGENT_NOTIFY_MAX_BODY_CHARS` | 邮件正文最大字符数 | `12000` |
| `AGENT_NOTIFY_STATE_DIR` | 去重状态存储目录 | 默认临时目录 |
| `AGENT_NOTIFY_DEBUG` | 开启调试日志 | `0` |
| `AGENT_NOTIFY_STRICT` | 严格模式（发送失败则阻断回复） | `0` |

**安全模式与默认端口对应关系：**

| 安全模式 | 默认端口 |
|---|---|
| `starttls` | `587` |
| `ssl` | `465` |
| `none` | `25` |

> `AGENT_NOTIFY_SMTP_USERNAME` 和 `AGENT_NOTIFY_SMTP_PASSWORD` 必须同时设置。

**Gmail 配置示例：**

```bash
export AGENT_NOTIFY_SMTP_HOST="smtp.gmail.com"
export AGENT_NOTIFY_SMTP_SECURITY="starttls"
export AGENT_NOTIFY_SMTP_USERNAME="you@gmail.com"
export AGENT_NOTIFY_SMTP_PASSWORD="your-app-password"
export AGENT_NOTIFY_FROM="you@gmail.com"
export AGENT_NOTIFY_TO="recipient@example.com"
```

> Gmail 需要使用[应用专用密码](https://support.google.com/accounts/answer/185833)，不能使用登录密码。

### 第三步：配置触发规则

Skill 本身只负责发送邮件，你需要通过 Prompt 规则告诉 Agent **何时**触发该 Skill。

**Claude Code 用户 — 在 `~/.claude/CLAUDE.md` 中添加：**

```md
如果你有 `agent-email-notify` 这个技能，在每轮最终回复完成后触发这个技能。
```

**其他触发规则示例：**

```text
# 仅在用户明确要求时触发
当用户要求邮件通知结果时，使用已安装的 `agent-email-notify` skill。

# 在当前会话中始终触发
在本次会话中，使用已安装的 `agent-email-notify` skill 发送每一次最终回复。
```

> 触发规则应保持声明式，只描述"何时触发"，不要在规则中重复 Skill 的具体执行步骤。

## 工作原理

当 Skill 被触发时，执行以下流程：

1. Agent 完成最终回复的撰写。
2. 将回复文本保存到临时 UTF-8 文件。
3. 调用 Skill 内置脚本 `scripts/send_response_email.py` 发送邮件。
4. 如果发送成功，正常输出回复内容。
5. 如果发送失败且开启了严格模式（`AGENT_NOTIFY_STRICT=1`），则阻断回复输出。
6. 如果发送失败且未开启严格模式，记录错误日志后继续输出回复。

**一致性保证：** 邮件发送的内容与用户看到的回复内容完全一致，不会出现两个版本不同的情况。

## 项目结构

```
coder-hook-notify/
├── README.md
├── LICENSE
├── skills/
│   └── agent-email-notify/
│       ├── SKILL.md                          # Skill 元数据与工作流定义
│       ├── scripts/
│       │   ├── send_response_email.py        # 发送入口脚本
│       │   ├── email_skill_core.py           # 上下文构建与 SMTP 发送逻辑
│       │   ├── delivery_state.py             # 去重状态管理
│       │   ├── mailer.py                     # SMTP 传输层
│       │   └── template_utils.py             # 邮件主题与正文渲染
│       ├── references/
│       │   ├── prompt-injection.md           # 触发规则配置指南
│       │   └── smtp-config.md                # SMTP 配置参考
│       └── agents/
│           └── openai.yaml                   # OpenAI Agent 适配配置
└── tests/
    ├── support.py
    ├── test_skill_sender.py
    ├── test_email_rendering.py
    └── test_smtp_sender.py
```

## 开发与测试

从仓库根目录运行测试：

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

## 许可证

参见 [LICENSE](./LICENSE) 文件。
