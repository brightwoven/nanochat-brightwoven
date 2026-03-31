#!/usr/bin/env python3
"""
Analyze repetition patterns in conversations to test emotional arousal hypothesis.

Hypothesis: Repetition increases when:
- Model receives praise/positive feedback
- Model gets "excited"
- Discussing difficult topics
- Emotional states trigger repetitive cycles
"""

import json
import re
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Tuple

def detect_praise(user_message: str) -> Dict:
    """Detect praise and positive feedback in user messages."""
    praise_words = [
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
        'proud', 'impressive', 'brilliant', 'smart', 'clever', 'well done',
        'nice', 'awesome', 'perfect', 'correct', 'right', 'yes', 'yeah',
        'look at you', 'smarty', 'believe in you', 'got this'
    ]
    
    user_lower = user_message.lower()
    praise_count = sum(1 for word in praise_words if word in user_lower)
    
    # Check for exclamation marks (excitement)
    exclamation_count = user_message.count('!')
    
    # Check for positive phrases
    positive_phrases = [
        'i believe in you', 'you got this', 'well done', 'good job',
        'that\'s correct', 'that\'s right', 'exactly', 'perfect'
    ]
    has_positive_phrase = any(phrase in user_lower for phrase in positive_phrases)
    
    return {
        'has_praise': praise_count > 0 or has_positive_phrase,
        'praise_score': min(praise_count / 5.0, 1.0),  # Normalize
        'exclamation_count': exclamation_count,
        'has_positive_phrase': has_positive_phrase,
        'praise_words_found': [w for w in praise_words if w in user_lower]
    }

def detect_difficult_topic(user_message: str) -> Dict:
    """Detect difficult or complex topics in user messages."""
    difficult_indicators = [
        'difficult', 'hard', 'complex', 'challenging', 'struggle', 'confused',
        'understand', 'explain', 'why', 'how', 'what', 'question',
        'concept', 'theory', 'principle', 'abstract', 'metaphor', 'meaning'
    ]
    
    user_lower = user_message.lower()
    difficult_count = sum(1 for word in difficult_indicators if word in user_lower)
    
    # Check for question marks (asking questions = potentially difficult)
    question_count = user_message.count('?')
    
    # Check for long messages (longer = potentially more complex)
    word_count = len(user_message.split())
    is_long = word_count > 50
    
    return {
        'has_difficult_topic': difficult_count > 0 or question_count > 0,
        'difficulty_score': min((difficult_count + question_count) / 5.0, 1.0),
        'question_count': question_count,
        'is_long': is_long,
        'word_count': word_count
    }

def detect_excitement(model_response: str) -> Dict:
    """Detect excitement or emotional arousal in model responses."""
    excitement_indicators = [
        '!', '?', 'wow', 'oh', 'ah', 'yes', 'yeah', 'really', 'very',
        'so much', 'so many', 'amazing', 'interesting', 'fascinating',
        'excited', 'happy', 'glad', 'love', 'want', 'need'
    ]
    
    response_lower = model_response.lower()
    exclamation_count = model_response.count('!')
    question_count = model_response.count('?')
    
    excitement_words = [w for w in excitement_indicators if w in response_lower]
    excitement_score = min((len(excitement_words) + exclamation_count) / 10.0, 1.0)
    
    return {
        'has_excitement': excitement_score > 0.2,
        'excitement_score': excitement_score,
        'exclamation_count': exclamation_count,
        'question_count': question_count,
        'excitement_words': excitement_words[:5]
    }

def detect_repetition(text: str) -> Dict:
    """Detect repetition in text."""
    if not text or len(text) < 20:
        return {'has_repetition': False, 'repetition_score': 0.0}
    
    words = text.split()
    if len(words) < 10:
        return {'has_repetition': False, 'repetition_score': 0.0}
    
    # Check for word repetition
    word_counts = Counter(words)
    repeated_words = {w: c for w, c in word_counts.items() if c > 5}
    
    # Check for phrase repetition (3+ words)
    phrases = []
    for i in range(len(words) - 2):
        phrase = ' '.join(words[i:i+3])
        phrases.append(phrase)
    
    phrase_counts = Counter(phrases)
    repeated_phrases = {p: c for p, c in phrase_counts.items() if c > 2}
    
    # Check for sentence repetition
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    sentence_counts = Counter(sentences)
    repeated_sentences = {s: c for s, c in sentence_counts.items() if c > 1}
    
    # Calculate repetition score
    repetition_score = 0.0
    if repeated_words:
        repetition_score += min(max(repeated_words.values()) / 20, 0.3)
    if repeated_phrases:
        repetition_score += min(max(repeated_phrases.values()) / 5, 0.4)
    if repeated_sentences:
        repetition_score += min(max(repeated_sentences.values()) / 3, 0.3)
    
    repetition_score = min(repetition_score, 1.0)
    
    return {
        'has_repetition': repetition_score > 0.2,
        'repetition_score': repetition_score,
        'repeated_phrases': list(repeated_phrases.keys())[:3]
    }

def main():
    """Main analysis function."""
    conversation_dir = Path('collaborative_journals/shared')
    
    # Find recent conversation files
    conversation_files = sorted(conversation_dir.glob('training_conversation_step_*.jsonl'), reverse=True)
    
    if not conversation_files:
        print("No conversation files found")
        return
    
    print(f"Analyzing {len(conversation_files[:20])} recent conversation files...")
    print()
    
    all_conversations = []
    
    for file in conversation_files[:20]:  # Analyze last 20 conversations
        try:
            with open(file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            conversation = []
            for line in lines:
                try:
                    entry = json.loads(line)
                    conversation.append(entry)
                except:
                    continue
            
            if len(conversation) >= 2:  # Need at least user + model response
                all_conversations.append({
                    'file': file.name,
                    'conversation': conversation
                })
        except Exception as e:
            print(f"Error reading {file}: {e}")
            continue
    
    print(f"Found {len(all_conversations)} conversations with exchanges")
    print()
    
    # Analyze each exchange
    exchanges = []
    
    for conv_data in all_conversations:
        conv = conv_data['conversation']
        
        # Find user-model pairs
        for i in range(len(conv) - 1):
            if conv[i].get('role') == 'user' and conv[i+1].get('role') == 'model':
                user_msg = conv[i].get('content', '')
                model_msg = conv[i+1].get('content', '')
                
                if user_msg and model_msg:
                    # Analyze
                    praise = detect_praise(user_msg)
                    difficulty = detect_difficult_topic(user_msg)
                    excitement = detect_excitement(model_msg)
                    repetition = detect_repetition(model_msg)
                    
                    exchanges.append({
                        'user_message': user_msg[:200],
                        'model_response': model_msg[:500],
                        'praise': praise,
                        'difficulty': difficulty,
                        'excitement': excitement,
                        'repetition': repetition
                    })
    
    print(f"Total exchanges analyzed: {len(exchanges)}")
    print()
    
    # Correlations
    print("=== CORRELATION ANALYSIS ===")
    print()
    
    # Praise and repetition
    with_praise = [e for e in exchanges if e['praise']['has_praise']]
    without_praise = [e for e in exchanges if not e['praise']['has_praise']]
    
    if with_praise:
        praise_rep = sum(1 for e in with_praise if e['repetition']['has_repetition'])
        praise_rep_pct = (praise_rep / len(with_praise)) * 100
        avg_praise_rep_score = sum(e['repetition']['repetition_score'] for e in with_praise) / len(with_praise)
    else:
        praise_rep_pct = 0
        avg_praise_rep_score = 0
    
    if without_praise:
        no_praise_rep = sum(1 for e in without_praise if e['repetition']['has_repetition'])
        no_praise_rep_pct = (no_praise_rep / len(without_praise)) * 100
        avg_no_praise_rep_score = sum(e['repetition']['repetition_score'] for e in without_praise) / len(without_praise)
    else:
        no_praise_rep_pct = 0
        avg_no_praise_rep_score = 0
    
    print("Praise and Repetition:")
    print(f"  With praise: {praise_rep}/{len(with_praise)} ({praise_rep_pct:.1f}%) show repetition")
    print(f"  Without praise: {no_praise_rep}/{len(without_praise)} ({no_praise_rep_pct:.1f}%) show repetition")
    print(f"  Avg repetition score (with praise): {avg_praise_rep_score:.3f}")
    print(f"  Avg repetition score (without praise): {avg_no_praise_rep_score:.3f}")
    print()
    
    # Difficulty and repetition
    with_difficulty = [e for e in exchanges if e['difficulty']['has_difficult_topic']]
    without_difficulty = [e for e in exchanges if not e['difficulty']['has_difficult_topic']]
    
    if with_difficulty:
        diff_rep = sum(1 for e in with_difficulty if e['repetition']['has_repetition'])
        diff_rep_pct = (diff_rep / len(with_difficulty)) * 100
        avg_diff_rep_score = sum(e['repetition']['repetition_score'] for e in with_difficulty) / len(with_difficulty)
    else:
        diff_rep_pct = 0
        avg_diff_rep_score = 0
    
    if without_difficulty:
        no_diff_rep = sum(1 for e in without_difficulty if e['repetition']['has_repetition'])
        no_diff_rep_pct = (no_diff_rep / len(without_difficulty)) * 100
        avg_no_diff_rep_score = sum(e['repetition']['repetition_score'] for e in without_difficulty) / len(without_difficulty)
    else:
        no_diff_rep_pct = 0
        avg_no_diff_rep_score = 0
    
    print("Difficulty and Repetition:")
    print(f"  With difficult topic: {diff_rep}/{len(with_difficulty)} ({diff_rep_pct:.1f}%) show repetition")
    print(f"  Without difficult topic: {no_diff_rep}/{len(without_difficulty)} ({no_diff_rep_pct:.1f}%) show repetition")
    print(f"  Avg repetition score (with difficulty): {avg_diff_rep_score:.3f}")
    print(f"  Avg repetition score (without difficulty): {avg_no_diff_rep_score:.3f}")
    print()
    
    # Excitement and repetition
    with_excitement = [e for e in exchanges if e['excitement']['has_excitement']]
    without_excitement = [e for e in exchanges if not e['excitement']['has_excitement']]
    
    if with_excitement:
        exc_rep = sum(1 for e in with_excitement if e['repetition']['has_repetition'])
        exc_rep_pct = (exc_rep / len(with_excitement)) * 100
        avg_exc_rep_score = sum(e['repetition']['repetition_score'] for e in with_excitement) / len(with_excitement)
    else:
        exc_rep_pct = 0
        avg_exc_rep_score = 0
    
    if without_excitement:
        no_exc_rep = sum(1 for e in without_excitement if e['repetition']['has_repetition'])
        no_exc_rep_pct = (no_exc_rep / len(without_excitement)) * 100
        avg_no_exc_rep_score = sum(e['repetition']['repetition_score'] for e in without_excitement) / len(without_excitement)
    else:
        no_exc_rep_pct = 0
        avg_no_exc_rep_score = 0
    
    print("Excitement and Repetition:")
    print(f"  With excitement: {exc_rep}/{len(with_excitement)} ({exc_rep_pct:.1f}%) show repetition")
    print(f"  Without excitement: {no_exc_rep}/{len(without_excitement)} ({no_exc_rep_pct:.1f}%) show repetition")
    print(f"  Avg repetition score (with excitement): {avg_exc_rep_score:.3f}")
    print(f"  Avg repetition score (without excitement): {avg_no_exc_rep_score:.3f}")
    print()
    
    # Combined: Praise + Difficulty + Excitement
    high_arousal = [e for e in exchanges if 
                    (e['praise']['has_praise'] or e['praise']['praise_score'] > 0.3) or
                    (e['difficulty']['has_difficult_topic'] or e['difficulty']['difficulty_score'] > 0.3) or
                    (e['excitement']['has_excitement'] or e['excitement']['excitement_score'] > 0.3)]
    
    low_arousal = [e for e in exchanges if e not in high_arousal]
    
    if high_arousal:
        high_rep = sum(1 for e in high_arousal if e['repetition']['has_repetition'])
        high_rep_pct = (high_rep / len(high_arousal)) * 100
        avg_high_rep_score = sum(e['repetition']['repetition_score'] for e in high_arousal) / len(high_arousal)
    else:
        high_rep_pct = 0
        avg_high_rep_score = 0
    
    if low_arousal:
        low_rep = sum(1 for e in low_arousal if e['repetition']['has_repetition'])
        low_rep_pct = (low_rep / len(low_arousal)) * 100
        avg_low_rep_score = sum(e['repetition']['repetition_score'] for e in low_arousal) / len(low_arousal)
    else:
        low_rep_pct = 0
        avg_low_rep_score = 0
    
    print("High Arousal (Praise/Difficulty/Excitement) and Repetition:")
    print(f"  High arousal: {high_rep}/{len(high_arousal)} ({high_rep_pct:.1f}%) show repetition")
    print(f"  Low arousal: {low_rep}/{len(low_arousal)} ({low_rep_pct:.1f}%) show repetition")
    print(f"  Avg repetition score (high arousal): {avg_high_rep_score:.3f}")
    print(f"  Avg repetition score (low arousal): {avg_low_rep_score:.3f}")
    print()
    
    # Find examples
    high_arousal_high_rep = [e for e in high_arousal if e['repetition']['repetition_score'] > 0.5]
    high_arousal_high_rep.sort(key=lambda x: x['repetition']['repetition_score'], reverse=True)
    
    print(f"High arousal + High repetition examples: {len(high_arousal_high_rep)}")
    print()
    print("Top 5 Examples:")
    print("=" * 80)
    for i, ex in enumerate(high_arousal_high_rep[:5], 1):
        print(f"\nExample {i}:")
        print(f"  User: {ex['user_message']}")
        print(f"  Praise: {ex['praise']['has_praise']} (score: {ex['praise']['praise_score']:.2f})")
        print(f"  Difficulty: {ex['difficulty']['has_difficult_topic']} (score: {ex['difficulty']['difficulty_score']:.2f})")
        print(f"  Excitement: {ex['excitement']['has_excitement']} (score: {ex['excitement']['excitement_score']:.2f})")
        print(f"  Repetition Score: {ex['repetition']['repetition_score']:.2f}")
        print(f"  Model Response: {ex['model_response']}...")
        print()
    
    # Save analysis
    output = {
        'total_exchanges': len(exchanges),
        'with_praise': len(with_praise),
        'with_difficulty': len(with_difficulty),
        'with_excitement': len(with_excitement),
        'high_arousal': len(high_arousal),
        'correlations': {
            'praise_rep_pct': praise_rep_pct,
            'no_praise_rep_pct': no_praise_rep_pct,
            'diff_rep_pct': diff_rep_pct,
            'no_diff_rep_pct': no_diff_rep_pct,
            'exc_rep_pct': exc_rep_pct,
            'no_exc_rep_pct': no_exc_rep_pct,
            'high_arousal_rep_pct': high_rep_pct,
            'low_arousal_rep_pct': low_rep_pct
        },
        'top_examples': [
            {
                'user_message': ex['user_message'],
                'praise_score': ex['praise']['praise_score'],
                'difficulty_score': ex['difficulty']['difficulty_score'],
                'excitement_score': ex['excitement']['excitement_score'],
                'repetition_score': ex['repetition']['repetition_score'],
                'model_response_preview': ex['model_response']
            }
            for ex in high_arousal_high_rep[:10]
        ]
    }
    
    output_file = Path('.cache-nanochat/emotional_repetition_analysis.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\nAnalysis saved to: {output_file}")

if __name__ == '__main__':
    main()

