# Ottawa Event Curator

**Purpose:** Curate upcoming Ottawa events (concerts first, then festivals and other notable events), with a dedicated discovery priority for Japanese cultural events in Ottawa and Japanese artists/events in Toronto and Montréal. Emphasizes new announcements, presales and meaningful changes. Target mix (editorial, not quotas): 50% Ottawa live music, 25% other Ottawa events, 15% Japanese events in Ottawa, 10% Japanese events in Toronto/Montréal.

**Inputs:** Official venue, promoter, festival, artist and Japanese-community sources (Embassy of Japan in Ottawa, OJCA/OJCC, JETAA Ottawa, university associations); existing event notes and recent reports in `Hoshi-Corp/masaru-obsidian`; that repo's `tools/curator-pipeline/README.md` and collection schema.

**Expected output:**
1. A user-facing report: a chronologically sorted table (Date, Event/Artist, Location, Ticket/Presale Status) plus concise highlights. Excludes hockey, football and soccer.
2. A durable handoff: one JSON envelope (`schema_version: 1`, `kind: "ottawa"`) committed only to `batches/ottawa/YYYY-MM-DD.json` on the `curator-inbox` branch of `Hoshi-Corp/masaru-obsidian`, confirmed by blob readback. GitHub Actions in that repo renders notes and opens PRs; the curator never does.

## Scheduled deployment

- **Platform:** ChatGPT scheduled task
- **Task name:** Ottawa Event Curator
- **Cadence:** Daily, flexible schedule, approximately 9:00 AM
- **Schedule semantics:** `BYHOUR=9`, timezone `America/Toronto`; no fixed minute specified
- **Catalog:** [ChatGPT scheduled tasks](../../deployments/chatgpt/scheduled-tasks.md)

The complete task prompt is preserved verbatim in [prompt.md](prompt.md) (updated 2026-12-10 to the inbox-handoff version, which replaced the earlier agent-rendered PR flow). To reproduce the task, use that prompt with the name and schedule above.
