# CPU Training Setup - What We're About to Do

## The Parameters (Intuitive Explanation)

**What we're training:**
- **Depth = 4**: Tiny model (4 layers)
  - Intuitive: Like a 4-story building (small, fast to build)
  - Technical: 4 transformer blocks
  - Why: CPU can handle this, good for learning

**Training settings:**
- **max_seq_len = 1024**: Context of 1024 tokens
  - Intuitive: Model sees ~750 words at once
  - Technical: Maximum sequence length
  - Why: Smaller = less memory needed

- **device_batch_size = 1**: One sequence at a time
  - Intuitive: Process one sentence at a time
  - Technical: Batch size per device
  - Why: CPU memory is limited

- **total_batch_size = 1024**: Effective batch of 1024 tokens
  - Intuitive: Accumulate learning across 1024 tokens before updating
  - Technical: Gradient accumulation
  - Why: Simulates larger batch without memory

- **num_iterations = 50**: Only 50 training steps
  - Intuitive: Quick test run (won't learn much, but you'll see the process)
  - Technical: Number of optimization steps
  - Why: Fast, just to see it work

**Evaluation:**
- **eval_every = 50**: Check progress every 50 steps
- **sample_every = 50**: Generate sample text every 50 steps
- **core_metric_every = 50**: Run benchmarks every 50 steps

## What Will Happen

1. **Model creation**: Build a tiny 4-layer model
2. **Data loading**: Load training data
3. **Training loop**: 50 steps of learning
4. **Evaluation**: Test the model
5. **Samples**: See what it generates

**Expected time**: A few minutes on CPU (vs hours for real training)

**Expected results**: 
- Model will be terrible (only 50 steps!)
- But you'll see the process
- Loss will decrease slightly
- Generated text will be mostly gibberish

This is just to **see how it works**, not to train a good model!

