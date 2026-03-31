# Physics Complete Training Setup

**Date:** January 23, 2025  
**Status:** ✅ Ready to Start  
**Training Strategy:** 3x Linear Passes → 1x Fragmented Pass

---

## Overview

This document outlines the complete setup for physics training with:
- ✅ **Complete physics dataset** (8,586 files with expanded keywords)
- ✅ **Pre-selection reasoning** (Chain-of-Thought before answer selection)
- ✅ **Post-selection reasoning** (Justification after answer selection)
- ✅ **CoT-enhanced few-shot examples** (High-quality reasoning examples)
- ✅ **Positive-based training philosophy** (Add good examples, observe and understand, don't suppress or punish)

---

## What's Been Set Up

### 0. Training Pause & Conversation Mechanism ✅

**Status:** Fully enabled and working

**How It Works:**
- **Understanding checks** every 250 steps (`--understanding_every=250`)
- **Consent mode enabled** (`--understanding_require_consent=True`) - model can request pauses
- **Self-play reflections** every 1000 steps (`--self_play_every=1000`) - model can use `[brb:...]` to pause
- **Pause loop** allows unlimited conversation turns

**When Training Pauses:**
1. **Model-requested pauses**: Model uses `[brb:question or concept]` to request a conversation
2. **Understanding checks**: Every 250 steps, model can request pause if it wants to discuss
3. **Scheduled check-ins**: Start of run, end of run, or every N steps (if configured)
4. **Critical issues**: Auto-pauses on bias, security, or activation explosions

**How to Have Conversations:**
1. Training pauses and waits (process stays alive)
2. Write message to: `collaborative_journals/shared/training_response.txt`
3. Model reads message and generates response
4. You can write another message (multiple turns allowed)
5. When done, create `/tmp/nanochat_continue` to resume training

**Example Flow:**
```
Step 74250: Training pauses (understanding check)
  → Model: "I've been learning about physics concepts..."
  → You write to training_response.txt: "What physics term are you learning about?"
  → Model responds
  → You write again: "That's interesting! Can you tell me more?"
  → Model responds
  → You create /tmp/nanochat_continue
  → Training resumes from step 74250
```

**Key Points:**
- ✅ Training **pauses** (doesn't stop) - process stays alive
- ✅ **Unlimited conversation turns** - can chat as long as you want
- ✅ **State preserved** - resumes from exact same step
- ✅ **Model can request pauses** - via `[brb:...]` commands
- ✅ **No timeout** - waits indefinitely for your response

### 1. Positive-Based Training Philosophy ✅

**Core Principle:** "Add good examples, observe and understand, don't suppress or punish"

**What This Means:**
- ✅ **Understanding Module**: Observation-only ("observe and ask questions, don't intervene")
  - Extracts activations (read-only)
  - Asks questions about learning patterns (analysis only)
  - Logs understanding insights (data collection)
  - Does NOT modify training, suppress features, or add penalties

- ✅ **CoT Examples**: Added as positive demonstrations (few-shot examples)
  - Shows model high-quality reasoning examples
  - Guides through positive examples, not punishment
  - Falls back to random examples if CoT examples aren't available

- ✅ **Pre/Post Reasoning**: Understanding-focused, not correction-focused
  - Pre-selection: "Think through this step by step" (guidance)
  - Post-selection: "Explain why you chose this" (understanding)
  - Includes reassurance: "It's okay to get it wrong—we can always try again"

- ✅ **Training Parameters**: Standard gradient-based learning
  - `matrix_lr=0.015` (standard learning rate)
  - `grad_clip=1.0` (prevents instability, not punishment)
  - No penalty terms in loss
  - No feature suppression
  - No forced corrections

**What We DON'T Do:**
- ❌ Suppress features or activations
- ❌ Add penalty terms to loss
- ❌ Force corrections or remove data
- ❌ Punish the model for wrong answers
- ❌ Intervene in training flow

**This is positive reinforcement training:**
- Add good examples (complete physics data, CoT demonstrations)
- Observe and understand (understanding module, reasoning analysis)
- Guide gently (CoT few-shot examples, reassurance in prompts)
- Set up for success (complete dataset, quality filtering)

### 1. Complete Physics Dataset ✅

**Location:** `.cache-nanochat/linear_data/physics_complete`  
**Files:** 8,586 (filtered from 9,477 original files)  
**Coverage:** 90.6% of original files matched expanded keywords

**Expanded Keywords Include:**
- Newton's laws: `action`, `reaction`, `friction`, `equilibrium`
- Thermodynamics: `adiabatic`, `compression`, `temperature`, `work`
- Electromagnetism: `magnetic field`, `electric field`, `induction`, `Faraday`
- Energy: `conservation`, `transformation`, `kinetic energy`, `potential energy`
- Quantum/Relativity: `duality`, `classical`, `relativity`
- Plus 60+ additional physics concepts

**Top Matched Keywords:**
- `work` (5,398 matches) - was missing!
- `energy` (5,204 matches)
- `force` (4,153 matches)
- `action` (3,120 matches) - was missing!
- `electric` (3,140 matches) - was missing!
- `temperature` (2,256 matches) - was missing!

### 2. Pre/Post Reasoning ✅

**Status:** Already enabled in `core_eval.py`

**How It Works:**
- **Pre-selection reasoning**: Generated BEFORE selecting an answer (Chain-of-Thought)
  - Prompts model to think through the question step-by-step
  - Max tokens: 1000
  - Includes reassurance: "It's okay to get it wrong—we can always try again"
  
- **Post-selection reasoning**: Generated AFTER selecting an answer (Justification)
  - Explains why the selected answer was chosen
  - Max tokens: 1000
  - Includes benchmark context and reassurance

**When Enabled:**
- Automatically enabled when `max_per_task > 0` (training uses 500)
- Requires `return_details=True` and `engine` to be provided
- Both conditions are met in `base_eval.py` during training

**Verification:**
```python
# In base_eval.py line 167:
eval_result = evaluate_task(model, tokenizer, data, device, task_meta, 
                            return_details=True, engine=engine, task_name=label)
```

### 3. CoT-Enhanced Few-Shot Examples ✅

**Status:** Implemented and ready

**What It Does:**
- Extracts high-quality Chain-of-Thought examples from previous benchmark runs
- Uses them as few-shot examples during evaluation
- Falls back to random examples if CoT examples aren't available

**CoT Examples Prepared:**
- **Step 74000:** 311 high-quality CoT examples extracted
- **Coverage:** 8 benchmarks (arc_easy, arc_challenge, piqa, etc.)
- **Quality:** Average confidence 0.88-0.98, coherence 0.50-0.95

**How It Works:**
1. `prepare_cot_fewshot_examples.py` extracts CoT examples from benchmark reasoning files
2. Examples saved to `.cache-nanochat/cot_fewshot_examples_step_74000.json`
3. `core_eval.py` automatically loads and uses CoT examples when available
4. Falls back to random examples if CoT examples aren't found

**Implementation:**
- Modified `evaluate_example()` in `core_eval.py` to prefer CoT examples
- Added `_load_cot_fewshot_examples()` function to load CoT examples
- Examples are cached per process for efficiency

---

## Training Scripts

### 1. Linear Passes (3x)

**Script:** `scripts/start_physics_complete_training.sh`

**Usage:**
```bash
# Pass 1: Steps 74000 → 76000
./scripts/start_physics_complete_training.sh 74000

# Pass 2: Steps 76000 → 78000
./scripts/start_physics_complete_training.sh 76000

# Pass 3: Steps 78000 → 80000
./scripts/start_physics_complete_training.sh 78000
```

**Configuration:**
- Data: `.cache-nanochat/linear_data/physics_complete`
- Benchmarks: `piqa,arc_easy,arc_challenge` (physics-focused)
- Iterations: 2000 steps per pass
- Reasoning: Pre + Post enabled (1000 tokens each)
- Few-shot: CoT examples preferred when available

### 2. Fragmented Pass (1x)

**Script:** `scripts/start_physics_complete_fragmented.sh`

**Usage:**
```bash
# Pass 4: Steps 80000 → 82000
./scripts/start_physics_complete_fragmented.sh 80000
```

**Configuration:**
- Data: `.cache-nanochat/filtered_data/communication_physics_fiction` (fragmented)
- Benchmarks: `piqa,arc_easy,arc_challenge` (physics-focused)
- Iterations: 2000 steps
- Reasoning: Pre + Post enabled (1000 tokens each)
- Few-shot: CoT examples preferred when available

---

## Verification Checklist

Before starting training, verify:

- [x] Complete physics dataset created (8,586 files)
- [x] Pre-selection reasoning implemented in `core_eval.py`
- [x] Post-selection reasoning implemented in `core_eval.py`
- [x] CoT few-shot examples prepared (311 examples from step 74000)
- [x] CoT loading function added to `core_eval.py`
- [x] Training scripts created
- [ ] Ready to start Pass 1

---

## Expected Improvements

### Mastery Test Targets

**Current (Step 74000):**
- Overall: 58.11%
- Foundational: 60.95%
- Application: 63.75%
- Integration: 51.10%
- Reasoning: 55.71%

**Target (After Complete Training):**
- Overall: **85%+** (mastery threshold)
- Foundational: **80%+** (target: 80%)
- Application: **75%+** (target: 75%)
- Integration: **70%+** (target: 70%)
- Reasoning: **75%+** (target: 75%)

### Key Improvements Expected

1. **Newton's Laws**: Should improve from 35.59% → 70%+
   - Now has `action` and `reaction` keywords (3,120 matches)
   
2. **Electromagnetism**: Should improve from 86.25% → 90%+
   - Now has `induction`, `Faraday`, `magnetic field`, `electric field`
   
3. **Thermodynamics**: Should improve from 52.23% → 75%+
   - Now has `adiabatic`, `compression`, `temperature`, `work`
   
4. **Integration**: Should improve from 51.10% → 70%+
   - More complete concept coverage enables better integration

---

## Monitoring During Training

### What to Watch

1. **Benchmark Accuracy**: Should improve across PIQA, ARC Easy, ARC Challenge
2. **Reasoning Quality**: 
   - Chain-of-Thought percentage (target: 90%+)
   - Reasoning coherence (target: 70%+)
3. **Training Metrics**:
   - Loss trends (should decrease in linear passes)
   - Gradient norms (should stabilize)
4. **Model Communication**: Check-ins during pauses

### Key Files to Monitor

- **Training Log:** `.cache-nanochat/logs/physics_complete_*.log`
- **Benchmark Reasoning:** `.cache-nanochat/benchmark_reasoning/*_answers_step_*.json`
- **Mastery Tests:** `.cache-nanochat/physics_mastery_step_*.json`

---

## Next Steps

1. **Start Pass 1 (Linear):**
   ```bash
   ./scripts/start_physics_complete_training.sh 74000
   ```

2. **After Pass 1 Completes (Step 76000):**
   - Run mastery test: `python scripts/evaluate_concept_mastery.py physics --step 76000`
   - Compare to baseline (58.11%)
   - Start Pass 2 if improvement is seen

3. **After Pass 3 Completes (Step 80000):**
   - Run mastery test: `python scripts/evaluate_concept_mastery.py physics --step 80000`
   - Start fragmented pass

4. **After Fragmented Pass (Step 82000):**
   - Run final mastery test: `python scripts/evaluate_concept_mastery.py physics --step 82000`
   - Compare to all previous tests
   - Validate improvement with complete dataset

---

## Summary

✅ **Complete physics dataset** with all mastery test concepts  
✅ **Pre/post reasoning** enabled (1000 tokens each)  
✅ **CoT-enhanced few-shot** examples prepared (311 examples)  
✅ **Training scripts** ready for 3x linear + 1x fragmented passes  

**Ready to start training!**

---

**Setup Date:** January 23, 2025  
**Status:** Complete - Ready to Train

