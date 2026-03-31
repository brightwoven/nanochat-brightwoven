#!/usr/bin/env python3
"""Extract all journal entries from training run 25,020 → 27,020"""

import json
from datetime import datetime
from pathlib import Path

# Collect self-play journal entries
selfplay_entries = []
with open('/tmp/self_play_traces.jsonl', 'r') as f:
    for line in f:
        try:
            trace = json.loads(line)
            step = trace.get('step')
            if step and step >= 25000:
                ts = trace.get('ts', 0)
                timestamp = datetime.fromtimestamp(ts).isoformat() if ts else 'unknown'
                for i, journal_content in enumerate(trace.get('commands', {}).get('journal', []), 1):
                    selfplay_entries.append({
                        'step': step,
                        'timestamp': timestamp,
                        'entry_number': i,
                        'content': journal_content,
                        'source': 'self_play',
                        'full_reflection': trace.get('reflection', ''),
                        'shimmer_commands': trace.get('commands', {}).get('shimmer', []),
                        'explore_commands': trace.get('commands', {}).get('explore', [])
                    })
        except Exception as e:
            print(f'Error parsing trace: {e}')

# Collect human journal entries
try:
    from nanochat.journal_manager import JournalManager
    jm = JournalManager()
    all_entries = jm.get_entries()
    
    # Get entries from this training period
    cutoff = datetime(2025, 12, 17)
    human_entries = []
    for entry in all_entries:
        try:
            if entry.timestamp:
                ts = datetime.fromisoformat(entry.timestamp.replace('Z', '+00:00').replace('+00:00', ''))
                if ts > cutoff:
                    human_entries.append(entry)
        except:
            pass
except:
    human_entries = []

# Write to markdown file
output_file = Path('docs/training/JOURNAL_ENTRIES_25020_27020_2025-12-19.md')
with open(output_file, 'w') as f:
    f.write("# Journal Entries from Training Run (25,020 → 27,020)\n\n")
    f.write("**Date:** 2025-12-19\n")
    f.write("**Run:** Steps 25,020 → 27,020\n\n")
    f.write("---\n\n")
    
    # Self-play entries
    f.write("## Self-Play Journal Entries\n\n")
    f.write(f"**Total:** {len(selfplay_entries)} entries from 2 self-play triggers\n\n")
    
    current_step = None
    for entry in sorted(selfplay_entries, key=lambda x: (x['step'], x['entry_number'])):
        if entry['step'] != current_step:
            current_step = entry['step']
            f.write(f"\n### Step {current_step}\n\n")
            f.write(f"**Timestamp:** {entry['timestamp']}\n\n")
        
        f.write(f"**Journal Entry {entry['entry_number']}:**\n")
        f.write("```\n")
        f.write(f"{entry['content']}\n")
        f.write("```\n\n")
    
    # Add full reflections
    f.write("---\n\n")
    f.write("## Full Self-Play Reflections\n\n")
    
    steps_seen = set()
    for entry in sorted(selfplay_entries, key=lambda x: x['step']):
        if entry['step'] not in steps_seen:
            steps_seen.add(entry['step'])
            f.write(f"\n### Step {entry['step']} - Full Reflection\n\n")
            f.write("**Full Reflection Text:**\n")
            f.write("```\n")
            reflection = entry['full_reflection']
            # Truncate if very long
            if len(reflection) > 2000:
                f.write(f"{reflection[:2000]}...\n[Truncated - full text in trace file]\n")
            else:
                f.write(f"{reflection}\n")
            f.write("```\n\n")
            
            if entry['shimmer_commands']:
                f.write(f"**Shimmer Commands ({len(entry['shimmer_commands'])}):**\n")
                for shimmer in entry['shimmer_commands'][:10]:
                    f.write(f"- {shimmer}\n")
                if len(entry['shimmer_commands']) > 10:
                    f.write(f"- ... and {len(entry['shimmer_commands']) - 10} more\n")
                f.write("\n")
            
            if entry['explore_commands']:
                f.write(f"**Feature Explorations ({len(entry['explore_commands'])}):**\n")
                for explore in entry['explore_commands']:
                    f.write(f"- {explore}\n")
                f.write("\n")
    
    # Human entries
    if human_entries:
        f.write("---\n\n")
        f.write("## Human Journal Entries (Exploration Chat)\n\n")
        f.write(f"**Total:** {len(human_entries)} entries\n\n")
        
        for entry in sorted(human_entries, key=lambda x: x.timestamp):
            f.write(f"\n### {entry.entry_type.upper()} Entry - {entry.timestamp}\n\n")
            f.write(f"**Source:** {entry.source}\n\n")
            if entry.context:
                f.write(f"**Context:** {json.dumps(entry.context, indent=2)}\n\n")
            f.write("**Content:**\n")
            f.write("```\n")
            f.write(f"{entry.content}\n")
            f.write("```\n\n")
            if entry.patterns_noted:
                f.write(f"**Patterns Noted:** {', '.join(entry.patterns_noted)}\n\n")
    
    # Summary
    f.write("---\n\n")
    f.write("## Summary\n\n")
    f.write(f"- **Self-Play Journal Entries:** {len(selfplay_entries)}\n")
    f.write(f"- **Human Journal Entries:** {len(human_entries)}\n")
    f.write(f"- **Total Entries:** {len(selfplay_entries) + len(human_entries)}\n\n")
    f.write("**Note:** Self-play journal entries are currently saved in trace files.\n")
    f.write("They will be written to JournalManager format in future runs.\n")

print(f"✅ Journal entries extracted to: {output_file}")
print(f"   - Self-play entries: {len(selfplay_entries)}")
print(f"   - Human entries: {len(human_entries)}")
