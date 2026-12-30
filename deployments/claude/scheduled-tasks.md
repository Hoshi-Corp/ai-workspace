# Claude scheduled tasks

Catalog of recurring scheduled tasks running on Claude for this account. Update this when tasks are added, changed, or removed.

## Active

### Daily productivity update (Masaru)
- **Schedule:** Weekdays at 12:00 PM UTC (`0 12 * * 1-5`)
- **Created:** Aug 17, 2026
- **Purpose:** Runs a comprehensive productivity sync — pulls TASKS.md/CLAUDE.md/memory/ from Hoshi-Corp/masaru-obsidian, checks Google Calendar and Pocket for new items, triages stale tasks, flags medical/dental appointments, and writes updates back to the vault on GitHub. Only surfaces a summary when something's actually notable.
- **Connectors used:** Google_Calendar, Pocket, GitHub_MCP, Mermaid_Chart, Zoom_for_Claude, Claude_Code_Remote
- **Trigger ID:** `trig_01LgMreHHC1Gu7fBpLGoET4H`

### Jocasta News Bot
- **Schedule:** Daily at 5:45 AM, `America/Toronto` (`CRON_TZ=America/Toronto 45 5 * * *`)
- **Created:** Dec 29, 2026
- **Purpose:** Sends a headlines-only news brief with links to Telegram. Replaces the daily news task on ChatGPT Dot.
- **Definition:** [Workflow overview](../../workflows/jocasta-news-bot/README.md) · [Full prompt](../../workflows/jocasta-news-bot/prompt.md)
- **Connectors used:** none
- **Trigger ID:** `trig_01BTvyuQZnqL7SVP4cC2mndg`

## Notes
- This list reflects what's actually configured, not aspirational tasks — keep it in sync when tasks change.
- Last synced: Sep 28, 2026.
