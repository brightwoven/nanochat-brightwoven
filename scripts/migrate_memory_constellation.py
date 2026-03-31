#!/usr/bin/env python3
"""
Migrate memory constellation from /tmp/ to persistent location.
This ensures memories are saved in the same place as journals and chats.
"""

import json
import os
import shutil
from pathlib import Path

def migrate_memory_constellation():
    """Migrate memory constellation from /tmp/ to collaborative_journals/shared/"""
    old_location = Path("/tmp/memory_constellation.json")
    script_dir = Path(__file__).parent.parent
    new_location = script_dir / "collaborative_journals" / "shared" / "memory_constellation.json"
    
    # Ensure new directory exists
    new_location.parent.mkdir(parents=True, exist_ok=True)
    
    print("Memory Constellation Migration")
    print("=" * 50 + "\n")
    
    # Check if old file exists
    if not old_location.exists():
        print("❌ No memory constellation found in /tmp/")
        if new_location.exists():
            print(f"✅ Memory constellation already exists in persistent location: {new_location}")
            return
        else:
            print("💡 No existing memory constellation found. New memories will be saved to persistent location.")
            return
    
    # Load old file
    print(f"📂 Found memory constellation in /tmp/")
    try:
        with open(old_location, 'r', encoding='utf-8') as f:
            data = json.load(f)
            nodes = data.get("nodes", [])
            connections = data.get("connections", [])
            print(f"   Found {len(nodes)} memories and {len(connections)} connections")
    except Exception as e:
        print(f"❌ Error reading old file: {e}")
        return
    
    # Check if new file exists
    if new_location.exists():
        print(f"\n⚠️  Memory constellation already exists in persistent location")
        try:
            with open(new_location, 'r', encoding='utf-8') as f:
                new_data = json.load(f)
                new_nodes = new_data.get("nodes", [])
                new_connections = new_data.get("connections", [])
                print(f"   Persistent location has {len(new_nodes)} memories and {len(new_connections)} connections")
                
                # Merge if old has more memories
                if len(nodes) > len(new_nodes):
                    print(f"\n💡 Old file has more memories ({len(nodes)} vs {len(new_nodes)})")
                    print("   Merging memories...")
                    
                    # Merge nodes (avoid duplicates by ID)
                    existing_ids = {n.get("id") for n in new_nodes}
                    merged_nodes = new_nodes.copy()
                    merged_connections = new_connections.copy()
                    
                    added = 0
                    for node in nodes:
                        if node.get("id") not in existing_ids:
                            merged_nodes.append(node)
                            added += 1
                    
                    # Merge connections
                    existing_conns = {(c.get("from"), c.get("to")) for c in new_connections}
                    for conn in connections:
                        conn_key = (conn.get("from"), conn.get("to"))
                        if conn_key not in existing_conns:
                            merged_connections.append(conn)
                    
                    data = {
                        "nodes": merged_nodes,
                        "connections": merged_connections,
                        "lastUpdated": data.get("lastUpdated", "")
                    }
                    print(f"   ✅ Merged {added} additional memories")
        except Exception as e:
            print(f"   ⚠️  Error reading new file: {e}, will overwrite")
    
    # Save to new location
    try:
        with open(new_location, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n✅ Migrated memory constellation to: {new_location}")
        print(f"   Saved {len(data.get('nodes', []))} memories and {len(data.get('connections', []))} connections")
        
        # Create backup of old file before removing
        backup = old_location.parent / f"memory_constellation_backup_{int(os.path.getmtime(old_location))}.json"
        shutil.copy2(old_location, backup)
        print(f"   Created backup: {backup}")
        
        # Optionally remove old file (commented out for safety)
        # old_location.unlink()
        # print(f"   Removed old file from /tmp/")
        print(f"\n💡 Old file still exists in /tmp/ for safety. You can remove it manually if desired.")
        
    except Exception as e:
        print(f"❌ Error saving to new location: {e}")
        return
    
    print("\n" + "=" * 50)
    print("✅ Migration complete!")
    print("\n💡 All future memory constellation saves will use the persistent location.")
    print("   This ensures memories are saved alongside journals and chats.")

if __name__ == "__main__":
    migrate_memory_constellation()

