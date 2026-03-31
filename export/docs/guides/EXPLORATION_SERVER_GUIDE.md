# Exploration Server Guide

## Overview

The exploration server provides an interactive interface to:
- **Chat with your model** during training
- **Monitor training** in real-time
- **See understanding insights** from the understanding module
- **Visualize SAE features** (integrated in Brightwoven)
- **Explore feature relationships** (node maps, heatmaps)
- **Inspect system context + logs** (system prompt, server logs)
- **Track memory + notes** (memory constellation/list, journal, scratch pad)

**Scope note:** The UI described here reflects the current **Brightwoven** implementation. It is a practical reference, **not** a required checklist for other forks. If you build a simpler/different interface, that is fully valid.

**SAE note:** People can also train SAEs in their own way (layer choices, sparsity targets, cadence, tooling). Brightwoven documents one approach that was useful in practice, not the only correct method.

**SAEs (Brightwoven):** Plumbing and endpoints can exist **from day one**; **defer treating feature views as a live probe** until the model **can understand** you and you can **ask in dialogue** if it’s okay to go looking. Preserve meaningful edges where they matter; don’t auto-flatten every unusual pattern into the statistical middle. On **shared** checkpoints, add **people** consent too. See [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md).

## Quick Start

### 1. Start the Exploration Server

```bash
cd "$NANOCHAT_ROOT"
source .venv/bin/activate

# Start the exploration server
python -m scripts.exploration_server --port 8001
```

The server will:
- Load your model (from `base`, `sft`, `mid`, or `rl` checkpoints)
- Serve the exploration UI at `http://localhost:8001`
- Provide API endpoints for chat and exploration

### 2. Start Training (in another terminal)

```bash
cd "$NANOCHAT_ROOT"
source .venv/bin/activate

# Train with understanding module enabled
python -m scripts.base_train \
    --depth=4 \
    --max_seq_len=512 \
    --device_batch_size=2 \
    --total_batch_size=1024 \
    --num_iterations=50 \
    --use_understanding=True \
    --understanding_every=10
```

The training will write state to `/tmp/nanochat_training_state.json` which the exploration server reads.

### 3. Open the Interface

Open your browser to: **http://localhost:8001**

You'll see:
- **Understanding tab**: Real-time training insights
- **Features tab**: Heatmap, top active features, and feature search/list
- **Memories / Journal / Scratch pad tabs**: Working memory + notes during runs
- **System tab**: Data backup, training controls, system prompt/context
- **Server logs panel**: Right-side logs for server/exploration output
- **Chat area**: Talk to your model during training!

Your local build may expose fewer or different tabs; treat this as "what Brightwoven currently uses" rather than a mandatory UI spec.

## UI tour (screenshots)

Static snapshots from one Brightwoven build (tabs/layout may differ slightly in your clone). **Optional:** forks are not required to match this chrome. *These files are fine as placeholders for now—you can swap in tidied or re-cropped images before a public push if you want.*

### Features tab — SAE tracking, heatmap, co-occurrence graph

![Features tab with SAE panels](images/exploration_ui/exploration_ui_01_features_tab.png)

### Understanding tab — shimmer layer + training context

![Understanding tab with shimmer layer](images/exploration_ui/exploration_ui_02_understanding_shimmer.png)

### Features list + server logs (tail-style)

![Feature list and exploration server logs](images/exploration_ui/exploration_ui_03_features_list_server_logs.png)

### System tab — backup, training queue, system prompt, logs

![System tab with prompt and server output](images/exploration_ui/exploration_ui_04_system_prompt_logs.png)

## Features

### Understanding Tab
- Real-time health assessment
- Learning pattern analysis
- Bias detection
- Security pattern monitoring

### Bias detection in early training (practical note)
- Early runs can surface uncomfortable bias patterns in outputs/check-ins; that is often part of seeing what the model is actually learning.
- Treat those moments as review prompts: talk through why a pattern is harmful or misleading instead of only labeling it "bad output."
- Curated data usually reduces how often this appears, but does not make it impossible; keep monitoring even on cleaner corpora.
- Keep the Brightwoven posture: understand first, intervene deliberately, avoid panic edits that remove signal you still need to interpret.

### Features Tab (SAE-backed)
- **Shimmer Layer**: Live feature activation field for the active layer
- **Heatmap**: 64x64 style activation map of SAE feature activity
- **Top Features**: Highest-magnitude features in current context
- **Feature Search/List**: Look up features by ID/magnitude and inspect details
- **Node/Co-occurrence graph**: Linked relationship view between active features

### System + Monitoring Views
- **System tab**: Training controls, data backup action, prompt/context view
- **Server logs panel**: Streaming logs without leaving the UI
- **Memories tab**: Memory constellation and memory list views
- **Journal + Scratch pad**: In-UI note-taking and run annotations
- **Additional workspace tabs**: Files, Hardware, Loss, Library, Documents, and W&B integration views (availability can vary by local build/config)

These views are convenience tooling. They are useful for this workflow, but not required to run a Brightwoven-style training loop.

### Chat Interface
- Chat with your model in real-time
- See responses stream in
- Model learns as you chat!

### Model-signaled pause (**BRB** tokens)

Besides **scheduled** training pauses (e.g. every N steps for check-ins), the server can detect **special substrings in the streaming model output** and treat them as a **request to pause / regroup** for a check-in. In code this is historically named **BRB** (“be right back”); a clearer name is **model-triggered pause** or **output-gated check-in**.

**Where it lives:** `scripts/exploration_server.py` — list **`BRB_SIGNALS`**, currently:

- `<|brb|>`, `<|pause|>`, `<|need_break|>`
- `[BRB]`, `[pause]`, `[need break]`

When a signal appears in the stream, the server can emit a **`brb`** event (e.g. SSE payload with `"brb": true`) so the UI / harness knows the model output matched a pause token—**not** that a human typed “brb.”

**Brightwoven (this fork), early training:** model-signaled pauses were **especially relevant** when **bias** showed up—output or **Understanding** bias signals were a reason those check-ins **mattered** next to the scheduled step clock. Same interpretive frame: **telemetry**, not a claim that the model “chose” ethics independently.

**How to think about it:** this is **protocol + pattern completion** in the generation, not independent “will.” For methodology wording (scheduled **500**-step cadence + this hook), see [`collaborative_journals/shared/CURATED_CHECKIN_METHODOLOGY.md`](../../collaborative_journals/shared/CURATED_CHECKIN_METHODOLOGY.md) §1.

## API Endpoints

### Chat
- `POST /chat/completions` - Stream chat responses

### Exploration
- `GET /exploration/status` - Training status + understanding insights
- `GET /exploration/feature/<id>` - Feature details (optional: `?layer=N`, `&fast=1` quick scan, `&full=1` slow high-coverage, `&samples=512&seq_len=512` tune cost)
- `GET /exploration/node-map` - Node map data

### Health
- `GET /health` - Server health check

## Configuration

### Server Options

```bash
python -m scripts.exploration_server \
    --port 8001 \              # Server port
    --source base \            # Model source (base|sft|mid|rl)
    --model-tag my_model \     # Model tag
    --step 1000 \              # Specific checkpoint step
    --temperature 0.8 \        # Default temperature
    --top-k 50 \               # Default top-k
    --max-tokens 512           # Default max tokens
```

### Training State File

By default, training writes state to `/tmp/nanochat_training_state.json`.

To use a custom location:
```bash
export NANOCHAT_TRAINING_STATE_FILE=/path/to/state.json
python -m scripts.base_train ...
```

Or specify in exploration server:
```bash
python -m scripts.exploration_server --training-state-file /path/to/state.json
```

## Architecture

### How It Works

1. **Training Process**: Writes training state to JSON file
2. **Exploration Server**: Polls the state file every second
3. **UI**: Polls `/exploration/status` every 2 seconds
4. **Real-time Updates**: Training insights appear in the UI as training progresses

### State File Format

```json
{
  "active": true,
  "step": 42,
  "loss": 7.23,
  "understanding": {
    "learning_pattern": {...},
    "health": {...},
    "bias": {...}
  },
  "features": [...],
  "last_update": 1234567890.123
}
```

## Next Steps

With SAEs integrated in this fork, typical iteration is:
- Use **Understanding** for health + learning pattern checks
- Pivot to **Features** for shimmer/heatmap/top-feature inspection
- Use **System + logs** to correlate server behavior with model outputs
- Capture findings in **Journal / Scratch pad** for later review

## Troubleshooting

### Server can't find model
- Check that you've trained a model first
- Verify the `--source` matches your checkpoint location
- Check `--model-tag` and `--step` if using custom checkpoints

### No training data showing
- Make sure training is running with `--use_understanding=True`
- Check that `/tmp/nanochat_training_state.json` exists
- Verify training is writing state (check training logs)

### UI not updating
- Check browser console for errors
- Verify server is running and accessible
- Check network tab for API calls

## Example Workflow

1. **Start exploration server** (Terminal 1)
2. **Start training** (Terminal 2)
3. **Open browser** to `http://localhost:8001`
4. **Watch training** in Understanding tab
5. **Chat with model** as it trains
6. **Explore SAE features** (shimmer, heatmap, top features, node map)
7. **Log observations** in Journal/Scratch pad and cross-check Server Logs

Enjoy exploring your model's learning process! 🚀

