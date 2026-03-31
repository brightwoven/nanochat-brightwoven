# Phase 0: Training Your First nanoChat Model - Learning Guide

## What We Just Did

1. **Installed `uv`**: A fast Python package manager (like pip but much faster)
2. **Created virtual environment**: Isolated Python environment at `.venv/`
3. **Installed dependencies**: All required packages including PyTorch (CPU version)

## The nanoChat Training Pipeline (Understanding Each Step)

The training process has **5 main phases**:

### 1. **Tokenizer Training** (`scripts/tok_train.py`)
**What it does:**
- Trains a BPE (Byte Pair Encoding) tokenizer on your pretraining data
- Converts text into tokens (numbers) that the model can understand
- Creates a vocabulary (default: 65,536 tokens)

**Why it matters:**
- The tokenizer determines how text is broken into pieces
- Better tokenization = more efficient model
- This is the first step because everything else needs tokens

**Files involved:**
- `rustbpe/` - Custom Rust tokenizer (fast!)
- `nanochat/tokenizer.py` - Python wrapper
- `scripts/tok_train.py` - Training script

### 2. **Base Training / Pretraining** (`scripts/base_train.py`)
**What it does:**
- Trains the base language model on raw text
- Learns to predict the next token in a sequence
- This is where the model learns language patterns

**Key concepts:**
- **Depth**: Number of transformer layers (d20 = 20 layers)
- **n_embd**: Embedding dimension (varies by depth: d20 → 1280)
- **Chinchilla scaling**: #tokens = 20 × #parameters
- Uses **Muon optimizer** for matrix params, **AdamW** for embeddings

**What you'll see:**
- Loss decreasing over time
- Model learning to predict next tokens
- Samples of generated text (will be gibberish at first!)

### 3. **Mid-training** (`scripts/mid_train.py`)
**What it does:**
- Teaches the model conversation format
- Introduces special tokens: `<|user_start|>`, `<|assistant_start|>`, etc.
- Teaches tool use (Python execution)
- Teaches multiple choice format

**Why it's called "mid":**
- It's between base training (raw text) and SFT (chat format)
- Prepares the model for chat without full fine-tuning yet

**Data sources:**
- SmolTalk: General conversations
- MMLU: Multiple choice questions
- Custom JSON: Your own conversation data
- Identity conversations: Personality/identity data

### 4. **SFT (Supervised Fine-tuning)** (`scripts/chat_sft.py`)
**What it does:**
- Fine-tunes the model on chat format
- Domain adaptation: learns to follow conversation structure
- Should see a small performance bump

**Key difference from mid-training:**
- More focused on chat quality
- Better at following instructions
- More conversational

### 5. **Evaluation** (`scripts/chat_eval.py`, `scripts/base_eval.py`)
**What it does:**
- Tests the model on various benchmarks:
  - **CORE**: General language understanding
  - **ARC**: Science questions
  - **GSM8K**: Math problems
  - **HumanEval**: Coding tasks
  - **MMLU**: Broad knowledge
  - **ChatCORE**: Chat quality

**Why it matters:**
- Shows what the model learned
- Compares different training stages
- Helps you understand model capabilities

## CPU vs GPU Training

### CPU Training (What we're doing now)
- **Purpose**: Learning the pipeline, testing code
- **Model size**: Very small (depth=4, ~few million params)
- **Speed**: Very slow (hours for tiny model)
- **Use case**: Understanding the process

### GPU Training (Next step)
- **Purpose**: Real training
- **Model size**: d20 (561M params) or larger
- **Speed**: Much faster (4 hours for d20 on 8XH100)
- **Use case**: Actually training a useful model

## Next Steps

1. **Install Rust** (needed for tokenizer)
2. **Build the Rust tokenizer**
3. **Download training data** (small amount for CPU)
4. **Train tokenizer**
5. **Train base model** (tiny version)
6. **Run mid-training**
7. **Run SFT**
8. **Test the model**

Let's continue!

