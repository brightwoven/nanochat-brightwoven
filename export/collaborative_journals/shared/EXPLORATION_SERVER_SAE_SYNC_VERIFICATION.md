# Exploration server & SAE sync verification (post 98k→100k run)

**Purpose:** Confirm exploration server code and config are in sync with current training setup (POST_RUN_TODO §2).

---

## Verified (March 2026)

| Item | Training config | Exploration server | Status |
|------|-----------------|--------------------|--------|
| **Model tag** | `MODEL_TAG="d12"` (`training_config_standard.sh`) | `model_tag or "d12"` in load_model, SAE paths | ✅ Same |
| **SAE layers** | `SAE_LAYERS="0,3,6,9,11"` | `sae_layers = [0, 3, 6, 9, 11]` in `exploration_server.py` | ✅ Same |
| **Training state path** | `get_training_state_path()` (nanochat.common) | `load_training_state()` uses same when no `--training-state-file` | ✅ Same |
| **Checkpoint / base dir** | `get_base_dir()` for checkpoints, cache | Exploration server uses `get_base_dir()` for SAE paths, training_state | ✅ Same |
| **Understanding layers** | `UNDERSTANDING_LAYERS="0,3,6,9,11"` | Understanding loaded via UnderstandingMonitor; layers from training_state / model | ✅ Consistent |

---

## Re-check on next run

- After changing `MODEL_TAG` or `SAE_LAYERS` in `training_config_standard.sh`, ensure exploration server is started with the same model tag (e.g. `./scripts/start_exploration.sh 8001 d12 "" true`).
- If new SAE layers are added, add them to the `sae_layers` list in `exploration_server.py` (~line 722) and to `SAE_LAYERS` / `UNDERSTANDING_LAYERS` in config.
- SAE files expected under: `{get_base_dir()}/sae_models/{model_tag}/layer_{N}_sae.pt` and `feature_top_words.json`.

---

*Part of POST_RUN_TODO_after_98k_run.md §2.*
