#!/usr/bin/env python3
"""Extract all data for comprehensive analysis: Steps 31,000 → 33,000"""

import json
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Output file
output_file = Path('docs/training/COMPREHENSIVE_ANALYSIS_31000_33000_2025-12-20.md')

# Collect data
data = {
    'self_play_traces': [],
    'journal_entries': [],
    'benchmark_results': {},
    'previous_benchmarks': {}
}

# 1. Extract self-play traces
print("Extracting self-play traces...")
from pathlib import Path
from nanochat.common import get_base_dir

base_dir = get_base_dir()
self_play_traces_path = Path(base_dir).parent / "collaborative_journals" / "shared" / "training_self_play_traces.jsonl"
# Fallback to project root if not in base_dir structure
if not self_play_traces_path.exists():
    script_dir = Path(__file__).parent.parent
    self_play_traces_path = script_dir / "collaborative_journals" / "shared" / "training_self_play_traces.jsonl"

if not self_play_traces_path.exists():
    print(f"  ⚠️  Self-play traces not found at {self_play_traces_path}")
    print("  Trying legacy location /tmp/self_play_traces.jsonl...")
    self_play_traces_path = Path('/tmp/self_play_traces.jsonl')

if self_play_traces_path.exists():
    with open(self_play_traces_path, 'r') as f:
    for line in f:
        try:
            trace = json.loads(line)
            step = trace.get('step')
            if step and 31000 <= step <= 33000:
                data['self_play_traces'].append(trace)
        except:
            pass
    print(f"  Found {len(data['self_play_traces'])} traces")
else:
    print("  ❌ Self-play traces file not found")

# 2. Extract journal entries
print("Extracting journal entries...")
journal_file = Path('collaborative_journals/books/training_selfplay/model_entries.jsonl')
if journal_file.exists():
    with open(journal_file, 'r') as f:
        for line in f:
            try:
                entry = json.loads(line)
                step = entry.get('context', {}).get('training_step')
                if step and 31000 <= step <= 33000:
                    data['journal_entries'].append(entry)
            except:
                pass

print(f"  Found {len(data['journal_entries'])} journal entries")

# 3. Find benchmark results
print("Finding benchmark results...")
base_eval_dir = Path.home() / '.cache/nanochat/base_eval'
if base_eval_dir.exists():
    for csv_file in base_eval_dir.glob('*.csv'):
        # Try to extract step from filename
        name = csv_file.stem
        if '33000' in name or '31000' in name or '30000' in name or '28000' in name:
            try:
                with open(csv_file, 'r') as f:
                    reader = csv.DictReader(f)
                    results = {}
                    for row in reader:
                        task = row.get('Task', '').strip()
                        if task and task != 'CORE':
                            try:
                                acc = float(row.get('Accuracy', 0))
                                results[task] = acc
                            except:
                                pass
                    if results:
                        data['benchmark_results'][name] = results
                        print(f"  Found benchmark: {name}")
            except Exception as e:
                print(f"  Error reading {csv_file}: {e}")

# 4. Check training state for validation loss
print("Checking training state...")
from nanochat.common import get_training_state_path
training_state_file = Path(get_training_state_path())
# Fallback to legacy location if not found
if not training_state_file.exists():
    training_state_file = Path('/tmp/nanochat_training_state.json')
if training_state_file.exists():
    try:
        with open(training_state_file, 'r') as f:
            state = json.load(f)
            data['training_state'] = state
            print(f"  Found training state: step {state.get('step')}")
    except:
        pass

# 5. Check checkpoint metadata
print("Checking checkpoint metadata...")
checkpoint_dir = Path.home() / '.cache/nanochat/base_checkpoints/d12'
for step in [28000, 30000, 31000, 33000]:
    meta_file = checkpoint_dir / f'meta_{step:05d}.json'
    if meta_file.exists():
        try:
            with open(meta_file, 'r') as f:
                meta = json.load(f)
                data['previous_benchmarks'][f'step_{step}'] = {
                    'validation_bpb': meta.get('validation_bpb'),
                    'loss': meta.get('loss'),
                    'step': step
                }
                print(f"  Found metadata for step {step}")
        except:
            pass

# Save extracted data as JSON for reference
json_output = Path('docs/training/EXTRACTED_DATA_31000_33000.json')
with open(json_output, 'w') as f:
    json.dump(data, f, indent=2, default=str)

print(f"\n✅ Data extracted!")
print(f"  Self-play traces: {len(data['self_play_traces'])}")
print(f"  Journal entries: {len(data['journal_entries'])}")
print(f"  Benchmark results: {len(data['benchmark_results'])}")
print(f"  Previous benchmarks: {len(data['previous_benchmarks'])}")
print(f"\n📁 Raw data saved to: {json_output}")
print(f"📝 Analysis document will be: {output_file}")
