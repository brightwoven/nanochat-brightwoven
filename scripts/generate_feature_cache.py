#!/usr/bin/env python3
"""
Generate feature_top_words.json cache for faster UI display.
Analyzes top features from each SAE layer and saves their top words.
"""

import os
import sys
import json
import torch
from collections import defaultdict
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nanochat.common import get_base_dir, autodetect_device_type
from nanochat.sae import load_sae
from nanochat.dataloader import tokenizing_distributed_data_loader
from nanochat.tokenizer import get_tokenizer
from nanochat.checkpoint_manager import load_model

def normalize_activations(x):
    """Normalize activations like SAE training."""
    return x / (x.norm(dim=-1, keepdim=True) + 1e-6)

def analyze_feature(model, sae, tokenizer, feature_id, layer_idx, device, num_samples=1000):
    """Analyze a single feature to find top words."""
    from contextlib import nullcontext
    
    device_type = "cuda" if device.type == "cuda" else "cpu"
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
    
    dataloader = tokenizing_distributed_data_loader(
        B=8,
        T=512,
        split="val",
        device=device
    )
    
    feature_token_scores = defaultdict(float)
    collected = 0
    
    model.eval()
    sae.eval()
    sae_device = next(sae.parameters()).device
    
    with torch.no_grad():
        for batch_idx, (x, y) in enumerate(dataloader):
            if collected >= num_samples:
                break
            
            with autocast_ctx:
                captured_activation = None
                
                def hook_fn(module, input, output):
                    nonlocal captured_activation
                    captured_activation = output[:, -1, :].detach().cpu()
                
                hook = model.transformer.h[layer_idx].register_forward_hook(hook_fn)
                _ = model(x, y)
                hook.remove()
                
                if captured_activation is not None:
                    act = captured_activation.to(sae_device, dtype=torch.float32)
                    act = normalize_activations(act)
                    _, features = sae(act)
                    
                    batch_size = features.size(0)
                    for i in range(batch_size):
                        if collected >= num_samples:
                            break
                        feat_value = features[i, feature_id].item()
                        if feat_value > 1e-6:
                            token_id = x[i, -1].item()
                            feature_token_scores[token_id] += feat_value
                        collected += 1
    
    # Get top tokens
    sorted_tokens = sorted(feature_token_scores.items(), key=lambda x: x[1], reverse=True)
    
    top_words = []
    for token_id, score in sorted_tokens[:10]:
        try:
            word = tokenizer.decode([token_id]).strip()
            if word and len(word) > 0:
                top_words.append([word, float(score)])
        except:
            continue
    
    return top_words

def main():
    print("=" * 60)
    print("Feature Cache Generator")
    print("=" * 60)
    
    base_dir = get_base_dir()
    device_type = autodetect_device_type()
    device = torch.device(device_type)
    
    print(f"Base dir: {base_dir}")
    print(f"Device: {device}")
    
    # Load tokenizer
    tokenizer = get_tokenizer()
    print(f"Tokenizer loaded")
    
    # Load model
    model_tag = "d12"
    print(f"Loading model (tag={model_tag})...")
    
    model, tokenizer, _ = load_model("base", device, phase="eval", model_tag=model_tag)
    model.eval()
    print("Model loaded")
    
    # Load SAEs
    sae_dir = os.path.join(base_dir, "sae_models", model_tag)
    sae_layers = [3, 6, 9, 11]
    saes = {}
    
    for layer in sae_layers:
        sae_path = os.path.join(sae_dir, f"layer_{layer}_sae.pt")
        if os.path.exists(sae_path):
            sae = load_sae(sae_path, input_dim=768, hidden_dim=6144, device=device)
            sae.eval()
            saes[layer] = sae
            print(f"Loaded SAE for layer {layer}")
    
    if not saes:
        print("No SAEs found!")
        return
    
    # Analyze top features from each layer
    all_feature_words = {}
    features_per_layer = 50  # Top 50 features per layer
    
    print(f"\nAnalyzing {features_per_layer} features per layer...")
    print("This will take ~15-30 minutes.\n")
    
    from contextlib import nullcontext
    
    for layer_idx, sae in saes.items():
        print(f"\n--- Layer {layer_idx} ---")
        
        # Get top features by running a few batches
        dataloader = tokenizing_distributed_data_loader(B=16, T=512, split="val", device=device)
        feature_magnitudes = defaultdict(float)
        
        device_type = "cuda" if device.type == "cuda" else "cpu"
        autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
        
        with torch.no_grad():
            for batch_idx, (x, y) in enumerate(dataloader):
                if batch_idx >= 10:
                    break
                
                captured_activation = None
                def hook_fn(module, input, output):
                    nonlocal captured_activation
                    captured_activation = output[:, -1, :].detach().cpu()
                
                hook = model.transformer.h[layer_idx].register_forward_hook(hook_fn)
                with autocast_ctx:
                    _ = model(x, y)
                hook.remove()
                
                if captured_activation is not None:
                    sae_device = next(sae.parameters()).device
                    act = captured_activation.to(sae_device, dtype=torch.float32)
                    act = normalize_activations(act)
                    _, features = sae(act)
                    
                    # Sum magnitudes per feature
                    for i in range(features.size(0)):
                        top_vals, top_idxs = torch.topk(features[i], k=100)
                        for val, idx in zip(top_vals.tolist(), top_idxs.tolist()):
                            feature_magnitudes[idx] += val
        
        # Get top N features
        top_features = sorted(feature_magnitudes.items(), key=lambda x: x[1], reverse=True)[:features_per_layer]
        
        print(f"Analyzing top {len(top_features)} features...")
        
        for i, (feature_id, _) in enumerate(top_features):
            print(f"  [{i+1}/{len(top_features)}] Feature {feature_id}...", end=" ", flush=True)
            
            top_words = analyze_feature(model, sae, tokenizer, feature_id, layer_idx, device, num_samples=500)
            
            if top_words:
                # Store with layer prefix to avoid collisions
                key = f"{layer_idx}_{feature_id}"
                all_feature_words[key] = top_words
                print(f"found {len(top_words)} words")
            else:
                print("no words found")
    
    # Save cache
    cache_path = os.path.join(sae_dir, "feature_top_words.json")
    with open(cache_path, 'w') as f:
        json.dump(all_feature_words, f, indent=2)
    
    print(f"\n{'=' * 60}")
    print(f"Cache saved to: {cache_path}")
    print(f"Total features analyzed: {len(all_feature_words)}")
    print("=" * 60)

if __name__ == "__main__":
    main()
