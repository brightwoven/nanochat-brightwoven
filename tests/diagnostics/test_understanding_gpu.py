#!/usr/bin/env python3
"""
Quick test script to verify understanding module works with GPU training
without the full training pipeline overhead.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor
from nanochat.dataloader import tokenizing_distributed_data_loader

print("="*60)
print("Testing Understanding Module with GPU")
print("="*60)

# Create a small model
print("\n1. Creating model...")
config = GPTConfig(sequence_len=512, vocab_size=65536, n_layer=4, n_head=4, n_kv_head=4, n_embd=256)
model = GPT(config)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)
print(f"   Model on device: {device}")

# Create understanding monitor
print("\n2. Setting up understanding monitor...")
monitor = UnderstandingMonitor(
    model=model,
    layer_indices=[0, 2, 3],
    enabled=True
)
monitor.start_monitoring()
print("   Monitor ready")

# Get a small batch of data
print("\n3. Loading data...")
try:
    train_loader = tokenizing_distributed_data_loader(
        B=2,  # device_batch_size
        T=512,  # max_seq_len
        split="train",
        device=device
    )
    x, y = next(train_loader)
    print(f"   Batch shape: {x.shape}")
except Exception as e:
    print(f"   Error loading data: {e}")
    print("   Using dummy data instead...")
    x = torch.randint(0, 65536, (2, 512), device=device)
    y = torch.randint(0, 65536, (2, 512), device=device)

# Test understanding module
print("\n4. Testing understanding module...")
model.train()
with torch.no_grad():
    # Simulate a training step - model returns loss directly when given targets
    loss = model(x, y)
    if isinstance(loss, torch.Tensor):
        loss_value = loss.item()
    else:
        loss_value = float(loss)

print(f"   Loss: {loss.item():.4f}")

# Ask questions
understanding = monitor.ask_questions(
    step=0,
    batch=x[:1],  # Just one example
    loss=loss_value
)

# Log understanding
print("\n5. Understanding output:")
monitor.log_understanding(0, understanding, verbose=True)

# Cleanup
monitor.cleanup()
print("\n✅ Test completed successfully!")
print("="*60)

