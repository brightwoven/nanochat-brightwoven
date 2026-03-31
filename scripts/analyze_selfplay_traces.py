#!/usr/bin/env python3
"""
Self-Play Traces Analysis

Analyzes self-play reflection traces from training to understand:
- Model's self-awareness and reasoning patterns
- Command usage (journal, shimmer, explore)
- Reflection quality and coherence
- Learning progression over time

Usage:
    python scripts/analyze_selfplay_traces.py [--trace-file PATH] [--output PATH]
"""

import os
import sys
import json
import argparse
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict
from datetime import datetime


def load_traces(trace_file: Path) -> List[Dict[str, Any]]:
    """Load self-play traces from JSONL file."""
    traces = []
    if not trace_file.exists():
        print(f"❌ Trace file not found: {trace_file}", file=sys.stderr)
        return traces
    
    try:
        with open(trace_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    traces.append(json.loads(line))
        return traces
    except Exception as e:
        print(f"❌ Error reading trace file: {e}", file=sys.stderr)
        return traces


def extract_reflection_content(reflection: str) -> str:
    """Extract the actual reflection content (remove system prompt repetition)."""
    # Remove the system prompt and instructions if present
    lines = reflection.split('\n')
    content_start = None
    
    for i, line in enumerate(lines):
        if '[Instructions]' in line or 'Reflect on your current learning state' in line:
            content_start = i + 1
            break
    
    if content_start:
        return '\n'.join(lines[content_start:]).strip()
    return reflection


def analyze_reflection_quality(reflection: str) -> Dict[str, Any]:
    """Analyze the quality and characteristics of a reflection."""
    content = extract_reflection_content(reflection)
    
    # Basic metrics
    word_count = len(content.split())
    char_count = len(content)
    sentence_count = len(re.split(r'[.!?]+', content))
    
    # Coherence indicators
    has_questions = '?' in content
    has_observations = any(word in content.lower() for word in ['learn', 'pattern', 'notice', 'observe', 'see'])
    has_self_reference = any(word in content.lower() for word in ['i', 'my', 'me', 'myself', 'i am', 'i have'])
    
    # Repetition detection
    words = content.lower().split()
    unique_words = len(set(words))
    repetition_ratio = unique_words / len(words) if words else 0
    
    # Check for coherent sentences (basic heuristic)
    coherent_sentences = 0
    for sentence in re.split(r'[.!?]+', content):
        sentence = sentence.strip()
        if len(sentence.split()) > 5 and not sentence.lower().startswith('write a journal'):
            coherent_sentences += 1
    
    # Check for specific patterns
    has_learning_mentions = content.lower().count('learn') + content.lower().count('learning')
    has_pattern_mentions = content.lower().count('pattern')
    has_skill_mentions = content.lower().count('skill')
    
    return {
        'word_count': word_count,
        'char_count': char_count,
        'sentence_count': sentence_count,
        'coherent_sentences': coherent_sentences,
        'has_questions': has_questions,
        'has_observations': has_observations,
        'has_self_reference': has_self_reference,
        'repetition_ratio': repetition_ratio,
        'unique_words': unique_words,
        'learning_mentions': has_learning_mentions,
        'pattern_mentions': has_pattern_mentions,
        'skill_mentions': has_skill_mentions,
        'quality_score': min(100, (coherent_sentences * 10 + has_observations * 20 + has_self_reference * 15 + repetition_ratio * 30))
    }


def analyze_commands(traces: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze command usage across traces."""
    command_stats = {
        'journal': {'total': 0, 'unique_entries': set(), 'steps': []},
        'shimmer': {'total': 0, 'types': defaultdict(int), 'steps': []},
        'explore': {'total': 0, 'feature_ids': set(), 'steps': []}
    }
    
    for trace in traces:
        step = trace.get('step', 0)
        commands = trace.get('commands', {})
        
        # Journal commands
        journal_entries = commands.get('journal', [])
        command_stats['journal']['total'] += len(journal_entries)
        command_stats['journal']['unique_entries'].update(journal_entries)
        if journal_entries:
            command_stats['journal']['steps'].append(step)
        
        # Shimmer commands
        shimmer_cmds = commands.get('shimmer', [])
        command_stats['shimmer']['total'] += len(shimmer_cmds)
        for cmd in shimmer_cmds:
            if isinstance(cmd, list) and len(cmd) > 0:
                cmd_type = cmd[0]
                command_stats['shimmer']['types'][cmd_type] += 1
        if shimmer_cmds:
            command_stats['shimmer']['steps'].append(step)
        
        # Explore commands
        explore_cmds = commands.get('explore', [])
        command_stats['explore']['total'] += len(explore_cmds)
        for cmd in explore_cmds:
            if isinstance(cmd, list) and len(cmd) > 0:
                try:
                    feature_id = int(cmd[0])
                    command_stats['explore']['feature_ids'].add(feature_id)
                except (ValueError, TypeError):
                    pass
        if explore_cmds:
            command_stats['explore']['steps'].append(step)
    
    # Convert sets to lists for JSON serialization
    return {
        'journal': {
            'total': command_stats['journal']['total'],
            'unique_count': len(command_stats['journal']['unique_entries']),
            'steps': command_stats['journal']['steps']
        },
        'shimmer': {
            'total': command_stats['shimmer']['total'],
            'types': dict(command_stats['shimmer']['types']),
            'steps': command_stats['shimmer']['steps']
        },
        'explore': {
            'total': command_stats['explore']['total'],
            'unique_features': len(command_stats['explore']['feature_ids']),
            'feature_ids': sorted(list(command_stats['explore']['feature_ids'])),
            'steps': command_stats['explore']['steps']
        }
    }


def analyze_progression(traces: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze how reflections change over training steps."""
    if not traces:
        return {}
    
    # Sort by step
    sorted_traces = sorted(traces, key=lambda x: x.get('step', 0))
    
    # Extract metrics over time
    steps = [t.get('step', 0) for t in sorted_traces]
    losses = []
    quality_scores = []
    
    for trace in sorted_traces:
        # Extract loss from context
        context = trace.get('context', '')
        loss_match = re.search(r'Loss: ([\d.]+)', context)
        if loss_match:
            losses.append(float(loss_match.group(1)))
        
        # Analyze reflection quality
        reflection = trace.get('reflection', '')
        quality = analyze_reflection_quality(reflection)
        quality_scores.append(quality['quality_score'])
    
    # Calculate trends
    if len(quality_scores) > 1:
        quality_trend = 'improving' if quality_scores[-1] > quality_scores[0] else 'declining' if quality_scores[-1] < quality_scores[0] else 'stable'
    else:
        quality_trend = 'insufficient_data'
    
    if len(losses) > 1:
        loss_improvement = losses[0] - losses[-1]  # Positive = improvement
    else:
        loss_improvement = 0
    
    return {
        'steps': steps,
        'losses': losses,
        'quality_scores': quality_scores,
        'quality_trend': quality_trend,
        'loss_improvement': loss_improvement,
        'first_reflection_quality': quality_scores[0] if quality_scores else 0,
        'last_reflection_quality': quality_scores[-1] if quality_scores else 0
    }


def print_analysis(traces: List[Dict[str, Any]], command_stats: Dict[str, Any], progression: Dict[str, Any]):
    """Print formatted analysis."""
    print("\n" + "="*70)
    print("  SELF-PLAY TRACES ANALYSIS")
    print("="*70)
    print(f"Total Traces: {len(traces)}")
    
    if not traces:
        print("⚠️  No traces found")
        return
    
    # Step range
    steps = [t.get('step', 0) for t in traces]
    print(f"Step Range: {min(steps)} → {max(steps)} ({max(steps) - min(steps)} steps)")
    
    # Command usage
    print("\n" + "-"*70)
    print("  COMMAND USAGE")
    print("-"*70)
    print(f"📝 Journal Commands: {command_stats['journal']['total']} total, {command_stats['journal']['unique_count']} unique")
    print(f"   Steps with journal: {len(command_stats['journal']['steps'])}")
    print(f"✨ Shimmer Commands: {command_stats['shimmer']['total']} total")
    if command_stats['shimmer']['types']:
        print(f"   Types: {dict(command_stats['shimmer']['types'])}")
    print(f"🔍 Explore Commands: {command_stats['explore']['total']} total")
    if command_stats['explore']['unique_features'] > 0:
        print(f"   Unique features explored: {command_stats['explore']['unique_features']}")
        print(f"   Feature IDs: {command_stats['explore']['feature_ids'][:10]}{'...' if len(command_stats['explore']['feature_ids']) > 10 else ''}")
    
    # Reflection quality
    print("\n" + "-"*70)
    print("  REFLECTION QUALITY")
    print("-"*70)
    
    quality_scores = []
    for trace in traces:
        reflection = trace.get('reflection', '')
        quality = analyze_reflection_quality(reflection)
        quality_scores.append(quality['quality_score'])
    
    if quality_scores:
        avg_quality = sum(quality_scores) / len(quality_scores)
        print(f"Average Quality Score: {avg_quality:.1f}/100")
        print(f"Quality Range: {min(quality_scores):.1f} - {max(quality_scores):.1f}")
        print(f"Quality Trend: {progression.get('quality_trend', 'unknown')}")
    
    # Progression
    if progression.get('losses'):
        print("\n" + "-"*70)
        print("  LEARNING PROGRESSION")
        print("-"*70)
        print(f"Loss at First Reflection: {progression['losses'][0]:.4f}")
        print(f"Loss at Last Reflection: {progression['losses'][-1]:.4f}")
        print(f"Loss Improvement: {progression['loss_improvement']:.4f}")
        print(f"Quality Improvement: {progression.get('last_reflection_quality', 0) - progression.get('first_reflection_quality', 0):.1f} points")
    
    # Sample reflections
    print("\n" + "-"*70)
    print("  SAMPLE REFLECTIONS")
    print("-"*70)
    
    # Show first and last
    sorted_traces = sorted(traces, key=lambda x: x.get('step', 0))
    if len(sorted_traces) >= 2:
        first = sorted_traces[0]
        last = sorted_traces[-1]
        
        print(f"\n📌 First Reflection (Step {first.get('step', 0)}):")
        first_content = extract_reflection_content(first.get('reflection', ''))
        print(f"   {first_content[:200]}{'...' if len(first_content) > 200 else ''}")
        
        print(f"\n📌 Last Reflection (Step {last.get('step', 0)}):")
        last_content = extract_reflection_content(last.get('reflection', ''))
        print(f"   {last_content[:200]}{'...' if len(last_content) > 200 else ''}")
    
    print("\n" + "="*70)


def main():
    parser = argparse.ArgumentParser(
        description="Analyze self-play traces from training"
    )
    parser.add_argument(
        '--trace-file',
        type=Path,
        default=Path('/tmp/self_play_traces.jsonl'),
        help='Path to self-play traces JSONL file'
    )
    parser.add_argument(
        '--output',
        type=Path,
        help='Optional output JSON file for detailed analysis'
    )
    
    args = parser.parse_args()
    
    # Load traces
    traces = load_traces(args.trace_file)
    
    if not traces:
        print("⚠️  No traces found", file=sys.stderr)
        sys.exit(1)
    
    # Analyze
    command_stats = analyze_commands(traces)
    progression = analyze_progression(traces)
    
    # Print analysis
    print_analysis(traces, command_stats, progression)
    
    # Save detailed analysis if requested
    if args.output:
        detailed_analysis = {
            'generated_at': datetime.now().isoformat(),
            'trace_file': str(args.trace_file),
            'total_traces': len(traces),
            'command_statistics': command_stats,
            'progression': progression,
            'reflection_analyses': [
                {
                    'step': t.get('step', 0),
                    'quality': analyze_reflection_quality(t.get('reflection', '')),
                    'commands': t.get('commands', {}),
                    'context': t.get('context', '')
                }
                for t in traces
            ]
        }
        
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(detailed_analysis, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Detailed analysis saved to: {args.output}")


if __name__ == "__main__":
    main()
