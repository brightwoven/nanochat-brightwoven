# Exploration server — ideas for future additions

Short list of possible enhancements. Nothing is required; the server is already feature-rich.

---

## Done (recent)

- **Scratch pad tab** — Model scratch pad (`model_scratch_pad.jsonl`) is now visible in the sidebar. Use it during check-ins to see what the model noted during training.
- **W&B tab** — Local wandb runs (summary + config) from `.cache-nanochat/wandb`, offline.
- **Documents tab** — Project markdown index + search + rendered viewer; run summaries live here.
- **Run summary at end of run** — Script + reminder to generate a summary that appears in Documents.

---

## Optional additions

1. **Overview / dashboard**
   - Single “Run at a glance” area: current step, loss, link to latest training log, link to latest run summary doc, link to current W&B run. Right now you open several tabs to get that picture.

2. **Highlight current run in W&B**
   - When training is active, match the active run (e.g. from training state or log path) to a W&B run and highlight it in the W&B list so you know which run you’re looking at.

3. **“Create run summary” from W&B tab**
   - Button on a run: “Create run summary” that calls `generate_training_summary.sh` (or an API that writes the summary). Ties W&B and the end-of-run workflow together without leaving the UI.

4. **Chat check-in quick list**
   - In Documents (or a small sub-tab), a “Recent check-ins” list that filters to `training_chat_checkin_step_*.md` with step and run, for fast jump to the right doc.

5. **Benchmark reasoning index**
   - List latest benchmark runs (e.g. from `.cache-nanochat/benchmark_reasoning/*.json`) with step, task, and coherence; link to open or copy path. W&B already has `reasoning_coherence` per run; this would be per-step/file.

6. **Training log in sidebar**
   - The training log already streams in the main area when training is active. Option: a sidebar tab that either embeds the same stream or “Open training log” that focuses/expands the existing log section.

7. **Keyboard shortcuts**
   - e.g. Ctrl+K to focus Documents search or open a small command palette (switch tab, refresh).

8. **Export**
   - Export current conversation or run summary as a file (e.g. .md or .json) from the UI.

---

## Notes

- The server already has: Understanding, Features, Memories, Journal, Files, Hardware, Loss, System, Library, Documents, W&B, and now Scratch pad. Adding more tabs increases clutter; consider folding “Overview” into the status area or a single “Run” tab that combines step, loss, log link, and W&B current run.
- All of the above are optional; the exploration server is already usable end-to-end for training, chat, and review.
