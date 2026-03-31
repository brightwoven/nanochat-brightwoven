#!/usr/bin/env python3
"""
Detailed diagnostic to understand exactly what's happening with the freeze.
"""
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import torch
import time
import sys
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor

print("="*70)
print("DETAILED FREEZE DIAGNOSIS")
print("="*70)

# Test exact scenario from base_train.py
print("\n[SETUP] Replicating exact base_train.py scenario")
print("-" * 70)

config = GPTConfig(sequence_len=512, vocab_size=65536, n_layer=4, n_head=4, n_kv_head=4, n_embd=256)
device = torch.device("cuda")

# Step 1: Create model (like base_train.py)
print("\n1. Creating model...")
model = GPT(config).to(device)
model.init_weights()
print(f"   ✅ Model created on {device}")

# Step 2: Save orig_model BEFORE compile
print("\n2. Saving orig_model reference...")
orig_model = model
print(f"   ✅ orig_model = model (same object: {id(orig_model) == id(model)})")

# Step 3: Check for hooks BEFORE compile
print("\n3. Checking for hooks on model BEFORE compile...")
hooks_before = {}
for layer_idx, block in enumerate(model.transformer.h):
    if hasattr(block, '_forward_hooks') and len(block._forward_hooks) > 0:
        hooks_before[layer_idx] = list(block._forward_hooks.keys())
        print(f"   ⚠️  Layer {layer_idx} has {len(block._forward_hooks)} hooks: {list(block._forward_hooks.keys())}")
    else:
        hooks_before[layer_idx] = []
print(f"   ✅ No hooks found before compile")

# Step 4: Create understanding monitor (like base_train.py does)
print("\n4. Creating UnderstandingMonitor on orig_model...")
monitor = UnderstandingMonitor(orig_model, layer_indices=[0, 2], enabled=True)
monitor.start_monitoring()
print(f"   ✅ Monitor created")

# Step 5: Check for hooks AFTER monitor creation, BEFORE compile
print("\n5. Checking for hooks on model AFTER monitor creation, BEFORE compile...")
hooks_after_monitor = {}
for layer_idx, block in enumerate(model.transformer.h):
    if hasattr(block, '_forward_hooks') and len(block._forward_hooks) > 0:
        hooks_after_monitor[layer_idx] = list(block._forward_hooks.keys())
        print(f"   ⚠️  Layer {layer_idx} has {len(block._forward_hooks)} hooks: {list(block._forward_hooks.keys())}")
    else:
        hooks_after_monitor[layer_idx] = []
if any(hooks_after_monitor.values()):
    print(f"   ❌ HOOKS FOUND! This is the problem!")
else:
    print(f"   ✅ No hooks found (good)")

# Step 6: Compile model (like base_train.py does)
print("\n6. Compiling model with torch.compile()...")
print("   This is where the warning appears...")
start_compile = time.time()
model_compiled = torch.compile(model, dynamic=False)
compile_time = time.time() - start_compile
print(f"   ✅ Compilation setup: {compile_time:.3f}s")

# Step 7: Check if model and orig_model are still the same object
print("\n7. Checking object references...")
print(f"   model id: {id(model)}")
print(f"   model_compiled id: {id(model_compiled)}")
print(f"   orig_model id: {id(orig_model)}")
print(f"   model == orig_model: {model is orig_model}")
print(f"   model_compiled == model: {model_compiled is model}")

# Step 8: First forward pass (compilation happens here)
print("\n8. First forward pass (actual compilation)...")
dummy_batch = torch.randint(0, 65536, (2, 512), device=device)
start = time.time()
try:
    with torch.cuda.amp.autocast(dtype=torch.bfloat16):
        loss = model_compiled(dummy_batch, dummy_batch)
    elapsed = time.time() - start
    print(f"   ✅ First forward pass: {elapsed:.3f}s")
    print(f"   Loss: {loss.item():.4f}")
    if elapsed > 10:
        print(f"   ⚠️  Took longer than 10s - might indicate compilation issues")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 9: Check hooks on compiled model
print("\n9. Checking for hooks on compiled model...")
# Note: compiled model might not expose hooks the same way
try:
    if hasattr(model_compiled, '_orig_mod'):
        # torch.compile wraps the model
        inner_model = model_compiled._orig_mod
        print(f"   Checking inner model (_orig_mod)...")
        for layer_idx, block in enumerate(inner_model.transformer.h):
            if hasattr(block, '_forward_hooks') and len(block._forward_hooks) > 0:
                print(f"   ⚠️  Layer {layer_idx} has {len(block._forward_hooks)} hooks")
except Exception as e:
    print(f"   Could not check compiled model hooks: {e}")

# Step 10: Test understanding check
print("\n10. Testing understanding check...")
start = time.time()
try:
    understanding = monitor.ask_questions(step=1, batch=dummy_batch[:1], loss=11.0)
    elapsed = time.time() - start
    print(f"   ✅ Understanding check: {elapsed:.3f}s")
    print(f"   Status: {understanding.get('is_progressing_well', {}).get('details', {}).get('status', 'unknown')}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Step 11: Second forward pass
print("\n11. Second forward pass (should be fast)...")
start = time.time()
try:
    with torch.cuda.amp.autocast(dtype=torch.bfloat16):
        loss2 = model_compiled(dummy_batch, dummy_batch)
    elapsed = time.time() - start
    print(f"   ✅ Second forward pass: {elapsed:.3f}s")
    if elapsed > 1.0:
        print(f"   ⚠️  Still slow - might be recompiling")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*70)
print("DIAGNOSIS SUMMARY")
print("="*70)
print(f"Hooks before monitor: {any(hooks_before.values())}")
print(f"Hooks after monitor: {any(hooks_after_monitor.values())}")
print(f"Model == orig_model: {model is orig_model}")
print("\nKey Questions:")
print("1. Are hooks being registered despite our fix?")
print("2. Is model and orig_model the same object (causing hook visibility)?")
print("3. Is torch.compile seeing hooks even though we don't register them?")

