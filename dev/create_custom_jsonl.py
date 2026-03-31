#!/usr/bin/env python3
"""
Helper script to create custom conversation data in JSONL format
for nanoChat mid-training and SFT.

Usage:
    python dev/create_custom_jsonl.py \
        --output ~/.cache/nanochat/identity_conversations.jsonl \
        --conversations your_conversations.txt

Format: Each line should be a JSON array of messages:
[{"role":"user","content":"Hi"},{"role":"assistant","content":"Hello"}]
"""
import argparse
import json
import sys
from pathlib import Path

def create_jsonl_from_conversations(conversations, output_path):
    """
    Create JSONL file from conversation data.
    
    Args:
        conversations: List of conversation lists, each with message dicts
        output_path: Path to output JSONL file
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for conv in conversations:
            # Validate format
            assert isinstance(conv, list), "Each conversation must be a list"
            for msg in conv:
                assert "role" in msg and "content" in msg, "Each message needs 'role' and 'content'"
            
            # Write as JSON line
            f.write(json.dumps(conv, ensure_ascii=False) + '\n')
    
    print(f"✅ Created {output_path}")
    print(f"   Conversations: {len(conversations)}")

def parse_simple_format(text):
    """
    Parse a simple text format into conversations.
    
    Format:
    User: message
    Assistant: response
    
    User: next message
    Assistant: next response
    
    (blank line separates conversations)
    """
    conversations = []
    current_conv = []
    
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            if current_conv:
                conversations.append(current_conv)
                current_conv = []
            continue
        
        if line.startswith('User:') or line.startswith('user:'):
            content = line.split(':', 1)[1].strip()
            current_conv.append({"role": "user", "content": content})
        elif line.startswith('Assistant:') or line.startswith('assistant:'):
            content = line.split(':', 1)[1].strip()
            current_conv.append({"role": "assistant", "content": content})
        else:
            # Continue previous message if no prefix
            if current_conv:
                current_conv[-1]["content"] += "\n" + line
    
    if current_conv:
        conversations.append(current_conv)
    
    return conversations

def main():
    parser = argparse.ArgumentParser(
        description="Create JSONL conversation file for nanoChat training"
    )
    parser.add_argument(
        "--input", "-i",
        type=str,
        help="Input file with conversations (or use stdin with -)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="Output JSONL file path"
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["simple", "jsonl"],
        default="simple",
        help="Input format: 'simple' (User:/Assistant:) or 'jsonl' (already JSONL)"
    )
    
    args = parser.parse_args()
    
    # Read input
    if args.input:
        if args.input == "-":
            input_text = sys.stdin.read()
        else:
            with open(args.input, 'r', encoding='utf-8') as f:
                input_text = f.read()
    else:
        input_text = sys.stdin.read()
    
    # Parse conversations
    if args.format == "simple":
        conversations = parse_simple_format(input_text)
    else:  # jsonl
        conversations = []
        for line in input_text.strip().split('\n'):
            if line.strip():
                conversations.append(json.loads(line))
    
    # Create JSONL
    create_jsonl_from_conversations(conversations, args.output)

if __name__ == "__main__":
    main()

