#!/usr/bin/env python3
"""
Migrate memory constellation from old location to standardized location.

This script:
1. Finds memory constellation files in old locations
2. Merges them into the standardized location: {base_dir}/collaborative_journals/shared/memory_constellation.json
3. Ensures no data is lost
"""

import json
import os
from pathlib import Path

# Import after setting up path
import sys
script_dir = Path(__file__).parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

from nanochat.common import get_base_dir, get_memory_constellation_path

def load_constellation(file_path):
    """Load a memory constellation file if it exists."""
    if not file_path.exists():
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return {
                'nodes': data.get('nodes', []),
                'connections': data.get('connections', []),
                'lastUpdated': data.get('lastUpdated')
            }
    except Exception as e:
        print(f"⚠️  Error reading {file_path}: {e}")
        return None

def merge_constellations(constellations):
    """Merge multiple constellations, avoiding duplicates by ID."""
    merged_nodes = {}
    merged_connections = set()
    
    for constellation in constellations:
        if not constellation:
            continue
        
        # Merge nodes by ID
        for node in constellation.get('nodes', []):
            node_id = node.get('id')
            if node_id:
                # Keep the most recent version if duplicate
                if node_id not in merged_nodes:
                    merged_nodes[node_id] = node
                else:
                    # Compare timestamps if available
                    existing_ts = merged_nodes[node_id].get('timestamp', '')
                    new_ts = node.get('timestamp', '')
                    if new_ts > existing_ts:
                        merged_nodes[node_id] = node
        
        # Merge connections (avoid duplicates)
        for conn in constellation.get('connections', []):
            conn_key = (conn.get('from'), conn.get('to'))
            if conn_key[0] and conn_key[1]:
                merged_connections.add(conn_key)
    
    # Convert connections set back to list format
    connections_list = [{'from': f, 'to': t} for f, t in merged_connections]
    
    return {
        'nodes': list(merged_nodes.values()),
        'connections': connections_list
    }

def main():
    print("=" * 60)
    print("Memory Constellation Migration to Standardized Location")
    print("=" * 60)
    print()
    
    # Standardized location (where everything should go)
    standard_path = Path(get_memory_constellation_path())
    base_dir = Path(get_base_dir())
    
    print(f"📂 Standardized location: {standard_path}")
    print(f"📂 Base directory: {base_dir}")
    print()
    
    # Find all potential old locations
    old_locations = [
        # Old project root location
        project_root / "collaborative_journals" / "shared" / "memory_constellation.json",
        # Old /tmp location (if it exists)
        Path("/tmp/memory_constellation.json"),
    ]
    
    # Load all constellations
    constellations = []
    
    # Load from standardized location (if it exists)
    standard_constellation = load_constellation(standard_path)
    if standard_constellation:
        print(f"✅ Found existing constellation in standardized location:")
        print(f"   - {len(standard_constellation['nodes'])} nodes")
        print(f"   - {len(standard_constellation['connections'])} connections")
        constellations.append(standard_constellation)
    
    # Load from old locations
    for old_path in old_locations:
        if old_path.exists() and old_path != standard_path:
            constellation = load_constellation(old_path)
            if constellation:
                print(f"📦 Found constellation in old location: {old_path}")
                print(f"   - {len(constellation['nodes'])} nodes")
                print(f"   - {len(constellation['connections'])} connections")
                constellations.append(constellation)
    
    if not constellations:
        print("💡 No existing memory constellations found.")
        print(f"   New memories will be saved to: {standard_path}")
        return
    
    # Merge all constellations
    print()
    print("🔄 Merging constellations...")
    merged = merge_constellations(constellations)
    
    print(f"✅ Merged result:")
    print(f"   - {len(merged['nodes'])} total nodes")
    print(f"   - {len(merged['connections'])} total connections")
    
    # Create backup of standardized location if it exists
    if standard_path.exists():
        backup_path = standard_path.parent / f"memory_constellation_backup_before_migration_{Path(__file__).stem}.json"
        try:
            import shutil
            shutil.copy2(standard_path, backup_path)
            print(f"💾 Created backup: {backup_path.name}")
        except Exception as e:
            print(f"⚠️  Could not create backup: {e}")
    
    # Save merged constellation to standardized location
    print()
    print(f"💾 Saving merged constellation to standardized location...")
    standard_path.parent.mkdir(parents=True, exist_ok=True)
    
    from datetime import datetime
    final_constellation = {
        'nodes': merged['nodes'],
        'connections': merged['connections'],
        'lastUpdated': datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    }
    
    with open(standard_path, 'w', encoding='utf-8') as f:
        json.dump(final_constellation, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Saved to: {standard_path}")
    
    # Optionally rename old files (don't delete, just rename for safety)
    print()
    print("📝 Renaming old files (keeping as backup)...")
    for old_path in old_locations:
        if old_path.exists() and old_path != standard_path:
            backup_name = old_path.name.replace('.json', '_migrated.json')
            backup_path = old_path.parent / backup_name
            try:
                old_path.rename(backup_path)
                print(f"   ✅ Renamed: {old_path.name} → {backup_name}")
            except Exception as e:
                print(f"   ⚠️  Could not rename {old_path.name}: {e}")
    
    print()
    print("=" * 60)
    print("✅ Migration complete!")
    print("=" * 60)
    print()
    print(f"All memory constellations are now in:")
    print(f"  {standard_path}")
    print()
    print("Old files have been renamed with '_migrated' suffix for safety.")

if __name__ == "__main__":
    main()

