# Benchmark Comparison Guide - December 12, 2025

## Current Status

**Last Training Run:** Steps 5420 → 7020 (1,600 steps)

**Available Checkpoints:**
- Step 7020 (Dec 12, 10:48) - **Current/Last run**
- Step 7000 (Dec 12, 10:38)
- Step 6800 (Dec 12, 10:08)
- Step 5420 (Dec 12, 06:45) - **Prior run (where last run started from)**

**Previous Benchmark Results (from docs/plans/NEXT_TRAINING_RUN_PLAN.md):**
- Step 2000 (Dec 7) - **BENCHMARKED**
  - ARC-Easy: 25.21% (599/2376)
  - ARC-Challenge: 26.19% (307/1172)
  - MMLU: 24.86% (3491/14042)
  - GSM8K: 0.00% (0/1319)
  - HumanEval: 0.00% (0/164)
  - SpellingBee: 0.00% (0/256)

## Running Benchmarks

### Option 1: Run CORE Benchmark (base_eval.py)

**For Step 7020 (current):**
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# The script loads the latest checkpoint by default
# To specify a step, you may need to modify the checkpoint directory or use environment variables
python -m scripts.base_eval
```

**Note:** `base_eval.py` currently loads the latest checkpoint. To benchmark a specific step, you may need to:
1. Temporarily move other checkpoints, or
2. Modify the script to accept a `--step` argument

**Output:** Results saved to `base_eval/base_model_<step>.csv`

### Option 2: Run Chat Evaluation (chat_eval.py)

**For Step 7020:**
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 7020
```

**For Step 5420 (prior):**
```bash
python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 5420
```

## Comparison Points

### Recommended Comparison
1. **Step 7020** (current) vs **Step 5420** (prior run start)
   - Shows improvement from the last 1,600 steps
   - Direct comparison of the training run

2. **Step 7020** (current) vs **Step 2000** (last benchmarked)
   - Shows overall progress from earlier training
   - Has existing benchmark data for comparison

## Exploration Server

**Status:** Starting (may need tokenizer fix)

**URL:** http://localhost:8001

**To check if ready:**
```bash
curl http://localhost:8001/health
```

**To view logs:**
```bash
tail -f /tmp/exploration_server.log
```

**Note:** The server is trying to load step 7020. If there's a tokenizer issue, it may need the tokenizer.json file (the tokenizer was migrated from pickle format).

## Next Steps

1. **Fix tokenizer issue** (if needed) - ensure tokenizer.json exists
2. **Run benchmarks** on step 7020
3. **Run benchmarks** on step 5420 (or use step 2000 results if available)
4. **Compare results** and document improvements
5. **Chat with model** via exploration server once it's ready

---

**Date:** December 12, 2025  
**Last Updated:** After training run 5420→7020
