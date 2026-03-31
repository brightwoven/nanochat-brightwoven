#!/usr/bin/env python3
"""
Concept Freezing Status Check
Analyzes current training state to show concept freezing status and create a benchmark report.

Usage:
    python scripts/check_concept_freezing.py [step]
    
    If step is provided, analyzes that specific step's understanding data.
    Otherwise, analyzes the current training state.
"""

import json
import sys
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict

def get_base_dir():
    """Get the base directory for nanochat."""
    script_dir = Path(__file__).parent.parent
    return script_dir

def load_training_state():
    """Load current training state."""
    base_dir = get_base_dir()
    state_file = base_dir / ".cache-nanochat" / "training_state" / "training_state.json"
    
    if not state_file.exists():
        return None
    
    with open(state_file, 'r') as f:
        return json.load(f)

def load_understanding_history(step: Optional[int] = None):
    """Load understanding history from training state."""
    state = load_training_state()
    if not state:
        return None
    
    understanding_history = state.get('understanding_history', [])
    
    if step is not None:
        # Find specific step
        for entry in understanding_history:
            if entry.get('step') == step:
                return entry
        return None
    
    # Return most recent
    if understanding_history:
        return understanding_history[-1]
    return None

def analyze_concept_freezing(understanding_data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze concept freezing status from understanding data."""
    if not understanding_data:
        return {
            'status': 'no_data',
            'message': 'No understanding data available'
        }
    
    concept_freezing = understanding_data.get('concept_freezing', {})
    
    if not concept_freezing:
        return {
            'status': 'not_checked',
            'message': 'Concept freezing not checked yet (only checked at final step)',
            'note': 'Concept freezing is currently only evaluated at the final training step'
        }
    
    answer = concept_freezing.get('answer', 'Unknown')
    ready_to_freeze = concept_freezing.get('ready_to_freeze', False)
    suggestions = concept_freezing.get('suggestions', [])
    details = concept_freezing.get('details', {})
    
    # Categorize suggestions
    feature_suggestions = [s for s in suggestions if 'feature_id' in s]
    layer_suggestions = [s for s in suggestions if 'layer' in s and 'feature_id' not in s]
    
    # Analyze feature suggestions
    feature_analysis = {}
    if feature_suggestions:
        by_layer = defaultdict(list)
        for feat in feature_suggestions:
            layer = feat.get('layer', 'unknown')
            by_layer[layer].append(feat)
        
        feature_analysis = {
            'total': len(feature_suggestions),
            'by_layer': {layer: len(feats) for layer, feats in by_layer.items()},
            'avg_stability': sum(f.get('stability', 0) for f in feature_suggestions) / len(feature_suggestions) if feature_suggestions else 0,
            'avg_strength': sum(f.get('strength', 0) for f in feature_suggestions) / len(feature_suggestions) if feature_suggestions else 0,
            'top_features': sorted(feature_suggestions, key=lambda x: x.get('stability', 0) * x.get('strength', 0), reverse=True)[:10]
        }
    
    # Analyze layer suggestions
    layer_analysis = {}
    if layer_suggestions:
        layer_analysis = {
            'total': len(layer_suggestions),
            'layers': [s.get('layer') for s in layer_suggestions],
            'avg_stability': sum(s.get('stability', 0) for s in layer_suggestions) / len(layer_suggestions) if layer_suggestions else 0,
            'avg_strength': sum(s.get('strength', 0) for s in layer_suggestions) / len(layer_suggestions) if layer_suggestions else 0
        }
    
    return {
        'status': 'analyzed',
        'ready_to_freeze': ready_to_freeze,
        'answer': answer,
        'feature_suggestions': feature_analysis,
        'layer_suggestions': layer_analysis,
        'details': details,
        'total_suggestions': len(suggestions)
    }

def create_benchmark_report(analysis: Dict[str, Any], step: Optional[int] = None) -> str:
    """Create a human-readable benchmark report."""
    lines = []
    lines.append("=" * 70)
    lines.append("Concept Freezing Status Report")
    lines.append("=" * 70)
    lines.append("")
    
    if step:
        lines.append(f"Step: {step}")
    else:
        lines.append("Current Training State")
    lines.append("")
    
    status = analysis.get('status')
    
    if status == 'no_data':
        lines.append("❌ No understanding data available")
        lines.append("   Make sure training has run with understanding module enabled")
        return "\n".join(lines)
    
    if status == 'not_checked':
        lines.append("ℹ️  Concept Freezing Status: Not Checked Yet")
        lines.append("")
        lines.append(analysis.get('message', ''))
        lines.append("")
        lines.append("Note: Concept freezing is currently only evaluated at the final")
        lines.append("      training step. To see freezing status, wait until training")
        lines.append("      completes or check a completed training run.")
        lines.append("")
        lines.append("Recommendation: Consider enabling periodic freezing checks")
        lines.append("                during training (not just at the end)")
        return "\n".join(lines)
    
    # Show analysis
    lines.append(f"Status: {'✅ Ready to Freeze' if analysis.get('ready_to_freeze') else '⏳ Not Ready'}")
    lines.append(f"Answer: {analysis.get('answer', 'Unknown')}")
    lines.append("")
    
    # Feature suggestions
    feature_analysis = analysis.get('feature_suggestions', {})
    if feature_analysis and feature_analysis.get('total', 0) > 0:
        lines.append("Feature-Level Suggestions:")
        lines.append(f"  Total: {feature_analysis['total']} features")
        lines.append(f"  Average Stability: {feature_analysis['avg_stability']:.3f}")
        lines.append(f"  Average Strength: {feature_analysis['avg_strength']:.4f}")
        lines.append("")
        
        if feature_analysis.get('by_layer'):
            lines.append("  By Layer:")
            for layer, count in sorted(feature_analysis['by_layer'].items()):
                lines.append(f"    Layer {layer}: {count} features")
            lines.append("")
        
        if feature_analysis.get('top_features'):
            lines.append("  Top Features (by stability × strength):")
            for i, feat in enumerate(feature_analysis['top_features'][:5], 1):
                feat_id = feat.get('feature_id', '?')
                layer = feat.get('layer', '?')
                stability = feat.get('stability', 0)
                strength = feat.get('strength', 0)
                lines.append(f"    {i}. Feature {feat_id} (Layer {layer}): stability={stability:.3f}, strength={strength:.4f}")
            lines.append("")
    
    # Layer suggestions
    layer_analysis = analysis.get('layer_suggestions', {})
    if layer_analysis and layer_analysis.get('total', 0) > 0:
        lines.append("Layer-Level Suggestions:")
        lines.append(f"  Total: {layer_analysis['total']} layers")
        lines.append(f"  Average Stability: {layer_analysis['avg_stability']:.3f}")
        lines.append(f"  Average Strength: {layer_analysis['avg_strength']:.4f}")
        lines.append(f"  Layers: {', '.join(layer_analysis.get('layers', []))}")
        lines.append("")
    
    # Details
    details = analysis.get('details', {})
    if details:
        lines.append("Detection Details:")
        lines.append(f"  SAEs Loaded: {details.get('saes_loaded', 0)}")
        lines.append(f"  Layers Tracked: {details.get('layers_tracked', 0)}")
        lines.append(f"  Feature Suggestions: {details.get('feature_suggestions', 0)}")
        lines.append(f"  Layer Suggestions: {details.get('layer_suggestions', 0)}")
        lines.append("")
        if details.get('note'):
            lines.append(f"  Note: {details['note']}")
            lines.append("")
    
    # Benchmark metrics
    lines.append("Benchmark Metrics:")
    total_suggestions = analysis.get('total_suggestions', 0)
    if total_suggestions > 0:
        lines.append(f"  ✅ {total_suggestions} concept(s) identified as ready to freeze")
        lines.append("  📊 This indicates stable patterns are forming")
    else:
        lines.append("  ⏳ No concepts ready to freeze yet")
        lines.append("  📊 Continue monitoring - concepts may stabilize later")
    lines.append("")
    
    lines.append("=" * 70)
    
    return "\n".join(lines)

def main():
    """Main entry point."""
    step = None
    if len(sys.argv) > 1:
        try:
            step = int(sys.argv[1])
        except ValueError:
            print(f"Error: Invalid step number: {sys.argv[1]}")
            sys.exit(1)
    
    # Load understanding data
    understanding_data = load_understanding_history(step)
    
    # Analyze
    analysis = analyze_concept_freezing(understanding_data)
    
    # Create and print report
    report = create_benchmark_report(analysis, step)
    print(report)
    
    # Also save to file
    base_dir = get_base_dir()
    report_dir = base_dir / "docs" / "analysis"
    report_dir.mkdir(parents=True, exist_ok=True)
    
    if step:
        report_file = report_dir / f"concept_freezing_step_{step}.txt"
    else:
        state = load_training_state()
        current_step = state.get('step', 0) if state else 0
        report_file = report_dir / f"concept_freezing_step_{current_step}.txt"
    
    with open(report_file, 'w') as f:
        f.write(report)
    
    print(f"\n✅ Report saved to: {report_file}")

if __name__ == "__main__":
    main()

