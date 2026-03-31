#!/usr/bin/env python3
"""
Diagnostic: Test what happens at the very first step of training
when understanding module is enabled.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
import time
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor
from nanochat.dataloader import tokenizing_distributed_data_loader

print("="*60)
print("FIRST STEP DIAGNOSIS")
print("="*60)

# Setup exactly like base_train.py
config = GPTConfig(sequence_len=512, vocab_size=65536, n_layer=4, n_head=4, n_kv_head=4, n_embd=256)
device = torch.device("cuda")

# Create model
model = GPT(config).to(device)
model.init_weights()

# Save orig_model BEFORE compile
orig_model = model
print("✅ Model created")

# Compile model
print("Compiling model...")
model = torch.compile(model, dynamic=False)
print("✅ Model compiled")

# Create understanding monitor (like base_train.py does)
print("Creating understanding monitor...")
monitor = UnderstandingMonitor(orig_model, layer_indices=[0, 2], enabled=True)
monitor.start_monitoring()
print("✅ Monitor created with hooks")

# Get data
print("\nLoading first batch...")
train_loader = tokenizing_distributed_data_loader(
    B=2, T=512, split="train", device=device
)
x, y = next(train_loader)
print(f"✅ Batch loaded: {x.shape}")

# Test: First forward pass (this is where compilation happens)
print("\n[TEST] First forward pass (compilation phase)...")
print("-" * 60)
model.train()
start = time.time()
try:
    with torch.cuda.amp.autocast(dtype=torch.bfloat16):
        loss = model(x, y)
    elapsed = time.time() - start
    print(f"✅ First forward pass completed: {elapsed:.3f}s")
    print(f"   Loss: {loss.item():.4f}")
except Exception as e:
    print(f"❌ Error during first forward: {e}")
    import traceback
    traceback.print_exc()

# Test: Understanding check at step 0 (even though we skip it, let's test)
print("\n[TEST] Understanding check at step 0...")
print("-" * 60)
print("   (This is what we're skipping, but let's see what happens)")
start = time.time()
try:
    sample_batch = x[:1].clone().detach()
    understanding = monitor.ask_questions(step=0, batch=sample_batch, loss=float(loss.item()))
    elapsed = time.time() - start
    print(f"✅ Understanding check completed: {elapsed:.3f}s")
except Exception as e:
    print(f"❌ Error during understanding check: {e}")
    import traceback
    traceback.print_exc()

# Test: Second forward pass
print("\n[TEST] Second forward pass...")
print("-" * 60)
x2, y2 = next(train_loader)
start = time.time()
try:
    with torch.cuda.amp.autocast(dtype=torch.bfloat16):
        loss2 = model(x2, y2)
    elapsed = time.time() - start
    print(f"✅ Second forward pass completed: {elapsed:.3f}s")
    print(f"   Loss: {loss2.item():.4f}")
except Exception as e:
    print(f"❌ Error during second forward: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("DIAGNOSIS COMPLETE")
print("="*60)
print("\nKey Findings:")
print("- If first forward pass freezes: compilation issue with hooks present")
print("- If understanding check freezes: extract_activations issue")
print("- If second forward pass freezes: ongoing recompilation issue")

