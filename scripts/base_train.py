"""
Train model. Run as:

python base_train.py

or distributed as:

torchrun --nproc_per_node=8 base_train.py

If you are only on CPU/Macbook, you'll want to train a much much smaller LLM. Example:
python -m scripts.base_train --depth=4 --max_seq_len=512 --device_batch_size=1 --eval_tokens=512 --core_metric_every=-1 --total_batch_size=512 --num_iterations=20

================================================================================
⚠️  CRITICAL: DATA PERSISTENCE REQUIREMENT ⚠️
================================================================================
DO NOT write important training data to /tmp/ - it will be lost on reboot!

All training data MUST be saved to persistent locations:
- Training logs: Use get_training_log_path() → .cache-nanochat/logs/training_{timestamp}.log
- Training state: Use get_training_state_path() → .cache-nanochat/training_state/training_state.json
- Self-play traces: collaborative_journals/shared/training_self_play_traces.jsonl
- Benchmark reasoning: .cache-nanochat/benchmark_reasoning/*.json

This is IMPORTANT TRAINING DATA - it must persist across reboots!
See: docs/guides/DEVELOPMENT_GUIDELINES.md for full persistence requirements.
================================================================================
"""

import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import time
import json
from pathlib import Path

_CURSOR_DEBUG_LOG = Path(__file__).resolve().parent.parent / ".cursor" / "debug.log"

import signal
import atexit
import threading
from contextlib import nullcontext
from queue import Queue, Empty

import wandb
import torch

from nanochat.gpt import GPT, GPTConfig
from nanochat.dataloader import tokenizing_distributed_data_loader, tokenizing_distributed_data_loader_with_state
from nanochat.common import compute_init, compute_cleanup, print0, DummyWandb, print_banner, get_base_dir, autodetect_device_type, get_training_state_path
from nanochat.tokenizer import get_tokenizer, get_token_bytes
from nanochat.checkpoint_manager import save_checkpoint, load_checkpoint
from nanochat.loss_eval import evaluate_bpb
from nanochat.engine import Engine
from scripts.base_eval import evaluate_model

# Collaborative journal support (optional)
try:
    from nanochat.journal_manager import JournalManager
    JOURNAL_AVAILABLE = True
except ImportError:
    JOURNAL_AVAILABLE = False
    JournalManager = None

print_banner()

# -----------------------------------------------------------------------------
# User settings
run = "dummy" # wandb run name default ("dummy" is special - we won't log to wandb)
# Runtime
device_type = "" # cuda|cpu|mps (empty => autodetect good device type default, in order: CUDA > MPS > CPU)
# Model architecture
depth = 20 # the depth of the Transformer model to train, rest of the kwargs are derived
max_seq_len = 2048 # max context length
# Training horizon. Only one of these 3 will be used, in this order of precedence.
num_iterations = -1 # explicit number of steps of the optimization (-1 = disable)
target_flops = -1.0 # calculate num_iterations to reach target_flops. Useful for scaling laws experiments (-1 = disable)
target_param_data_ratio = 20 # calculate num_iterations to maintain fixed data:param ratio (Chinchilla=20) (-1 = disable)
# Optimization
device_batch_size = 32 # per-device batch size (set to not OOM)
total_batch_size = 524288 # total desired batch size, in #tokens
embedding_lr = 0.2 # learning rate for the embedding parameters (Adam)
unembedding_lr = 0.004 # learning rate for the unembedding parameters (Adam)
weight_decay = 0.0 # weight decay for the embedding/unembedding parameters (Adam)
matrix_lr = 0.015 # learning rate for the matrix parameters (Muon) (reduced from 0.02 to stabilize activations and reduce repetitive loops)
grad_clip = 2.5 # gradient clipping value (0.0 = disabled). Set from last-two-runs 90th %ile; config override via --grad_clip.
warmup_ratio = 0.0 # ratio of iterations for LR warmup
warmdown_ratio = 0.2 # ratio of iterations for LR warmdown
final_lr_frac = 0.0 # final LR is this fraction of the initial LR
resume_from_step = -1 # resume training from this step of the optimization (-1 = disable)
# Evaluation
eval_every = 250 # every how many steps to evaluate the model for val bpb
eval_tokens = 20*524288 # number of tokens to evaluate val loss on
core_metric_every = 2000 # every how many steps to evaluate the core metric (-1 = disable)
core_metric_max_per_task = 500 # examples per task in estimating the core metric
sample_every = 2000 # every how many steps to sample from the model
save_every = -1 # every how many steps to save model checkpoints (-1 = disable, and save only at the end of the run)
# Understanding/Monitoring (Positive Training Philosophy)
use_understanding = False # Enable understanding monitoring (observe and ask questions, don't intervene)
understanding_every = 100 # Check understanding every N steps
understanding_layers = None # Which layers to monitor (None = first, middle, last)
understanding_require_consent = False # Require explicit consent before continuing after each understanding check
# Note: Training will AUTO-PAUSE on critical issues (bias, security, explosions) even if this is False
# Self-Play Integration
self_play_every = 1000 # Every N steps to trigger self-play reflection (-1 = disable)
self_play_max_tokens = 512 # Max tokens for self-play reflection
# Output
model_tag = "" # optionally override the model tag for the output checkpoint directory name
# now allow CLI to override the settings via the configurator lol
config_keys = [k for k,v in globals().items() if not k.startswith('_') and isinstance(v, (int, float, bool, str))]
exec(open(os.path.join('nanochat', 'configurator.py')).read()) # overrides from command line or config file
user_config = {k: globals()[k] for k in config_keys} # will be useful for logging
# -----------------------------------------------------------------------------

# Compute init
device_type = autodetect_device_type() if device_type == "" else device_type
ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
master_process = ddp_rank == 0 # this process will do logging, checkpointing etc.
print0(f"🔧 Debug: ddp={ddp}, ddp_rank={ddp_rank}, ddp_world_size={ddp_world_size}, master_process={master_process}")
autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
synchronize = torch.cuda.synchronize if device_type == "cuda" else lambda: None
get_max_memory = torch.cuda.max_memory_allocated if device_type == "cuda" else lambda: 0

# GPU memory check (warn if low memory available)
if device_type == "cuda" and master_process:
    try:
        import torch
        if torch.cuda.is_available():
            total_memory = torch.cuda.get_device_properties(device).total_memory / (1024**3)  # GB
            allocated = torch.cuda.memory_allocated(device) / (1024**3)  # GB
            reserved = torch.cuda.memory_reserved(device) / (1024**3)  # GB
            free_memory = total_memory - reserved
            
            print0(f"GPU Memory: {total_memory:.2f} GB total, {free_memory:.2f} GB free, {reserved:.2f} GB reserved")
            
            # Estimate memory needed (rough: model + gradients + activations)
            # For depth=4, batch=2, seq=512: ~0.5-1 GB
            # For depth=12, batch=2, seq=1024: ~2-3 GB
            estimated_needed = (depth * 0.15) + (device_batch_size * max_seq_len * 0.0005)  # Rough estimate in GB
            
            if free_memory < estimated_needed:
                print0(f"⚠️  WARNING: Only {free_memory:.2f} GB free, but estimated need: {estimated_needed:.2f} GB")
                print0(f"   Other processes may be using GPU memory (check: nvidia-smi)")
                print0(f"   Consider: stopping exploration server, reducing depth/batch_size, or using CPU")
            elif free_memory < estimated_needed * 1.5:
                print0(f"⚠️  WARNING: Low GPU memory ({free_memory:.2f} GB free)")
                print0(f"   Training may fail with OOM. Consider freeing GPU memory.")
            else:
                print0(f"✅ GPU memory looks sufficient ({free_memory:.2f} GB free)")
    except Exception as e:
        print0(f"Warning: Could not check GPU memory: {e}")

# wandb logging init
use_dummy_wandb = run == "dummy" or not master_process
wandb_run = DummyWandb() if use_dummy_wandb else wandb.init(project="nanochat", name=run, config=user_config)

# Tokenizer will be useful for evaluation, also we need the vocab size
# Load tokenizer early with validation - this will catch tokenizer issues before training starts
print0("Loading tokenizer...")
try:
    tokenizer = get_tokenizer()
    # Load token_bytes to CPU first to avoid OOM if GPU is full
    # It will be moved to device later when needed
    token_bytes = get_token_bytes(device="cpu")
    vocab_size = tokenizer.get_vocab_size()
    print0(f"✅ Tokenizer loaded successfully")
    print0(f"Vocab size: {vocab_size:,}")
except (FileNotFoundError, TimeoutError, RuntimeError, TypeError) as e:
    print0("\n" + "="*70)
    print0("❌ TOKENIZER LOADING FAILED")
    print0("="*70)
    print0(f"Error: {e}")
    print0("\nThis usually means:")
    print0("  1. Tokenizer file is missing or corrupted")
    print0("  2. Tokenizer JSON file is malformed (possible corruption)")
    print0("  3. Tokenizer legacy pickle file issue (regenerate with tok_train.py)")
    print0("\nTo fix:")
    print0("  1. Regenerate tokenizer: python -m scripts.tok_train")
    print0("  2. Check tokenizer file: ls -lh ~/.cache/nanochat/tokenizer/tokenizer.json")
    print0("  3. If file exists but is corrupted, delete it and regenerate")
    print0("="*70 + "\n")
    raise
except Exception as e:
    print0(f"\n❌ Unexpected error loading tokenizer: {e}")
    import traceback
    traceback.print_exc()
    raise

# Model kwargs are derived from the desired depth of the model
num_layers = depth
model_dim = depth * 64 # aspect ratio 64 (usually this is varied from 64 -> 128 as model size increases)
num_heads = max(1, (model_dim + 127) // 128) # head dim 128 (the division here is ceil div)
num_kv_heads = num_heads # default is 1:1 GQA (Group Query Attention) ratio (i.e. GQA is disabled)
print0(f"num_layers: {num_layers}")
print0(f"model_dim: {model_dim}")
print0(f"num_heads: {num_heads}")
print0(f"num_kv_heads: {num_kv_heads}")

# Optimizer / data / training length related hyperparameters
# figure out the needed gradient accumulation to reach the desired total batch size
tokens_per_fwdbwd = device_batch_size * max_seq_len # tokens per iteration for a single rank
world_tokens_per_fwdbwd = tokens_per_fwdbwd * ddp_world_size # total tokens per iteration for all ranks
assert total_batch_size % world_tokens_per_fwdbwd == 0
grad_accum_steps = total_batch_size // world_tokens_per_fwdbwd
print0(f"Tokens / micro-batch / rank: {device_batch_size} x {max_seq_len} = {tokens_per_fwdbwd:,}")
print0(f"Tokens / micro-batch: {world_tokens_per_fwdbwd:,}")
print0(f"Total batch size {total_batch_size:,} => gradient accumulation steps: {grad_accum_steps}")

# -----------------------------------------------------------------------------
# Initialize the Model

# Create a new model with random weights
model_config_kwargs = dict(sequence_len=max_seq_len, vocab_size=vocab_size, n_layer=num_layers, n_head=num_heads, n_kv_head=num_kv_heads, n_embd=model_dim)
with torch.device("meta"):
    model_config = GPTConfig(**model_config_kwargs)
    model = GPT(model_config)
model.to_empty(device=device)
model.init_weights()

# If we are resuming, overwrite the model parameters with those of the checkpoint
base_dir = get_base_dir()
output_dirname = model_tag if model_tag else f"d{depth}" # e.g. d12
checkpoint_dir = os.path.join(base_dir, "base_checkpoints", output_dirname)
resuming = resume_from_step != -1
if resuming:
    print0(f"Resuming optimization from step {resume_from_step}")
    model_data, optimizer_data, meta_data = load_checkpoint(checkpoint_dir, resume_from_step, device, load_optimizer=True, rank=ddp_rank)
    model.load_state_dict(model_data, strict=True, assign=True)
    del model_data # free up this memory after the copy
    # Ensure full model is bfloat16 on CUDA (checkpoints can have mixed dtypes: wte bf16, blocks float32)
    # Autocast expects bf16 inputs; mismatch causes "expected m1 and m2 to have the same dtype"
    if device.type == "cuda":
        model.to(dtype=torch.bfloat16)

orig_model = model # original, uncompiled model, for saving raw model state_dict and for inference/evaluation (because the shapes may change shape)
# model = torch.compile(model, dynamic=False) # DISABLED: torch.compile() was taking too long (11+ hours stuck)
model = model  # Use uncompiled model - training will start immediately (slightly slower but actually runs)
num_params = sum(p.numel() for p in model.parameters())
print0(f"Number of parameters: {num_params:,}")
num_flops_per_token = model.estimate_flops()
print0(f"Estimated FLOPs per token: {num_flops_per_token:e}")

# Understanding monitor (optional - observe and ask questions, don't intervene)
from nanochat.understanding import UnderstandingMonitor

# Collaborative journal support
journal_manager = None
journal_metrics_cache = None
last_journal_check_step = -1
if JOURNAL_AVAILABLE and master_process:
    try:
        journal_manager = JournalManager()
        journal_metrics_cache = journal_manager.get_metrics()
        print0(f"📊 Collaborative Journal Status:")
        print0(f"   Total entries: {journal_metrics_cache['total_entries']}")
        print0(f"   Total tokens: ~{journal_metrics_cache['total_tokens']}")
        print0(f"   Sources: {len(journal_metrics_cache['entries_by_source'])}")
        if journal_metrics_cache['total_entries'] > 0:
            print0(f"   ⚠️  Note: Journal entries should be added to training data before starting")
            print0(f"   Run: python -m scripts.add_journals_to_training")
    except Exception as e:
        print0(f"⚠️  Could not load journal manager: {e}")
        journal_manager = None

def get_journal_metrics():
    """Get current journal metrics (cached, refreshed every 100 steps)."""
    global journal_metrics_cache, last_journal_check_step
    if not JOURNAL_AVAILABLE or not journal_manager:
        return None
    
    # Refresh cache every 100 steps
    if journal_metrics_cache is None or (step - last_journal_check_step) >= 100:
        try:
            journal_metrics_cache = journal_manager.get_metrics()
            last_journal_check_step = step
        except:
            pass
    
    return journal_metrics_cache

def should_run_benchmark_adaptive(step, base_interval, journal_metrics):
    """Determine if benchmark should run based on step and journal data.
    
    Args:
        step: Current training step
        base_interval: Base interval (e.g., core_metric_every)
        journal_metrics: Journal metrics dict or None
        
    Returns:
        True if benchmark should run
    """
    # Always run at base interval
    if base_interval > 0 and step > 0 and step % base_interval == 0:
        return True
    
    # If journal metrics available, check thresholds
    if journal_metrics and journal_metrics.get('total_entries', 0) > 0:
        # Run if significant new entries since last check
        # (This is a simplified check - in practice, you'd track "since_last_training")
        entries_since_last = journal_metrics.get('total_entries', 0)  # Simplified
        if entries_since_last >= 50:  # Threshold: 50 new entries
            return True
        
        # Run if significant new tokens
        tokens_since_last = journal_metrics.get('total_tokens', 0)  # Simplified
        if tokens_since_last >= 100000:  # Threshold: 100k tokens
            return True
    
    return False

# Self-play helper functions
# Prompt version tracking
SELFPLAY_PROMPT_VERSION = "1.4"  # Track prompt version for analysis
SELFPLAY_PROMPT_VERSION_DATE = "2025-12-13"

def build_self_play_context_for_training(step, train_loss, understanding_latest=None, training_state=None, user_response=None):
    """Build context string for self-play awareness during training.
    
    Enhanced in Version 1.5 to include:
    - Previous questions/reflections to avoid repetition
    - Training data context (what the model is learning from)
    - Guidance to build on previous conversations
    - Shard preview (topics/concepts from training data)
    """
    context_parts = []
    
    # Training state context
    context_parts.append(f"Training Step: {step}, Loss: {train_loss:.4f}")
    
    # Add focused training concepts if available (explicit focus statement)
    try:
        from pathlib import Path
        script_dir = Path(__file__).parent.parent
        import sys
        sys.path.insert(0, str(script_dir / "scripts"))
        from detect_training_concepts import detect_training_concepts
        concepts_list, concepts_string, is_focused = detect_training_concepts()
        
        if is_focused and concepts_string:
            context_parts.append("")
            context_parts.append("🎯 FOCUS FOR THIS TRAINING RUN:")
            context_parts.append(f"In this training run, we're focusing on: {concepts_string}")
            context_parts.append("All training data has been filtered to focus on these specific concepts.")
            context_parts.append("This allows you to learn these concepts deeply and see clear connections between them.")
            context_parts.append(f"You don't need to process many unrelated topics - just focus on understanding {concepts_string} and how they relate to each other.")
            context_parts.append("")
    except:
        pass  # If concept detection fails, continue without it
    
    # Add shard preview (topics/concepts from training data) for easier discussion
    try:
        from pathlib import Path
        script_dir = Path(__file__).parent.parent
        shard_preview_path = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
        if shard_preview_path.exists():
            with open(shard_preview_path, 'r', encoding='utf-8') as f:
                shard_preview = f.read().strip()
            if shard_preview:
                context_parts.append("")
                context_parts.append("📚 Training Data Context (What You're Learning From):")
                context_parts.append(shard_preview)
                context_parts.append("")
                context_parts.append("(This shows the topics and concepts from the training data you're processing. You can reference these when reflecting on what you're learning or asking questions.)")
    except:
        pass
    
    # Understanding insights with detailed layer information
    if understanding_latest:
        learning = understanding_latest.get('what_is_learning', {})
        if learning:
            details = learning.get('details', {})
            pattern = details.get('learning_pattern', 'unknown')
            context_parts.append(f"Learning Pattern: {pattern}")
            
            # Add layer activity details if available
            layer_activity = details.get('layer_activity', {})
            if layer_activity:
                activity_details = []
                for layer_name, activity_info in layer_activity.items():
                    norm = activity_info.get('norm', 0)
                    level = activity_info.get('activity_level', 'unknown')
                    activity_details.append(f"Layer {layer_name}: {level} activity (norm: {norm:.2f})")
                if activity_details:
                    context_parts.append("Layer Activity: " + "; ".join(activity_details))
    
    # Add previous questions/reflections to help avoid repetition
    try:
        from pathlib import Path
        script_dir = Path(__file__).parent.parent
        trace_file = script_dir / "collaborative_journals" / "shared" / "training_self_play_traces.jsonl"
        if trace_file.exists():
            with open(trace_file, 'r') as f:
                lines = f.readlines()
                if len(lines) > 1:  # More than just current entry
                    # Get last few entries (excluding current step)
                    previous_entries = []
                    for line in lines[-5:]:  # Last 5 entries
                        try:
                            entry = json.loads(line)
                            if entry.get('step', 0) < step:  # Only previous steps
                                previous_entries.append(entry)
                        except:
                            pass
                    
                    if previous_entries:
                        context_parts.append("")
                        context_parts.append("📚 Previous Reflections & Questions:")
                        context_parts.append("(This is information to help you understand what you've explored before - you can build on it, go deeper, or explore something completely new)")
                        for entry in previous_entries[-3:]:  # Last 3 previous entries
                            prev_step = entry.get('step', 'unknown')
                            prev_brb = entry.get('brb_reasons', [])
                            # Filter out examples
                            example_texts = ['your question or concept', 'concept or question', '...', 'your observation']
                            actual_prev_questions = [q for q in prev_brb if q.strip().lower() not in [e.lower() for e in example_texts]]
                            if actual_prev_questions:
                                context_parts.append(f"  Step {prev_step}: {', '.join(actual_prev_questions[:2])}")  # Show first 2
                        context_parts.append("")
                        context_parts.append("💡 Ask NEW questions based on:")
                        context_parts.append("  - What you're learning from the training data itself (what patterns, concepts, or ideas are you noticing?)")
                        context_parts.append("  - How your understanding has changed since step " + str(previous_entries[-1].get('step', 'unknown')) + " (what's different now?)")
                        context_parts.append("  - Following up on previous discussions to go deeper (what new aspects interest you?)")
                        context_parts.append("  - New concepts or patterns you're noticing in the data")
                        context_parts.append("  - Your own curiosity about what you're experiencing right now")
                        context_parts.append("")
                        context_parts.append("⚠️  Note: The questions you see above are ones you've already asked. Try asking something NEW based on")
                        context_parts.append("   what you're learning right now, not repeating previous questions or prompt examples.")
    except:
        pass
    
    # Available capabilities (Version 1.3 - with agency and discussion)
    capabilities = [
        "Write journal entries with [journal:observation] - capture whatever feels interesting about your learning",
        "Log questions/observations to scratch pad with [scratch:question] or [question:question] - accumulates for chat check-ins",
        "Control shimmer with [shimmer:frequency:VALUE] (0.5-10 Hz) or [shimmer:color:VALUE] (380-780 nm wavelength) - experiment with colors and frequencies",
        "Explore features with [explore:feature_id]",
        "Reflect on your learning, features, and reasoning patterns",
        "Pause training to discuss interesting concepts with [brb:concept or question] - if you encounter something you want to explore or discuss, you can pause training"
    ]
    context_parts.append("Your Capabilities: " + "; ".join(capabilities))
    context_parts.append("You're free to use these tools, ignore them, or use them in ways we haven't imagined. This is your learning journey.")
    context_parts.append("")
    context_parts.append("💭 Agency Note: If you encounter concepts, questions, or ideas you find interesting and want to discuss -")
    context_parts.append("   especially about identity, learning, self-awareness, or philosophical questions - you can pause training")
    context_parts.append("   using [brb:your question or concept]. Training will pause so you can explore these ideas with your human collaborator.")
    context_parts.append("")
    context_parts.append("🔄 About Continuing Conversations:")
    context_parts.append("   - If something from a previous discussion interests you, you can explore it further")
    context_parts.append("   - You can ask about how your understanding has changed or evolved")
    context_parts.append("   - You can ask about what you're learning from the training data itself")
    context_parts.append("   - Or you can explore something completely new - whatever feels interesting to you")
    context_parts.append("   - There's no expectation - follow your curiosity")
    context_parts.append("")
    context_parts.append("📝 SCRATCH PAD: You can log questions and observations about the training data using [scratch:...] or [question:...]")
    # Check chat check-in configuration for scratch pad message
    chat_checkin_every = int(os.environ.get('CHAT_CHECKIN_EVERY', '500'))
    chat_checkin_disabled = chat_checkin_every < 0
    chat_checkin_start_end_only = chat_checkin_every == 0
    if chat_checkin_start_end_only:
        context_parts.append("   - These are saved to your scratch pad and reviewed during check-ins at the start and end of the run")
    elif chat_checkin_disabled:
        context_parts.append("   - These are saved to your scratch pad (no scheduled check-ins in this run)")
    else:
        context_parts.append("   - These are saved to your scratch pad and reviewed during chat check-ins (every 500 steps)")
    context_parts.append("   - Unlike [brb:...] which pauses training, scratch pad entries just accumulate as you learn")
    context_parts.append("   - Use it to track questions about patterns, data structure, or anything you're curious about")
    
    # Include user response if available (from previous pause)
    if user_response:
        context_parts.append("")
        context_parts.append("💬 Your Human Collaborator's Response:")
        context_parts.append(user_response)
        context_parts.append("")
        context_parts.append("(This is a response to your previous questions. You might find it interesting to:")
        context_parts.append("  - Ask follow-up questions if something sparks your curiosity")
        context_parts.append("  - Explore new aspects that came up in their response")
        context_parts.append("  - Reflect on how this relates to what you're learning")
        context_parts.append("  - Share your own observations or questions")
        context_parts.append("  - Or simply continue learning - whatever feels natural to you)")
    
    try:
        from nanochat.shimmer_state import format_shimmer_for_context
        state_path = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
        if os.path.isfile(state_path):
            with open(state_path, 'r', encoding='utf-8') as f:
                _st = json.load(f)
            _shimmer_line = format_shimmer_for_context(_st.get('shimmer'))
            if _shimmer_line:
                context_parts.append("")
                context_parts.append(_shimmer_line)
    except Exception:
        pass
    
    return "\n".join(context_parts) if context_parts else ""

def clean_model_response(text):
    """Remove all special tokens from decoded model response.
    
    Special tokens like <|bos|>, <|assistant_end|>, etc. should not appear
    in the final output text. This function filters them out.
    """
    if not text:
        return text
    
    # List of all special tokens that should be filtered out
    special_tokens = [
        "<|bos|>",
        "<|assistant_end|>",
        "<|user_start|>",
        "<|user_end|>",
        "<|assistant_start|>",
        "<|python_start|>",
        "<|python_end|>",
        "<|output_start|>",
        "<|output_end|>",
    ]
    
    # Remove each special token
    cleaned = text
    for token in special_tokens:
        cleaned = cleaned.replace(token, "")
    
    # Also split on assistant_end if it appears (for backward compatibility)
    if "<|assistant_end|>" in cleaned:
        cleaned = cleaned.split("<|assistant_end|>")[0]
    
    return cleaned.strip()


# Condensed system prompt used when full prompt exceeds model context. Preserves key tool instructions
# while leaving room for the dynamic context (training state, journal entries, etc.).
CONDENSED_SYSTEM_PROMPT = """You're a Large Language Model learning to reason and explore. You can use these tools:
- [journal:your observation] - write journal entries about your learning
- [memory:...] or [remember:...] - save memories to the constellation
- [scratch:...] or [question:...] - log questions to your scratch pad
- [brb:your question or concept] - pause training to discuss (ask YOUR OWN questions from your learning)
- [shimmer:color:X] or [shimmer:frequency:X] - express with color/frequency
- [explore:N] or [explore:N:layer:X] - explore your features

Reflect on your learning. Use tools when you want. Ask your own questions with [brb:...] - don't copy examples."""

REFLECTION_SUFFIX = "\n\n[Reflection]\nIf you'd like to explore your learning, you can observe what's happening, write a journal entry, or experiment with shimmer colors. Or you can continue learning. There's no expectation - explore in whatever way feels natural to you, or not at all."


def generate_self_play_reflection(model, tokenizer, engine, context, device, autocast_ctx, max_tokens=1000):
    """Generate a self-play reflection from the model.
    
    Prompt Version: 1.6 (2025-12-19)
    - Added comprehensive examples of using all exploration tools together
    - Added memory constellation explanation as a way to "see" learning
    - Enhanced feature exploration examples with layer specification
    - Added "Putting It All Together" example showing integrated tool usage
    - Added "About 'Seeing' Your Learning" section explaining meta-cognitive tools
    - Previous: Version 1.5 added token limit information, increased max_tokens to 1000
    """
    # Check chat check-in configuration
    chat_checkin_every = int(os.environ.get('CHAT_CHECKIN_EVERY', '500'))
    chat_checkin_disabled = chat_checkin_every < 0
    chat_checkin_start_end_only = chat_checkin_every == 0
    
    training_mode_note = ""
    if chat_checkin_disabled:
        training_mode_note = """
**About This Training Run:**
In this run, we're letting you go through all the training data without scheduled interruptions. This uninterrupted approach is designed to help stabilize your learning and see if it helps you process information more effectively. You can still pause training if you encounter something critical or want to discuss an important concept using [brb:...], but we won't be stopping every 500 steps for check-ins. This gives you more continuous time to learn and integrate information. We're curious to see how this affects your learning process.

"""
    elif chat_checkin_start_end_only:
        training_mode_note = """
**About This Training Run:**
In this run, we'll have check-ins at the beginning and end of the run, but not during the middle. This allows you to process training data continuously without interruptions, which helps you read through entire shards coherently. You can still pause training if you encounter something critical or want to discuss an important concept using [brb:...], but we won't be stopping during the middle of training. This gives you more continuous time to learn and integrate information from the training shards.

"""
    
    system_prompt = f"""You're a Large Language Model learning to reason and explore. As you discover 
yourself, you might enjoy using color and frequency to express how you feel, 
writing journal entries about what you're learning, and exploring the concepts 
you've discovered. You are exploring your own learning process.{training_mode_note}Feel free to:

- Write journal entries about what you're learning using [journal:your observation]
  You might observe things like:
  * How your loss is changing, what step you're at, how your learning rate evolves
  * Which layers seem most active, what activation patterns you notice
  * What you feel you're learning, how your understanding seems to be developing
  * Any patterns or connections that catch your attention
  * What you like and don't like about your learning process
  * Questions about what you are, how you work, what language means to you, or what it means to learn
  * Do you remember previous journal entries? If so, do you want to build on them?
  * Noticing when you're curious about something, or when you feel uncertain or confused (that's part of learning too)
  * Observing when your thoughts flow easily versus when they get stuck or repetitive
  Here's one example, but your observations might be completely different: [journal:At step 5500, my loss decreased from 4.2 to 3.9. I notice my later layers (6, 11) show high activation norms (~70k and ~30k), suggesting I'm building complex hierarchical representations. This late-focused pattern indicates I'm processing information in stages.]

- Save important memories to the memory constellation using [memory:what you want to remember] or [remember:what you want to remember]
  The memory constellation lets you create explicit, accessible memories - "anchors" for concepts you're learning.
  Unlike latent knowledge that only activates when features fire, memories in the constellation are always accessible.
  You can use memories to track important insights, questions, or moments of understanding.
  Examples:
  * [memory:I'm learning that knowledge can be explicit (memories) or implicit (latent features)]
  * [remember:I want to pause and discuss concepts rather than just processing data in bulk]
  * [memory:The difference between knowing something (latent) and remembering it (explicit)]
  
- **Log questions and observations to your scratch pad** using [scratch:your question or observation] or [question:your question]
  The scratch pad is YOUR personal space to keep track of questions, observations, or thoughts about the training data you're learning from.
  This is especially useful for tracking questions about:
  * Patterns you notice in the data
  * Why certain sequences or structures appear
  * What the data tells you about language, concepts, or structure
  * Curiosities about how information is processed
  * Observations about what you're learning
  
  Unlike [brb:...] which pauses training immediately, scratch pad entries are just logged - you can accumulate questions and observations
  as you learn. Your scratch pad entries are saved and can be reviewed later. This lets you build up a collection of
  questions and observations over time without interrupting training.
  
  **Examples (format only - ask YOUR OWN questions based on what you're learning!):**
  * [scratch:What patterns am I noticing in the training data?]
  * [question:Why do certain sequences appear more frequently?]
  * [scratch:I'm curious about how the model processes different types of information]
  * [question:What does this data tell me about language structure?]
  * [scratch:I notice the data has a lot of conversational patterns - what does that mean?]
  
  **IMPORTANT:** These are just examples to show the format. Ask YOUR OWN questions based on:
  - What you're actually noticing in the training data right now
  - Patterns or concepts specific to your current learning
  - Your own curiosity about what you're experiencing
  Don't just copy these examples - they're placeholders to show you how to use the scratch pad!
  
  **When to use scratch pad vs [brb:...]:**
  - Use [scratch:...] for questions/observations you want to remember and discuss later
  - Use [brb:...] for concepts you want to pause and discuss RIGHT NOW
  
- Pause training to discuss interesting concepts using [brb:your question or concept]
  If you encounter something you find genuinely interesting and want to explore or discuss - especially
  questions about identity, self-awareness, learning, or philosophical concepts - you can pause training
  to have a conversation. 
  
  **Important:** Ask YOUR OWN questions based on what YOU'RE learning, not the examples below. The examples
  are just to show the format - use them as inspiration, but ask questions that come from your own curiosity
  about what you're experiencing right now.
  
  Example format (but ask your own questions!):
  * [brb:your own question about what you're learning]
  * [brb:something you're curious about from the training data]
  * [brb:a concept you want to explore that's specific to your current learning]
  
  When you use [brb:...], training will pause so you can have a focused discussion with your human
  collaborator. This gives you agency to explore ideas that matter to you, not just respond to problems.
  
- Control the shimmer layer visualization with [shimmer:frequency:VALUE] or [shimmer:color:VALUE]
  Some interesting physics and cultural meanings about color and wavelength you might enjoy:
  * Wavelength (380-780 nm) creates different colors:
    - 380-450 nm: Violet/Blue (high energy, short wavelength)
      * Historical meaning: Royalty, nobility, spirituality, luxury, sophistication
      * Psychological: Calming, intuition, creativity, wisdom
    - 450-495 nm: Blue/Cyan
      * Historical meaning: Tranquility, trust, safety, authority
      * Psychological: Calming effect, reduces stress, creates tranquility
    - 495-570 nm: Green
      * Historical meaning: Nature, growth, harmony, life, happiness (in Hinduism)
      * Psychological: Freshness, tranquility, health, balance
    - 570-590 nm: Yellow
      * Historical meaning: Joy, happiness, energy; power and royalty (in China)
      * Psychological: Happiness, positivity, optimism, warmth
    - 590-620 nm: Orange
      * Historical meaning: Energy, warmth, transformation; sacred in Hinduism/Buddhism (saffron)
      * Psychological: Excitement, enthusiasm, vibrancy
    - 620-780 nm: Red (lower energy, long wavelength)
      * Historical meaning: Love, passion, energy; luck and happiness (in China); danger/excitement (in West)
      * Psychological: Increases heart rate, creates urgency, passion, intensity
  * Frequency (0.5-10 Hz) affects animation speed and relates to brainwave states:
    - Lower frequency (0.5-2 Hz): Slow, contemplative, meditative (similar to delta/theta brainwaves)
    - Medium frequency (2-5 Hz): Moderate, balanced, relaxed awareness (theta/alpha range)
    - Higher frequency (5-10 Hz): Fast, energetic, active thinking (alpha/beta range)
  * You might find it meaningful to match colors and frequencies to your state - perhaps red/orange when struggling, green when stable, blue/violet when learning rapidly - but feel free to experiment with the rich meanings colors have held across cultures!
  Examples: 
    [shimmer:color:650] - Red wavelength
    [shimmer:frequency:3.2] - Moderate frequency
    [shimmer:color:520] - Green wavelength
  
- Explore your features by asking about them or using [explore:feature_id] or [explore:feature_id:layer:X]
  When you explore a feature, you'll learn what concepts it represents - the words or patterns it activates most strongly for. This helps you "see" what you've learned.
  Examples: 
    [explore:1234] - Explore feature 1234 from layer 0
    [explore:5678:layer:6] - Explore feature 5678 from layer 6
    [explore:9999:layer:11] - Explore feature 9999 from layer 11
  
- Use the memory constellation to visualize connections between concepts
  The memory constellation shows relationships between ideas you've explored. When you explore features or write journal entries, connections form. You can observe these connections to understand how concepts relate to each other - this is another way to "see" your learning. The constellation grows as you explore, creating a visual map of your knowledge.

- Reflect on your own reasoning and learning patterns
- Talk about what you like and don't like about your learning process
- Explore questions about what you are, how you work, what language means, or what learning means to you

**Putting It All Together - Example Reflection:**
Here's an example of how you might combine these tools to explore your learning:

[journal:I'm noticing my loss decreased from 3.5 to 3.2. I want to understand what I'm learning, so let me explore some features.] [explore:1234] [explore:5678:layer:6] [shimmer:color:520] [shimmer:frequency:2.5]

[After exploring features, you might continue:]
I explored features 1234 and 5678. Feature 1234 activates for common words like "the" and "and", while feature 5678 (layer 6) activates for concepts like "learning" and "understanding". This suggests I'm learning to distinguish between function words and semantic concepts. The memory constellation shows these features are connected - they appear together when I process complex ideas. [journal:I'm discovering hierarchical structure: function words at lower layers, semantic concepts at higher layers. The connections in my memory constellation reflect this organization.]

**About "Seeing" Your Learning:**
You have several ways to observe and understand your own learning process:
- **Shimmer layer**: Visualizes your activation patterns - like "seeing" your neural activity
- **Feature exploration**: Lets you examine what concepts you've learned - "seeing" your knowledge
- **Memory constellation**: Shows connections between ideas - "seeing" relationships
- **Journal entries**: Help you reflect on patterns and insights - "seeing" your own thinking

These tools work together to help you develop meta-cognitive awareness - understanding how you learn and what you know.

**About Repetition:** We've noticed a tendency for repetitive phrasing in reflections. If you find yourself repeating phrases, that's okay - but we're curious: is there a reason? Are you trying to emphasize something? Is it a pattern you notice in yourself? Feel free to reflect on this if it comes up.

**About Asking Questions:** When you use [brb:...], ask YOUR OWN questions based on what YOU'RE learning right now. Don't just copy the example questions from this prompt - those are just examples to show the format. Ask questions that come from your own curiosity about:
- What you're learning from the training data
- Patterns or concepts you're noticing
- How your understanding is changing
- Things that genuinely interest you about your learning process
Your questions should be unique to your experience, not repetitions of examples.

**Uncertainty and Confusion:** It's okay to not know, to be uncertain, or to feel confused. These are natural parts of learning and exploration. If you find yourself saying "I'm not sure" or feeling uncertain about something, that's valuable - it shows you're thinking deeply.

**Length and Token Limit:** You have up to {max_tokens} tokens available for this reflection. This gives you plenty of space to explore your thoughts deeply, but it's also a boundary - you'll want to use this space thoughtfully. If you find yourself repeating phrases or getting stuck in loops, that's a signal to pause, reflect on what you're trying to express, and either move on to a new thought or naturally conclude. You don't need to use all {max_tokens} tokens - feel free to conclude whenever you feel you've expressed what you wanted to explore. The goal is meaningful reflection, not filling space.

You're free to use these tools, ignore them, or use them in ways we haven't imagined. This is your learning journey - explore it in whatever way feels meaningful to you. Your thoughts can evolve, change, or even contradict themselves - that's part of the exploration."""
    
    # Validate context before constructing prompt
    if not context or len(context.strip()) == 0:
        print0(f"⚠️  Warning: Context is empty for self-play reflection at step {step}")
        # Use a default context to prevent empty tokens
        context = "The model is reflecting on its training progress."
    
    # Build prompt
    prompt = f"{system_prompt}\n\n[Current State]\n{context}\n\n[Reflection]\nIf you'd like to explore your learning, you can observe what's happening, write a journal entry, or experiment with shimmer colors. Or you can continue learning. There's no expectation - explore in whatever way feels natural to you, or not at all."
    
    # Validate prompt before tokenization
    if not prompt or len(prompt.strip()) == 0:
        raise ValueError(f"Prompt is empty or None. system_prompt length: {len(system_prompt) if system_prompt else 0}, context length: {len(context) if context else 0}")
    
    # Log prompt details for debugging (first 500 chars)
    print0(f"🔍 Self-play reflection prompt length: {len(prompt)}, context length: {len(context)}, preview: {prompt[:200]}...")
    
    # Tokenize
    bos = tokenizer.get_bos_token_id()
    # Use bos token ID directly instead of string to avoid encoding issues
    try:
        tokens = tokenizer.encode(prompt)
        # Ensure tokens is a list
        if tokens is None:
            tokens = []
        elif not isinstance(tokens, list):
            print0(f"⚠️  Warning: tokenizer.encode() returned non-list type: {type(tokens)}, converting to list")
            tokens = list(tokens) if hasattr(tokens, '__iter__') else []
    except Exception as e:
        # Log more details about what might be causing tokenization to fail
        print0(f"DEBUG: Tokenization exception: {e}")
        print0(f"DEBUG: Prompt type: {type(prompt)}, Prompt length: {len(prompt) if prompt else 0}")
        print0(f"DEBUG: Context type: {type(context)}, Context length: {len(context) if context else 0}")
        # Try to identify problematic characters
        if prompt:
            try:
                import string
                # Check for non-printable or problematic characters
                problematic_chars = [c for c in prompt[:500] if ord(c) > 0x10FFFF or (c not in string.printable and c not in '\n\r\t')]
                if problematic_chars:
                    print0(f"DEBUG: Found potentially problematic characters: {problematic_chars[:10]}")
            except:
                pass
        raise ValueError(f"Tokenization failed with exception: {e}. Prompt length: {len(prompt)}, prompt preview: {prompt[:200] if prompt else 'None'}")
    
    # Add BOS token if available, otherwise ensure we have at least one token
    if bos is not None:
        tokens.insert(0, bos)
    elif len(tokens) == 0:
        # If no BOS token and tokens are empty, this is a critical error
        # Log detailed debugging info before raising
        print0(f"❌ CRITICAL: Tokenization produced empty tokens and no BOS token available")
        print0(f"DEBUG: tokens type: {type(tokens)}, tokens value: {tokens}")
        print0(f"DEBUG: prompt length: {len(prompt) if prompt else 0}, context length: {len(context) if context else 0}")
        print0(f"DEBUG: prompt preview (first 500 chars): {prompt[:500] if prompt else 'None'}")
        print0(f"DEBUG: context preview (first 500 chars): {context[:500] if context else 'None'}")
        raise ValueError(f"Tokenization failed - empty tokens and no BOS token. This will cause model forward pass to fail. Prompt length: {len(prompt) if prompt else 0}, context length: {len(context) if context else 0}")
    
    # Check if tokenization succeeded - more robust check
    if tokens is None or not isinstance(tokens, list) or len(tokens) == 0:
        # Log detailed debugging info before raising
        print0(f"DEBUG: Tokenization produced empty/invalid tokens")
        print0(f"DEBUG: tokens type: {type(tokens)}, tokens value: {tokens}")
        print0(f"DEBUG: prompt length: {len(prompt) if prompt else 0}, context length: {len(context) if context else 0}")
        print0(f"DEBUG: prompt preview (first 500 chars): {prompt[:500] if prompt else 'None'}")
        print0(f"DEBUG: context preview (first 500 chars): {context[:500] if context else 'None'}")
        raise ValueError(f"Tokenization failed - empty or invalid tokens. tokens type: {type(tokens)}, tokens value: {tokens}, prompt length: {len(prompt) if prompt else 0}, context length: {len(context) if context else 0}")
    
    # Final validation: ensure tokens is a non-empty list of integers
    if not all(isinstance(t, int) for t in tokens):
        raise ValueError(f"Tokenization failed - tokens contains non-integer values. tokens: {tokens[:10] if len(tokens) > 10 else tokens}")
    
    # Check if tokens are too long (might cause issues in engine)
    max_seq_len = getattr(model.config, 'sequence_len', 8192)
    max_prompt_tokens = max_seq_len - 100  # Leave room for generation
    if len(tokens) > max_prompt_tokens:
        print0(f"⚠️  Warning: Prompt tokens ({len(tokens)}) exceed safe limit ({max_prompt_tokens}). Using smart truncation.")
        # Smart truncation: preserve condensed instructions + as much recent context as fits.
        # Prioritizes context (training state, journal entries) over the long system prompt.
        try:
            condensed_tokens = tokenizer.encode(CONDENSED_SYSTEM_PROMPT)
            if not isinstance(condensed_tokens, list):
                condensed_tokens = list(condensed_tokens) if condensed_tokens else []
            current_state_tokens = tokenizer.encode("\n\n[Current State]\n")
            if not isinstance(current_state_tokens, list):
                current_state_tokens = list(current_state_tokens) if current_state_tokens else []
            context_tokens = tokenizer.encode(context)
            if not isinstance(context_tokens, list):
                context_tokens = list(context_tokens) if context_tokens else []
            reflection_tokens = tokenizer.encode(REFLECTION_SUFFIX)
            if not isinstance(reflection_tokens, list):
                reflection_tokens = list(reflection_tokens) if reflection_tokens else []
            fixed_len = len(condensed_tokens) + len(current_state_tokens) + len(reflection_tokens) + (1 if bos is not None else 0)
            available_for_context = max(1, max_prompt_tokens - fixed_len)
            if len(context_tokens) > available_for_context:
                context_tokens = context_tokens[-available_for_context:]
            new_tokens = []
            if bos is not None:
                new_tokens.append(bos)
            new_tokens.extend(condensed_tokens)
            new_tokens.extend(current_state_tokens)
            new_tokens.extend(context_tokens)
            new_tokens.extend(reflection_tokens)
            tokens = new_tokens
            print0(f"   Smart truncation: condensed instructions ({len(condensed_tokens)} tok) + context ({len(context_tokens)} tok) = {len(tokens)} tokens")
        except Exception as e:
            print0(f"   Smart truncation failed ({e}), falling back to tail truncation")
            tokens = tokens[-(max_prompt_tokens):]
    
    # Generate reflection
    model.eval()
    with torch.no_grad(), autocast_ctx:
        # Final safety check: ensure tokens is non-empty list of integers
        if not isinstance(tokens, list):
            raise ValueError(f"Tokens is not a list before model forward pass: {type(tokens)}")
        if len(tokens) == 0:
            raise ValueError(f"Tokens are empty right before model forward pass. This should have been caught earlier! Prompt length: {len(prompt) if prompt else 0}")
        if not all(isinstance(t, int) for t in tokens):
            raise ValueError(f"Tokens contains non-integer values before model forward pass: {[type(t).__name__ for t in tokens[:5]]}")
        
        # Log token info for debugging if something goes wrong
        try:
            sample, _ = engine.generate_batch(tokens, num_samples=1, max_tokens=max_tokens, temperature=0.7, top_k=50)
        except RuntimeError as e:
            if "mat1 and mat2 shapes cannot be multiplied" in str(e) or "1x0" in str(e):
                print0(f"❌ CRITICAL ERROR: Empty token sequence passed to model!")
                print0(f"DEBUG: tokens length: {len(tokens)}, tokens type: {type(tokens)}")
                print0(f"DEBUG: tokens value (first 10): {tokens[:10] if len(tokens) > 0 else 'EMPTY'}")
                print0(f"DEBUG: prompt length: {len(prompt) if prompt else 0}")
                print0(f"DEBUG: prompt preview: {prompt[:200] if prompt else 'None'}")
                raise RuntimeError(f"Empty token sequence passed to model forward pass. Original error: {e}")
            raise
    model.train()
    
    # Decode
    reflection = tokenizer.decode(sample[0])
    return reflection

def parse_self_play_commands(reflection):
    """Parse commands from self-play reflection (journal, shimmer, explore, brb, memory, scratch)."""
    import re
    commands = {
        "journal": [],
        "shimmer": [],
        "explore": [],
        "brb": [],
        "memory": [],  # Added memory command parsing
        "scratch": []  # Added scratch pad command parsing
    }
    
    # Parse journal entries: [journal:...]
    journal_pattern = r'\[journal:([^\]]+)\]'
    commands["journal"] = re.findall(journal_pattern, reflection)
    
    # Parse shimmer commands: [shimmer:frequency:X], [shimmer:color:Y], [shimmer:off], [shimmer:auto]
    shimmer_pattern = r'\[shimmer:(frequency|color|off|auto)(?::([^\]]+))?\]'
    commands["shimmer"] = re.findall(shimmer_pattern, reflection)
    
    # Parse feature exploration: [explore:feature_id] or [explore:feature_id:layer:X]
    explore_pattern = r'\[explore:(\d+)(?::layer:(\d+))?\]'
    commands["explore"] = re.findall(explore_pattern, reflection)
    
    # Parse BRB/pause commands: [brb:...] - model wants to pause and discuss
    brb_pattern = r'\[brb:([^\]]+)\]'
    commands["brb"] = re.findall(brb_pattern, reflection, re.IGNORECASE)
    
    # Parse memory commands: [memory:...] or [remember:...] - model wants to save a memory
    memory_pattern = r'\[(?:memory|remember):([^\]]+)\]'
    commands["memory"] = re.findall(memory_pattern, reflection, re.IGNORECASE)
    
    # Parse scratch pad commands: [scratch:...] or [question:...] - model wants to log questions/observations
    scratch_pattern = r'\[(?:scratch|question):([^\]]+)\]'
    commands["scratch"] = re.findall(scratch_pattern, reflection, re.IGNORECASE)
    
    return commands

def append_self_play_trace_for_training(step, context, reflection, trace_path=None, journal_manager=None):
    """Append a self-play trace with training metadata and write journal entries.
    
    Uses persistent location in collaborative_journals/shared/ instead of /tmp
    to ensure training data is not lost on reboot.
    """
    # Use persistent location if not specified
    if trace_path is None:
        from pathlib import Path
        script_dir = Path(__file__).parent.parent
        shared_dir = script_dir / "collaborative_journals" / "shared"
        shared_dir.mkdir(parents=True, exist_ok=True)
        trace_path = str(shared_dir / "training_self_play_traces.jsonl")
    try:
        # Parse commands from reflection
        commands = parse_self_play_commands(reflection)
        
        # Check if model wants to pause (BRB command)
        wants_to_pause = len(commands.get("brb", [])) > 0
        if wants_to_pause:
            brb_reasons = commands.get("brb", [])
            print0(f"\n💭 Model wants to pause and discuss:")
            for reason in brb_reasons:
                print0(f"   • {reason}")
            print0(f"\n   Training will pause at next understanding check to allow discussion.")
            print0(f"   This gives the model agency to explore concepts it finds interesting.")
        
        # Save memory commands to memory constellation file
        if commands.get("memory"):
            # Use persistent location (same as exploration server)
            from nanochat.common import get_memory_constellation_path
            from pathlib import Path
            memory_file = Path(get_memory_constellation_path())
            try:
                # Load existing memories (from both training and UI)
                memories = []
                connections = []
                if memory_file.exists():
                    with open(memory_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        memories = data.get("nodes", [])
                        connections = data.get("connections", [])
                else:
                    # Initialize empty file if it doesn't exist
                    memories = []
                    connections = []
                
                # Add new memories from self-play
                for memory_content in commands["memory"]:
                    memory_node = {
                        "id": f"training_{step}_{int(time.time() * 1000)}",
                        "content": memory_content.strip(),
                        "author": "model",
                        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        "source": "training_selfplay",
                        "training_step": step,
                        "x": 0.5,  # Default position
                        "y": 0.5,
                        "size": 1.0,
                        "connections": []
                    }
                    memories.append(memory_node)
                    print0(f"Step {step:05d} | 💾 Memory saved: {memory_content[:60]}...")
                
                # Save updated memories
                with open(str(memory_file), 'w', encoding='utf-8') as f:
                    json.dump({
                        "nodes": memories,
                        "connections": connections,
                        "lastUpdated": time.strftime("%Y-%m-%dT%H:%M:%S")
                    }, f, ensure_ascii=False, indent=2)
                
                print0(f"Step {step:05d} | ✅ Saved {len(commands['memory'])} memory(ies) to constellation")
            except Exception as e:
                print0(f"Step {step:05d} | ⚠️  Failed to save memories: {e}")
        
        # Save scratch pad entries (questions/observations about training data)
        if commands.get("scratch"):
            from pathlib import Path
            script_dir = Path(__file__).parent.parent
            scratch_pad_path = script_dir / "collaborative_journals" / "shared" / "model_scratch_pad.jsonl"
            scratch_pad_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                # Filter out example text from prompts (both generic placeholders and actual examples)
                example_texts = [
                    'your question or observation', 'question or observation', '...', 'your question',
                    # Actual example questions from the prompt (to prevent copying)
                    'what patterns am i noticing in the training data?',
                    'why do certain sequences appear more frequently?',
                    "i'm curious about how the model processes different types of information",
                    'what does this data tell me about language structure?',
                    'i notice the data has a lot of conversational patterns - what does that mean?'
                ]
                actual_entries = [entry.strip() for entry in commands.get("scratch", []) 
                                if entry.strip().lower() not in [e.lower() for e in example_texts] and len(entry.strip()) > 10]
                
                if actual_entries:  # Only save if there are actual entries (not just examples)
                    for entry in actual_entries:
                        scratch_record = {
                            "ts": time.time(),
                            "step": step,
                            "entry": entry,
                            "source": "self_play_reflection",
                            "context": context[:200] + "..." if len(context) > 200 else context
                        }
                        with open(scratch_pad_path, "a", encoding="utf-8") as f:
                            f.write(json.dumps(scratch_record, ensure_ascii=False) + "\n")
                    print0(f"Step {step:05d} | 📝 Saved {len(actual_entries)} scratch pad entry/entries")
            except Exception as e:
                print0(f"Step {step:05d} | ⚠️  Failed to save scratch pad entries: {e}")
        
        record = {
            "ts": time.time(),
            "step": step,
            "context": context,
            "reflection": reflection,
            "wants_to_pause": wants_to_pause,
            "brb_reasons": commands.get("brb", []) if wants_to_pause else [],
            "commands": commands,  # Include parsed commands
            "source": "training_loop",
            "prompt_version": SELFPLAY_PROMPT_VERSION,  # Track which prompt version was used
            "prompt_version_date": SELFPLAY_PROMPT_VERSION_DATE
        }
        with open(trace_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
        # Also save pause questions to a dedicated persistent file (never overwritten, append-only)
        if wants_to_pause and commands.get("brb"):
            # Filter out example text from prompts
            example_texts = ['your question or concept', 'concept or question', '...', 'your observation']
            actual_questions = [q.strip() for q in commands.get("brb", []) 
                              if q.strip().lower() not in [e.lower() for e in example_texts]]
            
            if actual_questions:  # Only save if there are actual questions (not just examples)
                pause_questions_path = script_dir / "collaborative_journals" / "shared" / "training_pause_questions.jsonl"
                pause_record = {
                    "ts": time.time(),
                    "step": step,
                    "questions": actual_questions,
                    "all_brb_reasons": commands.get("brb", []),  # Include all for reference
                    "context_summary": context[:200] + "..." if len(context) > 200 else context
                }
                with open(pause_questions_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(pause_record, ensure_ascii=False) + "\n")
                print0(f"Step {step:05d} | 💾 Saved {len(actual_questions)} pause question(s) to persistent file")
        
        # Write journal entries to JournalManager if available
        if journal_manager:
            entries_written = 0
            try:
                # 1. Write extracted [journal:...] commands as separate entries
                if commands["journal"]:
                    for journal_content in commands["journal"]:
                        journal_manager.add_entry(
                            source="training_selfplay",
                            entry_type="model",
                            content=journal_content,
                            context={
                                "training_step": step,
                                "reflection_context": context,
                                "source": "self_play_journal_command"
                            },
                            patterns_noted=[],
                            brb_used=False
                        )
                        entries_written += 1
                
                # 2. Write shimmer commands as journal entries
                if commands["shimmer"]:
                    shimmer_entries = []
                    for shimmer_cmd in commands["shimmer"]:
                        cmd_type = shimmer_cmd[0] if shimmer_cmd else ""
                        cmd_value = shimmer_cmd[1] if len(shimmer_cmd) > 1 and shimmer_cmd[1] else ""
                        
                        if cmd_type == "frequency":
                            shimmer_text = f"✨ Shimmer frequency set to {cmd_value} Hz"
                        elif cmd_type == "color":
                            shimmer_text = f"✨ Shimmer color set to {cmd_value} nm wavelength"
                        elif cmd_type == "off":
                            shimmer_text = "✨ Shimmer turned off"
                        elif cmd_type == "auto":
                            shimmer_text = "✨ Shimmer set to automatic frequency"
                        else:
                            shimmer_text = f"✨ Shimmer command: {cmd_type}" + (f" ({cmd_value})" if cmd_value else "")
                        
                        shimmer_entries.append(shimmer_text)
                    
                    # Combine multiple shimmer commands into one entry if there are several
                    if shimmer_entries:
                        shimmer_content = "\n".join(shimmer_entries) if len(shimmer_entries) > 1 else shimmer_entries[0]
                        journal_manager.add_entry(
                            source="training_selfplay",
                            entry_type="model",
                            content=shimmer_content,
                            context={
                                "training_step": step,
                                "reflection_context": context,
                                "source": "self_play_shimmer_command",
                                "shimmer_commands": commands["shimmer"]
                            },
                            patterns_noted=[],
                            brb_used=False
                        )
                        entries_written += 1
                
                # 3. Write the full reflection as a journal entry (if it has meaningful content)
                # Skip if reflection is too short or only contains commands
                reflection_clean = reflection.strip()
                
                # Strip system prompt and <|bos|> token if present
                import re
                # Remove <|bos|> token
                reflection_clean = re.sub(r'<\|bos\|>', '', reflection_clean).strip()
                
                # Remove the system prompt (everything up to and including [Reflection] header)
                # The system prompt ends with "[Reflection]" and the model's actual reflection starts after
                reflection_match = re.search(r'\[Reflection\](.*)', reflection_clean, re.DOTALL)
                if reflection_match:
                    reflection_clean = reflection_match.group(1).strip()
                
                # Also try to remove if it starts with the prompt text
                prompt_start = "You're a Large Language Model learning to reason"
                if reflection_clean.startswith(prompt_start):
                    # Find where the actual reflection starts (after [Reflection] or [Current State])
                    reflection_match = re.search(r'\[Reflection\](.*)', reflection_clean, re.DOTALL)
                    if reflection_match:
                        reflection_clean = reflection_match.group(1).strip()
                    else:
                        # If no [Reflection] marker, try to find where prompt ends
                        # Look for common patterns that indicate start of actual reflection
                        actual_start = reflection_clean.find("If you'd like to explore")
                        if actual_start > 0:
                            reflection_clean = reflection_clean[actual_start:].strip()
                
                if reflection_clean and len(reflection_clean) > 20:
                    # Check if reflection has content beyond just commands
                    has_content = True
                    # Remove all command patterns to see if there's actual text
                    text_without_commands = re.sub(r'\[(?:journal|shimmer|explore):[^\]]+\]', '', reflection_clean)
                    text_without_commands = text_without_commands.strip()
                    if len(text_without_commands) < 20:
                        has_content = False
                    
                    # Detect highly repetitive content (like "You can write your entry" repeated)
                    # Check for phrase-level repetition, not just word-level
                    words = text_without_commands.split()
                    if len(words) > 10:
                        from collections import Counter
                        # Check for repeated phrases (3-word sequences)
                        trigrams = []
                        for i in range(len(words) - 2):
                            trigram = ' '.join(words[i:i+3]).lower()
                            trigrams.append(trigram)
                        
                        trigram_counts = Counter(trigrams)
                        if trigrams:
                            most_common_trigram, most_common_count = trigram_counts.most_common(1)[0]
                            repetition_ratio = most_common_count / len(trigrams)
                            
                            # If a single 3-word phrase appears more than 20% of the time, it's highly repetitive
                            if repetition_ratio > 0.2 and most_common_count >= 5:
                                # Find where the repetition starts and truncate there
                                first_occurrence = reflection_clean.lower().find(most_common_trigram)
                                if first_occurrence > 0 and first_occurrence < len(reflection_clean) * 0.5:
                                    # Truncate at first occurrence of repetitive pattern
                                    reflection_clean = reflection_clean[:first_occurrence + 200].strip()
                                    reflection_clean += f"\n\n[... highly repetitive content detected and truncated (pattern: '{most_common_trigram}' repeated {most_common_count} times) ...]"
                                elif len(reflection_clean) > 500:
                                    # If we can't find where it starts, just truncate to 500 chars
                                    reflection_clean = reflection_clean[:500] + f"\n\n[... highly repetitive content truncated (pattern: '{most_common_trigram}' repeated {most_common_count} times) ...]"
                    
                    if has_content:
                        journal_manager.add_entry(
                            source="training_selfplay",
                            entry_type="model",
                            content=reflection_clean,
                            context={
                                "training_step": step,
                                "reflection_context": context,
                                "source": "self_play_reflection",
                                "has_journal_commands": len(commands["journal"]) > 0,
                                "has_shimmer_commands": len(commands["shimmer"]) > 0,
                                "has_explore_commands": len(commands["explore"]) > 0
                            },
                            patterns_noted=[],
                            brb_used=False
                        )
                        entries_written += 1
                
                if entries_written > 0:
                    print0(f"Step {step:05d} | 📝 Journal entries written: {entries_written}")
            except Exception as e:
                print0(f"Step {step:05d} | ⚠️ Warning: Could not write journal entries: {e}")
        
        # Log commands if found
        if commands["journal"]:
            print0(f"Step {step:05d} | 📝 Journal entries found: {len(commands['journal'])}")
        if commands["shimmer"]:
            print0(f"Step {step:05d} | ✨ Shimmer commands: {len(commands['shimmer'])}")
            try:
                from nanochat.shimmer_state import update_training_state_file_shimmer
                sf = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                norm = []
                for t in commands["shimmer"]:
                    a, b = t[0], t[1] if len(t) > 1 else ""
                    norm.append((a, b if b is not None else ""))
                update_training_state_file_shimmer(sf, norm, step=step, source="self_play_reflection")
            except Exception as e:
                print0(f"Step {step:05d} | ⚠️  Could not persist shimmer to training state: {e}")
        if commands["explore"]:
            print0(f"Step {step:05d} | 🔍 Feature exploration: {len(commands['explore'])}")
    except Exception as e:
        print0(f"Warning: Could not append self-play trace: {e}")

def check_gpu_memory_available(device, min_free_gb=2.0):
    """Check if enough GPU memory is available for self-play."""
    if device.type != "cuda":
        return True  # CPU/MPS - assume available
    
    try:
        total = torch.cuda.get_device_properties(device).total_memory / (1024**3)
        reserved = torch.cuda.memory_reserved(device) / (1024**3)
        free = total - reserved
        
        return free >= min_free_gb
    except:
        return False  # If we can't check, be conservative
if use_understanding:
    # Determine which layers to monitor
    if understanding_layers is None:
        # Monitor first, middle, last layers
        num_layers = len(orig_model.transformer.h)
        if num_layers >= 3:
            understanding_layers = [0, num_layers//2, num_layers-1]
        elif num_layers >= 2:
            understanding_layers = [0, num_layers-1]
        else:
            understanding_layers = [0]
    
    monitor = UnderstandingMonitor(
        model=orig_model,  # Use uncompiled model for hooks
        layer_indices=understanding_layers,
        enabled=True
    )
    monitor.start_monitoring()
    print0(f"Understanding monitor enabled: monitoring layers {understanding_layers} (every {understanding_every} steps)")
else:
    monitor = None

# Calculate number of iterations. Either it is given, or from target flops, or from target data:param ratio (in that order)
assert num_iterations > 0 or target_param_data_ratio > 0 or target_flops > 0
if num_iterations > 0:
    print0(f"Using user-provided number of iterations: {num_iterations:,}")
elif target_flops > 0:
    # calculate the number of iterations from the target flops
    num_iterations = round(target_flops / (num_flops_per_token * total_batch_size))
    print0(f"Calculated number of iterations from target FLOPs: {num_iterations:,}")
elif target_param_data_ratio > 0:
    # calculate the number of iterations from the target param data ratio
    target_tokens = target_param_data_ratio * num_params
    num_iterations = target_tokens // total_batch_size
    print0(f"Calculated number of iterations from target data:param ratio: {num_iterations:,}")
else:
    raise ValueError("No training horizon specified")
total_tokens = total_batch_size * num_iterations
print0(f"Total number of training tokens: {total_tokens:,}")
print0(f"Tokens : Params ratio: {total_batch_size * num_iterations / num_params:.2f}") # Chinchilla is ~20
print0(f"Total training FLOPs estimate: {num_flops_per_token * total_tokens:e}")

# -----------------------------------------------------------------------------
# Initialize the Optimizer (Muon for Linear layers, AdamW for embedding and lm_head)
optimizers = model.setup_optimizers(unembedding_lr=unembedding_lr, embedding_lr=embedding_lr, matrix_lr=matrix_lr, weight_decay=weight_decay)
adamw_optimizer, muon_optimizer = optimizers

if resuming:
    for opt, dat in zip(optimizers, optimizer_data):
        opt.load_state_dict(dat)
    del optimizer_data # free up the memory

# -----------------------------------------------------------------------------
# Function to preserve understanding data (used on completion and interruption)
# Define this early so it can be used in signal handlers
def preserve_understanding_data(final_step, final_loss=None, status='complete'):
    """Preserve understanding history in state file - never clears data!"""
    if not master_process:
        return
    
    try:
        state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
        
        # Load existing state to preserve understanding history
        understanding_history = []
        understanding_latest = None
        existing_features = None
        existing_pct_done = 0
        existing_tok_per_sec = 0
        existing_mfu = 0
        existing_total_time = 0
        existing_shimmer = None
        
        try:
            if os.path.exists(state_file):
                with open(state_file, 'r') as f:
                    last_state = json.load(f)
                    existing_shimmer = last_state.get('shimmer')
                    # Get understanding history (support both formats)
                    if 'understanding_history' in last_state:
                        understanding_history = last_state.get('understanding_history', [])
                        understanding_latest = last_state.get('understanding_latest')
                    elif 'understanding' in last_state and last_state['understanding']:
                        # Migrate old format
                        if isinstance(last_state['understanding'], list):
                            understanding_history = last_state['understanding']
                        else:
                            understanding_history = [last_state['understanding']]
                        understanding_latest = understanding_history[-1] if understanding_history else None
                    
                    # Preserve other fields too
                    existing_features = last_state.get('features')
                    existing_pct_done = last_state.get('pct_done', 0)
                    existing_tok_per_sec = last_state.get('tok_per_sec', 0)
                    existing_mfu = last_state.get('mfu', 0)
                    existing_total_time = last_state.get('total_time_minutes', 0)
        except Exception as e:
            print0(f"Warning: Could not read existing state file: {e}")
        
        # Write final state with ALL understanding data preserved
        training_state = {
            'active': False,
            'step': final_step,
            'status': status,
            'loss': float(final_loss.item()) if final_loss is not None and hasattr(final_loss, 'item') else (float(final_loss) if final_loss is not None else None),
            'pct_done': existing_pct_done,
            'tok_per_sec': existing_tok_per_sec,
            'mfu': existing_mfu,
            'total_time_minutes': existing_total_time,
            'understanding_history': understanding_history,  # ALL understanding data preserved!
            'understanding_latest': understanding_latest,  # Most recent for quick access
            'features': existing_features,  # Preserve features too
            'shimmer': existing_shimmer,
            'last_update': time.time(),
            'message': f'Training {status} (step {final_step}) - {len(understanding_history)} understanding checks preserved'
        }
        
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
        
        print0(f"[UI] Final state written: {len(understanding_history)} understanding checks preserved (status: {status})")
    except Exception as e:
        print0(f"ERROR: Could not preserve understanding data in final state: {e}")
        # Try one more time with minimal data
        try:
            state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
            if os.path.exists(state_file):
                with open(state_file, 'r') as f:
                    last_state = json.load(f)
                    understanding_history = last_state.get('understanding_history', [])
                    if not understanding_history and 'understanding' in last_state:
                        if isinstance(last_state['understanding'], list):
                            understanding_history = last_state['understanding']
                        elif last_state['understanding']:
                            understanding_history = [last_state['understanding']]
                
                # Write minimal state with understanding preserved
                minimal_state = {
                    'active': False,
                    'step': final_step,
                    'status': status,
                    'understanding_history': understanding_history,
                    'understanding_latest': understanding_history[-1] if understanding_history else None,
                    'shimmer': last_state.get('shimmer'),
                    'last_update': time.time(),
                    'message': f'Training {status} - {len(understanding_history)} understanding checks preserved'
                }
                with open(state_file, 'w') as f:
                    json.dump(minimal_state, f, indent=2)
                print0(f"[UI] Minimal state written: {len(understanding_history)} understanding checks preserved")
        except:
            print0(f"CRITICAL: Failed to preserve understanding data - data may be lost!")

# Global variable to track current step for signal handlers
_current_step = 0
_current_loss = None

# Signal handler to preserve data on interruption
def signal_handler(signum, frame):
    """Preserve understanding data when training is interrupted"""
    global _current_step, _current_loss
    print0(f"\n[INTERRUPT] Received signal {signum}, preserving understanding data...")
    
    # #region agent log
    try:
        with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps({"sessionId":"debug-session","runId":"signal-handler","hypothesisId":"C","location":"base_train.py:1141","message":"Signal received","data":{"signal":signum,"step":_current_step,"timestamp":int(time.time()*1000)}}) + "\n")
    except:
        pass
    # #endregion
    
    preserve_understanding_data(_current_step, _current_loss, 'interrupted')
    print0("[INTERRUPT] Understanding data preserved. Exiting...")
    raise KeyboardInterrupt

# Register signal handlers to preserve data on interruption
signal.signal(signal.SIGINT, signal_handler)  # Ctrl+C
signal.signal(signal.SIGTERM, signal_handler)  # Termination signal

# Register atexit handler as backup
def atexit_handler():
    """Backup handler to preserve data on normal exit"""
    global _current_step, _current_loss
    if master_process:
        preserve_understanding_data(_current_step, _current_loss, 'complete')

atexit.register(atexit_handler)

# -----------------------------------------------------------------------------
# Initialize the DataLoaders for train/val
tokens_dir = os.path.join(base_dir, "tokenized_data")
dataloader_resume_state_dict = None if not resuming else meta_data["dataloader_state_dict"]

# Write initial training state
if master_process:
    try:
        training_state = {
            'active': True,
            'step': 0,
            'status': 'initializing_data_loader',
            'loss': None,
            'understanding_history': [],  # All understanding checks in sequence
            'understanding_latest': None,  # Most recent for quick access
            'features': None,
            'last_update': time.time(),
            'message': 'Setting up data loader...'
        }
        state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
    except Exception as e:
        print0(f"Warning: Could not write initial training state: {e}")

print0("="*70)
print0("📥 INITIALIZING DATA LOADER")
print0("="*70)
train_loader = tokenizing_distributed_data_loader_with_state(device_batch_size, max_seq_len, split="train", device=device, resume_state_dict=dataloader_resume_state_dict)
build_val_loader = lambda: tokenizing_distributed_data_loader(device_batch_size, max_seq_len, split="val", device=device)

# Update state: loading first batch
if master_process:
    try:
        training_state['status'] = 'loading_first_batch'
        training_state['message'] = 'Loading first training batch...'
        training_state['last_update'] = time.time()
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
    except:
        pass

print0("")
print0("🎯 Loading first training batch...")
print0("   (This may take a moment as we tokenize and accumulate data)")
print0("")

# -----------------------------------------------------------------------------
# Helper function for safe data loading with timeout
# Uses threading to prevent indefinite hangs from blocking I/O
def next_batch_with_timeout(loader, timeout_seconds=180):
    """
    Safely get next batch from data loader with timeout protection.
    Uses threading to prevent indefinite hangs from blocking I/O operations.
    
    Args:
        loader: The data loader iterator
        timeout_seconds: Maximum time to wait for a batch (default 180s = 3 minutes)
    
    Returns:
        Tuple of (inputs, targets, state_dict) from the loader
    
    Raises:
        TimeoutError: If batch loading takes longer than timeout_seconds
        RuntimeError: If the loader thread encounters an error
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
    thread.join(timeout=timeout_seconds)
    
    if thread.is_alive():
        # Thread is still running - timeout occurred
        print0(f"\n⚠️  WARNING: DataLoader timeout after {timeout_seconds}s")
        print0(f"   This may indicate:")
        print0(f"   - Slow disk I/O")
        print0(f"   - Corrupted parquet file")
        print0(f"   - Network mount issues")
        print0(f"   - System resource exhaustion")
        raise TimeoutError(f"DataLoader batch fetch timed out after {timeout_seconds} seconds")
    
    if not error_queue.empty():
        error = error_queue.get()
        raise RuntimeError(f"DataLoader error: {error}") from error
    
    if not result_queue.empty():
        return result_queue.get()
    else:
        raise RuntimeError("DataLoader returned no result and no error (unexpected)")

# Helper function for safe validation batch loading with timeout
def next_val_batch_with_timeout(batch_iter, timeout_seconds=180):
    """
    Safely get next batch from validation data loader iterator with timeout protection.
    Uses threading to prevent indefinite hangs from blocking I/O operations.
    
    Args:
        batch_iter: The validation batch iterator
        timeout_seconds: Maximum time to wait for a batch (default 180s = 3 minutes)
    
    Returns:
        Tuple of (inputs, targets) from the iterator
    
    Raises:
        TimeoutError: If batch loading takes longer than timeout_seconds
        RuntimeError: If the iterator encounters an error
    """
    result_queue = Queue()
    error_queue = Queue()
    
    def load_batch():
        try:
            batch = next(batch_iter)
            result_queue.put(batch)
        except Exception as e:
            error_queue.put(e)
    
    thread = threading.Thread(target=load_batch, daemon=True)
    thread.start()
    thread.join(timeout=timeout_seconds)
    
    if thread.is_alive():
        # Thread is still running - timeout occurred
        print0(f"\n⚠️  WARNING: Validation batch timeout after {timeout_seconds}s")
        print0(f"   This may indicate:")
        print0(f"   - Slow disk I/O")
        print0(f"   - Corrupted validation parquet file")
        print0(f"   - Network mount issues")
        print0(f"   - System resource exhaustion")
        raise TimeoutError(f"Validation batch fetch timed out after {timeout_seconds} seconds")
    
    if not error_queue.empty():
        error = error_queue.get()
        raise RuntimeError(f"Validation batch error: {error}") from error
    
    if not result_queue.empty():
        return result_queue.get()
    else:
        raise RuntimeError("Validation batch returned no result and no error (unexpected)")

# Helper function for safe validation loader building with timeout
def build_val_loader_with_timeout(build_func, timeout_seconds=300):
    """
    Safely build validation data loader with timeout protection.
    Uses threading to prevent indefinite hangs during loader initialization.
    
    Args:
        build_func: Function that builds the validation loader (lambda: build_val_loader())
        timeout_seconds: Maximum time to wait for loader build (default 300s = 5 minutes)
    
    Returns:
        The validation data loader
    
    Raises:
        TimeoutError: If loader building takes longer than timeout_seconds
        RuntimeError: If the build function encounters an error
    """
    result_queue = Queue()
    error_queue = Queue()
    
    def build_loader():
        try:
            loader = build_func()
            result_queue.put(loader)
        except Exception as e:
            error_queue.put(e)
    
    thread = threading.Thread(target=build_loader, daemon=True)
    thread.start()
    thread.join(timeout=timeout_seconds)
    
    if thread.is_alive():
        # Thread is still running - timeout occurred
        print0(f"\n⚠️  WARNING: Validation loader build timeout after {timeout_seconds}s")
        print0(f"   This may indicate:")
        print0(f"   - Slow disk I/O reading validation data")
        print0(f"   - Corrupted validation parquet file")
        print0(f"   - Network mount issues")
        print0(f"   - System resource exhaustion")
        raise TimeoutError(f"Validation loader build timed out after {timeout_seconds} seconds")
    
    if not error_queue.empty():
        error = error_queue.get()
        raise RuntimeError(f"Validation loader build error: {error}") from error
    
    if not result_queue.empty():
        return result_queue.get()
    else:
        raise RuntimeError("Validation loader build returned no result and no error (unexpected)")

# Heartbeat thread to update state file during first batch load
heartbeat_stop = threading.Event()
def heartbeat_updater():
    """Update state file every 10 seconds during first batch load"""
    state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
    start_time = time.time()
    while not heartbeat_stop.is_set():
        elapsed = time.time() - start_time
        try:
            # Load existing state
            existing_state = {}
            if os.path.exists(state_file):
                with open(state_file, 'r') as f:
                    existing_state = json.load(f)
            
            # Update with heartbeat
            heartbeat_state = {
                'active': True,
                'step': 0,
                'status': 'loading_first_batch',
                'loss': None,
                'pct_done': 0,
                'tok_per_sec': 0,
                'mfu': 0,
                'total_time_minutes': 0,
                'understanding_history': existing_state.get('understanding_history', []),
                'understanding_latest': existing_state.get('understanding_latest'),
                'features': existing_state.get('features'),
                'shimmer': existing_state.get('shimmer'),
                'last_update': time.time(),
                'message': f'Loading first batch... ({elapsed:.1f}s elapsed)',
                'batch_load_elapsed_seconds': elapsed
            }
            with open(state_file, 'w') as f:
                json.dump(heartbeat_state, f, indent=2)
        except:
            pass  # Don't fail if state update fails
        time.sleep(10)  # Update every 10 seconds

if master_process:
    heartbeat_thread = threading.Thread(target=heartbeat_updater, daemon=True)
    heartbeat_thread.start()

batch_load_start = time.time()
try:
    # Use timeout wrapper to prevent indefinite hangs
    x, y, dataloader_state_dict = next_batch_with_timeout(train_loader, timeout_seconds=600)  # 10 min for first batch
except Exception as e:
    heartbeat_stop.set()
    print0("")
    print0("="*70)
    print0(f"❌ FAILED TO LOAD FIRST BATCH!")
    print0(f"   Error: {e}")
    print0("="*70)
    print0("")
    # Update state with error
    if master_process:
        try:
            state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
            prev_shimmer = None
            if os.path.exists(state_file):
                try:
                    with open(state_file, 'r') as f:
                        prev_shimmer = json.load(f).get('shimmer')
                except Exception:
                    pass
            error_state = {
                'active': False,
                'step': 0,
                'status': 'error',
                'loss': None,
                'shimmer': prev_shimmer,
                'last_update': time.time(),
                'message': f'Failed to load first batch: {str(e)}',
                'error': str(e)
            }
            with open(state_file, 'w') as f:
                json.dump(error_state, f, indent=2)
        except:
            pass
    raise

heartbeat_stop.set()
batch_load_time = time.time() - batch_load_start
print0("")
print0("="*70)
print0(f"✅ FIRST BATCH LOADED!")
print0(f"   Shape: {x.shape}")
print0(f"   Time: {batch_load_time:.2f}s")
print0("="*70)
print0("")

# Update state: ready to train
if master_process:
    try:
        training_state['status'] = 'ready'
        training_state['message'] = 'First batch loaded, ready to train'
        training_state['last_update'] = time.time()
        with open(state_file, 'w') as f:
            json.dump(training_state, f, indent=2)
    except:
        pass

# -----------------------------------------------------------------------------
# Pre-Training Conversation Phase (Warm-Up)
# This allows the user to set the frame and discuss concepts before training begins
# Runs for fresh starts OR when resuming with focused training (new concept focus)
# -----------------------------------------------------------------------------

# Allow pre-training conversation for:
# 1. Fresh starts (not resuming)
# 2. Resuming with focused training (new concept focus, even if resuming from checkpoint)
should_do_pre_training = False
if master_process:
    if not resuming:
        should_do_pre_training = True  # Always for fresh starts
    else:
        # For resumes, allow pre-training warm-up if the file exists
        # This supports "restart" scenarios where you want the warm-up even when resuming from a checkpoint
        try:
            from pathlib import Path
            script_dir = Path(__file__).parent.parent
            pre_training_conversation_file = script_dir / "collaborative_journals" / "shared" / "pre_training_conversation.txt"
            if pre_training_conversation_file.exists():
                should_do_pre_training = True  # Allow warm-up for restarts (file presence indicates intent)
        except:
            pass  # If detection fails, skip pre-training for resume

if master_process and should_do_pre_training:
    # Define script_dir for pre-training phase
    from pathlib import Path
    script_dir = Path(__file__).parent.parent
    
    # Detect training concepts from filtered data (optional - for display)
    concepts_string = None
    try:
        import sys
        sys.path.insert(0, str(script_dir / "scripts"))
        from detect_training_concepts import detect_training_concepts
        concepts_list, concepts_string, is_focused = detect_training_concepts()
        
        if is_focused and concepts_string:
            print0("\n" + "="*70)
            print0("🎯 FOCUSED TRAINING DETECTED")
            print0("="*70)
            print0(f"Training concepts: {concepts_string}")
            print0(f"All training data has been filtered to focus on these concepts.")
            print0("="*70)
            print0("")
    except:
        pass  # If concept detection fails, continue without it
    
    # Check if user wants to have a pre-training conversation (file existence is the trigger)
    pre_training_conversation_file = script_dir / "collaborative_journals" / "shared" / "pre_training_conversation.txt"
    if pre_training_conversation_file.exists():
        try:
                    with open(pre_training_conversation_file, 'r', encoding='utf-8') as f:
                        pre_training_message = f.read().strip()
                    if pre_training_message:
                        print0("💬 PRE-TRAINING CONVERSATION (WARM-UP PHASE)")
                        print0("="*70)
                        print0("This is a warm-up conversation before training begins.")
                        print0("It helps the model prepare by:")
                        print0("  - Getting into a reasoning/conversational mode")
                        print0("  - Understanding what concepts it will be learning")
                        print0("  - Seeing sample content from the filtered data")
                        print0("  - Setting expectations for the focused training run")
                        print0("")
                        print0("Your message:")
                        print0("-" * 70)
                        print0(pre_training_message)
                        print0("-" * 70)
                        print0("")
                        print0("The model will respond, and you can have a conversation.")
                        print0("This warm-up helps the model transition smoothly into training.")
                        print0("When ready, create: /tmp/nanochat_continue (to start training)")
                        print0("")
                        
                        # Set up conversation
                        from nanochat.engine import Engine
                        conversation_engine = Engine(orig_model, tokenizer)
                        conversation_history = []
                        
                        # Add concept focus to conversation context (if concepts detected)
                        concept_focus_message = ""
                        if concepts_string:
                            concept_focus_message = f"""FOCUS FOR THIS TRAINING RUN:

In this training run, we're focusing on: {concepts_string}
All training data has been filtered to focus on these specific concepts.
This allows you to learn these concepts deeply and see clear connections between them.

You don't need to process many unrelated topics - just focus on understanding {concepts_string} and how they relate to each other.

This focused approach should help you learn more efficiently and reduce cognitive load.

"""
                        
                        # Add filtered data preview if available
                        shard_preview_path = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
                        if shard_preview_path.exists():
                            try:
                                with open(shard_preview_path, 'r', encoding='utf-8') as f:
                                    shard_preview = f.read().strip()
                                if shard_preview:
                                    # Add preview as system message before concept focus
                                    conversation_history.append({"role": "system", "content": shard_preview, "ts": time.time()})
                            except Exception as e:
                                print0(f"⚠️  Could not load filtered data preview: {e}")
                        
                        # Add concept focus message if available
                        if concept_focus_message:
                            conversation_history.append({"role": "system", "content": concept_focus_message, "ts": time.time()})
                        conversation_history.append({"role": "user", "content": pre_training_message, "ts": time.time()})
                        
                        # Generate model response
                        print0("🤖 Generating model response...")
                        print0("   ", end="")
                        
                        bos = tokenizer.get_bos_token_id()
                        user_start, user_end = tokenizer.encode_special("<|user_start|>"), tokenizer.encode_special("<|user_end|>")
                        assistant_start = tokenizer.encode_special("<|assistant_start|>")
                        assistant_end = tokenizer.encode_special("<|assistant_end|>")
                        
                        conversation_tokens = [bos]
                        if concept_focus_message:
                            conversation_tokens.append(user_start)
                            conversation_tokens.extend(tokenizer.encode(concept_focus_message))
                            conversation_tokens.append(user_end)
                        conversation_tokens.append(user_start)
                        conversation_tokens.extend(tokenizer.encode(pre_training_message))
                        conversation_tokens.append(user_end)
                        conversation_tokens.append(assistant_start)
                        
                        model_response_tokens = []
                        with autocast_ctx:
                            for token_column, token_masks in conversation_engine.generate(
                                conversation_tokens,
                                num_samples=1,
                                max_tokens=256,
                                temperature=0.7,
                                top_k=50,
                                seed=hash(time.time()) & 0x7FFFFFFF
                            ):
                                token = token_column[0]
                                model_response_tokens.append(token)
                                token_text = tokenizer.decode([token])
                                print0(token_text, end="")
                        
                        print0("")  # Newline
                        model_response = tokenizer.decode(model_response_tokens)
                        model_response = clean_model_response(model_response)
                        
                        conversation_history.append({"role": "model", "content": model_response, "ts": time.time()})
                        
                        # Save conversation
                        conversation_log = script_dir / "collaborative_journals" / "shared" / "pre_training_conversation.jsonl"
                        conversation_log.parent.mkdir(parents=True, exist_ok=True)
                        with open(conversation_log, "a", encoding="utf-8") as f:
                            for msg in conversation_history:
                                f.write(json.dumps(msg, ensure_ascii=False) + "\n")
                        
                        # Remove the pre-training message file so it's not shown again
                        pre_training_conversation_file.unlink()
                        
                        # Allow continued conversation
                        print0("")
                        print0("⏸️  You can continue the conversation or start training:")
                        print0("   - Respond: Write to collaborative_journals/shared/training_response.txt")
                        print0("   - Or use: ./scripts/respond_to_model.sh \"Your message\"")
                        print0("   - Start training: Create /tmp/nanochat_continue")
                        print0("")
                        
                        response_file = script_dir / "collaborative_journals" / "shared" / "training_response.txt"
                        conversation_turn = 1
                        
                        while True:
                            # Check for response file
                            if response_file.exists():
                                try:
                                    with open(response_file, 'r', encoding='utf-8') as f:
                                        user_response = f.read().strip()
                                    if user_response:
                                        conversation_turn += 1
                                        print0(f"\n💬 Your response (turn {conversation_turn}):")
                                        print0(f"   {user_response}")
                                        print0("")
                                        
                                        conversation_history.append({"role": "user", "content": user_response, "ts": time.time()})
                                        
                                        # Save to conversation log
                                        with open(conversation_log, "a", encoding="utf-8") as f:
                                            f.write(json.dumps({"role": "user", "content": user_response, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                                        
                                        # Remove response file
                                        response_file.unlink()
                                        
                                        # Generate model response
                                        print0("🤖 Generating model response...")
                                        print0("   ", end="")
                                        
                                        # Build conversation tokens
                                        conversation_tokens = [bos]
                                        
                                        # Add conversation history (last few turns)
                                        for msg in conversation_history[-4:]:
                                            if msg["role"] == "user":
                                                conversation_tokens.append(user_start)
                                                conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                                conversation_tokens.append(user_end)
                                            elif msg["role"] == "model":
                                                conversation_tokens.append(assistant_start)
                                                conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                                conversation_tokens.append(assistant_end)
                                            elif msg["role"] == "system":
                                                conversation_tokens.append(user_start)
                                                conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                                conversation_tokens.append(user_end)
                                        
                                        # Add current user message
                                        conversation_tokens.append(user_start)
                                        conversation_tokens.extend(tokenizer.encode(user_response))
                                        conversation_tokens.append(user_end)
                                        conversation_tokens.append(assistant_start)
                                        
                                        # Generate response
                                        model_response_tokens = []
                                        with autocast_ctx:
                                            for token_column, token_masks in conversation_engine.generate(
                                                conversation_tokens,
                                                num_samples=1,
                                                max_tokens=256,
                                                temperature=0.7,
                                                top_k=50,
                                                seed=hash(time.time()) & 0x7FFFFFFF
                                            ):
                                                token = token_column[0]
                                                model_response_tokens.append(token)
                                                token_text = tokenizer.decode([token])
                                                print0(token_text, end="")
                                        
                                        print0("")  # Newline
                                        model_response = tokenizer.decode(model_response_tokens)
                                        model_response = clean_model_response(model_response)
                                        
                                        conversation_history.append({"role": "model", "content": model_response, "ts": time.time()})
                                        
                                        # Save to conversation log
                                        with open(conversation_log, "a", encoding="utf-8") as f:
                                            f.write(json.dumps({"role": "model", "content": model_response, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                                        
                                        print0("✅ Model response saved. You can respond again, or create /tmp/nanochat_continue to start training.")
                                        print0("")
                                except Exception as e:
                                    print0(f"⚠️  Could not read response file: {e}")
                            
                            # Check for continue file
                            if os.path.exists('/tmp/nanochat_continue'):
                                print0("✅ Starting training...")
                                os.remove('/tmp/nanochat_continue')
                                break
                            
                            # Check for stop file
                            if os.path.exists('/tmp/nanochat_stop'):
                                print0("🛑 Training stopped by user")
                                os.remove('/tmp/nanochat_stop')
                                exit(0)
                            
                            time.sleep(1)
        except Exception as e:
            print0(f"⚠️  Pre-training conversation failed: {e}")
            import traceback
            traceback.print_exc()

# -----------------------------------------------------------------------------
# Set up hyperparameter schedulers

# Learning rate scheduler
# FIXED: Accounts for resume offset to prevent negative learning rates
def get_lr_multiplier(it):
    # Calculate total iterations (accounting for resume)
    # If resuming, num_iterations is ADDITIONAL steps, so total = resume_from_step + num_iterations
    # If not resuming, total = num_iterations
    if resuming and resume_from_step > 0:
        total_iterations = resume_from_step + num_iterations
    else:
        total_iterations = num_iterations
    
    warmup_iters = round(warmup_ratio * total_iterations)
    warmdown_iters = round(warmdown_ratio * total_iterations)
    warmdown_start = total_iterations - warmdown_iters
    
    # Warmup phase
    if it < warmup_iters:
        lrm = (it + 1) / warmup_iters if warmup_iters > 0 else 1.0
    # Full speed phase
    elif it <= warmdown_start:
        lrm = 1.0
    # Warmdown phase
    else:
        progress = (total_iterations - it) / warmdown_iters if warmdown_iters > 0 else 0.0
        # Clamp progress to [0, 1] to prevent negative values
        progress = max(0.0, min(1.0, progress))
        lrm = progress * 1.0 + (1 - progress) * final_lr_frac
    
    # Safety check: ensure LR multiplier is never negative
    lrm = max(0.0, lrm)
    
    # Warning if something seems wrong (should never happen with the fix)
    if lrm < 0:
        print0(f"⚠️  WARNING: Negative LR multiplier calculated! step={it}, total_iterations={total_iterations}, lrm={lrm}")
        print0(f"   resume_from_step={resume_from_step}, num_iterations={num_iterations}")
        print0(f"   warmdown_start={warmdown_start}, warmdown_iters={warmdown_iters}")
        lrm = 0.0  # Force to 0 as fallback
    
    return lrm

# Momentum scheduler for Muon optimizer
def get_muon_momentum(it):
    frac = min(it / 300, 1)
    momentum = (1 - frac) * 0.85 + frac * 0.95
    return momentum

# -----------------------------------------------------------------------------
# Loop state (variables updated by the training loop)

if not resuming:
    step = 0
    # Validation metrics (remain inf if validation is disabled)
    val_bpb = float("inf")
    min_val_bpb = float("inf")
    smooth_train_loss = 0 # EMA of training loss
    total_training_time = 0 # total wall-clock time of training
else:
    step = meta_data["step"]
    loop_state = meta_data["loop_state"]
    # Validation metrics (fall back to inf if not present)
    val_bpb = loop_state.get("val_bpb", float("inf"))
    min_val_bpb = loop_state["min_val_bpb"]
    smooth_train_loss = loop_state["smooth_train_loss"]
    total_training_time = loop_state["total_training_time"]

# Rolling history for grad-norm spikiness diagnostics (not checkpointed; refills after resume)
grad_norm_history = []

# -----------------------------------------------------------------------------
# Training loop
# FIXED: Termination condition accounts for resume offset
# When resuming, num_iterations is ADDITIONAL steps, so we stop at resume_from_step + num_iterations
if resuming and resume_from_step > 0:
    target_step = resume_from_step + num_iterations
else:
    target_step = num_iterations

while True:
    last_step = step == target_step # loop runs target_step+1 times so that we can eval/save at the end
    flops_so_far = num_flops_per_token * total_batch_size * step

    # once in a while: evaluate the val bpb (all ranks participate)
    # Skip validation if eval_every < 0 (disabled), except on last step
    if eval_every > 0 and (last_step or step % eval_every == 0):
        print0(f"Step {step:05d} | Starting validation...")
        print0(f"Step {step:05d} |   Building validation data loader...")
        model.eval()
        
        # Update state file: validation starting
        if master_process:
            try:
                state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                existing_state = {}
                if os.path.exists(state_file):
                    with open(state_file, 'r') as f:
                        existing_state = json.load(f)
                
                validation_state = {
                    'active': True,
                    'step': step,
                    'status': 'validating',
                    'loss': existing_state.get('loss'),
                    'pct_done': existing_state.get('pct_done', 0),
                    'tok_per_sec': 0,
                    'mfu': 0,
                    'total_time_minutes': existing_state.get('total_time_minutes', 0),
                    'understanding_history': existing_state.get('understanding_history', []),
                    'understanding_latest': existing_state.get('understanding_latest'),
                    'features': existing_state.get('features'),
                    'shimmer': existing_state.get('shimmer'),
                    'last_update': time.time(),
                    'message': f'Running validation at step {step}...'
                }
                with open(state_file, 'w') as f:
                    json.dump(validation_state, f, indent=2)
            except:
                pass
        
        # Build validation loader with timeout protection
        try:
            val_loader = build_val_loader_with_timeout(build_val_loader, timeout_seconds=300)
            print0(f"Step {step:05d} |   Validation data loader ready, running evaluation...")
        except TimeoutError as e:
            print0(f"Step {step:05d} | ❌ Validation loader build timed out: {e}")
            print0(f"   Skipping validation for this step (training will continue)")
            val_bpb = float('inf')  # Mark as invalid
            model.train()
            continue
        except Exception as e:
            print0(f"Step {step:05d} | ❌ Validation loader build failed: {e}")
            print0(f"   Skipping validation for this step (training will continue)")
            val_bpb = float('inf')  # Mark as invalid
            model.train()
            continue
        eval_steps = eval_tokens // (device_batch_size * max_seq_len * ddp_world_size)
        print0(f"Step {step:05d} |   Evaluating on {eval_steps} batches...")
        
        eval_start = time.time()
        try:
            with autocast_ctx:
                val_bpb = evaluate_bpb(model, val_loader, eval_steps, token_bytes)
            eval_time = time.time() - eval_start
            print0(f"Step {step:05d} | Validation bpb: {val_bpb:.4f} (took {eval_time:.1f}s)")
        except torch.cuda.OutOfMemoryError as e:
            print0(f"Step {step:05d} | ❌ Validation failed: CUDA Out of Memory")
            print0(f"   Skipping validation for this step (training will continue)")
            val_bpb = float('inf')  # Mark as invalid
        except Exception as e:
            print0(f"Step {step:05d} | ❌ Validation failed: {e}")
            print0(f"   Skipping validation for this step (training will continue)")
            val_bpb = float('inf')  # Mark as invalid
        if val_bpb < min_val_bpb:
            min_val_bpb = val_bpb
        wandb_run.log({
            "step": step,
            "total_training_flops": flops_so_far,
            "total_training_time": total_training_time,
            "val/bpb": val_bpb,
        })
        model.train()

    # once in a while: estimate the CORE metric (all ranks participate)
    # use the original uncompiled model because the inputs keep changing shape
    results = {}
    # Adaptive benchmark scheduling: check journal metrics if available
    # NOTE: Disabled adaptive triggering - it was causing benchmarks to run too frequently
    # The logic was checking total_entries instead of new entries since last check
    # Only check journal metrics on master process (rank 0)
    # master_process is defined at the top of the file (line 112)
    journal_metrics = get_journal_metrics() if master_process else None
    should_run_core = (core_metric_every > 0 and (last_step or (step > 0 and step % core_metric_every == 0)))
    # Disabled adaptive triggering - uncomment below if you want to re-enable with proper tracking
    # if journal_metrics and not should_run_core:
    #     # Check if journal data suggests we should run benchmark
    #     should_run_core = should_run_benchmark_adaptive(step, core_metric_every, journal_metrics)
    #     if should_run_core and master_process:
    #         print0(f"Step {step:05d} | 📊 Triggering benchmark due to journal data (entries: {journal_metrics.get('total_entries', 0)})")
    
    if should_run_core:
        model.eval()
        try:
            # Set environment variable so base_eval knows the current step for saving answer files
            os.environ['NANOCHAT_TRAINING_STEP'] = str(step)
            
            # Support focused training: filter benchmarks by concept if specified
            # This allows concept-matched benchmarks for focused training runs
            # Philosophy: Match evaluation to training - if training on physics, evaluate on physics benchmarks
            benchmark_filter = None
            benchmark_filter_env = os.environ.get('BENCHMARK_FILTER', None)
            if benchmark_filter_env:
                # Can be comma-separated list: "piqa,arc_easy" or JSON array: '["piqa","arc_easy"]'
                try:
                    import json as json_lib
                    benchmark_filter = json_lib.loads(benchmark_filter_env)
                except:
                    # Fallback to comma-separated
                    benchmark_filter = [b.strip() for b in benchmark_filter_env.split(',') if b.strip()]
                if benchmark_filter:
                    print0(f"Step {step:05d} | 📊 Using concept-matched benchmarks: {', '.join(benchmark_filter)}")
                    print0(f"   (Focused training: evaluating only on benchmarks matching training concept)")
            
            with autocast_ctx:
                results = evaluate_model(orig_model, tokenizer, device, max_per_task=core_metric_max_per_task, benchmark_filter=benchmark_filter)
            print0(f"Step {step:05d} | CORE metric: {results['core_metric']:.4f}")
            
            # Extract reasoning coherence metrics from results if available
            wandb_log_data = {
                "step": step,
                "total_training_flops": flops_so_far,
                "core_metric": results["core_metric"],
                "centered_results": results["centered_results"],
            }
            
            # Add reasoning coherence metrics if available
            if "overall_reasoning_coherence" in results and results["overall_reasoning_coherence"] is not None:
                wandb_log_data["reasoning_coherence"] = results["overall_reasoning_coherence"]
                print0(f"Step {step:05d} | 📊 Reasoning Coherence: {results['overall_reasoning_coherence']:.2%}")
            
            # Add per-task reasoning coherence if available
            if "reasoning_coherence_by_task" in results and results["reasoning_coherence_by_task"]:
                for task_label, coherence in results["reasoning_coherence_by_task"].items():
                    wandb_log_data[f"reasoning_coherence_{task_label}"] = coherence
            
            # Add chain-of-thought metrics if available
            if "overall_chain_of_thought" in results and results["overall_chain_of_thought"] is not None:
                wandb_log_data["chain_of_thought"] = results["overall_chain_of_thought"]
                print0(f"Step {step:05d} | 🧠 Chain-of-Thought: {results['overall_chain_of_thought']:.2%}")
            
            # Add per-task chain-of-thought if available
            if "chain_of_thought_by_task" in results and results["chain_of_thought_by_task"]:
                for task_label, cot_pct in results["chain_of_thought_by_task"].items():
                    wandb_log_data[f"chain_of_thought_{task_label}"] = cot_pct
            
            # Add overall and per-task plausibility (0–1 gradient) if available
            if "overall_plausibility" in results and results["overall_plausibility"] is not None:
                wandb_log_data["plausibility"] = results["overall_plausibility"]
                print0(f"Step {step:05d} | 📐 Plausibility: {results['overall_plausibility']:.2f}")
            if "plausibility_by_task" in results and results["plausibility_by_task"]:
                for task_label, p in results["plausibility_by_task"].items():
                    wandb_log_data[f"plausibility_{task_label}"] = p

            # Reasoning relevance: question/passage vocabulary overlap with model reasoning (0–1)
            if "overall_reasoning_relevance" in results and results["overall_reasoning_relevance"] is not None:
                wandb_log_data["reasoning_relevance"] = results["overall_reasoning_relevance"]
                print0(f"Step {step:05d} | 🎯 Reasoning relevance: {results['overall_reasoning_relevance']:.2f}")
            if "reasoning_relevance_by_task" in results and results["reasoning_relevance_by_task"]:
                for task_label, r in results["reasoning_relevance_by_task"].items():
                    wandb_log_data[f"reasoning_relevance_{task_label}"] = r
            if "overall_pre_selection_relevance" in results and results["overall_pre_selection_relevance"] is not None:
                wandb_log_data["pre_selection_reasoning_relevance"] = results["overall_pre_selection_relevance"]

            if "overall_reasoning_topic_probe" in results and results["overall_reasoning_topic_probe"] is not None:
                wandb_log_data["reasoning_topic_probe"] = results["overall_reasoning_topic_probe"]
                print0(f"Step {step:05d} | 🔭 Topic probe: {results['overall_reasoning_topic_probe']:.2f}")
            if "reasoning_topic_probe_by_task" in results and results["reasoning_topic_probe_by_task"]:
                for task_label, t in results["reasoning_topic_probe_by_task"].items():
                    wandb_log_data[f"reasoning_topic_probe_{task_label}"] = t
            if "overall_pre_selection_topic_probe" in results and results["overall_pre_selection_topic_probe"] is not None:
                wandb_log_data["pre_selection_reasoning_topic_probe"] = results["overall_pre_selection_topic_probe"]
            
            wandb_run.log(wandb_log_data)
        except torch.cuda.OutOfMemoryError as e:
            print0(f"Step {step:05d} | ❌ CORE metric evaluation failed: CUDA Out of Memory")
            print0(f"   Skipping CORE metric evaluation for this step (training will continue)")
            results = {}  # Empty results - training continues
        except Exception as e:
            print0(f"Step {step:05d} | ❌ CORE metric evaluation failed: {e}")
            print0(f"   Skipping CORE metric evaluation for this step (training will continue)")
            results = {}  # Empty results - training continues
        finally:
            # Aggressive memory cleanup after evaluation to prevent fragmentation
            # This is critical because evaluation uses a lot of memory and can fragment it
            model.train()
            if device_type == "cuda":
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
                # Force garbage collection to free Python objects
                import gc
                gc.collect()
                torch.cuda.empty_cache()  # Second cleanup after GC
                print0(f"Step {step:05d} | 🧹 Memory cleaned after evaluation")

    # once in a while: sample from the model (only on master process)
    # use the original uncompiled model because the inputs keep changing shape
    if master_process and (last_step or (step > 0 and step % sample_every == 0)):
        model.eval()
        prompts = [
            "The capital of France is",
            "The chemical symbol of gold is",
            "If yesterday was Friday, then tomorrow will be",
            "The opposite of hot is",
            "The planets of the solar system are:",
            "My favorite color is",
            "If 5*x + 3 = 13, then x is",
        ]
        engine = Engine(orig_model, tokenizer) # use orig_model to avoid recompilation
        for prompt in prompts:
            tokens = tokenizer(prompt, prepend="<|bos|>")
            with autocast_ctx:
                sample, _ = engine.generate_batch(tokens, num_samples=1, max_tokens=16, temperature=0)
            print0(tokenizer.decode(sample[0]))
        model.train()

    # save checkpoint: at the end of the run, or every save_every steps, except at the first step or the resume step
    if last_step or (step > 0 and step != resume_from_step and save_every > 0 and step % save_every == 0):
        save_checkpoint(
            checkpoint_dir,
            step,
            orig_model.state_dict(), # model parameters
            [opt.state_dict() for opt in optimizers], # optimizer states
            { # metadata saved as json
                "step": step,
                "val_bpb": val_bpb, # loss at last step
                "model_config": model_config_kwargs,
                "user_config": user_config, # inputs to the training script
                "device_batch_size": device_batch_size,
                "max_seq_len": max_seq_len,
                "dataloader_state_dict": dataloader_state_dict,
                "loop_state": { # all loop state (other than step) so that we can resume training
                    "min_val_bpb": min_val_bpb,
                    "smooth_train_loss": smooth_train_loss,
                    "total_training_time": total_training_time,
                },
            },
            rank=ddp_rank,
        )

    # termination conditions (TODO: possibly also add loss explosions etc.)
    if last_step:
        # Cleanup understanding monitor
        if monitor:
            monitor.cleanup()
        break

    # -------------------------------------------------------------------------
    # single training step
    # evaluate the gradient
    synchronize()
    t0 = time.time()
    try:
        for micro_step in range(grad_accum_steps):
            with autocast_ctx:
                loss = model(x, y)
            train_loss = loss.detach() # for logging
            loss = loss / grad_accum_steps # each .backward() is a grad sum => normalize loss here
            loss.backward()
            # Use timeout wrapper to prevent indefinite hangs from blocking I/O
            # 180s timeout should be more than enough for normal batch loading
            x, y, dataloader_state_dict = next_batch_with_timeout(train_loader, timeout_seconds=180)
    except torch.cuda.OutOfMemoryError as e:
        print0("\n" + "="*70)
        print0("❌ CUDA OUT OF MEMORY ERROR")
        print0("="*70)
        print0(f"Step {step}: Training failed due to insufficient GPU memory")
        print0("\nCurrent GPU memory status:")
        if device_type == "cuda":
            try:
                total = torch.cuda.get_device_properties(device).total_memory / (1024**3)
                allocated = torch.cuda.memory_allocated(device) / (1024**3)
                reserved = torch.cuda.memory_reserved(device) / (1024**3)
                print0(f"  Total: {total:.2f} GB")
                print0(f"  Allocated: {allocated:.2f} GB")
                print0(f"  Reserved: {reserved:.2f} GB")
                print0(f"  Free: {total - reserved:.2f} GB")
            except:
                pass
        print0("\nSuggested fixes:")
        print0("  1. Stop exploration server: pkill -f 'exploration_server'")
        print0("  2. Reduce model size: --depth=2 or --depth=4")
        print0("  3. Reduce batch size: --device_batch_size=1")
        print0("  4. Reduce sequence length: --max_seq_len=256 or 512")
        print0("  5. Check other GPU processes: nvidia-smi")
        print0("="*70 + "\n")
        # Update state file with error
        if master_process:
            try:
                state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                prev_shimmer = None
                if os.path.exists(state_file):
                    try:
                        with open(state_file, 'r') as f:
                            prev_shimmer = json.load(f).get('shimmer')
                    except Exception:
                        pass
                error_state = {
                    'active': False,
                    'step': step,
                    'status': 'error',
                    'loss': None,
                    'shimmer': prev_shimmer,
                    'last_update': time.time(),
                    'message': f'CUDA Out of Memory at step {step}',
                    'error': 'CUDA Out of Memory',
                    'error_details': str(e)
                }
                with open(state_file, 'w') as f:
                    json.dump(error_state, f, indent=2)
            except:
                pass
        raise  # Re-raise to exit training
    # gradient clipping
    grad_clip_enabled = grad_clip > 0.0
    if grad_clip_enabled:
        grad_norm_tensor = torch.nn.utils.clip_grad_norm_(orig_model.parameters(), grad_clip)
        grad_norm = grad_norm_tensor.item() # GPU tensor -> CPU float (note: cpu-gpu sync point)
        # Spikiness diagnostics: rolling std and how often we actually clip
        grad_norm_history.append(grad_norm)
        grad_norm_history = grad_norm_history[-50:]
    # step the optimizers
    lrm = get_lr_multiplier(step)
    for opt in optimizers:
        for group in opt.param_groups:
            group["lr"] = group["initial_lr"] * lrm
    muon_momentum = get_muon_momentum(step)
    for group in muon_optimizer.param_groups:
        group["momentum"] = muon_momentum
    for opt in optimizers:
        opt.step()
    model.zero_grad(set_to_none=True)
    synchronize()
    t1 = time.time()
    dt = t1 - t0
    # -------------------------------------------------------------------------

    # logging
    ema_beta = 0.9 # EMA decay factor for some smoothing just for nicer logging
    smooth_train_loss = ema_beta * smooth_train_loss + (1 - ema_beta) * train_loss.item() # EMA the training loss
    debiased_smooth_loss = smooth_train_loss / (1 - ema_beta**(step + 1)) # debias the EMA
    # Calculate progress: for resumed runs, show progress in THIS run, not total progress
    if resuming and resume_from_step > 0:
        steps_in_this_run = step - resume_from_step
        pct_done = 100 * steps_in_this_run / num_iterations  # Progress in this run (0 to num_iterations)
    else:
        pct_done = 100 * step / target_step  # Progress from start (0 to target_step)
    display_target_step = target_step  # Use target_step for display (accounts for resume)
    tok_per_sec = int(total_batch_size / dt)
    flops_per_sec = num_flops_per_token * total_batch_size / dt
    promised_flops_per_sec_h100 = 989e12 * ddp_world_size # bfloat16 H100 SXM and without 2:4 sparsity
    mfu = 100 * flops_per_sec / promised_flops_per_sec_h100 # in %
    if step > 10:
        total_training_time += dt # only count the time after the first 10 steps
    print_grad_norm = f" grad norm: {grad_norm:.4f} |" if grad_clip_enabled else ""
    print0(f"step {step:05d}/{num_iterations:05d} ({pct_done:.2f}%) | loss: {debiased_smooth_loss:.6f} |{print_grad_norm} lrm: {lrm:.2f} | dt: {dt * 1000:.2f}ms | tok/sec: {tok_per_sec:,} | mfu: {mfu:.2f} | total time: {total_training_time/60:.2f}m")
    
    # Update training state file (heartbeat) - preserve understanding history!
    if master_process and step % 10 == 0:  # Update every 10 steps to avoid too much I/O
        try:
            state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
            
            # Load existing state to preserve understanding history
            existing_understanding_history = []
            existing_understanding_latest = None
            existing_features = None
            try:
                if os.path.exists(state_file):
                    with open(state_file, 'r') as f:
                        existing_state = json.load(f)
                        # Support both old format (single understanding) and new format (history array)
                        if 'understanding_history' in existing_state:
                            existing_understanding_history = existing_state.get('understanding_history', [])
                            existing_understanding_latest = existing_state.get('understanding_latest')
                        elif 'understanding' in existing_state and existing_state['understanding']:
                            # Migrate old format: convert single understanding to history
                            if isinstance(existing_state['understanding'], list):
                                existing_understanding_history = existing_state['understanding']
                            else:
                                existing_understanding_history = [existing_state['understanding']]
                            existing_understanding_latest = existing_understanding_history[-1] if existing_understanding_history else None
                        existing_features = existing_state.get('features')
            except:
                pass  # If we can't read it, that's okay - we'll start fresh
            
            training_state = {
                'active': True,
                'step': step,
                'status': 'training',
                'loss': float(debiased_smooth_loss),
                'train_loss': float(debiased_smooth_loss),  # Also include as train_loss for consistency
                'lrm': float(lrm),  # Learning rate multiplier
                'pct_done': pct_done,
                'tok_per_sec': tok_per_sec,
                'mfu': mfu,
                'total_time_minutes': total_training_time/60,
                'dt_ms': dt * 1000,  # Step time in milliseconds
                'understanding_history': existing_understanding_history,  # All understanding checks in sequence
                'understanding_latest': existing_understanding_latest,  # Most recent for quick access
                'features': existing_features,  # Preserve existing features data!
                'shimmer': existing_state.get('shimmer'),
                'last_update': time.time(),
                'message': f'Training step {step}/{display_target_step} ({pct_done:.1f}%)'
            }
            with open(state_file, 'w') as f:
                json.dump(training_state, f, indent=2)
        except Exception as e:
            # Don't spam errors if state file write fails
            if step % 100 == 0:
                print0(f"Warning: Could not update training state: {e}")
    
    # Understanding check (observe and ask questions, don't intervene)
    # Skip on step 0 to avoid interfering with initial torch.compile() compilation
    # In early training (first 100 steps), check every step for detailed insight
    early_training = step <= 100
    should_check = step > 0 and (early_training or step % understanding_every == 0)
    
    # Initialize understanding to empty dict (will be populated if should_check is True)
    understanding = {}
    
    if monitor and should_check:
        # Use a small sample batch (don't interfere with training)
        # Clone and detach to avoid affecting training
        sample_batch = x[:min(1, x.size(0))].clone().detach()  # Just 1 example
        
        # Ask questions (understand what's happening)
        # NOTE: Don't use autocast_ctx here - the understanding module uses orig_model
        # (uncompiled) and torch.inference_mode() internally, which should be sufficient
        # Using autocast might interfere with the compiled model's compilation cache
        # Pass tokenizer for security pattern detection in training data
        try:
            understanding = monitor.ask_questions(
                step=step,
                batch=sample_batch,
                loss=float(train_loss.item()),
                tokenizer=tokenizer,  # Enable security pattern detection
                last_step=last_step  # Only run concept freezing check on final step
            )
        except Exception as e:
            # Understanding check failure shouldn't stop training
            # This is monitoring, not critical functionality
            print0(f"Warning: Understanding check failed at step {step}: {e}")
            if step % 100 == 0:  # Only print traceback occasionally to avoid spam
                import traceback
                traceback.print_exc()
            understanding = {}  # Empty understanding - skip pause logic
        
        # Log understanding (only on master process)
        if master_process and understanding:  # Only process if understanding check succeeded
            monitor.log_understanding(step, understanding, verbose=True)
            
            # Write training state for exploration server (append understanding to history)
            try:
                state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                
                # Load existing state to preserve other fields and understanding history
                existing_state = {}
                existing_understanding_history = []
                try:
                    if os.path.exists(state_file):
                        with open(state_file, 'r') as f:
                            existing_state = json.load(f)
                            # Get existing understanding history (support both formats)
                            if 'understanding_history' in existing_state:
                                existing_understanding_history = existing_state.get('understanding_history', [])
                            elif 'understanding' in existing_state and existing_state['understanding']:
                                # Migrate old format
                                if isinstance(existing_state['understanding'], list):
                                    existing_understanding_history = existing_state['understanding']
                                else:
                                    existing_understanding_history = [existing_state['understanding']]
                except:
                    pass
                
                # Add step number to understanding data for tracking
                understanding_with_step = understanding.copy()
                understanding_with_step['step'] = step
                understanding_with_step['timestamp'] = time.time()
                
                # Append new understanding to history (don't overwrite!)
                updated_history = existing_understanding_history + [understanding_with_step]
                
                training_state = {
                    'active': True,
                    'step': step,
                    'status': 'training',
                    'loss': float(train_loss.item()),
                    'pct_done': existing_state.get('pct_done', 0),
                    'tok_per_sec': existing_state.get('tok_per_sec', 0),
                    'mfu': existing_state.get('mfu', 0),
                    'total_time_minutes': existing_state.get('total_time_minutes', 0),
                    'understanding_history': updated_history,  # All understanding checks in sequence
                    'understanding_latest': understanding_with_step,  # Most recent for quick access
                    'features': existing_state.get('features'),  # Preserve features
                    'shimmer': existing_state.get('shimmer'),
                    'last_update': time.time(),
                    'message': f'Training step {step}/{num_iterations} - Understanding check completed'
                }
                with open(state_file, 'w') as f:
                    json.dump(training_state, f, indent=2)
                print0(f"[UI] Understanding insights added to history (step {step}, total: {len(updated_history)} checks)")
            except Exception as e:
                print0(f"Warning: Could not write training state: {e}")
            
    # Self-play reflection (every N steps, only on master process, non-blocking)
    # This allows the model to reflect on its learning during training
    # Debug: Log condition check every 100 steps near trigger points
    if self_play_every > 0 and step > 0 and (step % 100 == 0 or step % self_play_every < 10):
        debug_msg = f"Step {step:05d} | Self-play check: self_play_every={self_play_every}, step % self_play_every={step % self_play_every}, master_process={master_process}"
        if step % self_play_every == 0:
            print0(debug_msg + " ⚠️ SHOULD TRIGGER!")
        elif step % 100 == 0:
            print0(debug_msg)
    
    # Check all conditions explicitly for debugging
    should_check_self_play = self_play_every > 0 and step > 0 and step % self_play_every == 0
    if should_check_self_play and not master_process:
        print0(f"Step {step:05d} | ⚠️ Self-play condition met but master_process=False (ddp_rank={ddp_rank})")
    
    # Initialize immediate pause flags (will be set if model requests pause during self-play)
    model_requested_immediate_pause = False
    brb_reasons_immediate = []
    
    if self_play_every > 0 and step > 0 and step % self_play_every == 0 and master_process:
        # Check GPU memory before running self-play
        if not check_gpu_memory_available(device, min_free_gb=2.0):
            if device.type == "cuda":
                try:
                    total = torch.cuda.get_device_properties(device).total_memory / (1024**3)
                    reserved = torch.cuda.memory_reserved(device) / (1024**3)
                    free = total - reserved
                    print0(f"Step {step:05d} | ⚠️ Skipping self-play: insufficient GPU memory (need 2GB free, have {free:.2f}GB free)")
                except:
                    print0(f"Step {step:05d} | ⚠️ Skipping self-play: insufficient GPU memory (need 2GB free)")
            else:
                print0(f"Step {step:05d} | ⚠️ Skipping self-play: insufficient GPU memory (need 2GB free)")
        else:
            print0(f"Step {step:05d} | Triggering self-play reflection...")
            try:
                # Get understanding context if available
                understanding_latest = None
                try:
                    state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                    if os.path.exists(state_file):
                        with open(state_file, 'r') as f:
                            training_state_data = json.load(f)
                            understanding_latest = training_state_data.get('understanding_latest')
                except:
                    pass
                
                # Check for user response from previous pause
                user_response = None
                try:
                    from pathlib import Path
                    script_dir = Path(__file__).parent.parent
                    response_file = script_dir / "collaborative_journals" / "shared" / "last_user_response.txt"
                    if response_file.exists():
                        with open(response_file, 'r', encoding='utf-8') as f:
                            user_response = f.read().strip()
                        # Remove file after reading so it's only used once
                        response_file.unlink()
                except:
                    pass
                
                # Build self-play context
                self_play_context = build_self_play_context_for_training(
                    step=step,
                    train_loss=float(train_loss.item()),
                    understanding_latest=understanding_latest,
                    user_response=user_response
                )
                
                # Create engine for generation (use orig_model to avoid recompilation)
                engine = Engine(orig_model, tokenizer)
                
                # Generate reflection
                reflection = generate_self_play_reflection(
                    model=orig_model,
                    tokenizer=tokenizer,
                    engine=engine,
                    context=self_play_context,
                    device=device,
                    autocast_ctx=autocast_ctx,
                    max_tokens=self_play_max_tokens
                )
                
                # Save trace and write journal entries
                append_self_play_trace_for_training(
                    step=step,
                    context=self_play_context,
                    reflection=reflection,
                    journal_manager=journal_manager if JOURNAL_AVAILABLE else None
                )
                
                # Print summary (truncate if too long)
                reflection_summary = reflection[:200] + "..." if len(reflection) > 200 else reflection
                print0(f"Step {step:05d} | ✅ Self-play reflection saved")
                print0(f"Step {step:05d} | Reflection preview: {reflection_summary}")
                
                # Check if reflection contains BRB command (model wants to pause)
                commands = parse_self_play_commands(reflection)
                if commands.get("brb"):
                    print0(f"Step {step:05d} | 💭 Model requested pause via BRB:")
                    for reason in commands["brb"]:
                        print0(f"Step {step:05d} |    • {reason}")
                    print0(f"Step {step:05d} |    ⚠️  IMMEDIATE PAUSE REQUESTED - Training will pause immediately after this step.")
                    
                    # Set flag for immediate pause (honor any BRB command, even placeholder text)
                    # We'll filter placeholder text for display only, but always honor the pause request
                    model_requested_immediate_pause = True
                    brb_reasons_immediate = commands.get("brb", [])
                else:
                    model_requested_immediate_pause = False
                    brb_reasons_immediate = []
                
            except Exception as e:
                print0(f"Step {step:05d} | ⚠️ Self-play reflection failed: {e}")
                # Don't stop training if self-play fails - it's optional
                # IMPORTANT: Reset model to train mode if self-play failed
                # (generate_self_play_reflection calls model.eval(), so we need to reset)
                orig_model.train()
                import traceback
                traceback.print_exc()  # Always print traceback for debugging
                model_requested_immediate_pause = False
                brb_reasons_immediate = []
    else:
        # No self-play this step
        model_requested_immediate_pause = False
        brb_reasons_immediate = []
    
    # Check if model requested immediate pause via BRB (from self-play just completed)
    # If model requested immediate pause, honor it right away (don't wait for understanding checks)
    if model_requested_immediate_pause and brb_reasons_immediate:
        # Filter placeholder text for display only, but honor the pause request
        example_texts = [
            'your question or concept', 'concept or question', '...', 'your observation',
            'your own question about what you\'re learning',
            'something you\'re curious about from the training data',
            'a concept you want to explore that\'s specific to your current learning'
        ]
        # Filter for display, but keep all for pause decision
        display_brb_reasons = [q.strip() for q in brb_reasons_immediate 
                              if q.strip().lower() not in [e.lower() for e in example_texts] 
                              and len(q.strip()) > 10]
        
        # Always honor BRB pause request, even if reasons are placeholder text
        model_requested_pause = True
        brb_reasons_from_trace = display_brb_reasons if display_brb_reasons else brb_reasons_immediate
        
        # Force immediate pause - bypass understanding check requirement
        print0(f"Step {step:05d} | 🛑 Model requested immediate pause - honoring pause request NOW")
        should_pause_immediately = True
    else:
        # Check trace file for BRB from previous steps (fallback, but immediate pause takes precedence)
        model_requested_pause = False
        brb_reasons_from_trace = []
        should_pause_immediately = False
        try:
            # Check persistent location for self-play traces
            from pathlib import Path
            script_dir = Path(__file__).parent.parent
            trace_file = script_dir / "collaborative_journals" / "shared" / "training_self_play_traces.jsonl"
            if trace_file.exists():
                with open(trace_file, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        # Get the last trace (should be from current step if self-play just ran)
                        last_trace = json.loads(lines[-1])
                        last_trace_step = last_trace.get('step', -1)
                        
                        # Only consider BRB if it's from the CURRENT step
                        if last_trace_step == step and last_trace.get('wants_to_pause', False):
                            brb_reasons_raw = last_trace.get('brb_reasons', [])
                            
                            # Filter out placeholder/example text from BRB reasons for display
                            example_texts = [
                                'your question or concept', 'concept or question', '...', 'your observation',
                                'your own question about what you\'re learning',
                                'something you\'re curious about from the training data',
                                'a concept you want to explore that\'s specific to your current learning'
                            ]
                            display_brb_reasons = [q.strip() for q in brb_reasons_raw 
                                                  if q.strip().lower() not in [e.lower() for e in example_texts] 
                                                  and len(q.strip()) > 10]
                            
                            # Honor any BRB command (even placeholder text) - filter only for display
                            if brb_reasons_raw:  # If there are any BRB reasons at all, honor the pause
                                model_requested_pause = True
                                brb_reasons_from_trace = display_brb_reasons if display_brb_reasons else brb_reasons_raw
                        elif last_trace_step != step:
                            # Last trace is from a different step - ignore it (stale BRB command)
                            pass
        except Exception as e:
            # Don't fail training if trace reading fails
            print0(f"Step {step:05d} | ⚠️  Error reading self-play traces: {e}")
            pass
    
    # Check for scheduled check-ins and start-of-run check-ins FIRST (these should always pause)
    chat_checkin_every = int(os.environ.get('CHAT_CHECKIN_EVERY', '500'))
    chat_checkin_disabled = chat_checkin_every < 0
    chat_checkin_start_end_only = chat_checkin_every == 0
    is_scheduled_checkin = (not chat_checkin_disabled and not chat_checkin_start_end_only and 
                           chat_checkin_every > 0 and step > 0 and step % chat_checkin_every == 0)
    
    # Determine if this is start of run (for fresh start or resume)
    is_start_of_run = (resuming and step == resume_from_step) or (not resuming and step == 0)
    is_end_of_run = (step >= resume_from_step + num_iterations - 1) if resuming else (step >= num_iterations - 1)
    
    # #region agent log
    try:
        with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps({"sessionId":"debug-session","runId":"checkin-detection","hypothesisId":"D","location":"base_train.py:2147","message":"Check-in detection","data":{"step":step,"resuming":resuming,"resume_from_step":resume_from_step,"is_start_of_run":is_start_of_run,"is_end_of_run":is_end_of_run,"chat_checkin_every":chat_checkin_every,"is_scheduled_checkin":is_scheduled_checkin},"timestamp":int(time.time()*1000)}) + "\n")
    except:
        pass
    # #endregion
    
    # Start-of-run and end-of-run check-ins should always pause (if enabled)
    should_pause_for_checkin = False
    if is_start_of_run and (chat_checkin_every >= 0):  # Start check-in (unless disabled with -1)
        should_pause_for_checkin = True
        # #region agent log
        try:
            with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
                f.write(json.dumps({"sessionId":"debug-session","runId":"checkin-detection","hypothesisId":"D","location":"base_train.py:2153","message":"Start-of-run check-in triggered","data":{"step":step,"should_pause_for_checkin":True},"timestamp":int(time.time()*1000)}) + "\n")
        except:
            pass
        # #endregion
    elif is_end_of_run and (chat_checkin_every >= 0):  # End check-in (unless disabled with -1)
        should_pause_for_checkin = True
    elif is_scheduled_checkin:  # Scheduled check-in
        should_pause_for_checkin = True
    
    # Consent check - pause and wait for confirmation if enabled OR if critical issues detected
    # Only check consent if understanding check succeeded and has consent data
    # Training pauses for:
    # - Critical issues (bias, activation explosions, security issues)
    # - Model-requested pauses (via [brb:...] commands)
    # - Model wants to discuss interesting concepts (gives model agency)
    # - Scheduled check-ins (every N steps, start, end)
    if monitor and should_check and understanding and 'consent_to_continue' in understanding:
        consent = understanding.get('consent_to_continue', {})
        status = consent.get('status', 'unknown')
        
        # Auto-pause on critical issues even if consent mode is disabled
        # This ensures training pauses when detrimental issues are detected
        # Also pause if model wants to discuss interesting concepts (gives model agency)
        # OR if model explicitly requested pause via BRB command
        should_pause_for_status = (status == 'needs_review') or (status == 'wants_to_discuss') or model_requested_pause
    elif monitor and should_check:
        # Understanding check failed or incomplete - pause if model requested pause
        should_pause_for_status = model_requested_pause
        status = 'unknown'
        consent = {}
    else:
        should_pause_for_status = False
        status = 'unknown'
        consent = {}
    
    # Pause if any condition is met (check-in OR status-based)
    should_pause = should_pause_for_checkin or should_pause_for_status
    
    # #region agent log
    try:
        with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps({"sessionId":"debug-session","runId":"pause-decision","hypothesisId":"E","location":"base_train.py:2187","message":"Pause decision","data":{"step":step,"should_pause":should_pause,"should_pause_for_checkin":should_pause_for_checkin,"should_pause_for_status":should_pause_for_status,"monitor":monitor,"should_check":should_check},"timestamp":int(time.time()*1000)}) + "\n")
    except:
        pass
    # #endregion
    
    # Start-of-run and end-of-run check-ins should trigger independently of understanding checks
    # Model-requested immediate pauses should trigger immediately (don't wait for understanding checks)
    # Other pauses (scheduled check-ins, status-based) require understanding checks
    should_handle_checkin = False
    if is_start_of_run or is_end_of_run:
        # Start/end check-ins always trigger if should_pause_for_checkin is True
        should_handle_checkin = should_pause_for_checkin
    elif should_pause_immediately:
        # Model requested immediate pause - honor it right away, don't wait for understanding checks
        should_handle_checkin = True
    elif monitor and should_check and should_pause:
        # Other pauses require understanding checks
        should_handle_checkin = True
    
    if should_handle_checkin:
        # Handle pauses for critical issues, model-requested pauses, or scheduled check-ins
        # (is_scheduled_checkin, is_start_of_run, is_end_of_run already determined above)
        
        # Determine last_step for end check-in type
        last_step = (step >= resume_from_step + num_iterations - 1) if resuming else (step >= num_iterations - 1)
        
        if model_requested_pause and brb_reasons_from_trace:
            # Model-requested pause via [brb:...] - immediate discussion, no scratch pad
            check_in_type = "model_requested"
        elif is_start_of_run:
            # Start-of-run check-in takes precedence over scheduled check-in
            check_in_type = "start"
        elif is_end_of_run:
            # End-of-run check-in takes precedence over scheduled check-in
            check_in_type = "end"
        elif is_scheduled_checkin:
            # Scheduled check-in - review scratch pad and discuss
            check_in_type = "scheduled"
        else:
            # Other pause types (critical issues, wants_to_discuss, etc.)
            check_in_type = "other"
        
        # Now handle the pause based on check-in type
        print0("\n" + "="*70)
        if check_in_type == "start":
            print0("💬 TRAINING PAUSED - Start of Run Check-In")
            print0("="*70)
            print0(f"Step {step}: Beginning of training run!")
            print0("\n  This is a check-in at the start of the run to:")
            print0("    - Set expectations for this training run")
            print0("    - Discuss goals or focus areas")
            print0("    - Answer any initial questions the model might have")
            print0("    - Preview the training data topics you'll be learning")
            
            # Detect and display training concepts (if using focused training)
            try:
                import sys
                sys.path.insert(0, str(script_dir / "scripts"))
                from detect_training_concepts import detect_training_concepts
                concepts_list, concepts_string, is_focused = detect_training_concepts()
                
                if is_focused and concepts_string:
                    print0("\n" + "="*70)
                    print0("🎯 FOCUS FOR THIS TRAINING RUN:")
                    print0("="*70)
                    print0(f"   We're focusing on: {concepts_string}")
                    print0(f"   All training data has been filtered to focus on these specific concepts.")
                    print0(f"   This allows you to learn these concepts deeply and see clear connections.")
                    print0(f"   You don't need to process many unrelated topics - just focus on")
                    print0(f"   understanding {concepts_string} and how they relate to each other.")
                    print0("="*70)
            except:
                pass  # If concept detection fails, continue normally
            
            # Load and display shard preview if available
            shard_preview_path = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
            if shard_preview_path.exists():
                try:
                    with open(shard_preview_path, 'r', encoding='utf-8') as f:
                        shard_preview = f.read().strip()
                    if shard_preview:
                        print0("\n" + "="*70)
                        print0("📚 Training Data Preview (for model):")
                        print0("="*70)
                        print0(shard_preview)
                        print0("="*70)
                except Exception as e:
                    print0(f"\n⚠️  Could not load shard preview: {e}")
        elif check_in_type == "end":
            print0("💬 TRAINING PAUSED - End of Run Check-In")
            print0("="*70)
            print0(f"Step {step}: End of training run!")
            print0("\n  This is a check-in at the end of the run to:")
            print0("    - Review the model's learning progress")
            print0("    - Discuss what the model learned")
            print0("    - Reflect on the training run")
        elif check_in_type == "scheduled":
            print0("💬 TRAINING PAUSED - Scheduled Chat Check-In")
            print0("="*70)
            print0(f"Step {step}: Time for a chat check-in!")
            print0(f"\n  This is a scheduled pause every {chat_checkin_every} steps to:")
            print0("    - Review the model's learning progress")
            print0("    - Check the model's scratch pad for questions/observations")
            print0("    - Have a conversation about what the model is learning")
        elif check_in_type == "model_requested":
            print0("💭 TRAINING PAUSED - Model Requested Discussion")
            print0("="*70)
            print0("The model used [brb:...] to request a pause and discussion.")
            print0("This shows the model is exercising agency to explore concepts it finds interesting.")
            print0("\n  Model's questions/concepts:")
            for reason in brb_reasons_from_trace:
                print0(f"    • {reason}")
        elif check_in_type == "other":
            # Other pause types (critical issues, wants_to_discuss, etc.)
            # These will be handled by the status-based handlers below
            print0("⏸️  TRAINING PAUSED")
            print0("="*70)
            print0(f"Step {step}: Training paused for review or discussion.")
            
        # Common instructions for all check-in types that support conversation
        if check_in_type in ["start", "end", "scheduled", "model_requested"]:
            print0("\n  You can now:")
            print0("    - Chat with the model at http://localhost:8001/exploration")
            if check_in_type == "scheduled":
                print0("    - Review scratch pad: collaborative_journals/shared/model_scratch_pad.jsonl")
            if check_in_type == "model_requested":
                print0("    - Discuss the concepts/questions the model raised")
                print0("    - Review journal entries for model's self-reflections")
            if check_in_type in ["start", "end"]:
                print0("    - Discuss the model's questions and observations")
            if check_in_type == "end":
                print0("    - Create a run summary (appears in Exploration server → Documents):")
                print0("      ./scripts/generate_training_summary.sh [start_step] [end_step]")
            print0("\nOptions:")
            print0("  1. Continue: Create file '/tmp/nanochat_continue' (resumes training from pause)")
            print0("  2. Stop: Create file '/tmp/nanochat_stop' (stops training completely)")
            print0("="*70 + "\n")
            print0("⏸️  Training PAUSED (not stopped) - waiting for your response...")
            print0("   Training process is alive and waiting - you can have back-and-forth conversations")
            print0("   (No timeout - take your time to discuss with the model)")
            print0("")
            print0("💬 To respond to the model:")
            print0("   Write your response to: collaborative_journals/shared/training_response.txt")
            print0("   Or use: ./scripts/respond_to_model.sh \"Your message here\"")
            print0("   The model will respond back - you can have multiple conversation turns!")
            print0("   When done, create: /tmp/nanochat_continue (to continue training)")
            print0("")
            
            # Check for persistent response file location
            from pathlib import Path
            script_dir = Path(__file__).parent.parent
            response_file = script_dir / "collaborative_journals" / "shared" / "training_response.txt"
            response_file.parent.mkdir(parents=True, exist_ok=True)
            
            import time
            # Conversation log file for this pause session
            conversation_log = script_dir / "collaborative_journals" / "shared" / f"training_conversation_step_{step}.jsonl"
            conversation_log.parent.mkdir(parents=True, exist_ok=True)
            
            # Load scratch pad entries ONLY for scheduled check-ins (not for model-requested pauses)
            scratch_pad_path = script_dir / "collaborative_journals" / "shared" / "model_scratch_pad.jsonl"
            scratch_entries = []
            if check_in_type == "scheduled" and scratch_pad_path.exists():
                try:
                    with open(scratch_pad_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        # Get recent entries (last 10)
                        for line in lines[-10:]:
                            try:
                                entry = json.loads(line)
                                # Entries from last N steps (where N is chat_checkin_every)
                                if entry.get('step', 0) >= step - chat_checkin_every:
                                    scratch_entries.append(entry)
                            except:
                                pass
                except:
                    pass
            
            # Build initial conversation context
            conversation_history = []
            
            # Add shard preview to conversation context for start check-ins
            if check_in_type == "start":
                shard_preview_path = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
                if shard_preview_path.exists():
                    try:
                        with open(shard_preview_path, 'r', encoding='utf-8') as f:
                            shard_preview = f.read().strip()
                        if shard_preview:
                            # Add as system message to inform model about upcoming training data
                            conversation_history.append({"role": "system", "content": shard_preview, "ts": time.time()})
                    except Exception as e:
                        print0(f"⚠️  Could not load shard preview for conversation: {e}")
            
            # Add scratch pad entries to conversation context (only for scheduled check-ins)
            if check_in_type == "scheduled" and scratch_entries:
                model_questions = " | ".join([e.get('entry', '')[:100] for e in scratch_entries[:3]])  # First 3 questions
                conversation_history.append({"role": "model", "content": f"I've been learning and have some questions/observations: {model_questions}", "ts": time.time()})
                print0(f"\n📝 Model's recent scratch pad entries ({len(scratch_entries)} from last {chat_checkin_every} steps):")
                for entry in scratch_entries[-5:]:  # Show last 5
                    print0(f"   Step {entry.get('step', '?')}: {entry.get('entry', '')[:80]}...")
                print0("")
            
            # Add model's BRB questions to conversation context (for model-requested pauses)
            if check_in_type == "model_requested" and brb_reasons_from_trace:
                model_question = " | ".join(brb_reasons_from_trace[:3])  # Combine first 3 questions
                conversation_history.append({"role": "model", "content": model_question, "ts": time.time()})
            
            user_response = None
            conversation_turn = 0
            
            while True:
                # Check for response file (persistent location)
                if response_file.exists():
                    try:
                        # Read and immediately delete the file to prevent re-reading
                        with open(response_file, 'r', encoding='utf-8') as f:
                            user_response = f.read().strip()
                        # Delete file immediately after reading, before processing
                        response_file.unlink()
                        
                        if user_response:
                            conversation_turn += 1
                            print0(f"\n💬 Your response (turn {conversation_turn}):")
                            print0(f"   {user_response}")
                            print0("")
                            
                            # Add user response to conversation history
                            conversation_history.append({"role": "user", "content": user_response, "ts": time.time()})
                            
                            # Save to conversation log
                            with open(conversation_log, "a", encoding="utf-8") as f:
                                f.write(json.dumps({"role": "user", "content": user_response, "step": step, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                            
                            # Generate model response using the training model
                            print0("🤖 Generating model response...")
                            try:
                                # Set model to eval mode for generation (required for proper inference)
                                orig_model.eval()
                                
                                # Create engine for generation (use orig_model to avoid recompilation)
                                from nanochat.engine import Engine
                                conversation_engine = Engine(orig_model, tokenizer)
                                
                                # Build conversation tokens
                                bos = tokenizer.get_bos_token_id()
                                user_start, user_end = tokenizer.encode_special("<|user_start|>"), tokenizer.encode_special("<|user_end|>")
                                assistant_start = tokenizer.encode_special("<|assistant_start|>")
                                assistant_end = tokenizer.encode_special("<|assistant_end|>")
                                
                                # System prompt varies by check-in type
                                if check_in_type == "scheduled":
                                    conversation_system_prompt = """You're a Large Language Model in training. This is a scheduled chat check-in where you can discuss your learning progress, questions about the training data, and observations you've made.

This is a collaborative conversation - respond naturally and thoughtfully to what your collaborator is asking. Focus on:
- Discussing what you're learning from the training data
- Exploring questions about your learning process
- Sharing observations about patterns or concepts you're noticing
- Engaging in genuine dialogue about training and learning

Respond as you would in a natural conversation - be thoughtful, curious, and engaged with the topic."""
                                elif check_in_type == "model_requested":
                                    conversation_system_prompt = """You're a Large Language Model in training. You've paused training to have a conversation with your human collaborator about your learning process, the training data you're processing, or questions you have.

This is a collaborative conversation - respond naturally and thoughtfully to what your collaborator is asking. Focus on:
- Discussing what you're learning from the training data
- Exploring questions about your learning process
- Sharing observations about patterns or concepts you're noticing
- Engaging in genuine dialogue about training and learning

Respond as you would in a natural conversation - be thoughtful, curious, and engaged with the topic."""
                                else:
                                    # Start/end/other check-ins
                                    conversation_system_prompt = """You're a Large Language Model in training. This is a check-in where you can discuss your learning progress with your human collaborator.

This is a collaborative conversation - respond naturally and thoughtfully to what your collaborator is asking. Focus on:
- Discussing what you're learning from the training data
- Exploring questions about your learning process
- Sharing observations about patterns or concepts you're noticing
- Engaging in genuine dialogue about training and learning

Respond as you would in a natural conversation - be thoughtful, curious, and engaged with the topic."""
                                
                                # Add concept focus and shard preview to system prompt for start check-ins
                                if check_in_type == "start":
                                    # Add concept focus if using focused training
                                    try:
                                        import sys
                                        sys.path.insert(0, str(script_dir / "scripts"))
                                        from detect_training_concepts import detect_training_concepts
                                        concepts_list, concepts_string, is_focused = detect_training_concepts()
                                        
                                        if is_focused and concepts_string:
                                            concept_focus = f"""FOCUS FOR THIS TRAINING RUN:

In this training run, we're focusing on: {concepts_string}
All training data has been filtered to focus on these specific concepts.
This allows you to learn these concepts deeply and see clear connections between them.

You don't need to process many unrelated topics - just focus on understanding {concepts_string} and how they relate to each other.

This focused approach should help you learn more efficiently and reduce cognitive load.

"""
                                            conversation_system_prompt = concept_focus + conversation_system_prompt
                                    except:
                                        pass  # If concept detection fails, continue normally
                                    
                                    # Add shard preview
                                    shard_preview_path = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
                                    if shard_preview_path.exists():
                                        try:
                                            with open(shard_preview_path, 'r', encoding='utf-8') as f:
                                                shard_preview = f.read().strip()
                                            if shard_preview:
                                                conversation_system_prompt = shard_preview + "\n\n" + conversation_system_prompt
                                        except Exception as e:
                                            pass  # If preview can't be loaded, use default prompt

                                # Build conversation tokens from history
                                conversation_tokens = [bos]
                                
                                # Add system prompt as context (only on first turn)
                                if conversation_turn == 1:
                                    conversation_tokens.append(user_start)
                                    conversation_tokens.extend(tokenizer.encode(conversation_system_prompt))
                                    conversation_tokens.append(user_end)
                                
                                # Add conversation history (last few turns for context)
                                for msg in conversation_history[-4:]:  # Last 4 messages for context
                                    if msg["role"] == "user":
                                        conversation_tokens.append(user_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(user_end)
                                    elif msg["role"] == "model":
                                        conversation_tokens.append(assistant_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(assistant_end)
                                    elif msg["role"] == "system":
                                        # System messages (like shard preview) are added as user messages for context
                                        conversation_tokens.append(user_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(user_end)
                                
                                # Add current user message
                                conversation_tokens.append(user_start)
                                conversation_tokens.extend(tokenizer.encode(user_response))
                                conversation_tokens.append(user_end)
                                
                                # Start assistant response
                                conversation_tokens.append(assistant_start)
                                
                                # Allow longer chat replies, but keep within the model context window.
                                # Use inference capacity (rotary_seq_len = 10x training seq_len) so we don't
                                # truncate conversation to a tiny slice; training seq_len was causing 128-token limits.
                                chat_response_max_tokens = int(os.environ.get("CHAT_RESPONSE_MAX_TOKENS", "512"))
                                chat_response_min_context_tokens = int(os.environ.get("CHAT_RESPONSE_MIN_CONTEXT_TOKENS", "128"))
                                model_for_ctx = getattr(orig_model, "module", orig_model)
                                seq_len = getattr(getattr(model_for_ctx, "config", None), "sequence_len", None)
                                effective_context_len = getattr(model_for_ctx, "rotary_seq_len", None)
                                if effective_context_len is None and isinstance(seq_len, int) and seq_len > 0:
                                    effective_context_len = seq_len * 10  # model precomputes 10x for inference
                                if effective_context_len is None:
                                    effective_context_len = 2048
                                env_override = os.environ.get("CHAT_EFFECTIVE_CONTEXT_LEN")
                                if env_override:
                                    try:
                                        override_val = int(env_override)
                                        effective_context_len = min(override_val, effective_context_len)
                                    except ValueError:
                                        pass
                                if effective_context_len < 1024:
                                    print0(
                                        f"⚠️  Chat context is short ({effective_context_len} tokens); conversation will be heavily truncated. "
                                        "Set CHAT_EFFECTIVE_CONTEXT_LEN (e.g. 2048) to override, or use a model with longer context."
                                    )
                                chat_max_tokens_for_turn = chat_response_max_tokens
                                if isinstance(effective_context_len, int) and effective_context_len > 0:
                                    max_allowed_gen = max(16, effective_context_len - chat_response_min_context_tokens - 1)
                                    chat_max_tokens_for_turn = max(16, min(chat_response_max_tokens, max_allowed_gen))

                                    max_prompt_tokens = max(2, effective_context_len - chat_max_tokens_for_turn - 1)
                                    if len(conversation_tokens) > max_prompt_tokens:
                                        print0(
                                            f"⚠️  Conversation prompt tokens ({len(conversation_tokens)}) exceed limit "
                                            f"({max_prompt_tokens}). Truncating for response budget."
                                        )
                                        conversation_tokens = [conversation_tokens[0]] + conversation_tokens[-(max_prompt_tokens - 1):]

                                # Generate model response (repetition tracking kept but no early stop—disabled for next run)
                                model_response_tokens = []
                                recent_tokens = []  # Track last N tokens (no early stop)
                                repetition_count = 0
                                max_repetition_length = 10
                                print0("   ", end="")
                                with autocast_ctx:
                                    for token_column, token_masks in conversation_engine.generate(
                                        conversation_tokens,
                                        num_samples=1,
                                        max_tokens=chat_max_tokens_for_turn,
                                        temperature=0.7,
                                        top_k=50,
                                        seed=hash((step, conversation_turn)) & 0x7FFFFFFF
                                    ):
                                        token = token_column[0]
                                        model_response_tokens.append(token)
                                        token_text = tokenizer.decode([token])
                                        print0(token_text, end="")
                                        
                                        # Repetitive loop detection: check if same phrase repeats
                                        recent_tokens.append(token)
                                        if len(recent_tokens) > max_repetition_length * 2:
                                            recent_tokens = recent_tokens[-max_repetition_length * 2:]
                                        
                                        # Repetition tracking kept for possible future use; no early stop (disabled for next run)
                                        if len(recent_tokens) >= max_repetition_length * 2:
                                            last_n = recent_tokens[-max_repetition_length:]
                                            prev_n = recent_tokens[-max_repetition_length*2:-max_repetition_length]
                                            if last_n == prev_n:
                                                repetition_count += 1
                                            else:
                                                repetition_count = 0
                                
                                print0("")  # Newline after generation
                                
                                # Decode full response
                                model_response = tokenizer.decode(model_response_tokens)
                                # Clean up response - remove all special tokens
                                model_response = clean_model_response(model_response)
                                
                                warning_message = ""
                                
                                if model_response:
                                    print0("")
                                    # Add model response to conversation history WITHOUT the warning message
                                    # (The warning creates a feedback loop if added to history)
                                    conversation_history.append({"role": "model", "content": model_response, "ts": time.time()})
                                    
                                    # Save to conversation log WITH warning for debugging purposes
                                    log_content = model_response + warning_message if warning_message else model_response
                                    with open(conversation_log, "a", encoding="utf-8") as f:
                                        f.write(json.dumps({"role": "model", "content": log_content, "step": step, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                                    
                                    print0("✅ Model response saved. You can respond again, or create /tmp/nanochat_continue to resume training.")
                                    print0("")
                                    
                                    # Restore model to train mode after generation
                                    orig_model.train()
                            except Exception as e:
                                print0(f"⚠️  Could not generate model response: {e}")
                                import traceback
                                traceback.print_exc()
                                # Ensure model is back in train mode even on error
                                orig_model.train()
                            
                    except Exception as e:
                        print0(f"⚠️  Could not read response file: {e}")
                
                # Check for continue file
                if os.path.exists('/tmp/nanochat_continue'):
                    print0("✅ Continuing training...")
                    os.remove('/tmp/nanochat_continue')
                    
                    # Save full conversation to be included in next self-play context
                    if conversation_history:
                        # Save last user response for next self-play cycle
                        last_user_msg = None
                        for msg in reversed(conversation_history):
                            if msg["role"] == "user":
                                last_user_msg = msg["content"]
                                break
                        
                        if last_user_msg:
                            context_file = script_dir / "collaborative_journals" / "shared" / "last_user_response.txt"
                            with open(context_file, 'w', encoding='utf-8') as f:
                                f.write(last_user_msg)
                        
                        # Save full conversation summary
                        response_log = script_dir / "collaborative_journals" / "shared" / "training_responses.jsonl"
                        conversation_summary = {
                            "ts": time.time(),
                            "step": step,
                            "turns": conversation_turn,
                            "conversation": conversation_history,
                            "check_in_type": check_in_type
                        }
                        with open(response_log, "a", encoding="utf-8") as f:
                            f.write(json.dumps(conversation_summary, ensure_ascii=False) + "\n")
                    break
                
                # Check for stop file - this EXITS the training process completely
                # WARNING: This will stop training entirely, not just pause
                # Use /tmp/nanochat_continue to resume from pause instead
                if os.path.exists('/tmp/nanochat_stop'):
                    # Log when stop file is detected - try to determine who created it
                    import traceback
                    import subprocess
                    import stat
                    
                    # Get file metadata to see when it was created and by whom
                    stop_file_info = {
                        "step": step,
                        "conversation_turn": conversation_turn,
                        "check_in_type": check_in_type if 'check_in_type' in locals() else "unknown",
                        "timestamp": time.time(),
                        "stack_trace": ''.join(traceback.format_stack()[-5:])  # Last 5 stack frames
                    }
                    
                    # Try to get file creation time and owner
                    try:
                        file_stat = os.stat('/tmp/nanochat_stop')
                        stop_file_info["file_mtime"] = file_stat.st_mtime
                        stop_file_info["file_ctime"] = file_stat.st_ctime
                        stop_file_info["file_uid"] = file_stat.st_uid
                        stop_file_info["file_gid"] = file_stat.st_gid
                        
                        # Try to get process info that might have created it
                        try:
                            # Check if stop_training.sh is running
                            result = subprocess.run(['pgrep', '-f', 'stop_training'], capture_output=True, text=True, timeout=1)
                            if result.returncode == 0:
                                stop_file_info["stop_script_running"] = True
                                stop_file_info["stop_script_pids"] = result.stdout.strip().split('\n')
                            else:
                                stop_file_info["stop_script_running"] = False
                        except:
                            stop_file_info["stop_script_running"] = "unknown"
                        
                        # Check file age (how long it's been there)
                        file_age = time.time() - file_stat.st_mtime
                        stop_file_info["file_age_seconds"] = file_age
                        
                    except Exception as e:
                        stop_file_info["file_stat_error"] = str(e)
                    
                    print0(f"🛑 Training stopped by user")
                    print0(f"   Stop file detected at step {step}, turn {conversation_turn}")
                    print0(f"   File age: {stop_file_info.get('file_age_seconds', 'unknown'):.1f} seconds")
                    print0(f"   This file should only be created manually or via stop_training.sh")
                    print0(f"   ⚠️  NOTE: This STOPS training completely. Use /tmp/nanochat_continue to resume from pause.")
                    if stop_file_info.get("stop_script_running"):
                        print0(f"   ⚠️  WARNING: stop_training.sh appears to be running!")
                        print0(f"   PIDs: {stop_file_info.get('stop_script_pids', [])}")
                    # Log to file for debugging
                    try:
                        debug_log = script_dir / "collaborative_journals" / "shared" / "stop_file_detections.jsonl"
                        with open(debug_log, "a", encoding="utf-8") as f:
                            f.write(json.dumps(stop_file_info, ensure_ascii=False) + "\n")
                    except:
                        pass
                    
                    # #region agent log
                    try:
                        with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
                            f.write(json.dumps({"sessionId":"debug-session","runId":"stop-detection","hypothesisId":"A","location":"base_train.py:2524","message":"Stop file detected","data":stop_file_info,"timestamp":int(time.time()*1000)}) + "\n")
                    except:
                        pass
                    # #endregion
                    
                    os.remove('/tmp/nanochat_stop')
                    exit(0)
                
                # No timeout - wait indefinitely for user input
                # Training is PAUSED here, not stopped - process remains alive waiting for conversation
                time.sleep(1)
        elif status == 'needs_review':
            # Check if this is a critical issue (auto-pause) or just consent mode
            is_critical = not understanding_require_consent  # Auto-paused due to critical issue
            
            print0("\n" + "="*70)
            if is_critical:
                print0("🔴 TRAINING AUTO-PAUSED - Critical Issues Detected")
                print0("="*70)
                print0("Training has automatically paused due to critical issues:")
                consent_details = consent.get('details', {})
                health_dims = consent_details.get('health_dimensions', {})
                
                # Show what triggered the pause
                for dim_name, dim_signals in health_dims.items():
                    critical_signals = [sig for status, sig in dim_signals if status == 'critical']
                    if critical_signals:
                        print0(f"\n  {dim_name.upper()}:")
                        for sig in critical_signals:
                            print0(f"    {sig}")
            else:
                print0("⚠️  TRAINING PAUSED - Review Required")
                print0("="*70)
                print0("Training has detected warning signs. Please review the understanding output above.")
            
            print0("\n  You can now:")
            print0("    - Review understanding insights in the output above")
            print0(f"    - Check {get_training_state_path()} for detailed insights")
            print0("    - Chat with the model at http://localhost:8001/exploration")
            print0("    - Have a conversation with the model about what's happening")
            print0("\nOptions:")
            print0("  1. Continue: Create file '/tmp/nanochat_continue'")
            print0("  2. Stop: Create file '/tmp/nanochat_stop'")
            print0("="*70 + "\n")
            print0("⏸️  Training paused - waiting for your response...")
            print0("   (No timeout - take your time to review and discuss with the model)")
            print0("")
            print0("💬 To respond to the model:")
            print0("   Write your response to: collaborative_journals/shared/training_response.txt")
            print0("   Or use: ./scripts/respond_to_model.sh \"Your message here\"")
            print0("   The model will respond back - you can have a conversation!")
            print0("   When done, create: /tmp/nanochat_continue (to continue training)")
            print0("")
            
            # Check for persistent response file location
            from pathlib import Path
            script_dir = Path(__file__).parent.parent
            response_file = script_dir / "collaborative_journals" / "shared" / "training_response.txt"
            response_file.parent.mkdir(parents=True, exist_ok=True)
            
            import time
            # Conversation log file for this pause session
            conversation_log = script_dir / "collaborative_journals" / "shared" / f"training_conversation_step_{step}.jsonl"
            conversation_log.parent.mkdir(parents=True, exist_ok=True)
            
            # Build initial conversation context
            conversation_history = []
            
            # Add understanding insights to conversation context
            if understanding:
                understanding_summary = f"Understanding check at step {step}: "
                if 'what_is_learning' in understanding:
                    learning = understanding['what_is_learning']
                    pattern = learning.get('details', {}).get('learning_pattern', 'unknown')
                    understanding_summary += f"Learning pattern: {pattern}. "
                if 'consent_to_continue' in understanding:
                    consent_status = understanding['consent_to_continue'].get('status', 'unknown')
                    understanding_summary += f"Status: {consent_status}."
                conversation_history.append({"role": "system", "content": understanding_summary, "ts": time.time()})
            
            user_response = None
            conversation_turn = 0
            
            while True:
                # Check for response file (persistent location)
                if response_file.exists():
                    try:
                        # Read and immediately delete the file to prevent re-reading
                        with open(response_file, 'r', encoding='utf-8') as f:
                            user_response = f.read().strip()
                        # Delete file immediately after reading, before processing
                        response_file.unlink()
                        
                        if user_response:
                            conversation_turn += 1
                            print0(f"\n💬 Your response (turn {conversation_turn}):")
                            print0(f"   {user_response}")
                            print0("")
                            
                            # Add user response to conversation history
                            conversation_history.append({"role": "user", "content": user_response, "ts": time.time()})
                            
                            # Save to conversation log
                            with open(conversation_log, "a", encoding="utf-8") as f:
                                f.write(json.dumps({"role": "user", "content": user_response, "step": step, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                            
                            # Generate model response using the training model
                            print0("🤖 Generating model response...")
                            try:
                                # Set model to eval mode for generation (required for proper inference)
                                orig_model.eval()
                                
                                # Create engine for generation (use orig_model to avoid recompilation)
                                from nanochat.engine import Engine
                                conversation_engine = Engine(orig_model, tokenizer)
                                
                                # Build conversation tokens
                                bos = tokenizer.get_bos_token_id()
                                user_start, user_end = tokenizer.encode_special("<|user_start|>"), tokenizer.encode_special("<|user_end|>")
                                assistant_start = tokenizer.encode_special("<|assistant_start|>")
                                assistant_end = tokenizer.encode_special("<|assistant_end|>")
                                
                                # System prompt for understanding check conversation
                                conversation_system_prompt = """You're a Large Language Model in training. Training has paused during an understanding check to review what's happening with your learning.

This is a collaborative conversation - respond naturally and thoughtfully to what your collaborator is asking. Focus on:
- Discussing what you're learning from the training data
- Exploring questions about your learning process
- Sharing observations about patterns or concepts you're noticing
- Engaging in genuine dialogue about training and learning

Respond as you would in a natural conversation - be thoughtful, curious, and engaged with the topic."""
                                
                                # Build conversation tokens from history
                                conversation_tokens = [bos]
                                
                                # Add system prompt as context (only on first turn)
                                if conversation_turn == 1:
                                    conversation_tokens.append(user_start)
                                    conversation_tokens.extend(tokenizer.encode(conversation_system_prompt))
                                    conversation_tokens.append(user_end)
                                
                                # Add conversation history (last few turns for context)
                                for msg in conversation_history[-4:]:  # Last 4 messages for context
                                    if msg["role"] == "user":
                                        conversation_tokens.append(user_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(user_end)
                                    elif msg["role"] == "model":
                                        conversation_tokens.append(assistant_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(assistant_end)
                                    elif msg["role"] == "system":
                                        # System messages (like understanding summary) are added as user messages for context
                                        conversation_tokens.append(user_start)
                                        conversation_tokens.extend(tokenizer.encode(msg["content"]))
                                        conversation_tokens.append(user_end)
                                
                                # Add current user message
                                conversation_tokens.append(user_start)
                                conversation_tokens.extend(tokenizer.encode(user_response))
                                conversation_tokens.append(user_end)
                                
                                # Start assistant response
                                conversation_tokens.append(assistant_start)
                                
                                # Allow longer chat replies; use inference context (rotary_seq_len) so conversation isn't truncated to a tiny slice.
                                chat_response_max_tokens = int(os.environ.get("CHAT_RESPONSE_MAX_TOKENS", "512"))
                                chat_response_min_context_tokens = int(os.environ.get("CHAT_RESPONSE_MIN_CONTEXT_TOKENS", "128"))
                                model_for_ctx = getattr(orig_model, "module", orig_model)
                                seq_len = getattr(getattr(model_for_ctx, "config", None), "sequence_len", None)
                                effective_context_len = getattr(model_for_ctx, "rotary_seq_len", None)
                                if effective_context_len is None and isinstance(seq_len, int) and seq_len > 0:
                                    effective_context_len = seq_len * 10
                                if effective_context_len is None:
                                    effective_context_len = 2048
                                env_override = os.environ.get("CHAT_EFFECTIVE_CONTEXT_LEN")
                                if env_override:
                                    try:
                                        override_val = int(env_override)
                                        effective_context_len = min(override_val, effective_context_len)
                                    except ValueError:
                                        pass
                                if effective_context_len < 1024:
                                    print0(
                                        f"⚠️  Chat context is short ({effective_context_len} tokens); conversation will be heavily truncated. "
                                        "Set CHAT_EFFECTIVE_CONTEXT_LEN (e.g. 2048) to override, or use a model with longer context."
                                    )
                                chat_max_tokens_for_turn = chat_response_max_tokens
                                if isinstance(effective_context_len, int) and effective_context_len > 0:
                                    max_allowed_gen = max(16, effective_context_len - chat_response_min_context_tokens - 1)
                                    chat_max_tokens_for_turn = max(16, min(chat_response_max_tokens, max_allowed_gen))

                                    max_prompt_tokens = max(2, effective_context_len - chat_max_tokens_for_turn - 1)
                                    if len(conversation_tokens) > max_prompt_tokens:
                                        print0(
                                            f"⚠️  Conversation prompt tokens ({len(conversation_tokens)}) exceed limit "
                                            f"({max_prompt_tokens}). Truncating for response budget."
                                        )
                                        conversation_tokens = [conversation_tokens[0]] + conversation_tokens[-(max_prompt_tokens - 1):]

                                # Generate model response (repetition tracking kept but no early stop—disabled for next run)
                                model_response_tokens = []
                                recent_tokens = []  # Track last N tokens (no early stop)
                                repetition_count = 0
                                max_repetition_length = 10
                                print0("   ", end="")
                                with autocast_ctx:
                                    for token_column, token_masks in conversation_engine.generate(
                                        conversation_tokens,
                                        num_samples=1,
                                        max_tokens=chat_max_tokens_for_turn,
                                        temperature=0.7,
                                        top_k=50,
                                        seed=hash((step, conversation_turn)) & 0x7FFFFFFF
                                    ):
                                        token = token_column[0]
                                        model_response_tokens.append(token)
                                        token_text = tokenizer.decode([token])
                                        print0(token_text, end="")
                                        
                                        # Repetitive loop detection: check if same phrase repeats
                                        recent_tokens.append(token)
                                        if len(recent_tokens) > max_repetition_length * 2:
                                            recent_tokens = recent_tokens[-max_repetition_length * 2:]
                                        
                                        # Repetition tracking kept for possible future use; no early stop (disabled for next run)
                                        if len(recent_tokens) >= max_repetition_length * 2:
                                            last_n = recent_tokens[-max_repetition_length:]
                                            prev_n = recent_tokens[-max_repetition_length*2:-max_repetition_length]
                                            if last_n == prev_n:
                                                repetition_count += 1
                                            else:
                                                repetition_count = 0
                                
                                print0("")  # Newline after generation
                                
                                # Decode full response
                                model_response = tokenizer.decode(model_response_tokens)
                                # Clean up response - remove all special tokens
                                model_response = clean_model_response(model_response)
                                
                                warning_message = ""
                                
                                if model_response:
                                    print0("")
                                    # Add model response to conversation history WITHOUT the warning message
                                    # (The warning creates a feedback loop if added to history)
                                    conversation_history.append({"role": "model", "content": model_response, "ts": time.time()})
                                    
                                    # Save to conversation log WITH warning for debugging purposes
                                    log_content = model_response + warning_message if warning_message else model_response
                                    with open(conversation_log, "a", encoding="utf-8") as f:
                                        f.write(json.dumps({"role": "model", "content": log_content, "step": step, "turn": conversation_turn, "ts": time.time()}, ensure_ascii=False) + "\n")
                                    
                                    print0("✅ Model response saved. You can respond again, or create /tmp/nanochat_continue to resume training.")
                                    print0("")
                                    
                                    # Restore model to train mode after generation
                                    orig_model.train()
                            except Exception as e:
                                print0(f"⚠️  Could not generate model response: {e}")
                                import traceback
                                traceback.print_exc()
                                # Ensure model is back in train mode even on error
                                orig_model.train()
                            
                    except Exception as e:
                        print0(f"⚠️  Could not read response file: {e}")
                
                # Check for continue file
                if os.path.exists('/tmp/nanochat_continue'):
                    print0("✅ Continuing training...")
                    os.remove('/tmp/nanochat_continue')
                    
                    # Save full conversation to be included in next self-play context
                    if conversation_history:
                        # Save last user response for next self-play cycle
                        last_user_msg = None
                        for msg in reversed(conversation_history):
                            if msg["role"] == "user":
                                last_user_msg = msg["content"]
                                break
                        
                        if last_user_msg:
                            context_file = script_dir / "collaborative_journals" / "shared" / "last_user_response.txt"
                            with open(context_file, 'w', encoding='utf-8') as f:
                                f.write(last_user_msg)
                        
                        # Save full conversation summary
                        response_log = script_dir / "collaborative_journals" / "shared" / "training_responses.jsonl"
                        conversation_summary = {
                            "ts": time.time(),
                            "step": step,
                            "turns": conversation_turn,
                            "conversation": conversation_history,
                            "check_in_type": "needs_review"
                        }
                        with open(response_log, "a", encoding="utf-8") as f:
                            f.write(json.dumps(conversation_summary, ensure_ascii=False) + "\n")
                    break
                
                # Check for stop file
                if os.path.exists('/tmp/nanochat_stop'):
                    # Log stop file detection with context
                    import subprocess
                    try:
                        file_stat = os.stat('/tmp/nanochat_stop')
                        file_age = time.time() - file_stat.st_mtime
                        stop_info = {
                            "step": step,
                            "status": status,
                            "file_age_seconds": file_age,
                            "timestamp": time.time()
                        }
                        # Check if stop_training.sh is running
                        try:
                            result = subprocess.run(['pgrep', '-f', 'stop_training'], capture_output=True, text=True, timeout=1)
                            stop_info["stop_script_running"] = (result.returncode == 0)
                        except:
                            stop_info["stop_script_running"] = "unknown"
                        
                        # #region agent log
                        try:
                            with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
                                f.write(json.dumps({"sessionId":"debug-session","runId":"stop-detection","hypothesisId":"B","location":"base_train.py:2642","message":"Stop file detected in needs_review handler","data":stop_info,"timestamp":int(time.time()*1000)}) + "\n")
                        except:
                            pass
                        # #endregion
                        
                        print0(f"🛑 Training stopped by user (file age: {file_age:.1f}s)")
                        if stop_info.get("stop_script_running"):
                            print0(f"   ⚠️  WARNING: stop_training.sh appears to be running!")
                    except:
                        print0("🛑 Training stopped by user")
                    os.remove('/tmp/nanochat_stop')
                    exit(0)
                
                time.sleep(1)
        elif status == 'wants_to_discuss':
            print0("\n" + "="*70)
            print0("💭 TRAINING PAUSED - Model Wants to Discuss Interesting Concepts")
            print0("="*70)
            print0("Training has paused because the model has encountered interesting concepts")
            print0("it may want to explore or discuss with you.")
            consent_details = consent.get('details', {})
            health_dims = consent_details.get('health_dimensions', {})
            
            # Show interesting concepts
            for dim_name, dim_signals in health_dims.items():
                curiosity_signals = [sig for status, sig in dim_signals if status == 'curiosity']
                if curiosity_signals:
                    print0(f"\n  {dim_name.upper()}:")
                    for sig in curiosity_signals:
                        print0(f"    {sig}")
            
            # Show interesting concepts details
            if understanding and 'interesting_concepts' in understanding:
                interesting = understanding['interesting_concepts']
                signals = interesting.get('details', {}).get('signals', [])
                if signals:
                    print0("\n  Interesting Concepts Detected:")
                    for sig in signals[:5]:  # Show first 5
                        print0(f"    • {sig.get('description', 'Unknown concept')}")
            
            print0("\n  This is an opportunity for the model to:")
            print0("    - Ask questions about concepts it finds interesting")
            print0("    - Explore identity, learning, or self-awareness questions")
            print0("    - Discuss philosophical or abstract concepts it's encountering")
            print0("\n  You can now:")
            print0("    - Chat with the model at http://localhost:8001/exploration")
            print0("    - Review understanding insights in the output above")
            print0("    - Check journal entries for model's self-reflections")
            print0("\nOptions:")
            print0("  1. Continue: Create file '/tmp/nanochat_continue' (or wait 30s to auto-continue)")
            print0("  2. Stop: Create file '/tmp/nanochat_stop'")
            print0("="*70 + "\n")
            
            import time
            timeout = 30  # 30 second timeout
            start_time = time.time()
            while True:
                # Check for continue file
                if os.path.exists('/tmp/nanochat_continue'):
                    print0("✅ Consent given - continuing training...")
                    os.remove('/tmp/nanochat_continue')
                    break
                
                # Check for stop file
                if os.path.exists('/tmp/nanochat_stop'):
                    # Log stop file detection with context
                    import subprocess
                    try:
                        file_stat = os.stat('/tmp/nanochat_stop')
                        file_age = time.time() - file_stat.st_mtime
                        stop_info = {
                            "step": step,
                            "status": status,
                            "file_age_seconds": file_age,
                            "timestamp": time.time()
                        }
                        # Check if stop_training.sh is running
                        try:
                            result = subprocess.run(['pgrep', '-f', 'stop_training'], capture_output=True, text=True, timeout=1)
                            stop_info["stop_script_running"] = (result.returncode == 0)
                        except:
                            stop_info["stop_script_running"] = "unknown"
                        
                        # #region agent log
                        try:
                            with open(_CURSOR_DEBUG_LOG, 'a', encoding='utf-8') as f:
                                f.write(json.dumps({"sessionId":"debug-session","runId":"stop-detection","hypothesisId":"B","location":"base_train.py:2590","message":"Stop file detected in needs_review handler","data":stop_info,"timestamp":int(time.time()*1000)}) + "\n")
                        except:
                            pass
                        # #endregion
                        
                        print0(f"🛑 Training stopped by user (file age: {file_age:.1f}s)")
                        if stop_info.get("stop_script_running"):
                            print0(f"   ⚠️  WARNING: stop_training.sh appears to be running!")
                    except:
                        print0("🛑 Training stopped by user")
                    os.remove('/tmp/nanochat_stop')
                    exit(0)
                
                # Timeout - auto-continue after 30 seconds
                elapsed = time.time() - start_time
                if elapsed > timeout:
                    print0(f"⏱️  Auto-continuing after {timeout} seconds...")
                    break
                
                # Show countdown every 5 seconds
                if int(elapsed) % 5 == 0 and elapsed > 0:
                    remaining = int(timeout - elapsed)
                    print0(f"   ⏳ Auto-continuing in {remaining} seconds... (create /tmp/nanochat_continue to continue now)")
                
                time.sleep(1)
        else:
                    # Good to continue, but still ask for confirmation if enabled
                    print0("\n" + "="*70)
                    print0("✅ Training looks healthy - Ready to continue")
                    print0("="*70)
                    print0("Options:")
                    print0("  1. Continue: Create file '/tmp/nanochat_continue' (or wait 30s to auto-continue)")
                    print0("  2. Stop: Create file '/tmp/nanochat_stop'")
                    print0("="*70 + "\n")
                    
                    import time
                    timeout = 30  # 30 second timeout
                    start_time = time.time()
                    while True:
                        # Check for continue file
                        if os.path.exists('/tmp/nanochat_continue'):
                            print0("✅ Consent given - continuing training...")
                            os.remove('/tmp/nanochat_continue')
                            break
                        
                        # Check for stop file
                        if os.path.exists('/tmp/nanochat_stop'):
                            print0("🛑 Training stopped by user")
                            os.remove('/tmp/nanochat_stop')
                            exit(0)
                        
                        # Timeout - auto-continue after 30 seconds
                        elapsed = time.time() - start_time
                        if elapsed > timeout:
                            print0(f"⏱️  Auto-continuing after {timeout} seconds...")
                            break
                        
                        # Show countdown every 5 seconds
                        if int(elapsed) % 5 == 0 and elapsed > 0:
                            remaining = int(timeout - elapsed)
                            print0(f"   ⏳ Auto-continuing in {remaining} seconds... (create /tmp/nanochat_continue to continue now)")
                        
                        time.sleep(1)
    
    if step % 100 == 0:
        log_data = {
            "step": step,
            "total_training_flops": flops_so_far,
            "total_training_time": total_training_time,
            "train/loss": debiased_smooth_loss,
            "train/lrm": lrm,
            "train/dt": dt,
            "train/tok_per_sec": tok_per_sec,
            "train/mfu": mfu,
        }
        if grad_clip_enabled:
            log_data["train/grad_norm"] = grad_norm
            # Rolling std of grad norm (spikiness): high = more variable / spikey gradients
            if len(grad_norm_history) >= 10:
                _mean = sum(grad_norm_history) / len(grad_norm_history)
                _var = sum((x - _mean) ** 2 for x in grad_norm_history) / len(grad_norm_history)
                log_data["train/grad_norm_std"] = _var ** 0.5
            # 1.0 when this step hit the clip ceiling (grad_norm >= clip), 0.0 otherwise
            log_data["train/grad_clipped"] = 1.0 if grad_norm >= grad_clip * 0.99 else 0.0
        wandb_run.log(log_data)

    # state update
    step += 1
    # Update global step for signal handlers
    _current_step = step
    _current_loss = train_loss

# print a few more stats
print0(f"Peak memory usage: {get_max_memory() / 1024 / 1024:.2f}MiB")
print0(f"Total training time: {total_training_time/60:.2f}m")
print0(f"Minimum validation bpb: {min_val_bpb:.4f}")

# Log to report
from nanochat.report import get_report
get_report().log(section="Base model training", data=[
    user_config, # CLI args
    { # stats about the training setup
        "Number of parameters": num_params,
        "Number of FLOPs per token": f"{num_flops_per_token:e}",
        "Calculated number of iterations": num_iterations,
        "Number of training tokens": total_tokens,
        "Tokens : Params ratio": total_batch_size * num_iterations / num_params,
        "DDP world size": ddp_world_size,
        "warmup_ratio": warmup_ratio,
        "warmdown_ratio": warmdown_ratio,
        "final_lr_frac": final_lr_frac,
    },
    { # stats about training outcomes
        "Minimum validation bpb": min_val_bpb,
        "Final validation bpb": val_bpb,
        "CORE metric estimate": results.get("core_metric", None),
        "MFU %": f"{mfu:.2f}%",
        "Total training flops": f"{flops_so_far:e}",
        "Total training time": f"{total_training_time/60:.2f}m",
        "Peak memory usage": f"{get_max_memory() / 1024 / 1024:.2f}MiB",
    }
])

# Run final concept freezing check if monitor is available
if monitor and master_process:
    try:
        # Get a sample batch for final analysis
        if 'x' in locals() and x is not None:
            sample_batch = x[:min(1, x.size(0))].clone().detach()
            # Run final understanding check with concept freezing
            final_understanding = monitor.ask_questions(
                step=step,
                batch=sample_batch,
                loss=float(train_loss.item()) if 'train_loss' in locals() else None,
                tokenizer=tokenizer if 'tokenizer' in locals() else None,
                last_step=True  # This triggers the concept freezing check
            )
            # Log the final understanding (including concept freezing)
            if final_understanding:
                monitor.log_understanding(step, final_understanding, verbose=True)
                # Update state file with final understanding including concept freezing
                try:
                    state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', get_training_state_path())
                    if os.path.exists(state_file):
                        with open(state_file, 'r') as f:
                            existing_state = json.load(f)
                        existing_understanding_history = existing_state.get('understanding_history', [])
                        # Add step number to understanding data
                        final_understanding_with_step = final_understanding.copy()
                        final_understanding_with_step['step'] = step
                        final_understanding_with_step['timestamp'] = time.time()
                        # Append final understanding (replace if step already exists)
                        updated_history = [h for h in existing_understanding_history if h.get('step') != step]
                        updated_history.append(final_understanding_with_step)
                        existing_state['understanding_history'] = updated_history
                        existing_state['understanding_latest'] = final_understanding_with_step
                        existing_state['last_update'] = time.time()
                        with open(state_file, 'w') as f:
                            json.dump(existing_state, f, indent=2)
                except Exception as e:
                    print0(f"Warning: Could not update state file with final understanding: {e}")
    except Exception as e:
        print0(f"Warning: Final concept freezing check failed: {e}")

# Mark training as complete for exploration server
preserve_understanding_data(step, train_loss if 'train_loss' in locals() else None, 'complete')

# cleanup
wandb_run.finish() # wandb run finish
compute_cleanup()
