#!/usr/bin/env python3
"""
Detect training concepts from filtered data directory or configuration.

This script:
1. Checks if TRAINING_DATA_DIR is set (filtered data)
2. Extracts concepts from directory name or config file
3. Returns concepts for communication to model at run start
"""

import os
import re
from pathlib import Path

def detect_training_concepts():
    """
    Detect what concepts this training run will focus on.
    
    Returns:
        tuple: (concepts_list, concepts_string, is_focused)
        - concepts_list: List of concept strings
        - concepts_string: Human-readable string of concepts
        - is_focused: True if using filtered/focused data
    """
    # Check for filtered data directory
    training_data_dir = os.environ.get('TRAINING_DATA_DIR')
    
    if not training_data_dir:
        # Not using filtered data - return None
        return None, None, False
    
    training_data_path = Path(training_data_dir)
    
    if not training_data_path.exists():
        # Directory doesn't exist - return None
        return None, None, False
    
    # Try to extract concepts from directory name
    # Examples:
    # - "communication_physics_fiction" -> ["communication", "physics", "fiction"]
    # - "physics_gravity" -> ["physics", "gravity"]
    dir_name = training_data_path.name
    
    # Split by underscores and filter out common words
    potential_concepts = dir_name.split('_')
    
    # Filter out common directory words
    filtered_concepts = []
    skip_words = {'data', 'filtered', 'focused', 'cache', 'nanochat', 'training'}
    
    for concept in potential_concepts:
        concept_lower = concept.lower()
        if concept_lower not in skip_words and len(concept) > 2:
            filtered_concepts.append(concept)
    
    if filtered_concepts:
        # Format for display
        if len(filtered_concepts) == 1:
            concepts_string = filtered_concepts[0]
        elif len(filtered_concepts) == 2:
            concepts_string = f"{filtered_concepts[0]} and {filtered_concepts[1]}"
        else:
            concepts_string = ", ".join(filtered_concepts[:-1]) + f", and {filtered_concepts[-1]}"
        
        return filtered_concepts, concepts_string, True
    
    # Check for concepts file in the directory
    concepts_file = training_data_path / "concepts.txt"
    if concepts_file.exists():
        try:
            with open(concepts_file, 'r') as f:
                concepts = [line.strip() for line in f if line.strip()]
            
            if concepts:
                if len(concepts) == 1:
                    concepts_string = concepts[0]
                elif len(concepts) == 2:
                    concepts_string = f"{concepts[0]} and {concepts[1]}"
                else:
                    concepts_string = ", ".join(concepts[:-1]) + f", and {concepts[-1]}"
                
                return concepts, concepts_string, True
        except:
            pass
    
    # No concepts found
    return None, None, True  # is_focused=True because TRAINING_DATA_DIR is set

if __name__ == "__main__":
    concepts_list, concepts_string, is_focused = detect_training_concepts()
    
    if is_focused and concepts_string:
        print(f"Focused training detected!")
        print(f"Concepts: {concepts_string}")
        print(f"Concepts list: {concepts_list}")
    elif is_focused:
        print("Focused training detected (TRAINING_DATA_DIR set), but concepts not found")
        print("Create a 'concepts.txt' file in the data directory with one concept per line")
    else:
        print("Not using focused training (standard data directory)")

