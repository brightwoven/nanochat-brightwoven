#!/bin/bash
# Standard Training Configuration
# This file defines the standard training parameters for all training runs
# Source this file in training scripts to ensure consistency

# =============================================================================
# MODEL ARCHITECTURE
# =============================================================================
export DEPTH=12
export MAX_SEQ_LEN=512
export MODEL_TAG="d12"

# =============================================================================
# TRAINING PARAMETERS
# =============================================================================
# Use env override for low-memory GPUs (e.g. DEVICE_BATCH_SIZE=1 TOTAL_BATCH_SIZE=16384)
export DEVICE_BATCH_SIZE=${DEVICE_BATCH_SIZE:-2}
export TOTAL_BATCH_SIZE=${TOTAL_BATCH_SIZE:-32768}  # Total tokens per batch
export NUM_ITERATIONS=2000    # Default: override per run
export SAVE_EVERY=500         # Save checkpoint every N steps

# =============================================================================
# OPTIMIZATION (Stabilized Settings)
# =============================================================================
# Reduced learning rate to stabilize activations and reduce repetitive loops
export MATRIX_LR=0.015        # Reduced from 0.02 (25% reduction)
export GRAD_CLIP=2.5          # Data-driven: 90th %ile of pre-clip grad norm from last two runs (training_20260306, training_20260228). Mean=1.67, 90th=2.64. Clip only true outliers; was 1.0 (over-clipping).
export EMBEDDING_LR=0.2       # Default embedding LR
export UNEMBEDDING_LR=0.004   # Default unembedding LR

# =============================================================================
# UNDERSTANDING MODULE (Standard Configuration)
# =============================================================================
# Understanding module enables:
# - SAE-based feature tracking for concept freezing
# - Bias detection and monitoring
# - Activation pattern analysis
# - Concept stability tracking
export USE_UNDERSTANDING=true
export UNDERSTANDING_EVERY=250  # Check every N steps (reduced frequency as model stabilizes)
export UNDERSTANDING_LAYERS="0,3,6,9,11"  # Layers with SAEs available (includes layer 0)
export UNDERSTANDING_REQUIRE_CONSENT=true  # Full agency mode - model can pause for any interesting concept
# Note: Setting to true enables pause for ALL understanding checks (full agency mode)
# Setting to false still pauses on critical issues and interesting concepts (auto-detection only)

# =============================================================================
# SELF-PLAY INTEGRATION (Standard Configuration)
# =============================================================================
# Self-play enables:
# - Model self-reflection on learning progress
# - Journal entry generation
# - Feature exploration commands
# - Meta-cognitive awareness
export SELF_PLAY_EVERY=1000      # Reflection every N steps
export SELF_PLAY_MAX_TOKENS=1000 # Max tokens per reflection

# =============================================================================
# CHAT CHECK-INS (Optional - Can be disabled for uninterrupted training)
# =============================================================================
# Chat check-ins pause training every N steps for human-model conversation
# Options:
#   -1: Disable scheduled chat check-ins (only pause for critical issues/model requests)
#    0: Check-ins only at start and end of run (no interruptions during training)
#   N:  Check-ins every N steps (e.g., 500 = every 500 steps)
# Default: 500 (every 500 steps)
# For uninterrupted training: Set to -1 or 0
# For start/end only: Set to 0
export CHAT_CHECKIN_EVERY=500   # Check-ins every 500 steps (restored - essential for model communication)

# =============================================================================
# WANDB LOGGING (Always Enabled)
# =============================================================================
# Wandb logging is always enabled by default
# Run name will be auto-generated if not set (format: training_YYYYMMDD_HHMMSS)
# You can override by setting WANDB_RUN before starting training
# Set to "dummy" to disable wandb logging (not recommended)
export WANDB_RUN=""  # Empty = auto-generate, or set to specific name like "training_42000_44000"

# =============================================================================
# EVALUATION (Standard Configuration)
# =============================================================================
export EVAL_EVERY=250            # Validation every N steps
export CORE_METRIC_EVERY=2000    # CORE benchmark every N steps (-1 to disable)
export CORE_METRIC_MAX_PER_TASK=500  # Examples per task in CORE evaluation

# Note: CORE metric now skips bigbench_language_identification (known OOM issue)
# CORE metric is calculated from the remaining 21 tasks, which is still valid
# Individual benchmark results are always available even if CORE calculation fails

# =============================================================================
# SAE CONFIGURATION (For Concept Freezing)
# =============================================================================
# SAEs are loaded automatically by the understanding module
# Available SAE layers: 0, 3, 6, 9, 11
# Layer 0 is critical for foundational concepts
export SAE_LAYERS="0,3,6,9,11"  # Layers with trained SAEs

# =============================================================================
# GPU/CPU EFFICIENCY (Resource Management)
# =============================================================================
# Training should run on GPU for best performance
# Exploration server should use CPU offloading to free GPU for training
export TRAINING_DEVICE="cuda"  # Use GPU for training (or "cpu" if needed)
export EXPLORATION_CPU_OFFLOAD=true  # Use CPU offloading for exploration server

# GPU Memory Management:
# - Training needs full GPU access (~7-8GB for model + gradients)
# - Exploration server should use CPU offloading when idle
# - Check GPU usage: nvidia-smi
# - Stop exploration server before training if needed: ./scripts/stop_exploration.sh

# CPU Offloading for Exploration Server:
# - Start with: ./scripts/start_exploration.sh 8001 d12 "" true
# - Model stays on CPU, moves to GPU only when actively chatting
# - Frees ~7GB GPU memory for training when idle

# =============================================================================
# FEATURES ENABLED
# =============================================================================
# ✅ Understanding Module: Enabled
#    - Feature-level concept freezing (via SAEs)
#    - Layer-level fallback for layers without SAEs
#    - Bias detection and monitoring
#    - Activation pattern analysis
#
# ✅ Self-Play: Enabled
#    - Self-reflection on learning
#    - Journal entry generation
#    - Feature exploration commands
#
# ✅ SAE Integration: Enabled
#    - Layer 0 SAE for foundational concepts
#    - Multi-layer SAE support (0, 3, 6, 9, 11)
#    - Feature stability tracking
#
# ✅ Bias Detection: Enabled (via Understanding Module)
#    - Automatic bias pattern detection
#    - Training data bias monitoring
#    - Auto-pause on critical bias issues
#
# ✅ GPU/CPU Efficiency: Configured
#    - Training optimized for GPU usage
#    - Exploration server uses CPU offloading
#    - Automatic memory management
