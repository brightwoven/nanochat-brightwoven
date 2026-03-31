#!/usr/bin/env python3
"""
Select benchmarks that match a given training concept.

This script maps concepts to appropriate benchmarks, ensuring that evaluation
matches the training domain. This prevents benchmark mismatch issues and
allows accurate measurement of focused learning.

Usage:
    python scripts/select_benchmarks_for_concept.py physics
    python scripts/select_benchmarks_for_concept.py mathematics
    python scripts/select_benchmarks_for_concept.py communication
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Optional

# Concept to benchmark mapping
CONCEPT_BENCHMARK_MAP = {
    "physics": {
        "primary": ["piqa"],  # Physical Interaction QA
        "secondary": ["arc_easy", "arc_challenge"],  # Science questions
        "description": "Physics-focused benchmarks testing physical reasoning and science knowledge"
    },
    "mathematics": {
        "primary": ["arc_easy", "arc_challenge"],  # Math/science questions
        "secondary": ["agi_eval_lsat_ar"],  # Analytical reasoning
        "description": "Mathematics-focused benchmarks testing mathematical and analytical reasoning"
    },
    "communication": {
        "primary": ["hellaswag", "commonsense_qa"],  # Commonsense reasoning
        "secondary": ["boolq"],  # Reading comprehension
        "description": "Communication-focused benchmarks testing language understanding and commonsense"
    },
    "reading_comprehension": {
        "primary": ["openbook_qa", "boolq"],  # Reading comprehension
        "secondary": ["hellaswag"],  # Context understanding
        "description": "Reading comprehension benchmarks testing understanding of text and context"
    },
    "fiction": {
        "primary": ["openbook_qa", "hellaswag"],  # Narrative understanding
        "secondary": ["boolq"],  # Reading comprehension
        "description": "Fiction-focused benchmarks testing narrative understanding and context"
    },
    "philosophy": {
        "primary": ["agi_eval_lsat_ar"],  # Analytical reasoning
        "secondary": ["arc_challenge"],  # Complex reasoning
        "description": "Philosophy-focused benchmarks testing abstract reasoning and logical thinking"
    },
    "reasoning": {
        "primary": ["agi_eval_lsat_ar", "arc_challenge"],  # Complex reasoning
        "secondary": ["commonsense_qa"],  # If philosophical reasoning
        "description": "Reasoning-focused benchmarks testing abstract and logical thinking"
    },
    "neuroscience": {
        "primary": ["arc_easy", "arc_challenge"],  # Science questions, biological systems
        "secondary": ["commonsense_qa", "piqa"],  # Biological reasoning, physical systems
        "description": "Neuroscience-focused benchmarks testing biological reasoning, scientific knowledge, and systems thinking"
    },
    "syntax": {
        "primary": ["hellaswag", "commonsense_qa"],  # Language understanding, sentence structure
        "secondary": ["boolq"],  # Reading comprehension, grammatical understanding
        "description": "Syntax-focused benchmarks testing language structure understanding, sentence comprehension, and grammatical reasoning"
    },
    "linguistics": {
        "primary": ["hellaswag", "commonsense_qa"],  # Language understanding
        "secondary": ["boolq"],  # Reading comprehension
        "description": "Linguistics-focused benchmarks testing language understanding and comprehension"
    }
}

# Map benchmark labels (as they appear in config) to our concept names
BENCHMARK_LABEL_MAP = {
    "piqa": "piqa",
    "arc_easy": "arc_easy",
    "arc_challenge": "arc_challenge",
    "commonsense_qa": "commonsense_qa",
    "hellaswag": "hellaswag",
    "boolq": "boolq",
    "openbook_qa": "openbook_qa",
    "agi_eval_lsat_ar": "agi_eval_lsat_ar"
}

def get_benchmarks_for_concept(concept: str, include_secondary: bool = True) -> Dict:
    """
    Get benchmarks for a given concept.
    
    Args:
        concept: Concept name (e.g., "physics", "mathematics")
        include_secondary: Whether to include secondary benchmarks
    
    Returns:
        Dict with 'primary', 'secondary' (if included), 'all', and 'description'
    """
    concept_lower = concept.lower()
    
    if concept_lower not in CONCEPT_BENCHMARK_MAP:
        available = ", ".join(CONCEPT_BENCHMARK_MAP.keys())
        raise ValueError(
            f"Unknown concept: '{concept}'. Available concepts: {available}"
        )
    
    mapping = CONCEPT_BENCHMARK_MAP[concept_lower]
    result = {
        "primary": mapping["primary"],
        "description": mapping["description"]
    }
    
    if include_secondary:
        result["secondary"] = mapping.get("secondary", [])
        result["all"] = result["primary"] + result["secondary"]
    else:
        result["all"] = result["primary"]
    
    return result

def get_benchmark_labels_for_concept(concept: str, include_secondary: bool = True) -> List[str]:
    """
    Get benchmark labels (as they appear in config) for a concept.
    
    Returns list of benchmark labels that can be used to filter tasks.
    """
    benchmarks = get_benchmarks_for_concept(concept, include_secondary)
    return benchmarks["all"]

def main():
    """CLI interface for benchmark selection."""
    if len(sys.argv) < 2:
        print("Usage: python scripts/select_benchmarks_for_concept.py <concept> [--json] [--no-secondary]")
        print(f"\nAvailable concepts: {', '.join(CONCEPT_BENCHMARK_MAP.keys())}")
        print("\nExamples:")
        print("  python scripts/select_benchmarks_for_concept.py physics")
        print("  python scripts/select_benchmarks_for_concept.py mathematics --json")
        print("  python scripts/select_benchmarks_for_concept.py communication --no-secondary")
        sys.exit(1)
    
    concept = sys.argv[1]
    output_json = "--json" in sys.argv
    no_secondary = "--no-secondary" in sys.argv
    
    try:
        benchmarks = get_benchmarks_for_concept(concept, include_secondary=not no_secondary)
        
        if output_json:
            print(json.dumps(benchmarks, indent=2))
        else:
            print(f"Benchmarks for concept: {concept}")
            print(f"Description: {benchmarks['description']}")
            print(f"\nPrimary benchmarks: {', '.join(benchmarks['primary'])}")
            if 'secondary' in benchmarks and benchmarks['secondary']:
                print(f"Secondary benchmarks: {', '.join(benchmarks['secondary'])}")
            print(f"\nAll benchmarks: {', '.join(benchmarks['all'])}")
    
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

