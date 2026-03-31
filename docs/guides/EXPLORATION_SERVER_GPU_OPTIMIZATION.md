# Exploration Server GPU Optimization & Shutdown Issues

## Current Issues

### 1. Shutdown Problems

**Root Cause:**
- The exploration server loads models, SAEs, and tensors on GPU
- No explicit GPU memory cleanup in shutdown path
- Background polling task is cancelled, but GPU memory isn't released
- FastAPI/Uvicorn may not properly clean up GPU resources

**Evidence:**
- `lifespan` context manager (line 429-448) cancels background task but doesn't clear GPU memory
- No `torch.cuda.empty_cache()` calls
- No explicit model/SAE cleanup

### 2. GPU Memory Usage

**Current Behavior:**
- Full model loaded on GPU (default: `cuda:0`)
- All SAEs loaded on GPU
- Model in eval mode but still uses significant VRAM
- No memory-efficient loading options

**Options Available:**
- `--device-type cpu` - Run entirely on CPU (no GPU usage)
- `--dtype float32` or `bfloat16` - Precision control (bfloat16 uses less memory)
- `--num-gpus 0` - Not available, defaults to 1

## Solutions for Continuous Low-GPU Operation

### Option 1: CPU Mode (Recommended for Always-On)

**Pros:**
- Zero GPU usage
- Can run continuously alongside training
- Fully offline

**Cons:**
- Slower inference (but acceptable for chat)
- May need to adjust timeout settings

**Implementation:**
```bash
./scripts/start_exploration.sh --device-type cpu
```

Or modify `start_exploration.sh` to add:
```bash
python -m scripts.exploration_server \
    --device-type cpu \
    --port "$PORT" \
    ...
```

### Option 2: Mixed Mode (CPU with GPU Offloading)

**Concept:**
- Keep model on CPU
- Offload to GPU only during active chat
- Return to CPU after idle period

**Implementation Needed:**
- Modify `WorkerPool` to support CPU/GPU switching
- Add idle detection
- Implement model offloading logic

### Option 3: Quantization (Future)

**Concept:**
- Load model in 8-bit or 4-bit quantized format
- Reduces GPU memory by 50-75%
- Maintains reasonable quality

**Implementation Needed:**
- Add quantization support to `load_model`
- Use `bitsandbytes` or similar library
- Modify model loading in `checkpoint_manager.py`

## Fixing Shutdown Issues

### Add Cleanup to Lifespan

Modify `exploration_server.py` lifespan function:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models on startup."""
    print("Loading models for exploration server...")
    app.state.worker_pool = WorkerPool(num_gpus=args.num_gpus)
    await app.state.worker_pool.initialize(args.source, model_tag=args.model_tag, step=args.step)
    print(f"Exploration server ready at http://localhost:{args.port}")
    
    # Start background task to poll training state
    async def poll_training_state():
        while True:
            load_training_state()
            await asyncio.sleep(1)
    
    task = asyncio.create_task(poll_training_state())
    
    yield
    
    # Cleanup
    print("Shutting down exploration server...")
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    
    # Clear GPU memory
    if app.state.worker_pool:
        for worker in app.state.worker_pool.workers:
            # Move models to CPU and delete
            if hasattr(worker, 'model'):
                worker.model = worker.model.cpu()
                del worker.model
            if hasattr(worker, 'sae') and worker.sae is not None:
                worker.sae = worker.sae.cpu()
                del worker.sae
            if hasattr(worker, 'saes'):
                for layer, sae in worker.saes.items():
                    sae = sae.cpu()
                    del sae
                worker.saes.clear()
        
        # Clear GPU cache
        if device_type == "cuda":
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
    
    print("Exploration server shutdown complete")
```

## Recommended Approach for Offline System

### 1. CPU Mode for Always-On Server

**Benefits:**
- Zero GPU contention with training
- Can run 24/7
- Fully offline
- Simple to implement

**Setup:**
```bash
# Modify start_exploration.sh to use CPU
python -m scripts.exploration_server \
    --device-type cpu \
    --port 8001 \
    --source base \
    --model-tag d12 \
    --step 15020
```

### 2. Add Proper Cleanup

Implement the cleanup code above to fix shutdown issues.

### 3. Monitor Resource Usage

Add monitoring to track:
- CPU usage
- Memory usage (RAM)
- Response times
- Active connections

## Next Steps

1. **Immediate**: Test CPU mode to verify it works for your use case
2. **Short-term**: Add cleanup code to fix shutdown issues
3. **Long-term**: Consider quantization if CPU is too slow

## Testing

To test CPU mode:
```bash
# Start in CPU mode
./scripts/start_exploration.sh --device-type cpu

# Test chat
curl http://localhost:8001/health

# Monitor CPU/memory
htop
# or
watch -n 1 'ps aux | grep exploration_server'
```
