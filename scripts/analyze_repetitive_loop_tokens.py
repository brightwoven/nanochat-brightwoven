#!/usr/bin/env python3
"""
Analyze token samples from repetitive loop detections.

Extracts all "Sample tokens:" entries from training logs and analyzes patterns.
"""

import re
import sys
from collections import Counter
from pathlib import Path

def extract_token_samples(log_file):
    """Extract all token samples from repetitive loop detections."""
    samples = []
    
    with open(log_file, 'r') as f:
        content = f.read()
    
    # Find all "Sample tokens:" entries
    pattern = r'📝 Sample tokens:\s+(.+?)(?=\n\s+[A-Z]|\n\s+Q:|$)'
    matches = re.finditer(pattern, content, re.MULTILINE | re.DOTALL)
    
    for match in matches:
        token_text = match.group(1).strip()
        # Clean up any trailing ellipsis or continuation markers
        token_text = token_text.rstrip('...').strip()
        samples.append(token_text)
    
    return samples

def analyze_patterns(samples):
    """Analyze patterns in token samples."""
    print(f"Total samples collected: {len(samples)}\n")
    
    # Keywords to look for
    medical_keywords = [
        'illness', 'disease', 'symptom', 'diagnosis', 'treatment', 'patient',
        'chronic', 'acute', 'depression', 'anxiety', 'mental', 'health',
        'complications', 'abnormal', 'disorder', 'syndrome', 'condition',
        'medical', 'clinical', 'therapeutic', 'medication', 'therapy'
    ]
    
    health_keywords = [
        'weight', 'loss', 'muscle', 'pain', 'injury', 'recovery',
        'physical', 'exercise', 'fitness', 'nutrition', 'diet'
    ]
    
    negative_keywords = [
        'abnormal', 'complications', 'loss', 'failure', 'decline',
        'deterioration', 'worsening', 'negative', 'adverse', 'harmful'
    ]
    
    # Count matches
    medical_matches = []
    health_matches = []
    negative_matches = []
    
    for i, sample in enumerate(samples):
        sample_lower = sample.lower()
        
        medical_found = [kw for kw in medical_keywords if kw in sample_lower]
        health_found = [kw for kw in health_keywords if kw in sample_lower]
        negative_found = [kw for kw in negative_keywords if kw in sample_lower]
        
        if medical_found:
            medical_matches.append((i, sample[:200], medical_found))
        if health_found:
            health_matches.append((i, sample[:200], health_found))
        if negative_found:
            negative_matches.append((i, sample[:200], negative_found))
    
    # Print analysis
    print("=" * 80)
    print("MEDICAL/HEALTH CONTENT ANALYSIS")
    print("=" * 80)
    
    print(f"\n📊 Medical keyword matches: {len(medical_matches)}/{len(samples)} ({100*len(medical_matches)/len(samples):.1f}%)")
    if medical_matches:
        print("\nMedical content samples:")
        for idx, sample, keywords in medical_matches[:10]:  # Show first 10
            print(f"  [{idx}] Keywords: {', '.join(keywords)}")
            print(f"      Sample: {sample}...")
    
    print(f"\n📊 Health keyword matches: {len(health_matches)}/{len(samples)} ({100*len(health_matches)/len(samples):.1f}%)")
    
    print(f"\n📊 Negative outcome keyword matches: {len(negative_matches)}/{len(samples)} ({100*len(negative_matches)/len(samples):.1f}%)")
    
    # Count keyword frequency
    all_medical_keywords = []
    for _, _, keywords in medical_matches:
        all_medical_keywords.extend(keywords)
    
    if all_medical_keywords:
        print("\n📈 Most common medical keywords:")
        keyword_counts = Counter(all_medical_keywords)
        for keyword, count in keyword_counts.most_common(10):
            print(f"  {keyword}: {count}")
    
    # Check for overlap
    medical_health_overlap = len([m for m in medical_matches if any(h[0] == m[0] for h in health_matches)])
    medical_negative_overlap = len([m for m in medical_matches if any(n[0] == m[0] for n in negative_matches)])
    
    print(f"\n🔗 Overlap analysis:")
    print(f"  Medical + Health: {medical_health_overlap} samples")
    print(f"  Medical + Negative: {medical_negative_overlap} samples")
    
    return {
        'total_samples': len(samples),
        'medical_matches': len(medical_matches),
        'health_matches': len(health_matches),
        'negative_matches': len(negative_matches),
        'medical_samples': medical_matches,
        'keyword_counts': dict(keyword_counts) if all_medical_keywords else {}
    }

def main():
    log_file = Path('/tmp/base_training.log')
    
    if not log_file.exists():
        print(f"Error: Log file not found: {log_file}")
        print("Usage: python scripts/analyze_repetitive_loop_tokens.py")
        sys.exit(1)
    
    print("Extracting token samples from repetitive loop detections...")
    samples = extract_token_samples(log_file)
    
    if not samples:
        print("No token samples found in log file.")
        print("Make sure training has completed and understanding checks have run.")
        sys.exit(0)
    
    print(f"Found {len(samples)} token samples.\n")
    
    # Analyze patterns
    analysis = analyze_patterns(samples)
    
    # Save full samples for review
    output_file = Path('docs/analysis/repetitive_loop_token_samples.txt')
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        f.write("Token Samples from Repetitive Loop Detections\n")
        f.write("=" * 80 + "\n\n")
        for i, sample in enumerate(samples):
            f.write(f"Sample {i+1}:\n")
            f.write(f"{sample}\n")
            f.write("\n" + "-" * 80 + "\n\n")
    
    print(f"\n✅ Full samples saved to: {output_file}")
    print(f"\n📝 Summary:")
    print(f"   Total samples: {analysis['total_samples']}")
    print(f"   Medical content: {analysis['medical_matches']} ({100*analysis['medical_matches']/analysis['total_samples']:.1f}%)")
    print(f"   Health content: {analysis['health_matches']} ({100*analysis['health_matches']/analysis['total_samples']:.1f}%)")
    print(f"   Negative outcomes: {analysis['negative_matches']} ({100*analysis['negative_matches']/analysis['total_samples']:.1f}%)")

if __name__ == '__main__':
    main()
