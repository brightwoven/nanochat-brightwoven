# Model-requested pauses (BRB) — full log

**What this is:** Every time the model has requested a pause via the BRB mechanism (`[brb:...]`). The model outputs the BRB token during **self-play reflection**; the training loop detects it and pauses so the user can chat.

**Are these regular intervals or off-interval?** They are **on a regular interval** — but that interval is the **self-play interval (every 1000 steps)**, not the scheduled chat check-in interval (every 500 steps). So:

- **Self-play** runs every **1000** steps (`self_play_every` in `base_train.py`). The model only does reflection (and can output `[brb:...]`) at steps 1000, 2000, … 34000, 35000, … 100000, 101000.
- **Scheduled chat check-ins** run every **500** steps (`CHAT_CHECKIN_EVERY`). So we pause at 500, 1000, 100500, 101000, etc., regardless of the model.
- **BRB** = at a **1000-step** boundary, the **model chose** to output `[brb:...]`. So the steps in this log are always multiples of 1000 (34k, 35k, … 100k, 101k). They are model-requested (the model had to emit the token) but the *opportunity* to request is only at those 1000-step self-play steps. There is no BRB at 100500, for example, because self-play doesn’t run there — only the scheduled 500-step check-in runs.

So: **BRB = model-requested pause, but only possible (and logged) at the regular 1000-step self-play boundaries.** The list below is “every time at one of those boundaries the model requested a pause.”

**Source:** Grep for `Model requested pause via BRB` in `.cache-nanochat/logs/*.log`. Each row = one BRB event (one run, one step).

**Note:** At step 60,000 (run training_20260110_091439) the pause was **not honored** because BRB reasons were filtered as placeholder text; see `docs/issues/MODEL_PAUSE_REQUEST_NOT_HONORED.md`. All other listed events indicate the pause was triggered (and typically honored).

---

## Chronological log (by run start date, then step)

| Run / log name | Step | Log path | Notes |
|----------------|------|----------|--------|
| training_20251228_085808 | 34,000 | .cache-nanochat/logs/training_20251228_085808.log | |
| training_20251228_151547 | 35,000 | .cache-nanochat/logs/training_20251228_151547.log | |
| training_20251228_170021 | 35,000 | .cache-nanochat/logs/training_20251228_170021.log | |
| training_20251228_184651 | 35,000 | .cache-nanochat/logs/training_20251228_184651.log | |
| training_20251228_184651 | 36,000 | .cache-nanochat/logs/training_20251228_184651.log | |
| training_20251229_115948_from_tmp | 36,000 | .cache-nanochat/logs/training_20251229_115948_from_tmp.log | |
| training_36000_38000_20251229_225702 | 36,000 | .cache-nanochat/logs/training_36000_38000_20251229_225702.log | |
| training_36000_38000_20251229_225702 | 37,000 | .cache-nanochat/logs/training_36000_38000_20251229_225702.log | |
| training_20251230_072527 | 38,000 | .cache-nanochat/logs/training_20251230_072527.log | |
| training_20251230_075147 | 38,000 | .cache-nanochat/logs/training_20251230_075147.log | |
| training_20251230_075147 | 39,000 | .cache-nanochat/logs/training_20251230_075147.log | |
| training_20251230_211631 | 40,000 | .cache-nanochat/logs/training_20251230_211631.log | |
| training_20251230_211631 | 41,000 | .cache-nanochat/logs/training_20251230_211631.log | |
| training_20260101_072621 | 42,000 | .cache-nanochat/logs/training_20260101_072621.log | |
| training_20260101_072621 | 43,000 | .cache-nanochat/logs/training_20260101_072621.log | |
| training_20260101_223744 | 44,000 | .cache-nanochat/logs/training_20260101_223744.log | |
| training_20260101_223744 | 45,000 | .cache-nanochat/logs/training_20260101_223744.log | |
| training_20260102_111015 | 46,000 | .cache-nanochat/logs/training_20260102_111015.log | |
| training_20260102_111015 | 47,000 | .cache-nanochat/logs/training_20260102_111015.log | |
| training_20260102_174132 | 48,000 | .cache-nanochat/logs/training_20260102_174132.log | |
| training_20260102_185544 | 48,000 | .cache-nanochat/logs/training_20260102_185544.log | |
| training_20260103_073009 | 48,000 | .cache-nanochat/logs/training_20260103_073009.log | |
| training_20260103_082130 | 48,000 | .cache-nanochat/logs/training_20260103_082130.log | |
| training_20260103_082130 | 49,000 | .cache-nanochat/logs/training_20260103_082130.log | |
| training_20260103_140551 | 50,000 | .cache-nanochat/logs/training_20260103_140551.log | |
| training_20260103_185245 | 51,000 | .cache-nanochat/logs/training_20260103_185245.log | |
| training_20260104_115145 | 52,000 | .cache-nanochat/logs/training_20260104_115145.log | |
| training_20260104_115145 | 53,000 | .cache-nanochat/logs/training_20260104_115145.log | |
| training_20260106_181930 | 54,000 | .cache-nanochat/logs/training_20260106_181930.log | |
| training_20260110_091439 | 60,000 | .cache-nanochat/logs/training_20260110_091439.log | **Pause NOT honored** (placeholder filter) |
| training_20260117_134233 | 69,000 | .cache-nanochat/logs/training_20260117_134233.log | |
| training_20260118_123305 | 70,000 | .cache-nanochat/logs/training_20260118_123305.log | |
| training_20260118_144620 | 70,000 | .cache-nanochat/logs/training_20260118_144620.log | |
| training_20260118_144620 | 71,000 | .cache-nanochat/logs/training_20260118_144620.log | |
| training_20260120_193359 | 72,000 | .cache-nanochat/logs/training_20260120_193359.log | |
| training_20260120_193359 | 73,000 | .cache-nanochat/logs/training_20260120_193359.log | |
| physics_complete_linear_20260123_085731 | 74,000 | .cache-nanochat/logs/physics_complete_linear_20260123_085731.log | |
| physics_complete_linear_20260123_085731 | 75,000 | .cache-nanochat/logs/physics_complete_linear_20260123_085731.log | |
| physics_complete_linear_pass2_20260124_175108 | 76,000 | .cache-nanochat/logs/physics_complete_linear_pass2_20260124_175108.log | |
| physics_complete_linear_pass2_20260124_175108 | 77,000 | .cache-nanochat/logs/physics_complete_linear_pass2_20260124_175108.log | |
| physics_complete_linear_pass3_20260125_201522 | 78,000 | .cache-nanochat/logs/physics_complete_linear_pass3_20260125_201522.log | |
| physics_complete_linear_pass3_20260125_201522 | 79,000 | .cache-nanochat/logs/physics_complete_linear_pass3_20260125_201522.log | |
| physics_clean_linear_pass2_20260127_055224 | 78,000 | .cache-nanochat/logs/physics_clean_linear_pass2_20260127_055224.log | |
| physics_clean_linear_pass3_20260131_061824 | 80,000 | .cache-nanochat/logs/physics_clean_linear_pass3_20260131_061824.log | |
| physics_clean_linear_pass3_20260131_061824 | 81,000 | .cache-nanochat/logs/physics_clean_linear_pass3_20260131_061824.log | |
| physics_clean_linear_pass3_20260131_061824 | 82,000 | .cache-nanochat/logs/physics_clean_linear_pass3_20260131_061824.log | |
| physics_clean_linear_pass3_20260131_061824 | 83,000 | .cache-nanochat/logs/physics_clean_linear_pass3_20260131_061824.log | |
| training_20260208_061803 | 84,000 | .cache-nanochat/logs/training_20260208_061803.log | |
| training_20260208_061803 | 85,000 | .cache-nanochat/logs/training_20260208_061803.log | |
| training_20260208_061803 | 86,000 | .cache-nanochat/logs/training_20260208_061803.log | |
| training_20260208_061803 | 87,000 | .cache-nanochat/logs/training_20260208_061803.log | |
| training_20260213_191821 | 88,000 | .cache-nanochat/logs/training_20260213_191821.log | |
| training_20260213_191821 | 89,000 | .cache-nanochat/logs/training_20260213_191821.log | |
| training_20260213_191821 | 90,000 | .cache-nanochat/logs/training_20260213_191821.log | |
| training_20260213_191821 | 91,000 | .cache-nanochat/logs/training_20260213_191821.log | |
| training_20260218_205426 | 92,000 | .cache-nanochat/logs/training_20260218_205426.log | |
| training_20260218_205426 | 93,000 | .cache-nanochat/logs/training_20260218_205426.log | |
| training_20260218_205426 | 94,000 | .cache-nanochat/logs/training_20260218_205426.log | |
| training_20260218_205426 | 95,000 | .cache-nanochat/logs/training_20260218_205426.log | |
| training_20260228_045713 | 96,000 | .cache-nanochat/logs/training_20260228_045713.log | |
| training_20260228_045713 | 97,000 | .cache-nanochat/logs/training_20260228_045713.log | |
| training_20260306_050945 | 98,000 | .cache-nanochat/logs/training_20260306_050945.log | |
| training_20260306_050945 | 99,000 | .cache-nanochat/logs/training_20260306_050945.log | |
| training_20260311_212121 | 100,000 | .cache-nanochat/logs/training_20260311_212121.log | Chat doc: [training_chat_checkin_step_100000_20260311_run.md](training_chat_checkin_step_100000_20260311_run.md) (33 turns) — *scheduled 100k was same step; doc may mix.* |
| training_20260311_212121 | 101,000 | .cache-nanochat/logs/training_20260311_212121.log | Chat doc: [training_chat_checkin_step_101000_20260311_run.md](training_chat_checkin_step_101000_20260311_run.md) (22 turns, model-requested) |

---

## Summary

- **Interval:** BRB requests only occur at **1000-step** boundaries (self-play steps). They are model-requested (model must output `[brb:...]`) but not "off-interval" — the model only gets the chance at those fixed steps. Scheduled 500-step check-ins are separate and can coincide (e.g. 100k, 101k have both).
- **First BRB in logs:** step 34,000 (training_20251228_085808).
- **Only “not honored” event:** step 60,000 (training_20260110_091439); see `docs/issues/MODEL_PAUSE_REQUEST_NOT_HONORED.md`.
- **Recent BRBs (current run):** 100,000 and 101,000 in training_20260311_212121 — both model-requested at 1k boundaries; 100.5k in that run was **scheduled only** (no self-play at 100.5k).
- **Chat check-in docs** that explicitly capture model-requested BRB conversations: step 101,000 (22-turn conversation). Step 100,000 may be a mix of BRB and scheduled depending on how the run was configured.

---

## How to update this log

When a new run produces a BRB, grep the new log:

```bash
grep "Model requested pause via BRB" .cache-nanochat/logs/<run>.log
```

Add a row to the table (by run date then step) and, if you create a chat check-in doc for that pause, link it in the Notes column.
