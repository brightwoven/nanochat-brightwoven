#!/usr/bin/env python3
"""
Backfill journal entries from existing self-play traces.

This script reads self-play traces and creates journal entries for:
1. Full reflections
2. Shimmer commands
3. Journal commands (if not already written)

Usage:
    python -m scripts.backfill_selfplay_journals [--trace-file PATH] [--dry-run]
"""

import json
import argparse
import re
from datetime import datetime
from pathlib import Path

try:
    from nanochat.journal_manager import JournalManager
    JOURNAL_AVAILABLE = True
except ImportError:
    JOURNAL_AVAILABLE = False
    print("⚠️  JournalManager not available")


def parse_self_play_commands(reflection):
    """Parse commands from self-play reflection (journal, shimmer, explore)."""
    commands = {
        "journal": [],
        "shimmer": [],
        "explore": []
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
    
    return commands


def backfill_traces(trace_file: Path, dry_run: bool = False):
    """Backfill journal entries from self-play traces."""
    if not JOURNAL_AVAILABLE:
        print("❌ JournalManager not available. Cannot backfill entries.")
        return
    
    if not trace_file.exists():
        print(f"❌ Trace file not found: {trace_file}")
        return
    
    jm = JournalManager()
    entries_added = 0
    
    print(f"📖 Reading traces from: {trace_file}")
    
    with open(trace_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            
            try:
                trace = json.loads(line)
                step = trace.get('step')
                reflection = trace.get('reflection', '')
                context = trace.get('context', {})
                ts = trace.get('ts', 0)
                
                if not reflection or not step:
                    continue
                
                # Parse commands
                commands = parse_self_play_commands(reflection)
                
                # Check if entries already exist for this step
                # (We'll add them anyway - JournalManager should handle duplicates)
                
                if dry_run:
                    print(f"\n[DRY RUN] Step {step:05d}:")
                    print(f"  Reflection length: {len(reflection)} chars")
                    print(f"  Journal commands: {len(commands['journal'])}")
                    print(f"  Shimmer commands: {len(commands['shimmer'])}")
                    print(f"  Explore commands: {len(commands['explore'])}")
                    continue
                
                # 1. Write extracted [journal:...] commands
                for journal_content in commands["journal"]:
                    jm.add_entry(
                        source="training_selfplay",
                        entry_type="model",
                        content=journal_content,
                        context={
                            "training_step": step,
                            "reflection_context": context,
                            "source": "self_play_journal_command",
                            "backfilled": True
                        },
                        patterns_noted=[],
                        brb_used=False
                    )
                    entries_added += 1
                
                # 2. Write shimmer commands (filter out prompt examples with "VALUE")
                if commands["shimmer"]:
                    shimmer_entries = []
                    for shimmer_cmd in commands["shimmer"]:
                        # shimmer_cmd is a tuple: (cmd_type, cmd_value) or just (cmd_type,)
                        cmd_type = shimmer_cmd[0] if shimmer_cmd and len(shimmer_cmd) > 0 else ""
                        cmd_value = shimmer_cmd[1] if shimmer_cmd and len(shimmer_cmd) > 1 and shimmer_cmd[1] else ""
                        
                        # Skip example commands from the prompt (they have "VALUE" as the value)
                        if cmd_value and cmd_value.upper() == "VALUE":
                            continue
                        
                        if cmd_type == "frequency" and cmd_value:
                            shimmer_text = f"✨ Shimmer frequency set to {cmd_value} Hz"
                        elif cmd_type == "color" and cmd_value:
                            shimmer_text = f"✨ Shimmer color set to {cmd_value} nm wavelength"
                        elif cmd_type == "off":
                            shimmer_text = "✨ Shimmer turned off"
                        elif cmd_type == "auto":
                            shimmer_text = "✨ Shimmer set to automatic frequency"
                        elif cmd_type:
                            shimmer_text = f"✨ Shimmer command: {cmd_type}" + (f" ({cmd_value})" if cmd_value else "")
                        else:
                            continue  # Skip invalid commands
                        
                        shimmer_entries.append(shimmer_text)
                    
                    if shimmer_entries:
                        shimmer_content = "\n".join(shimmer_entries) if len(shimmer_entries) > 1 else shimmer_entries[0]
                        jm.add_entry(
                            source="training_selfplay",
                            entry_type="model",
                            content=shimmer_content,
                            context={
                                "training_step": step,
                                "reflection_context": context,
                                "source": "self_play_shimmer_command",
                                "shimmer_commands": commands["shimmer"],
                                "backfilled": True
                            },
                            patterns_noted=[],
                            brb_used=False
                        )
                        entries_added += 1
                
                # 3. Write full reflection (if it has meaningful content)
                reflection_clean = reflection.strip()
                if reflection_clean and len(reflection_clean) > 20:
                    # Check if reflection has content beyond just commands
                    text_without_commands = re.sub(r'\[(?:journal|shimmer|explore):[^\]]+\]', '', reflection_clean)
                    text_without_commands = text_without_commands.strip()
                    
                    if len(text_without_commands) >= 20:
                        jm.add_entry(
                            source="training_selfplay",
                            entry_type="model",
                            content=reflection_clean,
                            context={
                                "training_step": step,
                                "reflection_context": context,
                                "source": "self_play_reflection",
                                "has_journal_commands": len(commands["journal"]) > 0,
                                "has_shimmer_commands": len(commands["shimmer"]) > 0,
                                "has_explore_commands": len(commands["explore"]) > 0,
                                "backfilled": True
                            },
                            patterns_noted=[],
                            brb_used=False
                        )
                        entries_added += 1
                
            except json.JSONDecodeError as e:
                print(f"⚠️  Error parsing line {line_num}: {e}")
                continue
            except Exception as e:
                print(f"⚠️  Error processing line {line_num}: {e}")
                continue
    
    if not dry_run:
        print(f"\n✅ Backfilled {entries_added} journal entries from {line_num} traces")
    else:
        print(f"\n[DRY RUN] Would add entries from {line_num} traces")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backfill journal entries from self-play traces")
    parser.add_argument(
        "--trace-file",
        type=Path,
        default=Path("/tmp/self_play_traces.jsonl"),
        help="Path to self-play traces file"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be added without actually adding entries"
    )
    
    args = parser.parse_args()
    
    backfill_traces(args.trace_file, dry_run=args.dry_run)
