"""
Collaborative Training Script

Trains the model using conversations from the exploration server queue.
Conversations are converted to training batches in real-time as you discuss
materials with the model.

Run as:
python -m scripts.collaborative_train

or distributed as:
torchrun --nproc_per_node=8 collaborative_train.py
"""

import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import time
import json
import signal
import atexit
import threading
from contextlib import nullcontext
from queue import Queue, Empty

import wandb
import torch

from nanochat.gpt import GPT, GPTConfig
from nanochat.conversation_dataloader import conversation_data_loader_with_state
from nanochat.conversation_queue_client import HTTPConversationQueue
from nanochat.dataloader import tokenizing_distributed_data_loader
from nanochat.common import compute_init, compute_cleanup, print0, DummyWandb, print_banner, get_base_dir, autodetect_device_type, get_training_state_path
from nanochat.tokenizer import get_tokenizer, get_token_bytes
from nanochat.checkpoint_manager import save_checkpoint, load_checkpoint
from nanochat.loss_eval import evaluate_bpb
from nanochat.engine import Engine
from scripts.base_eval import evaluate_model

print_banner()

# -----------------------------------------------------------------------------
# User settings
run = "collaborative"  # wandb run name
# Runtime
device_type = ""  # cuda|cpu|mps (empty => autodetect)
# Model architecture
depth = 20  # the depth of the Transformer model
max_seq_len = 2048  # max context length
# Training horizon
num_iterations = -1  # explicit number of steps (-1 = disable, train indefinitely)
# Optimization
device_batch_size = 32  # per-device batch size
total_batch_size = 524288  # total desired batch size, in #tokens
embedding_lr = 0.2  # learning rate for embedding parameters (Adam)
unembedding_lr = 0.004  # learning rate for unembedding parameters (Adam)
weight_decay = 0.0  # weight decay
matrix_lr = 0.015  # learning rate for matrix parameters (Muon)
grad_clip = 1.0  # gradient clipping value (0.0 = disabled)
warmup_ratio = 0.0  # ratio of iterations for LR warmup
warmdown_ratio = 0.2  # ratio of iterations for LR warmdown
final_lr_frac = 0.0  # final LR is this fraction of the initial LR
resume_from_step = -1  # resume training from this step (-1 = disable)
# Evaluation
eval_every = 250  # every how many steps to evaluate
eval_tokens = 20 * 524288  # number of tokens to evaluate val loss on
core_metric_every = 2000  # every how many steps to evaluate core metric (-1 = disable)
sample_every = 2000  # every how many steps to sample from the model
save_every = -1  # every how many steps to save checkpoints (-1 = disable)
# Exploration server connection
exploration_server_url = "http://localhost:8001"  # URL of exploration server
# Output
model_tag = ""  # optionally override the model tag

# Allow CLI to override settings
config_keys = [k for k, v in globals().items() if not k.startswith('_') and isinstance(v, (int, float, bool, str))]
exec(open(os.path.join('nanochat', 'configurator.py')).read())
user_config = {k: globals()[k] for k in config_keys}

# -----------------------------------------------------------------------------
# Compute init
device_type = autodetect_device_type() if device_type == "" else device_type
ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
master_process = ddp_rank == 0
print0(f"🔧 Debug: ddp={ddp}, ddp_rank={ddp_rank}, ddp_world_size={ddp_world_size}, master_process={master_process}")
autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
synchronize = torch.cuda.synchronize if device_type == "cuda" else lambda: None
get_max_memory = torch.cuda.max_memory_allocated if device_type == "cuda" else lambda: 0

# wandb logging init
use_dummy_wandb = run == "dummy" or not master_process
if use_dummy_wandb:
    wandb_run = DummyWandb()
else:
    try:
        # Try to initialize wandb, but fall back to dummy if it fails (e.g., no API key in non-interactive mode)
        wandb_run = wandb.init(project="nanochat", name=run, config=user_config)
    except Exception as e:
        print0(f"⚠️  wandb initialization failed: {e}")
        print0("   Falling back to DummyWandb (no logging)")
        wandb_run = DummyWandb()

# Load tokenizer
print0("Loading tokenizer...")
try:
    tokenizer = get_tokenizer()
    token_bytes = get_token_bytes(device="cpu")
    vocab_size = tokenizer.get_vocab_size()
    print0(f"✅ Tokenizer loaded successfully")
    print0(f"Vocab size: {vocab_size:,}")
except Exception as e:
    print0("\n" + "="*70)
    print0("❌ TOKENIZER LOADING FAILED")
    print0("="*70)
    print0(f"Error: {e}")
    print0("\nPlease check your tokenizer configuration.")
    print0("="*70 + "\n")
    raise

# Model architecture
num_layers = depth
num_heads = 16
num_kv_heads = 4
model_dim = 1024

# Calculate gradient accumulation
tokens_per_fwdbwd = device_batch_size * max_seq_len
world_tokens_per_fwdbwd = tokens_per_fwdbwd * ddp_world_size
assert total_batch_size % world_tokens_per_fwdbwd == 0
grad_accum_steps = total_batch_size // world_tokens_per_fwdbwd
print0(f"Tokens / micro-batch / rank: {device_batch_size} x {max_seq_len} = {tokens_per_fwdbwd:,}")
print0(f"Tokens / micro-batch: {world_tokens_per_fwdbwd:,}")
print0(f"Total batch size {total_batch_size:,} => gradient accumulation steps: {grad_accum_steps}")

# -----------------------------------------------------------------------------
# Initialize the Model
model_config_kwargs = dict(sequence_len=max_seq_len, vocab_size=vocab_size, n_layer=num_layers, n_head=num_heads, n_kv_head=num_kv_heads, n_embd=model_dim)
with torch.device("meta"):
    model_config = GPTConfig(**model_config_kwargs)
    model = GPT(model_config)
model.to_empty(device=device)
model.init_weights()

# Resume from checkpoint if specified
base_dir = get_base_dir()
output_dirname = model_tag if model_tag else f"d{depth}"
checkpoint_dir = os.path.join(base_dir, "base_checkpoints", output_dirname)
resuming = resume_from_step != -1
if resuming:
    print0(f"Resuming optimization from step {resume_from_step}")
    model_data, optimizer_data, meta_data = load_checkpoint(checkpoint_dir, resume_from_step, device, load_optimizer=True, rank=ddp_rank)
    model.load_state_dict(model_data, strict=True, assign=True)
    del model_data

orig_model = model
num_params = sum(p.numel() for p in model.parameters())
print0(f"Number of parameters: {num_params:,}")
num_flops_per_token = model.estimate_flops()
print0(f"Estimated FLOPs per token: {num_flops_per_token:e}")

# Initialize optimizers
optimizers = model.setup_optimizers(unembedding_lr=unembedding_lr, embedding_lr=embedding_lr, matrix_lr=matrix_lr, weight_decay=weight_decay)
adamw_optimizer, muon_optimizer = optimizers

# Learning rate schedule
def get_lr_multiplier(it):
    """Learning rate multiplier based on warmup/warmdown schedule."""
    if it < warmup_ratio * num_iterations:
        return it / (warmup_ratio * num_iterations) if warmup_ratio > 0 else 1.0
    elif it > (1 - warmdown_ratio) * num_iterations:
        decay_ratio = (it - (1 - warmdown_ratio) * num_iterations) / (warmdown_ratio * num_iterations)
        return final_lr_frac + (1 - final_lr_frac) * (1 - decay_ratio) if warmdown_ratio > 0 else 1.0
    else:
        return 1.0

# Muon momentum schedule
def get_muon_momentum(it):
    """Muon optimizer momentum schedule."""
    if num_iterations <= 0:
        return 0.95  # Default for indefinite training
    frac = it / num_iterations
    return (1 - frac) * 0.85 + frac * 0.95

# Loop state
if not resuming:
    step = 0
    val_bpb = float("inf")
    min_val_bpb = float("inf")
    smooth_train_loss = 0
    total_training_time = 0
else:
    step = meta_data["step"]
    loop_state = meta_data["loop_state"]
    val_bpb = loop_state.get("val_bpb", float("inf"))
    min_val_bpb = loop_state["min_val_bpb"]
    smooth_train_loss = loop_state["smooth_train_loss"]
    total_training_time = loop_state["total_training_time"]

# Training state file
state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())

# -----------------------------------------------------------------------------
# Initialize Conversation Queue and Data Loader
print0("="*70)
print0("📥 INITIALIZING COLLABORATIVE TRAINING")
print0("="*70)
print0(f"Connecting to exploration server: {exploration_server_url}")

# Create HTTP conversation queue
try:
    conversation_queue = HTTPConversationQueue(base_url=exploration_server_url)
    print0(f"✅ Connected to exploration server")
    
    # Restore any pending conversations from previous run (if training stopped before batch completion)
    restored = conversation_queue.restore_pending()
    if restored > 0:
        print0(f"   ✅ Restored {restored} conversation(s) from previous run")
    
    queue_size = conversation_queue.qsize()
    print0(f"   Queue size: {queue_size} conversations")
except Exception as e:
    print0(f"\n❌ Failed to connect to exploration server: {e}")
    print0(f"   Make sure the exploration server is running at {exploration_server_url}")
    raise

# Initialize conversation data loader
dataloader_resume_state_dict = None if not resuming else meta_data.get("dataloader_state_dict")
print0("")
print0("🎯 Initializing conversation data loader...")
print0("   (This will wait for conversations from the exploration server)")

train_loader = conversation_data_loader_with_state(
    B=device_batch_size,
    T=max_seq_len,
    conversation_queue=conversation_queue,
    tokenizer=tokenizer,
    device=device,
    resume_state_dict=dataloader_resume_state_dict
)

# Helper for safe batch loading with timeout
def next_batch_with_timeout(loader, timeout_seconds=None):
    """
    Safely get next batch with optional timeout protection.
    
    For collaborative training, timeout_seconds=None means wait indefinitely
    (since we're waiting for user conversations).
    """
    result_queue = Queue()
    error_queue = Queue()
    
    def load_batch():
        try:
            batch = next(loader)
            result_queue.put(batch)
        except Exception as e:
            error_queue.put(e)
    
    thread = threading.Thread(target=load_batch, daemon=True)
    thread.start()
    
    # If timeout is None, wait indefinitely (for collaborative training)
    if timeout_seconds is None:
        thread.join()
    else:
        thread.join(timeout=timeout_seconds)
        if thread.is_alive():
            print0(f"\n⚠️  WARNING: DataLoader timeout after {timeout_seconds}s")
            raise TimeoutError(f"DataLoader batch fetch timed out after {timeout_seconds} seconds")
    
    if not error_queue.empty():
        error = error_queue.get()
        raise RuntimeError(f"DataLoader error: {error}") from error
    
    if not result_queue.empty():
        return result_queue.get()
    else:
        raise RuntimeError("DataLoader returned no result and no error")

# Update training state
if master_process:
    try:
        training_state = {
            'active': True,
            'step': step,
            'status': 'ready',
            'loss': None,
            'last_update': time.time(),
            'message': 'Waiting for conversations...'
        }
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
    except Exception as e:
        print0(f"Warning: Could not write training state: {e}")

print0("")
print0("✅ Collaborative training ready!")
print0("   Start conversations in the exploration UI to begin training")
print0("")

# Build validation loader (uses parquet data for validation)
def build_val_loader():
    """Build validation data loader from parquet files."""
    return tokenizing_distributed_data_loader(device_batch_size, max_seq_len, split="val", device=device)

# Load first batch
print0("")
print0("🎯 Loading first training batch...")
print0("   (Waiting for conversations from exploration server)")
print0("   (This will wait indefinitely until enough conversations are available)")
# No timeout for first batch - wait indefinitely for conversations
x, y, dataloader_state_dict = next_batch_with_timeout(train_loader, timeout_seconds=None)
print0("✅ First batch loaded!")

# -----------------------------------------------------------------------------
# Training loop
target_step = resume_from_step + num_iterations if resuming and resume_from_step > 0 else num_iterations

while True:
    last_step = step == target_step if num_iterations > 0 else False
    
    # Check for stop signal
    if os.path.exists('/tmp/nanochat_stop'):
        print0(f"\n🛑 Stop signal detected at step {step}")
        break
    
    # Evaluation
    if eval_every > 0 and step > 0 and step % eval_every == 0:
        print0(f"\n{'='*70}")
        print0(f"📊 EVALUATION at step {step}")
        print0(f"{'='*70}")
        model.eval()
        val_loader = build_val_loader()
        val_bpb = evaluate_bpb(model, val_loader, eval_tokens, device, autocast_ctx)
        model.train()
        if val_bpb < min_val_bpb:
            min_val_bpb = val_bpb
        print0(f"Validation BPB: {val_bpb:.4f} (min: {min_val_bpb:.4f})")
    
    # Core metric evaluation
    if core_metric_every > 0 and step > 0 and step % core_metric_every == 0:
        print0(f"\n{'='*70}")
        print0(f"🎯 CORE METRIC at step {step}")
        print0(f"{'='*70}")
        evaluate_model(model, tokenizer, device, autocast_ctx)
    
    # Sampling
    if sample_every > 0 and step > 0 and step % sample_every == 0:
        print0(f"\n{'='*70}")
        print0(f"📝 SAMPLING at step {step}")
        print0(f"{'='*70}")
        model.eval()
        engine = Engine(model, tokenizer, device)
        with torch.no_grad(), autocast_ctx:
            sample = engine.generate("<|bos|>", max_tokens=100, temperature=0.8, top_k=50)
        print0(f"Sample: {sample}")
        model.train()
    
    # Save checkpoint
    if save_every > 0 and step > 0 and step % save_every == 0:
        print0(f"\n💾 Saving checkpoint at step {step}...")
        save_checkpoint(checkpoint_dir, step, model, optimizers, {
            "step": step,
            "loop_state": {
                "val_bpb": val_bpb,
                "min_val_bpb": min_val_bpb,
                "smooth_train_loss": smooth_train_loss,
                "total_training_time": total_training_time
            },
            "dataloader_state_dict": None  # Conversation loader doesn't need resume state
        }, rank=ddp_rank)
    
    # Training step
    t0 = time.time()
    try:
        for micro_step in range(grad_accum_steps):
            with autocast_ctx:
                loss = model(x, y)
            train_loss = loss.detach()
            loss = loss / grad_accum_steps
            loss.backward()
            # No timeout for collaborative training - wait for conversations
            x, y, dataloader_state_dict = next_batch_with_timeout(train_loader, timeout_seconds=None)
    except torch.cuda.OutOfMemoryError as e:
        print0("\n" + "="*70)
        print0("❌ CUDA OUT OF MEMORY ERROR")
        print0("="*70)
        print0(f"Step {step}: Training failed due to insufficient GPU memory")
        raise
    
    # Gradient clipping
    if grad_clip > 0.0:
        grad_norm_tensor = torch.nn.utils.clip_grad_norm_(orig_model.parameters(), grad_clip)
        grad_norm = grad_norm_tensor.item()
    
    # Update learning rates
    lrm = get_lr_multiplier(step)
    for opt in optimizers:
        for group in opt.param_groups:
            group["lr"] = group["initial_lr"] * lrm
    
    # Update muon momentum
    muon_momentum = get_muon_momentum(step)
    for group in muon_optimizer.param_groups:
        group["momentum"] = muon_momentum
    
    # Optimizer step
    for opt in optimizers:
        opt.step()
    model.zero_grad(set_to_none=True)
    synchronize()
    t1 = time.time()
    dt = t1 - t0
    
    # Logging
    ema_beta = 0.9
    smooth_train_loss = ema_beta * smooth_train_loss + (1 - ema_beta) * train_loss.item()
    debiased_smooth_loss = smooth_train_loss / (1 - ema_beta**(step + 1))
    
    total_training_time += dt
    
    if step % 10 == 0:
        print0(f"Step {step:05d} | Loss: {train_loss.item():.4f} | Smooth: {debiased_smooth_loss:.4f} | LR: {lrm:.4f} | Time: {dt:.2f}s")
    
    # Update training state
    if master_process:
        try:
            training_state = {
                'active': True,
                'step': step,
                'status': 'training',
                'loss': float(train_loss.item()),
                'smooth_loss': float(debiased_smooth_loss),
                'queue_size': conversation_queue.qsize(),
                'last_update': time.time(),
                'message': f'Training at step {step}'
            }
            with open(state_file, 'w') as f:
                json.dump(training_state, f, indent=2)
        except:
            pass
    
    step += 1
    
    if last_step:
        break

# Final checkpoint
if master_process:
    print0(f"\n💾 Saving final checkpoint at step {step}...")
    save_checkpoint(checkpoint_dir, step, model, optimizers, {
        "step": step,
        "loop_state": {
            "val_bpb": val_bpb,
            "min_val_bpb": min_val_bpb,
            "smooth_train_loss": smooth_train_loss,
            "total_training_time": total_training_time
        },
        "dataloader_state_dict": None
    }, rank=ddp_rank)
    
    # Update final state
    try:
        training_state = {
            'active': False,
            'step': step,
            'status': 'complete',
            'loss': float(train_loss.item()),
            'last_update': time.time(),
            'message': 'Training complete'
        }
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
    except:
        pass

print0(f"\n✅ Collaborative training complete! Final step: {step}")
compute_cleanup()

