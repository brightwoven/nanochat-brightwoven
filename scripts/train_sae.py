#!/usr/bin/env python3
"""
Train Sparse Autoencoders (SAEs) on nanoChat model activations.

This script:
1. Loads a trained nanoChat model
2. Extracts activations from specified layers
3. Trains SAEs on those activations
4. Saves trained SAE models

Usage:
    python -m scripts.train_sae \
        --source base \
        --model-tag d12 \
        --step 3000 \
        --layers 0 6 11 \
        --hidden-dim 4096 \
        --num-samples 100000 \
        --num-epochs 1000
"""

import argparse
import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from typing import List, Dict, Optional
import logging
from pathlib import Path
from contextlib import nullcontext

from nanochat.checkpoint_manager import load_model
from nanochat.dataloader import tokenizing_distributed_data_loader
from nanochat.sae import (
    SparseAutoencoder,
    normalize_activations,
    create_activation_dataloader,
    train_sae
)
from nanochat.common import get_base_dir, print0, autodetect_device_type

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActivationCollector:
    """Collects activations from model layers using hooks."""
    
    def __init__(self, model, layer_indices: List[int]):
        self.model = model
        self.layer_indices = layer_indices
        self.activations: Dict[int, List[torch.Tensor]] = {idx: [] for idx in layer_indices}
        self.hooks = []
        
    def _make_hook(self, layer_idx: int):
        """Create a hook function for a specific layer."""
        def hook_fn(module, input, output):
            # output is the residual stream after the Block
            # Shape: [batch_size, seq_len, n_embd]
            # Extract last token activations: [batch_size, n_embd]
            if isinstance(output, torch.Tensor):
                last_token_acts = output[:, -1, :].detach().cpu()
                self.activations[layer_idx].append(last_token_acts)
        return hook_fn
    
    def register_hooks(self):
        """Register forward hooks on specified layers."""
        for layer_idx in self.layer_indices:
            if layer_idx >= len(self.model.transformer.h):
                logger.warning(f"Layer {layer_idx} out of range (model has {len(self.model.transformer.h)} layers)")
                continue
            
            block = self.model.transformer.h[layer_idx]
            hook = block.register_forward_hook(self._make_hook(layer_idx))
            self.hooks.append(hook)
            logger.info(f"Registered hook on layer {layer_idx}")
    
    def remove_hooks(self):
        """Remove all registered hooks."""
        for hook in self.hooks:
            hook.remove()
        self.hooks = []
    
    def get_activations(self, layer_idx: int) -> torch.Tensor:
        """Get collected activations for a layer and clear the list."""
        if layer_idx not in self.activations:
            raise ValueError(f"No activations collected for layer {layer_idx}")
        
        acts = torch.cat(self.activations[layer_idx], dim=0)
        self.activations[layer_idx] = []  # Clear for next batch
        return acts
    
    def clear(self):
        """Clear all collected activations."""
        for layer_idx in self.activations:
            self.activations[layer_idx] = []


def collect_activations(
    model,
    tokenizer,
    layer_indices: List[int],
    num_samples: int,
    max_seq_len: int = 1024,
    device: torch.device = None
) -> Dict[int, torch.Tensor]:
    """
    Collect activations from model layers.
    
    Args:
        model: nanoChat model
        tokenizer: Tokenizer
        layer_indices: Which layers to collect from
        num_samples: Number of activation samples to collect
        max_seq_len: Maximum sequence length
        device: Device to run on
        
    Returns:
        Dictionary mapping layer_idx -> activations tensor [num_samples, n_embd]
    """
    if device is None:
        device = next(model.parameters()).device
    
    # Set up autocast for bfloat16 (like base_train.py)
    device_type = "cuda" if device.type == "cuda" else "cpu"
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
    
    model.eval()
    collector = ActivationCollector(model, layer_indices)
    collector.register_hooks()
    
    # Get dataloader for collecting activations
    # Use validation split to avoid interfering with training data
    dataloader = tokenizing_distributed_data_loader(
        B=8,  # Small batch for activation collection
        T=max_seq_len,
        split="val",  # Use validation data
        device=device
    )
    
    logger.info(f"Collecting activations from layers {layer_indices}")
    logger.info(f"Target: {num_samples} samples")
    
    collected = {idx: [] for idx in layer_indices}
    total_collected = 0
    
    with torch.no_grad():
        for batch_idx, (x, y) in enumerate(dataloader):
            if total_collected >= num_samples:
                break
            
            # Use autocast context for bfloat16 (like base_train.py)
            with autocast_ctx:
                # Forward pass (triggers hooks)
                _ = model(x, y)
            
            # Collect activations from this batch
            for layer_idx in layer_indices:
                batch_acts = collector.get_activations(layer_idx)
                collected[layer_idx].append(batch_acts)
                total_collected += batch_acts.size(0)
            
            if (batch_idx + 1) % 10 == 0:
                logger.info(f"Collected {total_collected}/{num_samples} samples")
            
            if total_collected >= num_samples:
                break
    
    collector.remove_hooks()
    
    # Concatenate all activations
    result = {}
    for layer_idx in layer_indices:
        if collected[layer_idx]:
            acts = torch.cat(collected[layer_idx], dim=0)
            # Trim to exact number requested
            acts = acts[:num_samples]
            # Move to CPU for SAE training (SAE training is lighter, can run on CPU or GPU)
            acts = acts.cpu()
            result[layer_idx] = acts
            logger.info(f"Layer {layer_idx}: Collected {acts.size(0)} activations, shape {acts.shape}")
        else:
            logger.warning(f"Layer {layer_idx}: No activations collected")
    
    return result


def main():
    parser = argparse.ArgumentParser(description="Train SAEs on nanoChat model activations")
    
    # Model loading
    parser.add_argument("--source", type=str, default="base", choices=["base", "mid", "sft"],
                       help="Model source (base, mid, sft)")
    parser.add_argument("--model-tag", type=str, default="d12",
                       help="Model tag (e.g., d12)")
    parser.add_argument("--step", type=int, default=None,
                       help="Checkpoint step (default: latest)")
    
    # SAE configuration
    parser.add_argument("--layers", type=int, nargs="+", default=[0, 6, 11],
                       help="Layer indices to train SAEs on")
    parser.add_argument("--hidden-dim", type=int, default=4096,
                       help="SAE hidden dimension (number of features)")
    parser.add_argument("--sparsity-target", type=float, default=0.01,
                       help="Target sparsity level")
    parser.add_argument("--sparsity-weight", type=float, default=0.1,
                       help="Sparsity loss weight")
    
    # Training configuration
    parser.add_argument("--num-samples", type=int, default=100000,
                       help="Number of activation samples to collect")
    parser.add_argument("--num-epochs", type=int, default=1000,
                       help="Number of training epochs")
    parser.add_argument("--learning-rate", type=float, default=0.001,
                       help="Learning rate")
    parser.add_argument("--batch-size", type=int, default=32,
                       help="Batch size for SAE training")
    parser.add_argument("--log-every", type=int, default=100,
                       help="Log loss every N epochs")
    
    # Data configuration
    parser.add_argument("--max-seq-len", type=int, default=1024,
                       help="Maximum sequence length")
    
    # Output
    parser.add_argument("--output-dir", type=str, default=None,
                       help="Output directory for SAE models (default: ~/.cache/nanochat/sae_models/)")
    
    args = parser.parse_args()
    
    # Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print0(f"Using device: {device}")
    
    # Load model
    print0(f"Loading model: source={args.source}, tag={args.model_tag}, step={args.step}")
    model, tokenizer, meta_data = load_model(
        source=args.source,
        device=device,
        phase="eval",
        model_tag=args.model_tag,
        step=args.step
    )
    
    model_config = meta_data.get("model_config", {})
    n_embd = model_config.get("n_embd", 768)
    print0(f"Model n_embd: {n_embd}")
    
    # Collect activations
    print0(f"Collecting activations from layers {args.layers}")
    activations = collect_activations(
        model=model,
        tokenizer=tokenizer,
        layer_indices=args.layers,
        num_samples=args.num_samples,
        max_seq_len=args.max_seq_len,
        device=device
    )
    
    # Output directory
    if args.output_dir is None:
        base_dir = get_base_dir()
        output_dir = os.path.join(base_dir, "sae_models", args.model_tag)
    else:
        output_dir = args.output_dir
    
    os.makedirs(output_dir, exist_ok=True)
    print0(f"SAE models will be saved to: {output_dir}")
    
    # Train SAE for each layer
    for layer_idx in args.layers:
        if layer_idx not in activations:
            print0(f"Skipping layer {layer_idx}: no activations collected")
            continue
        
        layer_activations = activations[layer_idx].to(device)
        print0(f"\n{'='*60}")
        print0(f"Training SAE for layer {layer_idx}")
        print0(f"Activations shape: {layer_activations.shape}")
        print0(f"{'='*60}")
        
        # Create SAE
        sae = SparseAutoencoder(
            input_dim=n_embd,
            hidden_dim=args.hidden_dim,
            sparsity_target=args.sparsity_target,
            sparsity_weight=args.sparsity_weight
        )
        sae.to(device)
        
        # Create dataloader (with normalization)
        dataloader = create_activation_dataloader(
            activations=layer_activations,
            batch_size=args.batch_size,
            shuffle=True,
            normalize=True
        )
        
        # Train SAE
        losses = train_sae(
            model=sae,
            dataloader=dataloader,
            num_epochs=args.num_epochs,
            learning_rate=args.learning_rate,
            device=device,
            log_every=args.log_every
        )
        
        # Save SAE
        sae_path = os.path.join(output_dir, f"layer_{layer_idx}_sae.pt")
        torch.save(sae.state_dict(), sae_path)
        print0(f"Saved SAE to: {sae_path}")
        
        # Save metadata
        metadata = {
            "layer_idx": layer_idx,
            "input_dim": n_embd,
            "hidden_dim": args.hidden_dim,
            "sparsity_target": args.sparsity_target,
            "sparsity_weight": args.sparsity_weight,
            "num_samples": layer_activations.size(0),
            "num_epochs": args.num_epochs,
            "final_loss": losses[-1] if losses else None,
        }
        metadata_path = os.path.join(output_dir, f"layer_{layer_idx}_sae_metadata.json")
        import json
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print0(f"Saved metadata to: {metadata_path}")
    
    print0("\n✅ SAE training complete!")
    print0(f"Models saved in: {output_dir}")


if __name__ == "__main__":
    main()

