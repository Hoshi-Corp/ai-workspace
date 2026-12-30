# Jocasta News Bot

**Purpose:** A daily, headlines-only news brief with links, sent to Telegram early in the morning. Covers finance, politics (Canada, Japan, USA, Brazil, then the world), tech with security and cloud, science, and pop culture. No sports. Replaces the daily news task on ChatGPT Dot.

**How it runs:** A Claude scheduled task starts a fresh cloud session, follows [prompt.md](prompt.md), and sends the result with [send.py](send.py). See the [catalog entry](../../deployments/claude/scheduled-tasks.md). To change topics or limits, edit `prompt.md` on `main`; the task reads it on every run.

**Setup**, in the settings of the Claude cloud environment that runs the task:

- Allowed host: `api.telegram.org`
- Environment variables: `TELEGRAM_BOT_TOKEN` (from @BotFather) and `TELEGRAM_CHAT_ID`. Never commit either: this repo is public.

The token is an environment variable and not a network secret because Telegram expects it in the URL path, and network secrets are only added as headers.

**Known limits**

- Stories come from web search, not publisher feeds, which the environment's network blocks.
- Runs share no memory, so a story that is still developing can appear two days in a row.
- The bot only sends. It does not read replies.

**Test:** `python3 -m unittest` in this folder. Preview without sending: `python3 send.py examples/2026-12-30.json --dry-run`.
