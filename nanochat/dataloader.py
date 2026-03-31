from collections import deque
import os
import time
import sys
import signal
from contextlib import contextmanager

import torch
import pyarrow.parquet as pq

from nanochat.common import get_dist_info, print0
from nanochat.dataset import list_parquet_files
from nanochat.tokenizer import get_tokenizer

# Timeout mechanism for blocking operations
class TimeoutError(Exception):
    pass

@contextmanager
def timeout_context(seconds):
    """Context manager for timeout on blocking operations"""
    def timeout_handler(signum, frame):
        raise TimeoutError(f"Operation timed out after {seconds} seconds")
    
    # Set up signal handler (Unix only)
    # Note: signal.SIGALRM only works in the main thread
    # If called from a thread, we'll skip the timeout (caller should handle timeout at higher level)
    if hasattr(signal, 'SIGALRM'):
        try:
            old_handler = signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)
            try:
                yield
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)
        except ValueError:
            # Signal can only be used in the main thread
            # If we're in a thread, just run without timeout (caller handles timeout)
            yield
    else:
        # Windows doesn't support SIGALRM, just run without timeout
        yield

def tokenizing_distributed_data_loader_with_state(B, T, split, tokenizer_threads=4, tokenizer_batch_size=128, device="cuda", resume_state_dict=None):
    """
    Stream pretraining text from parquet files, tokenize, yield training batches.

    This implementation became a bit more complex because we wish to support approximate resume training.
    Instead of turning this into a Class, we opt to return the state_dict with every batch,
    and then the caller can pass in a state_dict to resume training from a desired point.
    Note that this resumption is atm only *approximate* for simplicity.
    We won't repeat the same documents but we might skip a few.
    The state_dict that is returned can be later passed into this function via `resume_state_dict` to approximately resume.

    Perfect state resumption is possible but would be a lot more bloated, probably not worth it atm.
    """
    assert split in ["train", "val"], "split must be 'train' or 'val'"

    # Health check: Verify data files exist before starting
    print0(f"[DataLoader] Initializing data loader for split='{split}'...")
    # Support custom data directory via environment variable (for filtered/concept-focused training)
    custom_data_dir = os.environ.get('TRAINING_DATA_DIR', None)
    if custom_data_dir:
        print0(f"[DataLoader] Using custom data directory: {custom_data_dir}")
    parquet_paths = list_parquet_files(data_dir=custom_data_dir)
    if not parquet_paths:
        raise RuntimeError(f"[DataLoader] ❌ ERROR: No parquet files found in data directory! Cannot start training.")
    parquet_paths = parquet_paths[:-1] if split == "train" else parquet_paths[-1:]
    print0(f"[DataLoader] Found {len(parquet_paths)} parquet file(s) for {split} split")
    if len(parquet_paths) == 0:
        raise RuntimeError(f"[DataLoader] ❌ ERROR: No parquet files available for {split} split!")

    # infinite iterator over document batches (list of text strings)
    ddp, ddp_rank, ddp_local_rank, ddp_world_size = get_dist_info()
    def document_batches():
        resume_pq_idx = resume_state_dict["pq_idx"] if resume_state_dict is not None else 0
        resume_rg_idx = resume_state_dict["rg_idx"] if resume_state_dict is not None else None
        pq_idx = resume_pq_idx # we kick off parquet files at the resume index (or by default just 0)
        while True: # iterate infinitely (multi-epoch)
            while pq_idx < len(parquet_paths): # iterate over all parquet files
                filepath = parquet_paths[pq_idx]
                print0(f"[DataLoader] Opening parquet file {pq_idx+1}/{len(parquet_paths)}: {filepath.split('/')[-1]}")
                try:
                    pf = pq.ParquetFile(filepath)
                    print0(f"[DataLoader]   File has {pf.num_row_groups} row groups")
                except Exception as e:
                    print0(f"[DataLoader] ❌ ERROR: Failed to open parquet file {filepath}: {e}")
                    raise
                # Start from resume point if resuming on same file, otherwise from DDP rank
                # I know this state resumption is a little bit tricky and a little bit hacky... sigh.
                if resume_rg_idx is not None:
                    base_idx = resume_rg_idx // ddp_world_size # in units of ddp_world_size
                    base_idx += 1 # advance by 1 so that we definitely don't repeat data after resuming
                    rg_idx = base_idx * ddp_world_size + ddp_rank
                    resume_rg_idx = None # set to None as we only want to do this a single time
                else:
                    rg_idx = ddp_rank
                while rg_idx < pf.num_row_groups:
                    print0(f"[DataLoader]   Reading row group {rg_idx+1}/{pf.num_row_groups}...")
                    t0 = time.time()
                    try:
                        # Add timeout for parquet read (60 seconds max per row group)
                        # Note: timeout_context only works on Unix, Windows will skip timeout
                        try:
                            with timeout_context(60):
                                rg = pf.read_row_group(rg_idx)
                                batch = rg.column('text').to_pylist() # each batch is a parquet group, e.g. 1024 rows
                        except TimeoutError:
                            print0(f"[DataLoader] ❌ ERROR: Timeout reading row group {rg_idx} from {filepath} (60s limit)")
                            raise RuntimeError(f"Parquet read timeout: row group {rg_idx} took >60 seconds")
                        dt = time.time() - t0
                        print0(f"[DataLoader]   ✅ Read {len(batch)} documents in {dt:.2f}s")
                        if dt > 30:
                            print0(f"[DataLoader]   ⚠️  WARNING: Row group read took {dt:.1f}s (slow I/O?)")
                    except Exception as e:
                        print0(f"[DataLoader] ❌ ERROR: Failed to read row group {rg_idx} from {filepath}: {e}")
                        raise
                    # the tokenizer encode might want to go in even smaller batches, e.g. 128 rows
                    for i in range(0, len(batch), tokenizer_batch_size):
                        yield batch[i:i+tokenizer_batch_size], (pq_idx, rg_idx)
                    rg_idx += ddp_world_size # advance to the next row group (in DDP)
                pq_idx += 1 # advance to the next parquet file
            # Reset indices for next epoch (fix infinite loop bug)
            # Without this, pq_idx stays at len(parquet_paths) and inner loop never runs again
            pq_idx = 0
            rg_idx = ddp_rank
    batches = document_batches()

    # Now emit batches of tokens.
    needed_tokens = B * T + 1 # +1 is because we also need the target at the last token
    print0(f"[DataLoader] Need {needed_tokens:,} tokens per batch (B={B}, T={T})")
    
    # get the tokenizer and the bos token
    print0(f"[DataLoader] Loading tokenizer...")
    t0 = time.time()
    tokenizer = get_tokenizer()
    bos_token = tokenizer.get_bos_token_id()
    dt = time.time() - t0
    print0(f"[DataLoader] ✅ Tokenizer loaded in {dt:.2f}s")
    
    # scratch buffer holds the tokens for one iteration
    token_buffer = deque() # we stream tokens on the right and pop from the left
    first_batch = True
    batch_count = 0
    
    while True:
        # Accumulate enough tokens for one iteration before yielding.
        if first_batch:
            print0(f"[DataLoader] 🎯 Starting first batch accumulation...")
            print0(f"[DataLoader]   Target: {needed_tokens:,} tokens")
            print0(f"[DataLoader]   Buffer: {len(token_buffer):,} tokens")
        
        tokens_accumulated = 0
        doc_batch_count = 0
        accumulation_start = time.time()
        last_progress_time = accumulation_start
        
        while len(token_buffer) < needed_tokens:
            # Progress heartbeat every 5 seconds
            now = time.time()
            elapsed = now - accumulation_start
            
            # Timeout detection - if taking too long, something is wrong
            if elapsed > 300:  # 5 minutes
                print0(f"[DataLoader] ⚠️  WARNING: First batch accumulation taking {elapsed:.1f}s (>5min)")
                print0(f"[DataLoader]   This may indicate a problem. Current state:")
                print0(f"[DataLoader]   - Buffer: {len(token_buffer):,}/{needed_tokens:,} tokens")
                print0(f"[DataLoader]   - Documents processed: {doc_batch_count}")
                print0(f"[DataLoader]   - Time elapsed: {elapsed:.1f}s")
            if elapsed > 600:  # 10 minutes - abort
                print0(f"[DataLoader] ❌ ERROR: First batch accumulation exceeded 10 minutes!")
                print0(f"[DataLoader]   Aborting to prevent indefinite hang.")
                raise RuntimeError(f"First batch accumulation timeout: took {elapsed:.1f}s (>10min limit)")
            
            if first_batch and (now - last_progress_time) > 5.0:
                print0(f"[DataLoader]   ⏳ Still accumulating... {len(token_buffer):,}/{needed_tokens:,} tokens ({100*len(token_buffer)/needed_tokens:.1f}%) | {elapsed:.1f}s elapsed")
                last_progress_time = now
            
            # Fetch next document batch
            if first_batch and tokens_accumulated == 0:
                print0(f"[DataLoader]   📥 Fetching first document batch...")
            try:
                fetch_start = time.time()
                doc_batch, (pq_idx, rg_idx) = next(batches)
                fetch_time = time.time() - fetch_start
                doc_batch_count += 1
                if first_batch:
                    print0(f"[DataLoader]   ✅ Got {len(doc_batch)} documents in {fetch_time:.2f}s")
            except StopIteration:
                print0(f"[DataLoader] ❌ ERROR: Document iterator exhausted unexpectedly!")
                raise
            except Exception as e:
                print0(f"[DataLoader] ❌ ERROR: Failed to fetch document batch: {e}")
                raise
            
            # Tokenize
            if first_batch:
                print0(f"[DataLoader]   🔤 Tokenizing {len(doc_batch)} documents (threads={tokenizer_threads})...")
            try:
                tokenize_start = time.time()
                # Add timeout for tokenization (120 seconds max per batch)
                try:
                    with timeout_context(120):
                        token_lists = tokenizer.encode(doc_batch, prepend=bos_token, num_threads=tokenizer_threads)
                except TimeoutError:
                    print0(f"[DataLoader] ❌ ERROR: Timeout tokenizing batch (120s limit)")
                    raise RuntimeError(f"Tokenization timeout: batch took >120 seconds")
                tokenize_time = time.time() - tokenize_start
                if first_batch:
                    total_tokens = sum(len(t) for t in token_lists)
                    print0(f"[DataLoader]   ✅ Tokenized in {tokenize_time:.2f}s → {total_tokens:,} tokens ({total_tokens/tokenize_time:.0f} tokens/sec)")
                if tokenize_time > 60:
                    print0(f"[DataLoader]   ⚠️  WARNING: Tokenization took {tokenize_time:.1f}s (slow?)")
            except Exception as e:
                print0(f"[DataLoader] ❌ ERROR: Tokenization failed: {e}")
                raise
            
            # Add to buffer
            for tokens in token_lists:
                token_buffer.extend(tokens)
                tokens_accumulated += len(tokens)
            
            if first_batch:
                print0(f"[DataLoader]   📊 Buffer: {len(token_buffer):,}/{needed_tokens:,} tokens ({100*len(token_buffer)/needed_tokens:.1f}%)")
        
        # First batch complete
        if first_batch:
            total_time = time.time() - accumulation_start
            print0(f"[DataLoader] ✅ First batch accumulation complete!")
            print0(f"[DataLoader]   Total time: {total_time:.2f}s")
            print0(f"[DataLoader]   Documents processed: {doc_batch_count}")
            print0(f"[DataLoader]   Tokens accumulated: {len(token_buffer):,}")
        
        # Move tokens from the deque into the scratch buffer
        if first_batch:
            print0(f"[DataLoader] 🔨 Creating tensors...")
        tensor_start = time.time()
        tokens = [token_buffer.popleft() for _ in range(needed_tokens)]
        
        # CUDA supports memory pinning for asynchronous transfers between CPU and GPU
        use_cuda_optimizations = device == "cuda"
        scratch = torch.tensor(tokens, dtype=torch.long, pin_memory=use_cuda_optimizations) # in PyTorch, long=int64
        # Create the inputs/targets as 1D tensors
        inputs_cpu = scratch[:-1]
        targets_cpu = scratch[1:]
        # Reshape to 2D and move to GPU async
        inputs = inputs_cpu.view(B, T).to(device=device, non_blocking=use_cuda_optimizations)
        targets = targets_cpu.view(B, T).to(device=device, non_blocking=use_cuda_optimizations)
        tensor_time = time.time() - tensor_start
        
        if first_batch:
            print0(f"[DataLoader] ✅ First batch ready! Shape: {inputs.shape} (created in {tensor_time:.2f}s)")
            first_batch = False
        
        batch_count += 1
        if batch_count % 100 == 0:
            print0(f"[DataLoader] 📦 Generated {batch_count} batches so far...")
        
        state_dict = {"pq_idx": pq_idx, "rg_idx": rg_idx} # we need this in case we wish to approximately resume training
        yield inputs, targets, state_dict

def tokenizing_distributed_data_loader(*args, **kwargs):
    # helper function that only emits the inputs/targets and not the state_dict
    for inputs, targets, state_dict in tokenizing_distributed_data_loader_with_state(*args, **kwargs):
        yield inputs, targets
