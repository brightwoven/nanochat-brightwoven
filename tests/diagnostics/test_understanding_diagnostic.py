"""
Quick test to see what the understanding module reports
"""
import torch
from nanochat.gpt import GPT, GPTConfig
from nanochat.understanding import UnderstandingMonitor

# Create model
config = GPTConfig(sequence_len=128, vocab_size=1000, n_layer=4, n_head=4, n_kv_head=4, n_embd=128)
model = GPT(config)
model.eval()

# Create monitor
monitor = UnderstandingMonitor(model, layer_indices=[0, 2, 3], enabled=True)
monitor.start_monitoring()

# Simulate training steps with different loss values
print("Simulating training steps to see what triggers 'needs_attention'...\n")

losses = [11.0, 10.5, 10.0, 9.5, 9.0, 8.5, 8.0, 7.8, 7.6, 7.5, 7.4, 7.3, 7.3, 7.3, 7.3]
for step, loss in enumerate(losses):
    dummy_batch = torch.randint(0, 1000, (2, 32))
    understanding = monitor.ask_questions(step=step, batch=dummy_batch, loss=loss)
    
    if step % 5 == 0:  # Print every 5 steps
        print(f"\n{'='*60}")
        print(f"Step {step}: Loss = {loss:.2f}")
        print(f"{'='*60}")
        monitor.log_understanding(step, understanding, verbose=True)

monitor.cleanup()

