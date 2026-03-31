"""
Conversation-based data loader for collaborative training.

This module provides a data loader that converts conversations into training batches,
maintaining the same format and training signal as parquet-based training.
"""

from __future__ import annotations

import time
from collections import deque
from typing import Optional, Dict, Any, Iterator, Tuple
from queue import Queue, Empty

import torch

from nanochat.common import print0, get_dist_info
from nanochat.tokenizer import get_tokenizer


def format_conversation_for_training(conversation: Dict[str, Any]) -> str:
    """
    Format a conversation into training text.
    
    Args:
        conversation: Dict with 'messages' list, each with 'role' and 'content'
        
    Returns:
        Formatted text string ready for tokenization
    """
    messages = conversation.get("messages", [])
    if not messages:
        return ""
    
    # Format as: "User: ...\n\nAssistant: ...\n\nUser: ..."
    formatted_parts = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        
        # Map roles to readable format
        if role == "user":
            role_label = "User"
        elif role == "assistant":
            role_label = "Assistant"
        elif role == "system":
            role_label = "System"
        else:
            role_label = role.capitalize()
        
        formatted_parts.append(f"{role_label}: {content}")
    
    return "\n\n".join(formatted_parts)


def conversation_data_loader_with_state(
    B: int,
    T: int,
    conversation_queue: Queue,
    tokenizer=None,
    device: str = "cuda",
    resume_state_dict: Optional[Dict[str, Any]] = None
) -> Iterator[Tuple[torch.Tensor, torch.Tensor, Dict[str, Any]]]:
    """
    Create training batches from conversation queue.
    
    This maintains the same interface and batch format as 
    tokenizing_distributed_data_loader_with_state, ensuring identical
    training signal.
    
    Args:
        B: Batch size (device_batch_size)
        T: Sequence length (max_seq_len)
        conversation_queue: Queue containing conversation dicts
        tokenizer: Tokenizer instance (will load if None)
        device: Device to move tensors to
        resume_state_dict: Optional state for resuming
        
    Yields:
        (inputs, targets, state_dict) tuples
        - inputs: (B, T) tensor of token IDs
        - targets: (B, T) tensor of token IDs (shifted by 1)
        - state_dict: State for resuming (conversation index, etc.)
    """
    assert B > 0 and T > 0, "Batch size and sequence length must be positive"
    
    print0(f"[ConversationDataLoader] Initializing for collaborative training...")
    print0(f"[ConversationDataLoader] Batch size: {B}, Sequence length: {T}")
    
    # Get tokenizer
    if tokenizer is None:
        print0(f"[ConversationDataLoader] Loading tokenizer...")
        t0 = time.time()
        tokenizer = get_tokenizer()
        dt = time.time() - t0
        print0(f"[ConversationDataLoader] ✅ Tokenizer loaded in {dt:.2f}s")
    
    bos_token = tokenizer.get_bos_token_id()
    needed_tokens = B * T + 1  # +1 for target
    print0(f"[ConversationDataLoader] Need {needed_tokens:,} tokens per batch")
    
    # Token buffer (same as parquet loader)
    token_buffer = deque()
    first_batch = True
    batch_count = 0
    conversation_count = 0
    
    # Resume state
    if resume_state_dict:
        conversation_count = resume_state_dict.get("conversation_count", 0)
        print0(f"[ConversationDataLoader] Resuming from conversation {conversation_count}")
    
    while True:
        # Accumulate tokens until we have enough for a batch
        if first_batch:
            print0(f"[ConversationDataLoader] 🎯 Starting first batch accumulation...")
            print0(f"[ConversationDataLoader]   Target: {needed_tokens:,} tokens")
        
        accumulation_start = time.time()
        last_progress_time = accumulation_start
        
        while len(token_buffer) < needed_tokens:
            # Progress heartbeat
            now = time.time()
            elapsed = now - accumulation_start
            
            if first_batch and (now - last_progress_time) > 5.0:
                print0(f"[ConversationDataLoader]   ⏳ Still accumulating... {len(token_buffer):,}/{needed_tokens:,} tokens ({100*len(token_buffer)/needed_tokens:.1f}%) | {elapsed:.1f}s elapsed")
                last_progress_time = now
            
            # Timeout detection (warnings only for collaborative training - no hard timeout)
            # For collaborative training, we wait indefinitely for conversations
            if elapsed > 300:  # 5 minutes - just a warning
                print0(f"[ConversationDataLoader] ⚠️  WARNING: Batch accumulation taking {elapsed:.1f}s (>5min)")
                print0(f"[ConversationDataLoader]   Buffer: {len(token_buffer):,}/{needed_tokens:,} tokens")
                print0(f"[ConversationDataLoader]   Conversations processed: {conversation_count}")
                print0(f"[ConversationDataLoader]   💡 Keep adding conversations - training will start when enough data is available")
            
            # No hard timeout for collaborative training - wait indefinitely for conversations
            # (The timeout was removed because collaborative training is meant to wait for user conversations)
            
            # Get conversation from queue (blocking with timeout)
            try:
                # Wait up to 60 seconds for a conversation
                # If queue is empty, we'll wait for user to add conversations
                conversation = conversation_queue.get(timeout=60)
                conversation_count += 1
                conversations_in_current_batch += 1  # Track for marking as processed
                
                if first_batch:
                    print0(f"[ConversationDataLoader]   📥 Got conversation #{conversation_count}")
            except Empty:
                # Queue is empty - wait a bit and try again
                print0(f"[ConversationDataLoader]   ⏳ Waiting for conversations... (queue empty)")
                continue
            except Exception as e:
                print0(f"[ConversationDataLoader] ❌ ERROR: Failed to get conversation: {e}")
                raise
            
            # Format conversation
            try:
                text = format_conversation_for_training(conversation)
                if not text.strip():
                    print0(f"[ConversationDataLoader]   ⚠️  Warning: Empty conversation, skipping")
                    continue
            except Exception as e:
                print0(f"[ConversationDataLoader] ❌ ERROR: Failed to format conversation: {e}")
                continue
            
            # Tokenize
            try:
                if first_batch:
                    print0(f"[ConversationDataLoader]   🔤 Tokenizing conversation...")
                tokenize_start = time.time()
                tokens = tokenizer.encode(text, prepend=bos_token)
                tokenize_time = time.time() - tokenize_start
                
                if first_batch:
                    print0(f"[ConversationDataLoader]   ✅ Tokenized in {tokenize_time:.2f}s → {len(tokens):,} tokens")
            except Exception as e:
                print0(f"[ConversationDataLoader] ❌ ERROR: Tokenization failed: {e}")
                continue
            
            # Add to buffer
            token_buffer.extend(tokens)
            
            if first_batch:
                print0(f"[ConversationDataLoader]   📊 Buffer: {len(token_buffer):,}/{needed_tokens:,} tokens ({100*len(token_buffer)/needed_tokens:.1f}%)")
        
        # First batch complete
        if first_batch:
            total_time = time.time() - accumulation_start
            print0(f"[ConversationDataLoader] ✅ First batch accumulation complete!")
            print0(f"[ConversationDataLoader]   Total time: {total_time:.2f}s")
            print0(f"[ConversationDataLoader]   Conversations processed: {conversation_count}")
            print0(f"[ConversationDataLoader]   Tokens accumulated: {len(token_buffer):,}")
        
        # Create tensors (same as parquet loader)
        if first_batch:
            print0(f"[ConversationDataLoader] 🔨 Creating tensors...")
        tensor_start = time.time()
        tokens = [token_buffer.popleft() for _ in range(needed_tokens)]
        
        # CUDA supports memory pinning for asynchronous transfers
        use_cuda_optimizations = device == "cuda"
        scratch = torch.tensor(tokens, dtype=torch.long, pin_memory=use_cuda_optimizations)
        
        # Create inputs/targets (shifted by 1)
        inputs_cpu = scratch[:-1]
        targets_cpu = scratch[1:]
        
        # Reshape to 2D and move to device
        inputs = inputs_cpu.view(B, T).to(device=device, non_blocking=use_cuda_optimizations)
        targets = targets_cpu.view(B, T).to(device=device, non_blocking=use_cuda_optimizations)
        tensor_time = time.time() - tensor_start
        
        if first_batch:
            print0(f"[ConversationDataLoader] ✅ First batch ready! Shape: {inputs.shape} (created in {tensor_time:.2f}s)")
            first_batch = False
        
        batch_count += 1
        if batch_count % 100 == 0:
            print0(f"[ConversationDataLoader] 📦 Generated {batch_count} batches so far...")
        
        # Mark conversations as processed (only after batch is successfully created)
        # This ensures conversations aren't lost if training stops before batch completion
        if hasattr(conversation_queue, 'mark_processed') and conversations_in_current_batch > 0:
            try:
                conversation_queue.mark_processed(count=conversations_in_current_batch)
            except Exception as e:
                print0(f"[ConversationDataLoader] ⚠️  Warning: Could not mark conversations as processed: {e}")
        
        # Reset counter for next batch
        conversations_in_current_batch = 0
        
        # State dict for resuming
        state_dict = {
            "conversation_count": conversation_count,
            "batch_count": batch_count
        }
        
        yield inputs, targets, state_dict


def conversation_data_loader(*args, **kwargs):
    """Helper that only emits inputs/targets (no state_dict)."""
    for inputs, targets, state_dict in conversation_data_loader_with_state(*args, **kwargs):
        yield inputs, targets

