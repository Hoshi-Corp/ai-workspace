# Restaurant Curator

**Purpose:** Produce a weekly guide to noteworthy, culturally distinctive restaurants, primarily in Ottawa and secondarily along the Toronto–Montreal corridor, skipping standard North American fare (pizza, tacos, burgers, fish and chips).

**Schedule:** Once a week, every Thursday. The source conversation does not specify a time of day or timezone.

**Inputs:** The [task prompt](prompt.md) (preserved verbatim); current restaurant, opening and menu information; and, in `Hoshi-Corp/masaru-obsidian`, `Productivity/restaurants/Restaurants.md`, experience notes, existing profiles, recent reports, `tools/curator-pipeline/README.md` and the collection schema.

**Standing feedback (from the prompt):** Lola's Kamayan was visited and loved; Tehran Persian Cafe was visited and good, but isn't the user's preferred Persian restaurant; Ottawa Chinatown Night Market was visited repeatedly and disliked. Visited venues are not pitched as new.

**Expected output:**
1. A user-facing report briefly explaining why each recommendation is worth attention, with source URLs and verification limitations.
2. A durable handoff: one JSON envelope (`schema_version: 1`, `kind: "restaurants"`) committed only to `batches/restaurants/YYYY-MM-DD.json` on the `curator-inbox` branch of `Hoshi-Corp/masaru-obsidian`, confirmed by blob readback. GitHub Actions in that repo renders notes and opens PRs; the curator never does.

**History:** Prompt updated 2026-12-10 to the inbox-handoff version supplied by the user, replacing the earlier report-only prompt. The schedule is unchanged.

**Deployment:** See the [ChatGPT scheduled-task catalog](../../deployments/chatgpt/scheduled-tasks.md#restaurant-curator). This definition preserves the user's existing task; storing it here does not create or change a live schedule.
