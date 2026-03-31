# Run Summary: training_20260213_191821

**Resume:** 88,000 → **92,000** (4,000 steps)  
**Data:** Generalized (base_data / fineweb-edu)  
**Log:** `.cache-nanochat/logs/training_20260213_191821.log`  
**Model tag:** d12 (depth=12, max_seq_len=512)

---

## 1. Run at a glance

| Item | Value |
|------|--------|
| **Run ID** | training_20260213_191821 |
| **Started** | 2026-02-13 19:18 (local) |
| **Ended** | 2026-02-18 11:50 (final checkpoint saved) |
| **Steps** | 88,000 → 92,000 (4,000 steps) |
| **Total training time** | ~9,407 minutes (~156.8 h / ~6.5 days) |
| **Data** | `.cache-nanochat/base_data` (1,341 parquet train files) |
| **Batch** | device_batch_size=2, total_batch_size=32,768, max_seq_len=512 |
| **Tokens this run** | 131,072,000 |
| **Tokens : Params** | 0.71 |

---

## 2. Training metrics

**Loss (training):**

| Step | Loss | Note |
|------|------|------|
| 88,000 | 5.156 | Start of run |
| 89,000 | ~5.24–5.30 | Mid-run |
| 90,000 | 5.194 | Val + core metric + checkpoint |
| 91,999 | 5.235 | Last step before end-of-run save |

**Validation (step 90,000):** bpb = **1.2480** (eval on 10,240 batches).

**Learning rate:** Muon matrix_lr=0.015, warmdown in second half; lrm ~0.22 → ~0.11 → 0.00 at 91,999.

**Grad norm:** Typically 0.8–1.9; no explosions. Throughput ~13–17k tok/s, MFU ~1.2–1.4.

---

## 3. Checkpoints

Saved every 500 steps (save_every=500):

- 88,500 · 89,000 · 89,500 · 90,000 · 90,500 · 91,000 · 91,500 · **92,000**

Path: `.cache-nanochat/base_checkpoints/d12/`  
Final model: `model_092000.pt` (saved 2026-02-18 11:50:44).

---

## 4. Evaluation during run

**Step 90,000 (mid-run):**

- **Core metric:** -0.0197  
- **Reasoning coherence (mean):** 50.33%  
- **Chain-of-thought:** 96.20%  
- All 8 reasoning benchmarks run; answer files written to `.cache-nanochat/benchmark_reasoning/*_answers_step_90000.json`

**Step 92,000 (post-run):**  
Full benchmark analysis at 92k is in `benchmark_analysis_step_92000.md`. Summary:

- **Best accuracy:** PIQA 51.6%, BoolQ 38.0%  
- **Lowest accuracy:** Commonsense QA 17.0%, AGI Eval LSAT AR 22.6%  
- **Highest mean reasoning coherence:** HellaSwag 0.71, PIQA 0.61  
- **Lowest coherence:** BoolQ 0.36  

Accuracy and coherence are not aligned (e.g. BoolQ high accuracy, low coherence).

---

## 5. Reasoning throughlines at 92k

- **Pre-selection:** Dominated by **question-dense exploratory register** (“What is the answer?”, “What is the question?”) and meta-task phrasing across tasks; little passage- or constraint-based reasoning.  
- **Post-selection:** **Thematic echo** (team, group, color, ordinals), **evaluative** (“correct answer,” “right way”), **tangent** (e.g. food, numbers), and some **BOS**-terminated outputs.  
- **Throughline:** Same “question-as-reasoning” habit as in earlier physics-era method, but **amplified and unmoored** on generalized data; no recovery of constraint-based or passage-grounded justification.  
- Details: `AGI_EVAL_LSAT_AR_reasoning_throughlines.md`, `ARC_CHALLENGE_reasoning_throughlines.md`, `benchmark_analysis_step_92000.md`.

---

## 6. Understanding, self-play, chat

- **Understanding:** Every 250 steps; layers 0, 3, 6, 9, 11; require_consent=True. Multiple checks across 88k→92k.  
- **Self-play:** Every 1,000 steps (88,000, 89,000, 90,000); max 1,000 tokens per reflection; journal/memory writes at 90k.  
- **Chat check-in:** One scheduled check-in during the run (around step 88,500–89,000). Conversation hit the **128-token prompt truncation** (“Conversation prompt tokens (808) exceed limit (128). Truncating for response budget”), so the model saw very little context; responses were repetitive (class, students, teacher). The truncation fix (effective context from inner model + `CHAT_EFFECTIVE_CONTEXT_LEN`) is now in `base_train.py` for the next run.

---

## 7. Configuration (overrides)

- depth=12, max_seq_len=512, device_batch_size=2, total_batch_size=32,768  
- num_iterations=4000, resume_from_step=88000  
- matrix_lr=0.015, grad_clip=1.0  
- eval_every=250, core_metric_every=2000, core_metric_max_per_task=500  
- save_every=500  
- use_understanding=True, understanding_every=250, understanding_layers=(0,3,6,9,11), understanding_require_consent=True  
- self_play_every=1000, self_play_max_tokens=1000  
- TRAINING_DATA_DIR = generalized base_data  

---

## 8. What’s next

- **Next run:** 4,000 steps from **92,000** → 96,000 on generalized data.  
- **Start:** `./scripts/start_next_generalized_run.sh` or `./scripts/start_generalized_training.sh 92000 4000`.  
- **Checkpoint to resume:** `model_092000.pt` in `.cache-nanochat/base_checkpoints/d12/`.  
- Chat check-ins will use the new context-length logic so conversation is no longer truncated to 128 tokens (unless the model’s capacity is smaller).

---

*Summary generated from the run log, loss_progression_linear_physics_to_now.md, benchmark_analysis_step_92000.md, and throughline docs.*
