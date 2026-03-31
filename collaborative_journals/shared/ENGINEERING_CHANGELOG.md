# Engineering changelog (exploration + server)

**Purpose:** One place for **UI / exploration_server** milestones so `PROJECT_OVERVIEW_BRIGHTWOVEN.md` §8 can stay short. Not every commit—only user-visible or API-relevant changes.

---

## 2026-03

- **Exploration guide refresh:** `docs/guides/EXPLORATION_SERVER_GUIDE.md` updated for the current Brightwoven UI (SAE-backed Features tab, shimmer, System + server logs, memories/journal/scratch pad, optional-scope + SAE-method notes, early-training bias note). Added **UI tour** screenshots under `docs/guides/images/exploration_ui/`.
- **Feature analysis latency:** `GET /exploration/feature/{id}` — lower default samples/context; query params `fast`, `full`, `samples`, `seq_len`; avoid double SAE load (`_analyze_feature_sync` + optional pre-loaded `sae`). See `scripts/exploration_server.py`, `docs/guides/EXPLORATION_SERVER_GUIDE.md`.
- **Exploration UI:** feature-detail fetches append `&fast=1` for snappier first paint (`exploration_ui.html`).

## Earlier (see git / plans for detail)

- Heatmap ↔ graph linking; magnitude-colored nodes; ego panels; cluster highlight + JSON export.
- Save conversation → activation traces under `saved_activation_traces/`; UI “Saved activation traces” + downloads.
- Shimmer: idle resonance when training inactive but `step > 0` (server + client poll).
- Feature detail: indeterminate loading bar.
- Collaborative training entry: `POST /exploration/training/start?training_type=collaborative` (System panel).

---

*Append dated sections as you ship.*

---

## Tone (not changelog)

For **maintainer voice**—serious methodology vs optional **feral canon** in the margins—see [`PROJECT_VOICE.md`](./PROJECT_VOICE.md). **TL;DR:** that file **does not** override **publishing** or the fork **README**; **if in doubt**, follow **[`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md)** (full detail at the **top** of `PROJECT_VOICE`). Still read publishing before you **ship** anything **public**.
