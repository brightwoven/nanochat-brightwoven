"""
Feature Analysis: Find top words/tokens that activate each SAE feature.

This module provides utilities to analyze which tokens/words activate
specific features in a trained SAE.
"""

import torch
import numpy as np
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


def analyze_feature_activations(
    sae,
    tokenizer,
    model,
    num_samples: int = 10000,
    top_k: int = 20,
    device: torch.device = None
) -> Dict[int, List[Tuple[str, float]]]:
    """
    Analyze which tokens activate each SAE feature.
    
    Args:
        sae: Trained SparseAutoencoder
        tokenizer: Tokenizer for decoding tokens
        model: Base model (for getting activations)
        num_samples: Number of samples to analyze
        top_k: Number of top words to return per feature
        device: Device to run on
        
    Returns:
        Dictionary mapping feature_id -> [(word, activation_score), ...]
    """
    if device is None:
        device = next(model.parameters()).device
    
    sae.eval()
    model.eval()
    
    # Collect activations and their corresponding tokens
    feature_token_activations = defaultdict(list)  # feature_id -> [(token_id, activation_value)]
    
    # Get a sample of data
    from nanochat.dataloader import tokenizing_distributed_data_loader
    from contextlib import nullcontext
    
    device_type = "cuda" if device.type == "cuda" else "cpu"
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
    
    dataloader = tokenizing_distributed_data_loader(
        B=8,
        T=1024,
        split="val",
        device=device
    )
    
    logger.info(f"Analyzing features on {num_samples} samples...")
    
    collected = 0
    with torch.no_grad():
        for batch_idx, (x, y) in enumerate(dataloader):
            if collected >= num_samples:
                break
            
            with autocast_ctx:
                # Forward through model to get activations
                # Hook to capture layer 0 output
                captured_activation = None
                
                def hook_fn(module, input, output):
                    nonlocal captured_activation
                    # Get last token activation
                    captured_activation = output[:, -1, :].detach().cpu()
                
                # Register hook on layer 0
                hook = model.transformer.h[0].register_forward_hook(hook_fn)
                
                _ = model(x, y)
                
                hook.remove()
                
                if captured_activation is not None:
                    # Run through SAE
                    _, features = sae(captured_activation)
                    
                    # For each sample in batch
                    batch_size = features.size(0)
                    for i in range(batch_size):
                        if collected >= num_samples:
                            break
                        
                        # Get tokens for this sample (last token)
                        token_id = x[i, -1].item()
                        
                        # Get feature activations
                        feature_acts = features[i]  # [hidden_dim]
                        
                        # Find active features
                        active_features = (feature_acts > 1e-4).nonzero(as_tuple=True)[0]
                        
                        for feat_id in active_features:
                            feat_id = feat_id.item()
                            activation_value = feature_acts[feat_id].item()
                            feature_token_activations[feat_id].append((token_id, activation_value))
                        
                        collected += 1
                
                if (batch_idx + 1) % 10 == 0:
                    logger.info(f"Analyzed {collected}/{num_samples} samples")
    
    # Aggregate: for each feature, find most common tokens
    feature_top_words = {}
    
    for feat_id, token_activations in feature_token_activations.items():
        if not token_activations:
            continue
        
        # Aggregate by token (sum activations)
        token_scores = defaultdict(float)
        for token_id, activation in token_activations:
            token_scores[token_id] += activation
        
        # Sort by score
        sorted_tokens = sorted(token_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Get top words
        top_words = []
        for token_id, score in sorted_tokens[:top_k]:
            try:
                word = tokenizer.decode([token_id])
                top_words.append((word, score))
            except:
                # Skip if decode fails
                continue
        
        if top_words:
            feature_top_words[feat_id] = top_words
    
    logger.info(f"Analyzed {len(feature_top_words)} features with top words")
    return feature_top_words


def get_feature_top_words_simple(
    sae,
    tokenizer,
    sample_texts: List[str],
    top_k: int = 20
) -> Dict[int, List[Tuple[str, float]]]:
    """
    Simpler version: analyze features on provided sample texts.
    
    Args:
        sae: Trained SparseAutoencoder
        tokenizer: Tokenizer
        sample_texts: List of text samples to analyze
        top_k: Number of top words per feature
        
    Returns:
        Dictionary mapping feature_id -> [(word, score), ...]
    """
    feature_token_activations = defaultdict(list)
    
    sae.eval()
    
    for text in sample_texts:
        # Tokenize
        tokens = tokenizer.encode(text)
        if len(tokens) == 0:
            continue
        
        # Create a dummy activation (in real use, this would come from model)
        # For now, we'll use a simple approach: analyze which tokens correlate with features
        # This is a simplified version - full version needs model activations
        
        # For each token, create a sample activation and see which features activate
        # This is a placeholder - real implementation needs model forward pass
        pass
    
    return {}


def analyze_feature_from_activations(
    sae,
    tokenizer,
    activations: torch.Tensor,
    tokens: torch.Tensor,
    top_k: int = 20
) -> Dict[int, List[Tuple[str, float]]]:
    """
    Analyze features from pre-collected activations and their tokens.
    
    Args:
        sae: Trained SparseAutoencoder
        tokenizer: Tokenizer
        activations: Activation tensor [num_samples, n_embd]
        tokens: Token IDs [num_samples]
        top_k: Number of top words per feature
        
    Returns:
        Dictionary mapping feature_id -> [(word, score), ...]
    """
    sae.eval()
    
    feature_token_activations = defaultdict(list)
    
    with torch.no_grad():
        # Get features for all activations
        _, features = sae(activations)  # [num_samples, hidden_dim]
        
        # For each sample
        for i in range(activations.size(0)):
            token_id = tokens[i].item()
            feature_acts = features[i]
            
            # Find active features
            active_features = (feature_acts > 1e-4).nonzero(as_tuple=True)[0]
            
            for feat_id in active_features:
                feat_id = feat_id.item()
                activation_value = feature_acts[feat_id].item()
                feature_token_activations[feat_id].append((token_id, activation_value))
    
    # Aggregate by token
    feature_top_words = {}
    
    for feat_id, token_activations in feature_token_activations.items():
        if not token_activations:
            continue
        
        # Aggregate by token (sum activations)
        from collections import defaultdict
        token_scores = defaultdict(float)
        for token_id, activation in token_activations:
            token_scores[token_id] += activation
        
        # Sort by score
        sorted_tokens = sorted(token_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Get top words
        top_words = []
        for token_id, score in sorted_tokens[:top_k]:
            try:
                word = tokenizer.decode([token_id])
                # Clean up word (remove special tokens, etc.)
                word = word.strip()
                if word and len(word) > 0:
                    top_words.append((word, score))
            except:
                continue
        
        if top_words:
            feature_top_words[feat_id] = top_words
    
    return feature_top_words

