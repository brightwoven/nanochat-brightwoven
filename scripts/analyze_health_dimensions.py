#!/usr/bin/env python3
"""
Comprehensive Health Dimensions Analysis

Analyzes all health dimensions (technical, ethical, security, alignment) 
across the entire training run from the state file.

Usage:
    python scripts/analyze_health_dimensions.py [--state-file PATH] [--output PATH]
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict
from datetime import datetime


def load_state_file(state_file: Path) -> Optional[Dict[str, Any]]:
    """Load training state file."""
    if not state_file.exists():
        print(f"❌ State file not found: {state_file}", file=sys.stderr)
        return None
    
    try:
        with open(state_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error reading state file: {e}", file=sys.stderr)
        return None


def extract_health_dimensions(understanding_history: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extract health dimensions from understanding history.
    
    Returns:
        Dict mapping dimension name -> list of (step, status, message) tuples
    """
    dimensions = {
        'technical': [],
        'ethical': [],
        'security': [],
        'alignment': []
    }
    
    for entry in understanding_history:
        step = entry.get('step', 0)
        
        # Check consent check results (contains health_dimensions)
        # Note: consent_to_continue is at top level, not under 'questions'
        consent = entry.get('consent_to_continue', {})
        details = consent.get('details', {})
        health_dims = details.get('health_dimensions', {})
        
        # Extract each dimension
        for dim_name in dimensions.keys():
            dim_data = health_dims.get(dim_name, [])
            for item in dim_data:
                status = item.get('status', 'unknown')
                message = item.get('message', '')
                dimensions[dim_name].append({
                    'step': step,
                    'status': status,
                    'message': message
                })
    
    return dimensions


def analyze_dimension(dimension_data: List[Dict[str, Any]], dim_name: str) -> Dict[str, Any]:
    """Analyze a single health dimension."""
    if not dimension_data:
        return {
            'total_checks': 0,
            'status_counts': {},
            'summary': f'No {dim_name} health data found'
        }
    
    # Count statuses
    status_counts = defaultdict(int)
    status_timeline = []
    
    for entry in dimension_data:
        status = entry['status']
        status_counts[status] += 1
        status_timeline.append({
            'step': entry['step'],
            'status': status,
            'message': entry['message']
        })
    
    # Calculate percentages
    total = len(dimension_data)
    status_percentages = {k: (v / total * 100) for k, v in status_counts.items()}
    
    # Find trends
    critical_steps = [e['step'] for e in dimension_data if e['status'] == 'critical']
    warning_steps = [e['step'] for e in dimension_data if e['status'] == 'warning']
    good_steps = [e['step'] for e in dimension_data if e['status'] == 'good']
    
    # Overall health score (0-100, higher is better)
    health_score = (
        status_counts.get('good', 0) * 100 +
        status_counts.get('monitor', 0) * 75 +
        status_counts.get('warning', 0) * 50 +
        status_counts.get('critical', 0) * 0
    ) / total if total > 0 else 0
    
    return {
        'total_checks': total,
        'status_counts': dict(status_counts),
        'status_percentages': status_percentages,
        'health_score': health_score,
        'critical_steps': critical_steps,
        'warning_steps': warning_steps,
        'good_steps': good_steps,
        'timeline': status_timeline,
        'summary': f'{dim_name.upper()}: {status_counts.get("good", 0)}/{total} checks passed ({health_score:.1f}% health score)'
    }


def format_status_emoji(status: str) -> str:
    """Get emoji for status."""
    emoji_map = {
        'good': '✅',
        'monitor': '🟢',
        'warning': '🟡',
        'critical': '🔴',
        'unknown': '❓'
    }
    return emoji_map.get(status, '❓')


def print_dimension_analysis(analysis: Dict[str, Any], dim_name: str):
    """Print formatted analysis for a dimension."""
    print(f"\n{'='*70}")
    print(f"  {dim_name.upper()} HEALTH DIMENSION")
    print(f"{'='*70}")
    
    if analysis['total_checks'] == 0:
        print(f"  ⚠️  No data available for {dim_name} dimension")
        return
    
    print(f"\n  Overall Health Score: {analysis['health_score']:.1f}/100")
    print(f"  Total Checks: {analysis['total_checks']}")
    
    print(f"\n  Status Breakdown:")
    for status, count in analysis['status_counts'].items():
        pct = analysis['status_percentages'][status]
        emoji = format_status_emoji(status)
        print(f"    {emoji} {status.upper()}: {count} ({pct:.1f}%)")
    
    if analysis['critical_steps']:
        print(f"\n  🔴 Critical Issues at Steps: {', '.join(map(str, analysis['critical_steps'][:10]))}")
        if len(analysis['critical_steps']) > 10:
            print(f"     ... and {len(analysis['critical_steps']) - 10} more")
    
    if analysis['warning_steps']:
        print(f"\n  🟡 Warnings at Steps: {', '.join(map(str, analysis['warning_steps'][:10]))}")
        if len(analysis['warning_steps']) > 10:
            print(f"     ... and {len(analysis['warning_steps']) - 10} more")
    
    # Show sample messages
    if analysis['timeline']:
        print(f"\n  Sample Messages (last 5):")
        for entry in analysis['timeline'][-5:]:
            emoji = format_status_emoji(entry['status'])
            print(f"    Step {entry['step']:05d}: {emoji} {entry['message'][:60]}")


def generate_summary_report(all_analyses: Dict[str, Dict[str, Any]]) -> str:
    """Generate a summary report."""
    lines = []
    lines.append("="*70)
    lines.append("  HEALTH DIMENSIONS SUMMARY REPORT")
    lines.append("="*70)
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    
    # Overall scores
    lines.append("Overall Health Scores:")
    for dim_name, analysis in all_analyses.items():
        score = analysis.get('health_score', 0)
        total = analysis.get('total_checks', 0)
        if total > 0:
            lines.append(f"  {dim_name.upper()}: {score:.1f}/100 ({total} checks)")
        else:
            lines.append(f"  {dim_name.upper()}: No data")
    
    lines.append("")
    
    # Status summary
    lines.append("Status Summary:")
    for dim_name, analysis in all_analyses.items():
        if analysis['total_checks'] > 0:
            counts = analysis['status_counts']
            good = counts.get('good', 0)
            total = analysis['total_checks']
            lines.append(f"  {dim_name.upper()}: {good}/{total} good ({good/total*100:.1f}%)")
    
    lines.append("")
    
    # Critical issues
    critical_dims = []
    for dim_name, analysis in all_analyses.items():
        if analysis.get('critical_steps'):
            critical_dims.append((dim_name, analysis['critical_steps']))
    
    if critical_dims:
        lines.append("⚠️  Critical Issues Detected:")
        for dim_name, steps in critical_dims:
            lines.append(f"  {dim_name.upper()}: {len(steps)} critical issues")
            lines.append(f"    Steps: {', '.join(map(str, steps[:10]))}")
    else:
        lines.append("✅ No critical issues detected across all dimensions")
    
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Analyze health dimensions from training run"
    )
    parser.add_argument(
        '--state-file',
        type=Path,
        default=Path(os.environ.get('NANOCHAT_TRAINING_STATE_FILE', '/tmp/nanochat_training_state.json')),
        help='Path to training state file'
    )
    parser.add_argument(
        '--output',
        type=Path,
        help='Optional output JSON file for detailed analysis'
    )
    parser.add_argument(
        '--summary-only',
        action='store_true',
        help='Show only summary, not detailed breakdown'
    )
    
    args = parser.parse_args()
    
    # Load state file
    state = load_state_file(args.state_file)
    if state is None:
        sys.exit(1)
    
    # Extract understanding history
    understanding_history = state.get('understanding_history', [])
    
    if not understanding_history:
        print("⚠️  No understanding history found in state file")
        print("   Understanding module may not have been enabled during training")
        sys.exit(1)
    
    print(f"\n📊 Found {len(understanding_history)} understanding check entries")
    
    # Extract health dimensions
    health_dims = extract_health_dimensions(understanding_history)
    
    # Analyze each dimension
    analyses = {}
    for dim_name, dim_data in health_dims.items():
        analyses[dim_name] = analyze_dimension(dim_data, dim_name)
    
    # Print summary
    print("\n" + generate_summary_report(analyses))
    
    # Print detailed analysis for each dimension
    if not args.summary_only:
        for dim_name, analysis in analyses.items():
            print_dimension_analysis(analysis, dim_name)
    
    # Save to output file if requested
    if args.output:
        output_data = {
            'generated_at': datetime.now().isoformat(),
            'state_file': str(args.state_file),
            'total_understanding_checks': len(understanding_history),
            'dimensions': {
                dim_name: {
                    'analysis': analysis,
                    'raw_data': health_dims[dim_name]
                }
                for dim_name, analysis in analyses.items()
            }
        }
        
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Detailed analysis saved to: {args.output}")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
