#!/usr/bin/env python3
"""
Extract shard-subject mapping from reorganize log file.

This creates a JSON mapping of which shards contain which subjects,
based on the statistics logged during processing.
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict

def extract_shard_subjects_from_log(log_file):
    """Extract shard-subject mapping from log file."""
    shard_subjects = {}
    current_shard = None
    
    with open(log_file, 'r') as f:
        for line in f:
            # Find shard being processed
            match = re.search(r'📦 Processing: (shard_\d+\.parquet)', line)
            if match:
                current_shard = match.group(1)
                shard_subjects[current_shard] = {}
            
            # Find subjects statistics
            if current_shard and 'Subjects:' in line:
                # Extract subjects dict: {'physics': 395, 'communication': 12}
                match = re.search(r"Subjects: ({[^}]+})", line)
                if match:
                    try:
                        # Parse the dict string
                        subjects_str = match.group(1)
                        # Convert to proper dict
                        subjects = eval(subjects_str)  # Safe here since it's from our own log
                        shard_subjects[current_shard] = subjects
                    except:
                        pass
    
    return shard_subjects

def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_shard_subjects_from_log.py <log_file> [output_file]")
        sys.exit(1)
    
    log_file = Path(sys.argv[1])
    if not log_file.exists():
        print(f"❌ Log file not found: {log_file}")
        sys.exit(1)
    
    print(f"📖 Extracting shard-subject mapping from: {log_file}")
    
    shard_subjects = extract_shard_subjects_from_log(log_file)
    
    if not shard_subjects:
        print("❌ No shard-subject data found in log file")
        sys.exit(1)
    
    # Output file
    if len(sys.argv) >= 3:
        output_file = Path(sys.argv[2])
    else:
        output_file = log_file.parent / "shard_subject_mapping.json"
    
    # Save mapping
    with open(output_file, 'w') as f:
        json.dump(shard_subjects, f, indent=2, sort_keys=True)
    
    print(f"✅ Extracted {len(shard_subjects)} shards")
    print(f"💾 Saved to: {output_file}")
    
    # Summary statistics
    subject_shard_count = defaultdict(int)
    for shard, subjects in shard_subjects.items():
        for subject in subjects.keys():
            subject_shard_count[subject] += 1
    
    print(f"\n📊 Subjects found across shards:")
    for subject, count in sorted(subject_shard_count.items(), key=lambda x: x[1], reverse=True):
        print(f"   {subject}: {count} shards")

if __name__ == "__main__":
    main()

