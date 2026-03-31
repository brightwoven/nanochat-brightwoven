# Understanding Integration Guide

## What We Built

A simple **understanding/monitoring system** that:
- ✅ Observes what the model is learning (doesn't control)
- ✅ Asks questions about training (investigates, doesn't assume)
- ✅ Logs understanding (records what we learn, not what we do)
- ✅ Aligns with positive training philosophy

## Philosophy

**This is observation-only:**
- We understand what's happening
- We ask questions
- We don't intervene (yet)
- We set up for future gentle guidance

**Like dog training:**
- Watch the dog learn
- Understand what's working
- Notice patterns
- Guide later (gently)

---

## How to Use

### Option 1: Simple Integration (Recommended for First Time)

Add to `base_train.py` training loop:

```python
# At the top, import the monitor
from nanochat.understanding import UnderstandingMonitor

# After model initialization, create monitor
if use_understanding:  # Add this flag
    monitor = UnderstandingMonitor(
        model=orig_model,  # Use orig_model (not compiled)
        layer_indices=[0, len(model.transformer.h)//2, len(model.transformer.h)-1],  # Monitor a few layers
        enabled=True
    )
    monitor.start_monitoring()
else:
    monitor = None

# In training loop, add understanding checks
if monitor and step % understanding_every == 0:  # Every N steps
    # Get a sample batch
    sample_batch = x[:1]  # Just one example
    
    # Ask questions (understand what's happening)
    understanding = monitor.ask_questions(
        step=step,
        batch=sample_batch,
        loss=float(train_loss.item())
    )
    
    # Log understanding (record what we learned)
    if master_process:  # Only on main process
        monitor.log_understanding(step, understanding, verbose=True)
```

### Option 2: Standalone Script (Test First)

Create a test script to see how it works:

```python
# test_understanding.py
import torch
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor

# Create a tiny model
config = GPTConfig(
    sequence_len=128,
    vocab_size=1000,
    n_layer=4,
    n_head=4,
    n_embd=128
)
model = GPT(config)
model.eval()

# Create monitor
monitor = UnderstandingMonitor(
    model=model,
    layer_indices=[0, 2, 3],  # Monitor layers 0, 2, 3
    enabled=True
)
monitor.start_monitoring()

# Test with dummy batch
dummy_batch = torch.randint(0, 1000, (2, 32))  # batch_size=2, seq_len=32

# Ask questions
understanding = monitor.ask_questions(
    step=0,
    batch=dummy_batch,
    loss=2.5
)

# Log understanding
monitor.log_understanding(0, understanding, verbose=True)

# Cleanup
monitor.cleanup()
```

---

## Integration into base_train.py

### Step 1: Add Configuration Flags

Add these to the config section (around line 60):

```python
# Understanding/Monitoring
use_understanding = False  # Enable understanding monitoring
understanding_every = 100  # Check understanding every N steps
understanding_layers = None  # Which layers to monitor (None = all)
```

### Step 2: Import and Initialize

After model initialization (around line 135):

```python
# Understanding monitor (optional)
from nanochat.understanding import UnderstandingMonitor
if use_understanding:
    # Determine which layers to monitor
    if understanding_layers is None:
        # Monitor first, middle, last layers
        num_layers = len(orig_model.transformer.h)
        understanding_layers = [0, num_layers//2, num_layers-1]
    
    monitor = UnderstandingMonitor(
        model=orig_model,  # Use uncompiled model
        layer_indices=understanding_layers,
        enabled=True
    )
    monitor.start_monitoring()
    print0(f"Understanding monitor enabled: monitoring layers {understanding_layers}")
else:
    monitor = None
```

### Step 3: Add to Training Loop

In the training loop (around line 300, after gradient step):

```python
# Understanding check (observe and ask questions)
if monitor and step % understanding_every == 0:
    # Use a small sample batch
    sample_batch = x[:min(1, x.size(0))]  # Just 1 example
    
    # Ask questions (understand what's happening)
    understanding = monitor.ask_questions(
        step=step,
        batch=sample_batch,
        loss=float(train_loss.item())
    )
    
    # Log understanding (only on master process)
    if master_process:
        monitor.log_understanding(step, understanding, verbose=True)
```

### Step 4: Cleanup

At the end of training (before break):

```python
# Cleanup understanding monitor
if monitor:
    monitor.cleanup()
```

---

## What You'll See

When understanding monitoring is enabled, you'll see output like:

```
============================================================
Step 100: Understanding What's Happening
============================================================
Q: What is the model learning?
A: Model shows balanced learning pattern
   Details: {'layer_activity': {...}, 'learning_pattern': 'balanced'}

Q: Is learning progressing well?
A: Training appears healthy
   - Loss is decreasing (good!)
   - Activation norms are stable

Q: Are there any concerns?
A: No immediate concerns
   Details: {'concerns': [], 'count': 0}

============================================================
```

---

## Philosophy in Action

**What this does:**
- ✅ Observes activations (understand what's happening)
- ✅ Asks questions (investigate, don't assume)
- ✅ Logs understanding (record what we learn)
- ✅ Doesn't intervene (just observe)

**What this doesn't do:**
- ❌ Doesn't modify training
- ❌ Doesn't suppress features
- ❌ Doesn't force corrections
- ❌ Doesn't punish model

**This sets up for:**
- Future gentle guidance (when we understand what's needed)
- Bias detection (when we add SAEs)
- Positive reinforcement (when we add counter-examples)

---

## Next Steps

1. **Test it first** (Option 2 above)
   - See how it works
   - Understand the output
   - Get comfortable

2. **Integrate into training** (Option 1 above)
   - Add to base_train.py
   - Run with `--use_understanding=True`
   - See understanding during training

3. **Iterate**
   - Adjust `understanding_every` (how often to check)
   - Adjust `understanding_layers` (which layers to monitor)
   - Add more questions (customize)

4. **Build on it**
   - Add SAE integration (observe/read features)
   - Add bias detection (ask about bias)
   - Add gentle mitigation (when ready)

---

## Command Line Usage

After integration, you can use it like:

```bash
# Train with understanding monitoring
python -m scripts.base_train \
    --depth=4 \
    --max_seq_len=1024 \
    --device_batch_size=1 \
    --total_batch_size=1024 \
    --num_iterations=50 \
    --use_understanding=True \
    --understanding_every=50 \
    --understanding_layers="[0,2,3]"
```

Or disable it:

```bash
# Train without understanding (default)
python -m scripts.base_train \
    --depth=4 \
    --max_seq_len=1024 \
    --device_batch_size=1 \
    --total_batch_size=1024 \
    --num_iterations=50
```

---

## Questions?

This is a foundation for understanding. As you train, you'll see:
- What the model is learning
- How learning is progressing
- Any concerns that arise
- Patterns in activations

All without intervening - just understanding!

