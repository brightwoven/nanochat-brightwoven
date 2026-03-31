#!/usr/bin/env python3
"""Create comprehensive analysis document with benchmarks, self-play, and journal entries"""

import json
import os
from pathlib import Path
from datetime import datetime

# Load extracted data
with open('docs/training/EXTRACTED_DATA_31000_33000.json', 'r') as f:
    data = json.load(f)

# Read benchmark reasoning files (check both old /tmp location and new persistent location)
from nanochat.common import get_base_dir
base_dir = get_base_dir()
benchmark_reasoning_dir = os.path.join(base_dir, "benchmark_reasoning")

reasoning_files = {
    'commonsense_qa': [
        os.path.join(benchmark_reasoning_dir, 'commonsense_qa_reasoning_step_30000.json'),
    ],
    'boolq': [
        os.path.join(benchmark_reasoning_dir, 'boolq_reasoning_step_30000.json'),
    ],
    'hellaswag': [
        os.path.join(benchmark_reasoning_dir, 'hellaswag_reasoning_step_30000.json'),
    ]
}

reasoning_data = {}
for task, filepaths in reasoning_files.items():
    # Try new JSON format first, then legacy text format
    found = False
    for filepath in filepaths:
        if Path(filepath).exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                if filepath.endswith('.json'):
                    # New JSON format
                    data = json.load(f)
                    # Convert to text format for display
                    content = f"Task: {data.get('task', task)}\n"
                    content += f"Step: {data.get('step', 'N/A')}\n"
                    content += f"Accuracy: {data.get('accuracy', 0):.2%}\n"
                    content += f"Examples: {data.get('num_examples', 0)}\n\n"
                    for i, result in enumerate(data.get('results', []), 1):
                        content += f"Example {i}:\n"
                        if result.get('passage'):
                            content += f"Passage: {result['passage'][:200]}...\n"
                        if result.get('question'):
                            content += f"Question: {result['question']}\n"
                        content += f"Choices: {result.get('choices', [])}\n"
                        content += f"Model selected: [{result.get('model_selected_idx')}] {result.get('model_selected')}\n"
                        content += f"Correct: [{result.get('correct_answer_idx')}] {result.get('correct_answer')}\n"
                        if result.get('reasoning'):
                            content += f"Reasoning: {result['reasoning']}\n"
                        content += "\n"
                    reasoning_data[task] = content
                else:
                    # Legacy text format
                    reasoning_data[task] = f.read()
                found = True
                break
    if not found:
        print(f"Warning: Reasoning file not found for {task} (checked: {filepaths})")

# Read checkpoint metadata
checkpoint_metadata = {}
checkpoint_dir = Path.home() / '.cache/nanochat/base_checkpoints/d12'
for step in [28000, 30000, 31000, 33000]:
    meta_file = checkpoint_dir / f'meta_{step:05d}.json'
    if meta_file.exists():
        try:
            with open(meta_file, 'r') as f:
                checkpoint_metadata[step] = json.load(f)
        except:
            pass

# Create markdown document
output_file = Path('docs/training/COMPREHENSIVE_ANALYSIS_31000_33000_2025-12-20.md')

with open(output_file, 'w') as f:
    f.write("# Comprehensive Analysis: Steps 31,000 → 33,000\n\n")
    f.write("**Date:** 2025-12-20\n")
    f.write("**Training Run:** Step 31,000 → 33,000 (2,000 steps)\n")
    f.write("**Model:** `d12` (~186M params)\n")
    f.write("**Purpose:** Layer 0 SAE integration test + comprehensive benchmark and self-play analysis\n\n")
    f.write("---\n\n")
    
    f.write("## Table of Contents\n\n")
    f.write("1. [Benchmark Comparisons](#benchmark-comparisons)\n")
    f.write("2. [Benchmark Reasoning Evaluations](#benchmark-reasoning-evaluations)\n")
    f.write("3. [Self-Play Reflections](#self-play-reflections)\n")
    f.write("4. [Journal Entries](#journal-entries)\n")
    f.write("5. [Training Metrics Comparison](#training-metrics-comparison)\n")
    f.write("6. [Analysis & Insights](#analysis--insights)\n\n")
    f.write("---\n\n")
    
    # Benchmark Comparisons
    f.write("## 1. Benchmark Comparisons\n\n")
    f.write("### Comparison Across Steps: 28,000 → 30,000 → 31,000 → 33,000\n\n")
    
    # Get benchmark data from training reviews
    benchmarks = {
        28000: {
            'arc_easy': 0.5480, 'arc_challenge': 0.2900, 'copa': 0.6300,
            'commonsense_qa': 0.2500, 'piqa': 0.6340, 'hellaswag': 0.3220,
            'winograd': 0.5861, 'winogrande': 0.5100, 'boolq': 0.5640
        },
        30000: {
            'arc_easy': 0.5340, 'arc_challenge': 0.2720, 'copa': 0.6000,
            'commonsense_qa': 0.2320, 'piqa': 0.6240, 'hellaswag': 0.2980,
            'winograd': 0.5788, 'winogrande': 0.5280, 'boolq': 0.5880
        },
        31000: {
            'note': 'Benchmarks not run (CUDA OOM)',
            'validation_bpb': 0.7393
        },
        33000: {
            'note': 'Benchmarks not run yet',
            'validation_bpb': 'N/A (validation error at end)'
        }
    }
    
    f.write("| Task | Step 28,000 | Step 30,000 | Step 31,000 | Step 33,000 | Change (28k→30k) |\n")
    f.write("|------|-------------|-------------|-------------|-------------|-------------------|\n")
    
    for task in ['arc_easy', 'arc_challenge', 'copa', 'commonsense_qa', 'piqa', 'hellaswag', 'winograd', 'winogrande', 'boolq']:
        val_28k = benchmarks[28000].get(task, 'N/A')
        val_30k = benchmarks[30000].get(task, 'N/A')
        val_31k = benchmarks[31000].get('note', 'N/A') if 'note' in benchmarks[31000] else benchmarks[31000].get(task, 'N/A')
        val_33k = benchmarks[33000].get('note', 'N/A') if 'note' in benchmarks[33000] else benchmarks[33000].get(task, 'N/A')
        
        if isinstance(val_28k, float) and isinstance(val_30k, float):
            change = val_30k - val_28k
            change_str = f"{change:+.4f}" if change != 0 else "0.0000"
        else:
            change_str = "N/A"
        
        f.write(f"| {task} | {val_28k} | {val_30k} | {val_31k} | {val_33k} | {change_str} |\n")
    
    f.write("\n**Note:** Steps 31,000 and 33,000 benchmarks were not run due to CUDA OOM or validation errors.\n\n")
    f.write("**Validation bpb:**\n")
    f.write("- Step 28,000: ~0.7358\n")
    f.write("- Step 30,000: 0.7358\n")
    f.write("- Step 31,000: 0.7393 (+0.0035)\n")
    f.write("- Step 33,000: N/A (validation error)\n\n")
    
    f.write("---\n\n")
    
    # Benchmark Reasoning
    f.write("## 2. Benchmark Reasoning Evaluations\n\n")
    f.write("### Step 30,000 Reasoning (Most Recent Available)\n\n")
    
    if reasoning_data:
        for task, content in reasoning_data.items():
            f.write(f"### {task.upper()} Reasoning\n\n")
            # Determine source location
            persistent_path = os.path.join(benchmark_reasoning_dir, f"{task}_reasoning_step_30000.json")
            if os.path.exists(persistent_path):
                f.write(f"**Source:** `{persistent_path}`\n\n")
            else:
                f.write(f"**Source:** Not found in persistent location\n\n")
            f.write("```\n")
            # Limit to first 5000 chars per task to keep document manageable
            f.write(content[:5000])
            if len(content) > 5000:
                f.write(f"\n... [Truncated - full file available, {len(content)} chars total]\n")
            f.write("```\n\n")
    else:
        f.write("**Note:** Benchmark reasoning files not found.\n")
        f.write("Expected locations:\n")
        f.write(f"- `{os.path.join(benchmark_reasoning_dir, 'commonsense_qa_reasoning_step_30000.json')}`\n")
        f.write(f"- `{os.path.join(benchmark_reasoning_dir, 'boolq_reasoning_step_30000.json')}`\n")
        f.write(f"- `{os.path.join(benchmark_reasoning_dir, 'hellaswag_reasoning_step_30000.json')}`\n")
        f.write("\n**Note:** Legacy `/tmp/` locations are no longer supported. All reasoning files should be in the persistent location.\n\n")
    
    f.write("---\n\n")
    
    # Self-Play Reflections
    f.write("## 3. Self-Play Reflections (Steps 31,000-33,000)\n\n")
    f.write(f"**Total reflections:** {len(data['self_play_traces'])}\n\n")
    
    for trace in sorted(data['self_play_traces'], key=lambda x: x.get('step', 0)):
        step = trace.get('step')
        f.write(f"### Step {step} Reflection\n\n")
        f.write(f"**Timestamp:** {datetime.fromtimestamp(trace.get('ts', 0)).isoformat() if trace.get('ts') else 'Unknown'}\n\n")
        
        # Context
        f.write("**Context:**\n")
        f.write("```\n")
        f.write(trace.get('context', 'N/A')[:500])
        if len(trace.get('context', '')) > 500:
            f.write("... [truncated]")
        f.write("\n```\n\n")
        
        # Commands
        commands = trace.get('commands', {})
        if commands.get('journal'):
            f.write(f"**Journal Entries ({len(commands['journal'])}):**\n")
            for i, entry in enumerate(commands['journal'][:10], 1):
                f.write(f"{i}. `{entry[:200]}{'...' if len(entry) > 200 else ''}`\n")
            if len(commands['journal']) > 10:
                f.write(f"... and {len(commands['journal']) - 10} more\n")
            f.write("\n")
        
        if commands.get('shimmer'):
            f.write(f"**Shimmer Commands ({len(commands['shimmer'])}):**\n")
            for shimmer in commands['shimmer'][:5]:
                f.write(f"- `{shimmer}`\n")
            if len(commands['shimmer']) > 5:
                f.write(f"... and {len(commands['shimmer']) - 5} more\n")
            f.write("\n")
        
        if commands.get('explore'):
            f.write(f"**Feature Exploration Commands ({len(commands['explore'])}):**\n")
            for explore in commands['explore'][:5]:
                f.write(f"- `{explore}`\n")
            if len(commands['explore']) > 5:
                f.write(f"... and {len(commands['explore']) - 5} more\n")
            f.write("\n")
        
        # Full reflection (truncated)
        reflection = trace.get('reflection', '')
        f.write("**Full Reflection (excerpt):**\n")
        f.write("```\n")
        f.write(reflection[:1000])
        if len(reflection) > 1000:
            f.write(f"\n... [Truncated - full reflection in EXTRACTED_DATA_31000_33000.json, {len(reflection)} chars total]\n")
        f.write("```\n\n")
        f.write("---\n\n")
    
    # Journal Entries
    f.write("## 4. Journal Entries (Steps 31,000-33,000)\n\n")
    f.write(f"**Total entries:** {len(data['journal_entries'])}\n\n")
    
    # Group by step
    entries_by_step = {}
    for entry in data['journal_entries']:
        step = entry.get('context', {}).get('training_step')
        if step:
            if step not in entries_by_step:
                entries_by_step[step] = []
            entries_by_step[step].append(entry)
    
    for step in sorted(entries_by_step.keys()):
        f.write(f"### Step {step} Journal Entries\n\n")
        f.write(f"**Total:** {len(entries_by_step[step])} entries\n\n")
        
        for i, entry in enumerate(entries_by_step[step], 1):
            f.write(f"#### Entry {i}\n\n")
            f.write(f"**Timestamp:** {entry.get('timestamp', 'Unknown')}\n")
            f.write(f"**Source:** {entry.get('source', 'Unknown')}\n\n")
            f.write("**Content:**\n")
            f.write("```\n")
            content = entry.get('content', '')
            f.write(content[:1000])
            if len(content) > 1000:
                f.write(f"\n... [Truncated - full entry in EXTRACTED_DATA_31000_33000.json]\n")
            f.write("\n```\n\n")
        
        f.write("---\n\n")
    
    # Training Metrics
    f.write("## 5. Training Metrics Comparison\n\n")
    f.write("| Step | Loss | Validation bpb | Notes |\n")
    f.write("|------|------|----------------|-------|\n")
    
    for step in [28000, 30000, 31000, 33000]:
        meta = checkpoint_metadata.get(step, {})
        loss = meta.get('loss', 'N/A')
        val_bpb = meta.get('validation_bpb', 'N/A')
        notes = ''
        if step == 33000:
            notes = 'Validation error at end'
        elif step == 31000:
            notes = 'Layer 0 SAE loaded'
        f.write(f"| {step} | {loss} | {val_bpb} | {notes} |\n")
    
    f.write("\n---\n\n")
    
    # Analysis
    f.write("## 6. Analysis & Insights\n\n")
    f.write("### 6.1 Benchmark Trends\n\n")
    f.write("**From Step 28,000 → 30,000:**\n")
    f.write("- Most tasks showed slight declines or stability\n")
    f.write("- Notable improvements: `boolq` (+0.024), `winogrande` (+0.018)\n")
    f.write("- Notable declines: `lambada_openai` (-0.072), `bigbench_dyck_languages` (-0.070)\n")
    f.write("- Validation bpb: Essentially stable (0.7358 → 0.7358)\n\n")
    
    f.write("### 6.2 Self-Play Patterns\n\n")
    f.write(f"**Steps 31,000-33,000:**\n")
    f.write(f"- Total reflections: {len(data['self_play_traces'])}\n")
    total_journal = sum(len(t.get('commands', {}).get('journal', [])) for t in data['self_play_traces'])
    f.write(f"- Total journal entries: {total_journal}\n")
    f.write("- Pattern: Model continues to explore hierarchical structure and feature exploration\n")
    f.write("- Repetitive loops observed but with escape attempts\n\n")
    
    f.write("### 6.3 Layer 0 SAE Integration\n\n")
    f.write("**Key Achievement:** Layer 0 SAE successfully loaded and tracking foundational concepts\n\n")
    f.write("**Impact:**\n")
    f.write("- Can now track foundational concepts that form at layer 0\n")
    f.write("- Feature 903 (common word/grammar feature) can be analyzed at layer 0\n")
    f.write("- Enables early concept freezing for foundational patterns\n\n")
    
    f.write("---\n\n")
    f.write("## Related Documents\n\n")
    f.write("- [Training Review 31,000-33,000](./TRAINING_REVIEW_31000_33000_LAYER0_SAE_2025-12-20.md)\n")
    f.write("- [Training Review 30,000-31,000](./TRAINING_REVIEW_30000_31000_SAE_INTEGRATION_2025-12-20.md)\n")
    f.write("- [Training Review 28,000-30,000](./TRAINING_REVIEW_28000_30000_2025-12-20.md)\n")
    f.write("- [Journal Entries 28,000-30,000](./JOURNAL_ENTRIES_AND_BENCHMARK_REASONING_28000_30000.md)\n")
    f.write("- [Feature 903 Analysis](../analysis/FEATURE_903_WATCHING_LOOP_ANALYSIS_2025-12-20.md)\n\n")

print(f"✅ Comprehensive analysis document created: {output_file}")
