#!/usr/bin/env python3
"""
Extract potential memories from saved conversations.
This helps recover memories that were added manually during training.
"""

import json
import os
from pathlib import Path
from datetime import datetime

def extract_from_conversations():
    """Extract memory-like content from saved conversations."""
    print("=== Extracting Memories from Saved Conversations ===\n")
    
    journal_base = Path(__file__).resolve().parent.parent / "collaborative_journals"
    if not journal_base.exists():
        print("❌ Collaborative journals directory not found")
        return []
    
    potential_memories = []
    
    # Check exploration_chat conversations
    chat_file = journal_base / "books/exploration_chat/human_entries.jsonl"
    if chat_file.exists():
        print(f"Checking {chat_file.name}...")
        with open(chat_file, 'r') as f:
            for line_num, line in enumerate(f):
                try:
                    entry = json.loads(line)
                    content = entry.get('content', '')
                    
                    # Look for saved conversations that might contain memory-worthy content
                    if 'Saved conversation:' in content:
                        # Extract the conversation
                        conversation = content.replace('Saved conversation:', '').strip()
                        
                        # Check if it contains memory-like keywords
                        keywords = ['rapport', 'exciting', 'self-play', 'communication', 'developed', 
                                   'understanding', 'learning', 'relationship', 'anchor']
                        if any(keyword in content.lower() for keyword in keywords):
                            # This might be a conversation that led to a memory
                            potential_memories.append({
                                'source': 'saved_conversation',
                                'timestamp': entry.get('timestamp'),
                                'content': conversation[:500] + '...' if len(conversation) > 500 else conversation,
                                'full_content': conversation
                            })
                            print(f"  Found potential memory source at line {line_num}")
                except json.JSONDecodeError:
                    continue
    
    return potential_memories

def create_memory_from_text(text, author="user"):
    """Create a memory node from text."""
    return {
        "id": f"recovered_{int(datetime.now().timestamp() * 1000)}",
        "content": text.strip(),
        "author": author,
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "source": "recovered_from_conversations",
        "x": 0.5,
        "y": 0.5,
        "size": 1.0,
        "connections": []
    }

def main():
    print("Memory Recovery from Conversations\n")
    print("=" * 50 + "\n")
    
    # Extract potential memories
    potential = extract_from_conversations()
    
    if not potential:
        print("❌ No potential memories found in saved conversations")
        print("\n💡 Next steps:")
        print("1. Check browser localStorage (refresh exploration UI and check console)")
        print("2. If you remember the memory content, we can recreate them manually")
        print("3. The memories might be in a different location")
        return
    
    print(f"\n✅ Found {len(potential)} potential memory sources\n")
    
    # Show the user what we found
    for i, mem in enumerate(potential, 1):
        print(f"Memory Source {i}:")
        print(f"  Timestamp: {mem['timestamp']}")
        print(f"  Preview: {mem['content'][:200]}...")
        print()
    
    # Ask if user wants to create memories from these
    print("\n" + "=" * 50)
    print("\n💡 These are conversations that might have led to memories.")
    print("   If you remember which conversations had memories added, we can recreate them.")
    print("\n   To recreate a memory:")
    print("   1. Copy the text you want to save as a memory")
    print("   2. Use the exploration UI to add it back")
    print("   3. Or we can create a script to bulk-add them")

if __name__ == "__main__":
    main()

