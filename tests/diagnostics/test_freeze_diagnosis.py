#!/usr/bin/env python3
"""
Diagnostic script to isolate the freeze issue with understanding module.
Tests different scenarios to identify the root cause.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
import time
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor

print("="*60)
print("FREEZE DIAGNOSIS: Understanding Module")
print("="*60)

# Test 1: Model without hooks, without compile
print("\n[TEST 1] Model without hooks, without compile")
print("-" * 60)
config = GPTConfig(sequence_len=128, vocab_size=1000, n_layer=4, n_head=4, n_kv_head=4, n_embd=128)
model1 = GPT(config).cuda()
dummy_batch = torch.randint(0, 1000, (2, 32)).cuda()
start = time.time()
with torch.no_grad():
    _ = model1(dummy_batch)
elapsed = time.time() - start
print(f"✅ Forward pass: {elapsed:.3f}s")

# Test 2: Model with hooks, without compile
print("\n[TEST 2] Model with hooks, without compile")
print("-" * 60)
model2 = GPT(config).cuda()
monitor2 = UnderstandingMonitor(model2, layer_indices=[0, 2], enabled=True)
monitor2.start_monitoring()
start = time.time()
with torch.no_grad():
    activations = monitor2.extract_activations(dummy_batch)
elapsed = time.time() - start
print(f"✅ Forward pass with hooks: {elapsed:.3f}s")
print(f"   Activations extracted: {list(activations.keys())}")

# Test 3: Model with compile, without hooks
print("\n[TEST 3] Model with compile, without hooks")
print("-" * 60)
model3 = GPT(config).cuda()
model3_compiled = torch.compile(model3, dynamic=False)
print("   Compiling model (first forward pass)...")
start = time.time()
with torch.no_grad():
    _ = model3_compiled(dummy_batch)
elapsed = time.time() - start
print(f"✅ First compiled forward: {elapsed:.3f}s")
print("   Second forward pass...")
start = time.time()
with torch.no_grad():
    _ = model3_compiled(dummy_batch)
elapsed = time.time() - start
print(f"✅ Second compiled forward: {elapsed:.3f}s")

# Test 4: Model with compile, hooks registered BEFORE compile
print("\n[TEST 4] Model with compile, hooks registered BEFORE compile")
print("-" * 60)
print("   This is the problematic scenario...")
model4 = GPT(config).cuda()
monitor4 = UnderstandingMonitor(model4, layer_indices=[0, 2], enabled=True)
monitor4.start_monitoring()
print("   Hooks registered on uncompiled model")
print("   Now compiling...")
model4_compiled = torch.compile(model4, dynamic=False)
print("   First forward pass (compilation)...")
start = time.time()
try:
    with torch.no_grad():
        _ = model4_compiled(dummy_batch)
    elapsed = time.time() - start
    print(f"✅ First compiled forward: {elapsed:.3f}s")
    if elapsed > 10:
        print("   ⚠️  Took longer than 10s - might be stuck!")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Model with compile, hooks registered AFTER compile
print("\n[TEST 5] Model with compile, hooks registered AFTER compile")
print("-" * 60)
model5 = GPT(config).cuda()
model5_compiled = torch.compile(model5, dynamic=False)
print("   Compiling first...")
with torch.no_grad():
    _ = model5_compiled(dummy_batch)
print("   Now registering hooks on uncompiled model...")
monitor5 = UnderstandingMonitor(model5, layer_indices=[0, 2], enabled=True)
monitor5.start_monitoring()
print("   Testing extract_activations on uncompiled model...")
start = time.time()
with torch.no_grad():
    activations = monitor5.extract_activations(dummy_batch)
elapsed = time.time() - start
print(f"✅ Extract activations: {elapsed:.3f}s")
print(f"   Activations extracted: {list(activations.keys())}")

# Test 6: Check if hooks on orig_model affect compiled model
print("\n[TEST 6] Check if hooks on orig_model affect compiled model")
print("-" * 60)
model6 = GPT(config).cuda()
orig_model6 = model6
model6_compiled = torch.compile(model6, dynamic=False)
print("   Compiled model created")
monitor6 = UnderstandingMonitor(orig_model6, layer_indices=[0, 2], enabled=True)
monitor6.start_monitoring()
print("   Hooks registered on orig_model (uncompiled)")
print("   Testing compiled model forward...")
start = time.time()
with torch.no_grad():
    _ = model6_compiled(dummy_batch)
elapsed = time.time() - start
print(f"✅ Compiled forward: {elapsed:.3f}s")
print("   Testing extract_activations on orig_model...")
start = time.time()
with torch.no_grad():
    activations = monitor6.extract_activations(dummy_batch)
elapsed = time.time() - start
print(f"✅ Extract activations: {elapsed:.3f}s")

print("\n" + "="*60)
print("DIAGNOSIS COMPLETE")
print("="*60)
print("\nKey Questions:")
print("1. Does Test 4 freeze? (hooks before compile)")
print("2. Does Test 5 work? (hooks after compile)")
print("3. Does Test 6 work? (hooks on orig_model, compiled separate)")

