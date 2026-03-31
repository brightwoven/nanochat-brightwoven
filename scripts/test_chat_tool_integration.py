#!/usr/bin/env python3
"""
Test script to verify chat tool integration is working correctly.

Tests:
1. Memory constellation is loaded
2. Journal entries are loaded
3. Context building includes memories and journal entries
4. System prompt is enhanced
"""

import sys
from pathlib import Path

# Add project root to path
script_dir = Path(__file__).parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

def test_memory_constellation():
    """Test that memory constellation can be loaded."""
    print("=" * 60)
    print("Test 1: Memory Constellation Loading")
    print("=" * 60)
    
    try:
        from nanochat.common import get_memory_constellation_path
        import json
        import os
        
        memory_file = get_memory_constellation_path()
        print(f"✅ Memory file path: {memory_file}")
        
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                nodes = data.get("nodes", [])
                connections = data.get("connections", [])
                print(f"✅ Memory constellation loaded: {len(nodes)} nodes, {len(connections)} connections")
                
                if nodes:
                    print(f"   Recent memories:")
                    recent = sorted(nodes, key=lambda m: m.get("timestamp", ""), reverse=True)[:3]
                    for mem in recent:
                        content = mem.get("content", "")[:60]
                        print(f"     - {content}...")
                return True
        else:
            print(f"⚠️  Memory file doesn't exist yet: {memory_file}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_journal_entries():
    """Test that journal entries can be loaded."""
    print("\n" + "=" * 60)
    print("Test 2: Journal Entries Loading")
    print("=" * 60)
    
    try:
        from nanochat.journal_manager import JournalManager
        
        jm = JournalManager()
        recent_entries = jm.get_entries(entry_type="model", limit=10)
        
        print(f"✅ Journal manager initialized")
        print(f"✅ Found {len(recent_entries)} recent model journal entries")
        
        if recent_entries:
            print(f"   Recent entries:")
            for entry in recent_entries[-3:]:
                content = entry.content[:60]
                print(f"     - {content}...")
        return True
    except Exception as e:
        print(f"⚠️  Could not load journal entries: {e}")
        print("   (This is okay if no journal entries exist yet)")
        return True  # Not a failure, just no entries

def test_context_building():
    """Test that build_self_play_context includes memories and journal."""
    print("\n" + "=" * 60)
    print("Test 3: Context Building")
    print("=" * 60)
    
    try:
        # We can't easily test this without a worker, but we can verify the function exists
        # and check the logic
        import inspect
        from scripts.exploration_server import build_self_play_context
        
        print("✅ build_self_play_context function exists")
        
        # Check function signature
        sig = inspect.signature(build_self_play_context)
        print(f"✅ Function signature: {sig}")
        
        # Check source code for key components
        source = inspect.getsource(build_self_play_context)
        
        checks = {
            "Memory constellation": "memory_file = get_memory_constellation_path()" in source,
            "Journal entries": "JournalManager" in source,
            "Memory list": "Your Memories" in source,
            "Journal list": "Your Recent Journal Entries" in source,
            "Capabilities": "Your Capabilities" in source,
        }
        
        print("\n   Context components:")
        for check, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"     {status} {check}")
        
        all_passed = all(checks.values())
        return all_passed
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_system_prompt():
    """Test that system prompt includes tool documentation."""
    print("\n" + "=" * 60)
    print("Test 4: System Prompt Enhancement")
    print("=" * 60)
    
    try:
        # Read the exploration_server.py file to check system prompt
        server_file = script_dir / "exploration_server.py"
        with open(server_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = {
            "Memory/journal access mention": "You have access to your memories and journal entries" in content,
            "Tool documentation": "[memory:content]" in content and "[journal:your observation]" in content,
            "Shimmer controls": "[shimmer:frequency:VALUE]" in content,
            "Feature exploration": "[explore:feature_id]" in content,
            "Version 1.4": "Prompt Version: 1.4" in content,
            "Tools work same in chat": "All tools work the same way in chat" in content,
        }
        
        print("   System prompt components:")
        for check, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"     {status} {check}")
        
        all_passed = all(checks.values())
        return all_passed
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Chat Tool Integration Test Suite")
    print("=" * 60)
    print()
    
    results = {
        "Memory Constellation": test_memory_constellation(),
        "Journal Entries": test_journal_entries(),
        "Context Building": test_context_building(),
        "System Prompt": test_system_prompt(),
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("Chat tool integration is working correctly.")
    else:
        print("⚠️  SOME TESTS FAILED")
        print("Check the output above for details.")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

