#!/usr/bin/env python3
"""
Diagnostic: Test understanding module in a simulated training loop
to see where the freeze happens.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
import time
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor
from nanochat.dataloader import tokenizing_distributed_data_loader

print("="*60)
print("TRAINING LOOP DIAGNOSIS")
print("="*60)

# Setup
config = GPTConfig(sequence_len=512, vocab_size=65536, n_layer=4, n_head=4, n_kv_head=4, n_embd=256)
device = torch.device("cuda")

# Create model
model = GPT(config).to(device)
orig_model = model
model = torch.compile(model, dynamic=False)

# Create understanding monitor
monitor = UnderstandingMonitor(orig_model, layer_indices=[0, 2], enabled=True)
monitor.start_monitoring()

# Get data
print("\nLoading data...")
train_loader = tokenizing_distributed_data_loader(
    B=2, T=512, split="train", device=device
)
x, y = next(train_loader)
print(f"Batch shape: {x.shape}")

# Simulate training loop
print("\nSimulating training loop...")
print("-" * 60)

for step in range(5):
    print(f"\n[Step {step}]")
    
    # Training forward (compiled model)
    print("  Training forward (compiled)...")
    start = time.time()
    model.train()
    loss = model(x, y)
    elapsed = time.time() - start
    print(f"    ✅ Loss: {loss.item():.4f}, Time: {elapsed:.3f}s")
    
    # Understanding check (every 2 steps)
    if step % 2 == 0 and step > 0:  # Skip step 0
        print("  Understanding check...")
        start = time.time()
        try:
            understanding = monitor.ask_questions(
                step=step,
                batch=x[:1],
                loss=float(loss.item())
            )
            elapsed = time.time() - start
            print(f"    ✅ Understanding extracted: {elapsed:.3f}s")
            print(f"    Status: {understanding.get('is_progressing_well', {}).get('details', {}).get('status', 'unknown')}")
        except Exception as e:
            print(f"    ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            break

print("\n" + "="*60)
print("DIAGNOSIS COMPLETE")
print("="*60)

