# Training data so far & next run setup

**Current checkpoint (human snapshot):** see [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)—update that file when you resume. **On-disk truth:** `training_state.json` / your checkpoint dir.

---

## What data we’ve gone through (by step range)

Rough timeline from logs and `loss_progression_linear_physics_to_now.md`:

| Step range   | Data used | Notes |
|-------------|-----------|--------|
| **0 – ~40k** | Base / mixed | Early runs; Karpathy-style + various adds (FineWeb-Edu, Turing, PhysicsEval, ArXiv physics, Linguistic Calibration, etc.). |
| **40k – 56k** | Mixed / focused | Continued mixed; some runs used filtered (communication/physics/fiction) or linear physics. |
| **56k – 60k** | **Linear physics** | Same physics data consecutive runs; validation bpb ~1.1–1.3. |
| **60k – 83,999** | **Physics** (fragmented, clean, mixed) | Physics fragmented → physics clean / mixed; training loss ~2.8–3.6; **84k** = first generalized step. |
| **84k – 104k+** | **Generalized (fineweb-edu)** | Switch at 84k to broad unfiltered `.cache-nanochat/base_data`. Loss spiked then settled; continued through 102k milestone and **102k→104k** run (see [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)). |

So **so far** the model has seen:

1. **Early:** Mixed educational + physics + reasoning + linguistics.
2. **Middle:** Focused linear physics (56k–83,999; generalized from step 84k).
3. **Recent (from 84k):** Generalized fineweb-edu only (`base_data`)—through 102k and into the 104k band per journal snapshot; confirm step on disk.

---

## Data directories available now

| Directory | Parquet count | Typical use |
|----------|----------------|-------------|
| **`.cache-nanochat/base_data`** | **1,348** | **Generalized** – broad fineweb-edu (what 84k→102k used). Default when `TRAINING_DATA_DIR` unset; also set explicitly by `start_generalized_training.sh`. |
| **`.cache-nanochat/linear_data`** | **22,110** | Linear / physics-oriented runs (used in 56k–84k phase). |
| **`.cache-nanochat/filtered_data/communication_physics_fiction`** | **2,422** | Focused filtered (communication, physics, fiction). Used when `TRAINING_DATA_DIR` points here and no custom dir is set. |

Data selection:

- **`TRAINING_DATA_DIR`** (env) overrides everything. Used by:
  - `start_generalized_training.sh` → `base_data`
  - `start_training_standard.sh` → if unset, uses filtered dir if it exists, else “standard” (script doesn’t set base_data; dataloader falls back to **base_data** when `TRAINING_DATA_DIR` is unset – see `nanochat/dataloader.py` and `nanochat/dataset.py`).
- So: **generalized** = `base_data` (1,348 shards); **physics/linear** = point `TRAINING_DATA_DIR` at `linear_data` or a physics subdir; **focused** = point at `filtered_data/communication_physics_fiction`.

---

## Setting up the next training run

**Resume from:** your **actual** last step in `training_state.json` (and [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)). The examples below use **`104000`** as the start step if you’ve completed the run that ended at 104k—if you’re still at 102k (or another step), substitute that number.

### Option A: Continue generalized (recommended if you want more of the same)

Same data as 84k→present (base_data):

```bash
./scripts/start_generalized_training.sh 104000 2000
```

- Uses `.cache-nanochat/base_data` (1,348 parquet files).
- `104000` + `2000` steps → final step **106,000**. Change both arguments to match **your** checkpoint and desired span.

### Option B: Standard script with explicit data dir

- **Generalized (base_data):**
  ```bash
  export TRAINING_DATA_DIR="$PWD/.cache-nanochat/base_data"
  ./scripts/start_training_standard.sh 104000 2000   # replace 104000 with your checkpoint step
  ```
- **Linear / physics (linear_data):**
  ```bash
  export TRAINING_DATA_DIR="$PWD/.cache-nanochat/linear_data"
  ./scripts/start_training_standard.sh 104000 2000
  ```
- **Focused (communication/physics/fiction):**
  ```bash
  export TRAINING_DATA_DIR="$PWD/.cache-nanochat/filtered_data/communication_physics_fiction"
  ./scripts/start_training_standard.sh 104000 2000
  ```

### Config and check-ins

- **Config:** `scripts/training_config_standard.sh` (LR, grad_clip 2.5, understanding, self-play, chat check-ins every 500, etc.).
- **Chat check-ins:** Every 500 steps (set `CHAT_CHECKIN_EVERY=0` for start/end only, or `-1` to disable).
- **Logs:** `.cache-nanochat/logs/<WANDB_RUN>.log` (e.g. `training_YYYYMMDD_HHMMSS.log`).

---

## References

- Loss / data phases: `loss_progression_linear_physics_to_now.md`
- 84k spike (physics → generalized): `gradient_spikiness_notes.md`, `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md` (§ 84k as outlier)
- Post-102k summary: `POST_RUN_SUMMARY_102000.md`
- Data loader: `nanochat/dataloader.py` (uses `TRAINING_DATA_DIR` or default `base_data`), `nanochat/dataset.py` (`list_parquet_files`)
