#!/usr/bin/env python3
"""
Recovery script to check for memory constellation backups or remnants.
This script searches for any traces of lost memories.
"""

import json
import os
from pathlib import Path
from datetime import datetime

def check_file_backups():
    """Check for backup files or old versions."""
    print("=== Checking for backup files ===\n")
    
    backup_locations = [
        "/tmp/memory_constellation.json",
        "/tmp/memory_constellation.json.bak",
        "/tmp/memory_constellation.json.old",
        "/tmp/.memory_constellation.json",
        "~/.cache/nanochat/memory_constellation.json",
        "~/.local/share/nanochat/memory_constellation.json",
    ]
    
    # Check backup directory
    backup_dir = Path("/tmp/memory_constellation_backups")
    if backup_dir.exists():
        print(f"Checking backup directory: {backup_dir}")
        backups = sorted(backup_dir.glob("memory_constellation_*.json"), reverse=True)
        for backup_file in backups[:5]:  # Show most recent 5
            backup_locations.append(str(backup_file))
        print(f"   Found {len(backups)} backup files\n")
    
    found = []
    for loc in backup_locations:
        expanded = os.path.expanduser(loc)
        if os.path.exists(expanded):
            try:
                with open(expanded, 'r') as f:
                    data = json.load(f)
                    nodes = data.get('nodes', [])
                    print(f"✅ Found: {expanded}")
                    print(f"   Nodes: {len(nodes)}")
                    print(f"   Last updated: {data.get('lastUpdated', 'unknown')}")
                    if nodes:
                        print(f"   Sample memory: {nodes[0].get('content', '')[:60]}...")
                    found.append((expanded, data))
                    print()
            except Exception as e:
                print(f"⚠️  Found but unreadable: {expanded} - {e}\n")
    
    if not found:
        print("❌ No backup files found\n")
    
    return found

def check_training_logs():
    """Check training logs for memory references."""
    print("=== Checking training logs ===\n")
    
    log_files = [
        "/tmp/self_play_traces.jsonl",
        "/tmp/nanochat_training_state.json",
    ]
    
    memories_found = []
    for log_file in log_files:
        if not os.path.exists(log_file):
            continue
        
        print(f"Checking {log_file}...")
        try:
            if log_file.endswith('.jsonl'):
                # Check JSONL file
                with open(log_file, 'r') as f:
                    for i, line in enumerate(f):
                        try:
                            data = json.loads(line)
                            # Check for memory commands
                            commands = data.get('commands', {})
                            if 'memory' in commands:
                                mems = commands['memory']
                                if mems and isinstance(mems, list):
                                    for mem in mems:
                                        if mem and mem.strip() and mem != "your observation":
                                            memories_found.append({
                                                'source': log_file,
                                                'line': i,
                                                'content': mem,
                                                'step': data.get('step'),
                                                'timestamp': data.get('ts')
                                            })
                        except json.JSONDecodeError:
                            continue
            else:
                # Check JSON file
                with open(log_file, 'r') as f:
                    data = json.load(f)
                    # Look for memory references
                    if 'memories' in data:
                        print(f"   Found 'memories' key with {len(data['memories'])} entries")
                    if 'memory_constellation' in data:
                        print(f"   Found 'memory_constellation' key")
        except Exception as e:
            print(f"   Error reading {log_file}: {e}")
    
    if memories_found:
        print(f"\n✅ Found {len(memories_found)} memory references in logs:")
        for mem in memories_found[:10]:  # Show first 10
            print(f"   - Step {mem.get('step', '?')}: {mem['content'][:80]}...")
    else:
        print("\n❌ No memory references found in training logs")
    
    return memories_found

def suggest_recovery():
    """Suggest recovery options."""
    print("\n=== Recovery Suggestions ===\n")
    print("Since the memories were likely added manually in the UI:")
    print("1. Check browser localStorage:")
    print("   - Open browser console (F12)")
    print("   - Run: JSON.parse(localStorage.getItem('memory_constellation'))")
    print("   - This will show if memories are stored in the browser\n")
    
    print("2. If you remember what the memories were about:")
    print("   - We can recreate them manually")
    print("   - Or you can add them back through the UI\n")
    
    print("3. To prevent future loss:")
    print("   - We should add automatic backups")
    print("   - Save to multiple locations")
    print("   - Add version history\n")

if __name__ == "__main__":
    print("Memory Constellation Recovery Tool\n")
    print("=" * 50 + "\n")
    
    backups = check_file_backups()
    logs = check_training_logs()
    suggest_recovery()
    
    print("\n" + "=" * 50)
    print(f"\nSummary:")
    print(f"  - Backup files found: {len(backups)}")
    print(f"  - Memory references in logs: {len(logs)}")
    
    if backups or logs:
        print("\n✅ Some recovery data found - check output above")
    else:
        print("\n❌ No recovery data found - memories may be lost")

