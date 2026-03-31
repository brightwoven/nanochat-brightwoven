#!/usr/bin/env python3
"""
Test if training actually progresses or truly freezes.
This will run actual training steps and show progress.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
import time
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor
from nanochat.dataloader import tokenizing_distributed_data_loader
from nanochat.adamw import DistAdamW
from nanochat.muon import DistMuon

print("="*70)
print("ACTUAL TRAINING PROGRESS TEST")
print("="*70)

# Setup exactly like base_train.py
config = GPTConfig(sequence_len=512, vocab_size=65536, n_layer=4, n_head=4, n_kv_head=4, n_embd=256)
device = torch.device("cuda")

# Create model
model = GPT(config).to(device)
model.init_weights()
orig_model = model
model = torch.compile(model, dynamic=False)

# Setup optimizers
optimizers = model.setup_optimizers(unembedding_lr=0.004, embedding_lr=0.2, matrix_lr=0.02, weight_decay=0.0)
adamw_optimizer, muon_optimizer = optimizers

# Create understanding monitor
monitor = UnderstandingMonitor(orig_model, layer_indices=[0, 2], enabled=True)
monitor.start_monitoring()

# Get data
print("\nLoading data...")
train_loader = tokenizing_distributed_data_loader(B=2, T=512, split="train", device=device)
x, y = next(train_loader)
print(f"✅ Data loaded: {x.shape}")

# Simulate training with understanding checks
print("\n" + "="*70)
print("TRAINING SIMULATION")
print("="*70)

autocast_ctx = torch.amp.autocast(device_type="cuda", dtype=torch.bfloat16)

for step in range(10):
    print(f"\n[Step {step}]")
    
    # Training forward/backward
    print("  Training step...")
    step_start = time.time()
    
    model.train()
    with autocast_ctx:
        loss = model(x, y)
    
    loss.backward()
    
    # Step optimizers
    for opt in optimizers:
        opt.step()
    model.zero_grad(set_to_none=True)
    
    step_time = time.time() - step_start
    print(f"    ✅ Loss: {loss.item():.4f}, Time: {step_time:.3f}s")
    
    # Understanding check (every 3 steps, skip step 0)
    if step > 0 and step % 3 == 0:
        print("  Understanding check...")
        check_start = time.time()
        try:
            sample_batch = x[:1].clone().detach()
            understanding = monitor.ask_questions(
                step=step,
                batch=sample_batch,
                loss=float(loss.item())
            )
            check_time = time.time() - check_start
            status = understanding.get('is_progressing_well', {}).get('details', {}).get('status', 'unknown')
            print(f"    ✅ Check complete: {check_time:.3f}s, Status: {status}")
        except Exception as e:
            print(f"    ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            break
    
    # Get next batch
    x, y = next(train_loader)

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
print("If you see all steps complete, training works!")
print("If it hangs at a specific step, that's where the issue is.")

