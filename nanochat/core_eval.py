"""
Functions for evaluating the CORE metric, as described in the DCLM paper.
https://arxiv.org/abs/2406.11794

TODOs:
- All tasks ~match except for squad. We get 31% reference is 37%. Figure out why.
"""
import random
import re
import os
from collections import Counter
import json
from pathlib import Path
from difflib import SequenceMatcher

from jinja2 import Template
import torch
import torch.distributed as dist

# -----------------------------------------------------------------------------
# Prompt rendering utilities

def render_prompts_mc(item, continuation_delimiter, fewshot_examples=None):
    """Render complete prompts for a multiple choice question"""
    template_str = """
{%- for example in fewshot_examples -%}
{{ example.query }}{{ continuation_delimiter }}{{ example.choices[example.gold] }}

{% endfor -%}
{{ item.query }}{{ continuation_delimiter }}{{ choice }}""".strip()
    template = Template(template_str)
    fewshot_examples = fewshot_examples or []
    context = {
        'fewshot_examples': fewshot_examples,
        'continuation_delimiter': continuation_delimiter,
        'item': item
    }
    prompts = [template.render(choice=choice, **context) for choice in item['choices']]
    return prompts


def render_prompts_schema(item, continuation_delimiter, fewshot_examples=None):
    """Render complete prompts for a schema question"""
    template_str = """
{%- for example in fewshot_examples -%}
{{ example.context_options[example.gold] }}{{ continuation_delimiter }}{{ example.continuation }}

{% endfor -%}
{{ context }}{{ continuation_delimiter }}{{ item.continuation }}""".strip()
    template = Template(template_str)
    fewshot_examples = fewshot_examples or []
    context = {
        'fewshot_examples': fewshot_examples,
        'continuation_delimiter': continuation_delimiter,
        'item': item
    }
    prompts = [template.render(context=context_option, **context)
               for context_option in item['context_options']]
    return prompts


def render_prompts_lm(item, continuation_delimiter, fewshot_examples=None):
    """
    Render complete prompt for a language modeling task.
    Notice that we manually trim the context in the template,
    which in some datasets seems to have trailing whitespace (which we don't want).
    """
    template_str = """
{%- for example in fewshot_examples -%}
{{ example.context | trim }}{{ continuation_delimiter }}{{ example.continuation }}

{% endfor -%}
{{ item.context | trim }}{{ continuation_delimiter }}{% if include_continuation %}{{ item.continuation }}{% endif %}""".strip()
    template = Template(template_str)
    fewshot_examples = fewshot_examples or []
    context = {
        'fewshot_examples': fewshot_examples,
        'continuation_delimiter': continuation_delimiter,
        'item': item
    }
    # Return two prompts: without and with the continuation
    prompt_without = template.render(include_continuation=False, **context)
    prompt_with = template.render(include_continuation=True, **context)
    # Due to the way the data seems to be stored, I think I need to strip in the case of LM here.
    # Otherwise we may get trailing whitespaces in prompt_without (which get absorbed into the next
    # token in prompt_with), meaning we don't get a nice and clean prefix in the token space
    # to detect the final continuation. Tokenizers...
    prompt_without = prompt_without.strip()
    return [prompt_without, prompt_with]


def find_common_length(token_sequences, direction='left'):
    """
    Find the length of the common prefix or suffix across token sequences
    - direction: 'left' for prefix, 'right' for suffix
    """
    min_len = min(len(seq) for seq in token_sequences)
    indices = {
        'left': range(min_len),
        'right': range(-1, -min_len-1, -1)
    }[direction]
    # Find the first position where the token sequences differ
    for i, idx in enumerate(indices):
        token = token_sequences[0][idx]
        if not all(seq[idx] == token for seq in token_sequences):
            return i
    return min_len


def stack_sequences(tokens, pad_token_id):
    """Stack up a list of token sequences, pad to longest on the right"""
    bsz, seq_len = len(tokens), max(len(x) for x in tokens)
    input_ids = torch.full((bsz, seq_len), pad_token_id, dtype=torch.long)
    for i, x in enumerate(tokens):
        input_ids[i, :len(x)] = torch.tensor(x, dtype=torch.long)
    return input_ids


def batch_sequences_mc(tokenizer, prompts):
    # In multiple choice, contexts are the same but the continuation is different (common prefix)
    tokens = tokenizer(prompts, prepend=tokenizer.get_bos_token_id())
    # figure out the start and end of each continuation
    answer_start_idx = find_common_length(tokens, direction='left')
    start_indices = [answer_start_idx] * len(prompts)
    end_indices = [len(x) for x in tokens]
    return tokens, start_indices, end_indices


def batch_sequences_schema(tokenizer, prompts):
    # In schema tasks, contexts vary but continuation is the same (common suffix)
    tokens = tokenizer(prompts, prepend=tokenizer.get_bos_token_id())
    # figure out the start and end of each context
    suffix_length = find_common_length(tokens, direction='right')
    end_indices = [len(x) for x in tokens]
    start_indices = [ei - suffix_length for ei in end_indices]
    return tokens, start_indices, end_indices


def batch_sequences_lm(tokenizer, prompts):
    # In LM tasks, we have two prompts: without and with continuation
    tokens = tokenizer(prompts, prepend=tokenizer.get_bos_token_id())
    tokens_without, tokens_with = tokens
    start_idx, end_idx = len(tokens_without), len(tokens_with)
    assert start_idx < end_idx, "prompt without is supposed to be a prefix of prompt with"
    assert tokens_without == tokens_with[:start_idx], "prompt without is supposed to be a prefix of prompt with"
    # we only need the with continuation prompt in the LM task, i.e. batch size of 1
    return [tokens_with], [start_idx], [end_idx]


@torch.no_grad()
def forward_model(model, input_ids):
    """
    Take BxT tensor of token ids, return BxT tensor of losses and argmax predictions.
    The last column of losses is set to nan because we don't have autoregressive targets there.
    """
    batch_size, seq_len = input_ids.size()
    outputs = model(input_ids)
    # Roll the tensor to the left by one position to get the (autoregressive) target ids
    target_ids = torch.roll(input_ids, shifts=-1, dims=1)
    # Calculate cross entropy at all positions
    losses = torch.nn.functional.cross_entropy(
        outputs.view(batch_size * seq_len, -1),
        target_ids.view(batch_size * seq_len),
        reduction='none'
    ).view(batch_size, seq_len)
    # Set the last column to be nan because there is no autoregressive loss there
    losses[:, -1] = float('nan')
    # Get the argmax predictions at each position
    predictions = outputs.argmax(dim=-1)
    return losses, predictions


def compute_plausibility_score(selected_answer, correct_answer, is_correct):
    """
    Compute a continuous reward signal in [0, 1] for benchmark answers.
    Replaces pure right/wrong with partial credit so "plausibly correct" answers
    get a tangible signal the model can use (e.g. for analysis or future reward-based training).
    - Exact match / is_correct -> 1.0
    - Wrong but similar (e.g. wording variant, alternative valid method) -> 0.2--0.95 by similarity
    - Clearly wrong -> near 0.0
    """
    if selected_answer is None or correct_answer is None:
        return 1.0 if is_correct else 0.0
    if is_correct:
        return 1.0
    a = (selected_answer or "").strip().lower()
    b = (correct_answer or "").strip().lower()
    if not a or not b:
        return 0.0
    # Sequence similarity: 0-1, high when texts are similar (e.g. "pressure cooker" vs "saucepan" still different)
    seq_ratio = SequenceMatcher(None, a, b).ratio()
    # Word overlap (Jaccard-ish): helps when same ideas, different wording
    words_a = set(re.findall(r"\w+", a))
    words_b = set(re.findall(r"\w+", b))
    if words_a or words_b:
        overlap = len(words_a & words_b) / len(words_a | words_b)
    else:
        overlap = 0.0
    # Blend: seq_ratio for surface form, overlap for semantic-ish match; cap so clearly wrong stays low
    plausibility = 0.6 * seq_ratio + 0.4 * overlap
    return round(min(max(plausibility, 0.0), 1.0), 4)


# Content words for query–reasoning relevance (complements coherence, which is answer-aligned).
_RELEVANCE_STOPWORDS = frozenset({
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "must", "shall", "can", "need", "ought",
    "to", "of", "in", "for", "on", "with", "at", "by", "from", "as", "into",
    "through", "during", "before", "after", "above", "below", "between", "under",
    "again", "further", "then", "once", "here", "there", "when", "where", "why",
    "how", "all", "each", "every", "both", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "just", "and", "but", "if", "or", "because", "until", "while",
    "this", "that", "these", "those", "what", "which", "who", "whom",
    "it", "its", "they", "them", "their", "we", "our", "you", "your",
    "he", "she", "his", "her", "i", "me", "my",
    # Benchmark boilerplate (keeps score focused on domain terms)
    "question", "passage", "following", "choose", "select", "answer", "options", "option",
})


def _relevance_content_words(text):
    """Lowercased alphanumeric tokens, len>2, not stopwords."""
    if not text:
        return set()
    words = re.findall(r"\w+", text.lower())
    return {w for w in words if len(w) > 2 and w not in _RELEVANCE_STOPWORDS}


def build_relevance_query_text(item, task_name=None):
    """
    Text against which post-/pre-selection reasoning relevance is scored.
    BoolQ: passage + question; else query / question field (truncated).
    """
    tn = (task_name or "").lower()
    if "boolq" in tn and item.get("passage") is not None:
        passage = (item.get("passage") or "")[:2000]
        q = item.get("question") or item.get("query") or ""
        return f"{passage}\n{q}"[:4000]
    return (item.get("query") or item.get("question") or "")[:4000]


def evaluate_reasoning_relevance(query_text, reasoning):
    """
    How topically aligned reasoning is with the **question stem** (and passage for BoolQ).

    This is separate from ``evaluate_reasoning_coherence`` (which measures alignment with the
    model's *selected answer*). A response can be incorrect yet still reuse vocabulary from
    the scenario (e.g. movies, times, theater) — relevance captures that axis.

    Returns a score in [0, 1]:
    - Blend of **recall** (share of question content words that appear in reasoning) and
      **Dice** overlap (down-weights reasoning that is huge but only weakly connected).
    - Error placeholders like ``[Could not generate...]`` score 0.0.
    """
    if not query_text or not reasoning:
        return 0.0
    rs = reasoning.strip()
    if rs.startswith("[") and ("could not" in rs.lower() or "error" in rs.lower()):
        return 0.0

    q_words = _relevance_content_words(query_text)
    r_words = _relevance_content_words(reasoning)
    if not q_words:
        return 0.0 if r_words else 0.0
    if not r_words:
        return 0.0

    inter = q_words & r_words
    ni = len(inter)
    if ni == 0:
        return 0.0

    recall = ni / len(q_words)
    dice = (2.0 * ni) / (len(q_words) + len(r_words))
    score = 0.65 * recall + 0.35 * dice
    return round(min(max(score, 0.0), 1.0), 4)


def _expand_anchor_morphology(word: str) -> set:
    """Naive singular/plural variants for matching stem anchors in paraphrased reasoning."""
    w = (word or "").lower().strip()
    if len(w) < 3:
        return {w} if w else set()
    out = {w}
    if w.endswith("ies") and len(w) > 3:
        out.add(w[:-3] + "y")
    elif w.endswith("es") and len(w) > 4:
        out.add(w[:-2])
    elif w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        out.add(w[:-1])
    return out


def _content_word_sequence(text: str):
    """Ordered content tokens (for bigrams)."""
    if not text:
        return []
    return [
        w
        for w in re.findall(r"\w+", text.lower())
        if len(w) > 2 and w not in _RELEVANCE_STOPWORDS
    ]


def extract_topic_anchors(query_text: str, max_words: int = 8, max_phrases: int = 4):
    """
    Heuristic "topic" anchors from the stem: salient single words + adjacent content-word pairs.
    Longer and less repeated tokens in the stem are weighted as more specific anchors.
    Returns (word_anchors, phrase_anchors) — lists of strings.
    """
    if not query_text or not query_text.strip():
        return [], []

    seq = _content_word_sequence(query_text)
    if not seq:
        return [], []

    counts = Counter(seq)
    seen_w = set()
    scored_words = []
    for w in seq:
        if w in seen_w:
            continue
        seen_w.add(w)
        weight = len(w) * (1.4 if counts[w] == 1 else 1.0)
        scored_words.append((weight, w))
    scored_words.sort(key=lambda x: -x[0])
    word_anchors = [w for _, w in scored_words[:max_words]]

    phrase_candidates = []
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        phrase = f"{a} {b}"
        if len(a) + len(b) >= 6:
            phrase_candidates.append((len(phrase), phrase))
    phrase_candidates.sort(key=lambda x: -x[0])
    phrase_anchors = []
    seen_p = set()
    for _, p in phrase_candidates:
        if p not in seen_p:
            seen_p.add(p)
            phrase_anchors.append(p)
        if len(phrase_anchors) >= max_phrases:
            break

    return word_anchors, phrase_anchors


def evaluate_topic_probe_touch(query_text, reasoning):
    """
    Graded signal: how much the reasoning **touches** salient **topic anchors** derived from the stem
    (not full token-for-token stem overlap). Uses:

    - **Word anchors:** highest-salience content words from the question (length + repetition heuristic),
      matched against reasoning with simple morphology expansion (e.g. movies ↔ movie).
    - **Phrase anchors:** adjacent content-word pairs from the stem, matched as substrings in reasoning.

    Returns 0.0–1.0. Complements ``evaluate_reasoning_relevance`` (full stem word overlap): this
    foregrounds a smaller set of likely "topic" hooks. Still lexical — not premise entailment.
    """
    if not query_text or not reasoning:
        return 0.0
    rs = reasoning.strip()
    if rs.startswith("[") and ("could not" in rs.lower() or "error" in rs.lower()):
        return 0.0

    words, phrases = extract_topic_anchors(query_text)
    if not words and not phrases:
        return 0.0

    r_tokens = _relevance_content_words(reasoning)
    rl = reasoning.lower()

    word_hits = 0
    for a in words:
        variants = _expand_anchor_morphology(a)
        if r_tokens & variants:
            word_hits += 1
    word_score = word_hits / len(words) if words else 0.0

    phrase_hits = 0
    for p in phrases:
        if p in rl:
            phrase_hits += 1
    phrase_score = phrase_hits / len(phrases) if phrases else 0.0

    if words and phrases:
        score = 0.48 * word_score + 0.52 * phrase_score
    elif words:
        score = word_score
    else:
        score = phrase_score
    return round(min(max(score, 0.0), 1.0), 4)


def evaluate_reasoning_coherence(reasoning, selected_answer, all_choices=None):
    """
    Evaluate how coherent the reasoning is with the selected answer.
    
    IMPORTANT: This metric measures INTERNAL CONSISTENCY, not correctness.
    It evaluates whether the model's reasoning aligns with its own answer choice,
    regardless of whether that choice matches the "expected" answer.
    
    Novel, creative, or alternative reasoning is valued - this metric only checks
    if the reasoning makes sense given the model's own selection.
    
    Returns a score from 0.0 to 1.0 based on:
    1. Does the reasoning mention or relate to the selected answer?
    2. Does the reasoning logically support the selected answer?
    3. Is the reasoning coherent and meaningful (not just noise)?
    
    Args:
        reasoning: The reasoning text generated by the model
        selected_answer: The answer choice the model selected (not the "correct" one)
        all_choices: Optional list of all answer choices (for context)
    
    Returns:
        float: Coherence score from 0.0 (incoherent) to 1.0 (highly coherent)
        Note: High coherence means reasoning aligns with model's choice, not that it's "correct"
    """
    if not reasoning or not selected_answer:
        return 0.0
    
    # Normalize text for comparison
    reasoning_lower = reasoning.lower().strip()
    selected_lower = selected_answer.lower().strip()
    
    # Check for error messages or invalid reasoning
    if reasoning.startswith("[") or "could not" in reasoning_lower or "error" in reasoning_lower:
        return 0.0
    
    # Check if reasoning is too short or repetitive (likely not meaningful)
    if len(reasoning) < 10:
        return 0.2  # Very short reasoning gets low score
    
    # Check for high repetition (simple heuristic: same word/phrase repeated many times)
    words = reasoning_lower.split()
    if len(words) > 0:
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        max_repetition = max(word_counts.values()) if word_counts else 0
        if max_repetition > len(words) * 0.5:  # More than 50% repetition
            return 0.3
    
    score = 0.0
    
    # Criterion 1: Does reasoning mention or relate to the selected answer?
    # Check for direct mention of answer text (or key words from answer)
    selected_words = set(re.split(r'\W+', selected_lower))
    selected_words = {w for w in selected_words if len(w) > 2}  # Filter out very short words
    
    reasoning_words = set(re.split(r'\W+', reasoning_lower))
    reasoning_words = {w for w in reasoning_words if len(w) > 2}
    
    # Check for word overlap
    overlap = selected_words.intersection(reasoning_words)
    word_overlap_ratio = 0.0
    if len(selected_words) > 0:
        word_overlap_ratio = len(overlap) / len(selected_words)
        if word_overlap_ratio > 0.3:  # At least 30% word overlap
            score += 0.4
        elif word_overlap_ratio > 0.1:  # Some overlap
            score += 0.2
    
    # Also check if selected answer appears as substring (for short answers)
    if len(selected_answer) > 3 and selected_lower in reasoning_lower:
        score += 0.3
    
    # Criterion 2: Does reasoning logically support the selected answer?
    # Look for positive indicators that suggest the reasoning supports the answer
    # Note: We're lenient here - creative reasoning with alternative perspectives is valued
    positive_indicators = [
        'because', 'since', 'due to', 'as', 'therefore', 'thus', 'so',
        'indicates', 'suggests', 'shows', 'implies', 'means', 'explains',
        'supports', 'confirms', 'validates', 'demonstrates',
        'think', 'believe', 'consider', 'interpret', 'understand', 'see',
        'reason', 'logic', 'makes sense', 'seems', 'appears'
    ]
    
    has_supportive_language = any(indicator in reasoning_lower for indicator in positive_indicators)
    if has_supportive_language:
        score += 0.2
    
    # Check for logical connectors that suggest reasoning
    logical_connectors = ['because', 'since', 'therefore', 'thus', 'so', 'as a result', 'for this reason']
    has_logical_structure = any(connector in reasoning_lower for connector in logical_connectors)
    if has_logical_structure:
        score += 0.1
    
    # Also give credit for reasoning that shows thinking process, even if not perfectly structured
    # This rewards creative/novel reasoning approaches
    thinking_indicators = ['think', 'consider', 'interpret', 'understand', 'reason', 'logic', 'perspective', 'view']
    has_thinking_process = any(indicator in reasoning_lower for indicator in thinking_indicators)
    if has_thinking_process and not has_supportive_language:
        score += 0.15  # Reward thinking process even without explicit connectors
    
    # Criterion 3: Is the reasoning coherent and meaningful?
    # Check for reasonable length (not too short, not too long)
    if 20 <= len(reasoning) <= 300:
        score += 0.1
    elif len(reasoning) < 20:
        score += 0.05  # Very short gets minimal credit
    
    # Check for sentence structure (has periods, capitalization, etc.)
    has_sentence_structure = '.' in reasoning or '!' in reasoning or '?' in reasoning
    if has_sentence_structure:
        score += 0.1
    
    # Be lenient with novel/creative reasoning - don't penalize too harshly
    # If reasoning shows any thinking process, give it some credit even if connection is weak
    if score < 0.3:
        # Check if there's any meaningful content (not just noise)
        if len(reasoning) > 30 and has_sentence_structure:
            # Has some structure and length - might be novel reasoning
            score = max(score, 0.2)  # Give some credit for attempting reasoning
        elif not has_supportive_language and word_overlap_ratio < 0.1:
            # Truly unrelated - minimal score
            score = max(score, 0.1)  # Minimum score for any reasoning attempt
    
    # Cap at 1.0
    return min(score, 1.0)


# Cache for CoT few-shot examples (loaded once per process)
_cot_fewshot_cache = None

def _load_cot_fewshot_examples(task_name: str) -> list:
    """
    Load Chain-of-Thought few-shot examples for a specific task.
    
    Returns list of examples formatted for use in few-shot prompts.
    Returns empty list if no CoT examples are available.
    """
    global _cot_fewshot_cache
    
    # Normalize task name (handle variations like 'arc_easy' vs 'arc-easy')
    task_name_normalized = task_name.lower().replace('-', '_')
    
    # Try to load from cache first
    if _cot_fewshot_cache is None:
        # Try to find CoT examples file
        # Look for files matching pattern: cot_fewshot_examples_step_*.json
        base_dir = Path(__file__).resolve().parents[1]
        cot_dir = base_dir / ".cache-nanochat"
        
        if not cot_dir.exists():
            return []
        
        # Find the most recent CoT examples file
        cot_files = list(cot_dir.glob("cot_fewshot_examples_step_*.json"))
        if not cot_files:
            return []
        
        # Load the most recent file
        latest_file = sorted(cot_files, key=lambda p: p.stat().st_mtime, reverse=True)[0]
        try:
            with open(latest_file, 'r', encoding='utf-8') as f:
                cot_data = json.load(f)
            _cot_fewshot_cache = cot_data.get('examples_by_task', {})
        except Exception as e:
            # If loading fails, cache empty dict to avoid retrying
            _cot_fewshot_cache = {}
    
    # Get examples for this task (try normalized name and original)
    examples = _cot_fewshot_cache.get(task_name_normalized, [])
    if not examples:
        examples = _cot_fewshot_cache.get(task_name, [])
    
    return examples


def detect_chain_of_thought(reasoning):
    """
    Detect if reasoning shows chain-of-thought patterns.
    
    Chain-of-thought indicators:
    - Multiple sentences (structured thinking)
    - Step indicators ("first", "then", "next", "finally")
    - Logical connectors ("because", "therefore", "since")
    - Reasoning verbs ("consider", "think", "analyze")
    - Self-questioning ("what", "why", "how")
    
    Returns:
        dict with:
        - is_cot: bool - whether chain-of-thought is detected
        - confidence: float - confidence score (0.0 to 1.0)
        - indicators: list - which indicators were found
        - sentence_count: int - number of sentences
    """
    if not reasoning or len(reasoning) < 20:
        return {
            'is_cot': False,
            'confidence': 0.0,
            'indicators': [],
            'sentence_count': 0
        }
    
    reasoning_lower = reasoning.lower()
    indicators = []
    confidence = 0.0
    
    # Count sentences
    sentence_count = reasoning.count('.') + reasoning.count('!') + reasoning.count('?')
    
    # Step indicators
    step_indicators = ['first', 'then', 'next', 'finally', 'step 1', 'step 2', 'step 3', 
                       'step one', 'step two', 'step three', 'step 4', 'step 5',
                       'firstly', 'secondly', 'thirdly', 'lastly']
    has_steps = any(indicator in reasoning_lower for indicator in step_indicators)
    if has_steps:
        indicators.append('step_indicators')
        confidence += 0.3
    
    # Logical connectors
    logical_connectors = ['because', 'since', 'therefore', 'thus', 'so', 'as a result', 
                         'consequently', 'hence', 'for this reason', 'due to']
    has_logic = any(connector in reasoning_lower for connector in logical_connectors)
    if has_logic:
        indicators.append('logical_connectors')
        confidence += 0.25
    
    # Reasoning verbs
    reasoning_verbs = ['consider', 'think', 'reason', 'analyze', 'evaluate', 'examine', 
                      'compare', 'reflect', 'ponder', 'contemplate']
    has_reasoning = any(verb in reasoning_lower for verb in reasoning_verbs)
    if has_reasoning:
        indicators.append('reasoning_verbs')
        confidence += 0.2
    
    # Self-questioning
    question_words = ['what', 'why', 'how', 'when', 'where', 'which']
    # Check if question words appear in question form (followed by question mark or at start of sentence)
    has_questions = any(word in reasoning_lower for word in question_words) and '?' in reasoning
    if has_questions:
        indicators.append('self_questioning')
        confidence += 0.15
    
    # Multiple sentences (structured thinking)
    if sentence_count >= 2:
        indicators.append('multiple_sentences')
        confidence += 0.1
    if sentence_count >= 4:
        confidence += 0.1  # Bonus for more sentences
    
    # Determine if it's chain-of-thought
    # Need at least 2 indicators OR high confidence
    is_cot = (len(indicators) >= 2) or (confidence >= 0.4)
    
    # Cap confidence at 1.0
    confidence = min(confidence, 1.0)
    
    return {
        'is_cot': is_cot,
        'confidence': confidence,
        'indicators': indicators,
        'sentence_count': sentence_count
    }


@torch.no_grad()
def generate_pre_selection_reasoning(engine, tokenizer, question_context, choices, task_name, device, task_type='multiple_choice'):
    """Generate reasoning BEFORE selecting an answer (chain-of-thought reasoning)"""
    import re
    
    # Benchmark context: clarify these are evaluation questions + reassurance + take your time
    benchmark_context = """These are benchmark evaluation questions. They are automatic evaluations that run without your human collaborator interacting with you during them. These are not conversational questions from your human collaborator. These questions are a way for the human to evaluate how you are thinking about questions that might not necessarily match the training data. They are questions to see what knowledge you are retaining. Please reason about the question directly and answer it to the best of your ability. Focus on the specific question being asked, not on general learning or vocabulary topics.

It's okay to get it wrong—we can always try again. You don't have to be as fast as possible. Take your time to think before selecting your answer. We can't go through each question and explain why an answer is right or wrong, but your answer will receive a plausibility score (how close to correct it was)—a gradient, not just right or wrong—so you get a signal you can use. We're looking for how you think about the question.

When thinking step by step about the question, try explaining not just asking. Use statements around your process. This is an evaluation, not a conversation—we're looking for how you're thinking through the problem.

"""
    
    # Format choices as a list
    choices_text = "\n".join([f"{i+1}. {choice}" for i, choice in enumerate(choices)])
    
    # Format question context based on task type
    if task_name and 'boolq' in task_name.lower():
        # BoolQ has passage and question separate
        if isinstance(question_context, dict):
            passage = question_context.get('passage', '')
            question = question_context.get('question', '')
            reasoning_prompt = f"""{benchmark_context}Passage: {passage}

Question: {question}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
        else:
            reasoning_prompt = f"""{benchmark_context}Question: {question_context}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
    else:
        # Other multiple choice tasks
        if isinstance(question_context, dict):
            question_text = question_context.get('question', question_context.get('query', ''))
        else:
            question_text = question_context
        
        reasoning_prompt = f"""{benchmark_context}Question: {question_text}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
    
    # Tokenize the prompt
    try:
        prompt_tokens = tokenizer.encode(reasoning_prompt, prepend=tokenizer.get_bos_token_id())
    except Exception as e:
        return f"[Could not tokenize pre-selection prompt: {str(e)}]"
    
    # Generate reasoning (1000 tokens max for pre-selection)
    try:
        # Engine.generate yields (token_column, token_masks) tuples
        generated_tokens = []
        for token_column, token_masks in engine.generate(
            prompt_tokens,
            num_samples=1,
            max_tokens=1000,  # Increased to 1000 tokens for detailed reasoning
            temperature=0.7,
            top_k=50,
            seed=42
        ):
            # token_column is a list of tokens for each sample (we only have 1 sample)
            if len(token_column) > 0:
                generated_tokens.append(token_column[0])
        
        # Decode the reasoning
        if not generated_tokens:
            return "[No tokens generated for pre-selection reasoning]"
        reasoning = tokenizer.decode(generated_tokens)
        # Clean up - remove any special tokens or extra whitespace
        reasoning = reasoning.strip()
        # Don't truncate - allow full 1000 tokens of reasoning
        # But ensure we return something meaningful
        if not reasoning:
            return "[Pre-selection reasoning was empty after decoding]"
        
        return reasoning
    except Exception as e:
        return f"[Could not generate pre-selection reasoning: {str(e)}]"


@torch.no_grad()
def generate_reasoning(engine, tokenizer, question_context, selected_choice, task_name, device, task_type='multiple_choice', is_correct=None):
    """Generate a short explanation for why the model selected this answer"""
    # Benchmark context: clarify these are evaluation questions + reassurance (reduces error-awareness distraction)
    benchmark_context = """These are benchmark evaluation questions. They are automatic evaluations that run without your human collaborator interacting with you during them. These are not conversational questions from your human collaborator. These questions are a way for the human to evaluate how you are thinking about questions that might not necessarily match the training data. They are questions to see what knowledge you are retaining. Please reason about the question directly and answer it to the best of your ability. Focus on the specific question being asked, not on general learning or vocabulary topics.

When thinking step by step about the question, try explaining not just asking. Use statements around your process. This is an evaluation, not a conversation—we're looking for how you thought through the problem.

"""
    
    # Add feedback about correctness if we know the answer
    feedback = ""
    if is_correct is not None:
        if is_correct:
            feedback = "Yes! You got it right. Being able to see your reasoning is really helpful to understand how you think and process information. Good job!\n\n"
        else:
            feedback = "You got it wrong but that's okay! This is all part of the process. Your answer also gets a plausibility score (how close it was to correct)—so you're not left with only 'wrong' with no information; you get a gradient you can narrow it down with. We're looking for how you reasoned toward your choice.\n\n"
    
    benchmark_context += feedback + "Your reasoning helps us understand how you think.\n\n"
    
    # Format question context based on task type
    if task_type == 'schema':
        # Schema tasks (Winogrande, Winograd): explain why a context option makes semantic sense
        if isinstance(question_context, dict) and 'context_options' in question_context:
            context_options = question_context.get('context_options', [])
            continuation = question_context.get('continuation', '')
            selected_idx = question_context.get('selected_idx', 0)
            
            # Build prompt showing all options
            options_text = "\n".join([f"Option {i}: {opt}" for i, opt in enumerate(context_options)])
            
            # Very gentle, casual structure for schema tasks - completely optional
            reasoning_prompt = benchmark_context + f"""I evaluated which sentence beginning makes semantic sense with the continuation.

Context Options:
{options_text}

Continuation: {continuation}

I selected Option {selected_idx}: {context_options[selected_idx] if selected_idx < len(context_options) else 'N/A'}

Complete sentence: {selected_choice}

My reasoning:"""
        else:
            # Fallback if context format is unexpected
            reasoning_prompt = benchmark_context + f"""I selected this sentence: {selected_choice}

My reasoning:"""
    elif task_name and 'boolq' in task_name.lower():
        # BoolQ has passage and question separate
        if isinstance(question_context, dict):
            passage = question_context.get('passage', '')
            question = question_context.get('question', '')
            # Very gentle, casual structure for BoolQ - completely optional
            reasoning_prompt = benchmark_context + f"""Passage: {passage}

Question: {question}

I answered: {selected_choice}

My reasoning:"""
        else:
            reasoning_prompt = benchmark_context + f"""Question: {question_context}

I answered: {selected_choice}

My reasoning:"""
    else:
        # Other multiple choice tasks
        if isinstance(question_context, dict):
            question_text = question_context.get('question', question_context.get('query', ''))
        else:
            question_text = question_context
        
        # Very gentle, casual structure - completely optional
        reasoning_prompt = benchmark_context + f"""Question: {question_text}

I selected: {selected_choice}

My reasoning:"""
    
    # Tokenize the prompt
    try:
        prompt_tokens = tokenizer.encode(reasoning_prompt, prepend=tokenizer.get_bos_token_id())
    except Exception as e:
        return f"[Could not tokenize prompt: {str(e)}]"
    
    # Generate reasoning (1000 tokens max)
    try:
        # Engine.generate yields (token_column, token_masks) tuples
        generated_tokens = []
        for token_column, token_masks in engine.generate(
            prompt_tokens,
            num_samples=1,
            max_tokens=1000,  # Increased to 1000 tokens for detailed reasoning
            temperature=0.7,
            top_k=50,
            seed=42
        ):
            # token_column is a list of tokens for each sample (we only have 1 sample)
            if len(token_column) > 0:
                generated_tokens.append(token_column[0])
        
        # Decode the reasoning
        if not generated_tokens:
            return "[No tokens generated for reasoning]"
        reasoning = tokenizer.decode(generated_tokens)
        # Clean up - remove any special tokens or extra whitespace
        reasoning = reasoning.strip()
        # Don't truncate - allow full 1000 tokens of reasoning
        # But ensure we return something meaningful
        if not reasoning:
            return "[Reasoning was empty after decoding]"
        
        return reasoning
    except Exception as e:
        return f"[Could not generate reasoning: {str(e)}]"


@torch.no_grad()
def evaluate_example(idx, model, tokenizer, data, device, task_meta, return_details=False, engine=None, task_name=None):
    """Evaluate a single example, return True if correct, False otherwise.
    
    If return_details=True, returns dict with 'is_correct', 'selected_answer', 'correct_answer', etc.
    This allows capturing the actual answer text for multiple choice questions.
    
    If engine is provided and return_details=True, will also generate reasoning for the answer.
    """
    item = data[idx]
    task_type = task_meta['task_type']
    num_fewshot = task_meta['num_fewshot']
    continuation_delimiter = task_meta['continuation_delimiter']

    # Sample few-shot examples (excluding current item)
    # Prefer CoT examples if available
    fewshot_examples = []
    if num_fewshot > 0:
        rng = random.Random(1234 + idx)
        available_indices = [i for i in range(len(data)) if i != idx]
        
        # Try to load CoT examples for this task
        cot_examples = _load_cot_fewshot_examples(task_name or '')
        
        if cot_examples and len(cot_examples) >= num_fewshot:
            # Use CoT examples as few-shot examples
            # Sample from CoT examples (they're already high-quality)
            fewshot_examples = rng.sample(cot_examples, min(num_fewshot, len(cot_examples)))
            # Remove metadata fields that aren't needed for rendering
            fewshot_examples = [
                {k: v for k, v in ex.items() if not k.startswith('_')}
                for ex in fewshot_examples
            ]
        else:
            # Fall back to random sampling from dataset
            fewshot_indices = rng.sample(available_indices, num_fewshot)
            fewshot_examples = [data[i] for i in fewshot_indices]

    # Render prompts and batch sequences based on task type
    if task_type == 'multiple_choice':
        prompts = render_prompts_mc(item, continuation_delimiter, fewshot_examples)
        tokens, start_idxs, end_idxs = batch_sequences_mc(tokenizer, prompts)
    elif task_type == 'schema':
        prompts = render_prompts_schema(item, continuation_delimiter, fewshot_examples)
        tokens, start_idxs, end_idxs = batch_sequences_schema(tokenizer, prompts)
    elif task_type == 'language_modeling':
        prompts = render_prompts_lm(item, continuation_delimiter, fewshot_examples)
        tokens, start_idxs, end_idxs = batch_sequences_lm(tokenizer, prompts)
    else:
        raise ValueError(f"Unsupported task type: {task_type}")

    # Some models can't forward sequences beyond a certain length (e.g. GPT-2)
    # In these cases, we have to truncate sequences to max length and adjust the indices
    if hasattr(model, 'max_seq_len') and model.max_seq_len is not None:
        max_tokens = model.max_seq_len
        new_tokens, new_start_idxs, new_end_idxs = [], [], []
        for t, s, e in zip(tokens, start_idxs, end_idxs):
            if len(t) > max_tokens:
                num_to_crop = len(t) - max_tokens
                new_tokens.append(t[-max_tokens:]) # take the last max_tokens tokens
                new_start_idxs.append(s - num_to_crop) # shift the indices down
                new_end_idxs.append(e - num_to_crop)
                assert s - num_to_crop >= 0, "this should never happen right?"
                assert e - num_to_crop >= 0, "this should never happen right?"
            else:
                new_tokens.append(t) # keep unchanged
                new_start_idxs.append(s)
                new_end_idxs.append(e)
        tokens, start_idxs, end_idxs = new_tokens, new_start_idxs, new_end_idxs

    # Stack up all the sequences into a batch
    pad_token_id = tokenizer.get_bos_token_id() # use BOS as pad token is ok
    input_ids = stack_sequences(tokens, pad_token_id)
    input_ids = input_ids.to(device)

    # Generate pre-selection reasoning if engine is available and return_details is True
    pre_selection_reasoning = None
    if engine is not None and return_details and task_type in ['multiple_choice', 'schema']:
        try:
            # Extract choices and question context for pre-selection reasoning
            if task_type == 'schema':
                # Schema tasks: show all context options and continuation
                context_options = item.get('context_options', [])
                continuation = item.get('continuation', '')
                question_context = {
                    'context_options': context_options,
                    'continuation': continuation
                }
                choices = context_options
            elif task_name and 'boolq' in task_name.lower() and 'passage' in item:
                # BoolQ tasks have passage and question separate
                question_context = {
                    'passage': item.get('passage', '')[:500],  # Truncate long passages
                    'question': item.get('question', '')
                }
                choices = ['yes', 'no']  # BoolQ is binary
            else:
                # Other multiple choice tasks
                question_context = item.get('query', item.get('question', ''))[:500]
                choices = item.get('choices', [])
            
            # Only generate pre-selection reasoning if we have choices
            if choices:
                pre_selection_reasoning = generate_pre_selection_reasoning(
                    engine, tokenizer, question_context, choices, task_name or '', device, task_type=task_type
                )
        except Exception as e:
            # If pre-selection reasoning generation fails, just skip it
            pre_selection_reasoning = f"[Could not generate pre-selection reasoning: {str(e)}]"

    # Forward the model, get the autoregressive loss and argmax prediction at each token
    losses, predictions = forward_model(model, input_ids)

    # See if the losses/predictions come out correctly
    pred_idx = None
    selected_answer = None
    correct_answer = None
    
    if task_type == 'language_modeling':
        # language modeling task is currently always batch size 1
        si = start_idxs[0]
        ei = end_idxs[0]
        # predictions[i] predict input_ids[i+1] autoregressively
        predicted_tokens = predictions[0, si-1:ei-1]
        actual_tokens = input_ids[0, si:ei]
        is_correct = torch.all(predicted_tokens == actual_tokens).item()
        # LM tasks don't have answer choices
    elif task_type in ['multiple_choice', 'schema']:
        # For MC/schema: find the option with lowest average loss
        mean_losses = [losses[i, si-1:ei-1].mean().item()
                        for i, (si, ei) in enumerate(zip(start_idxs, end_idxs))]
        pred_idx = mean_losses.index(min(mean_losses))
        is_correct = pred_idx == item['gold']
        
        # Extract answer text for multiple choice and schema questions
        if return_details:
            if 'choices' in item:
                # Multiple choice task
                selected_answer = item['choices'][pred_idx] if pred_idx < len(item['choices']) else None
                correct_answer = item['choices'][item['gold']] if item['gold'] < len(item['choices']) else None
            elif 'context_options' in item:
                # Schema task (e.g., Winogrande, Winograd)
                selected_answer = item['context_options'][pred_idx] if pred_idx < len(item['context_options']) else None
                correct_answer = item['context_options'][item['gold']] if item['gold'] < len(item['context_options']) else None
                # For schema tasks, also include the continuation for context
                if 'continuation' in item:
                    selected_answer = f"{selected_answer}{continuation_delimiter}{item['continuation']}" if selected_answer else None
                    correct_answer = f"{correct_answer}{continuation_delimiter}{item['continuation']}" if correct_answer else None
    else:
        raise ValueError(f"Unsupported task type: {task_type}")

    if return_details:
        result = {
            'is_correct': is_correct,
            'selected_answer': selected_answer,
            'correct_answer': correct_answer,
            'selected_idx': pred_idx,
            'correct_idx': item.get('gold') if task_type in ['multiple_choice', 'schema'] else None
        }
        # Plausibility score (0-1): partial credit for "plausibly correct" answers, tangible for the model
        if task_type in ['multiple_choice', 'schema'] and (selected_answer is not None or correct_answer is not None):
            result['plausibility_score'] = compute_plausibility_score(
                selected_answer, correct_answer, is_correct
            )
        # Add pre-selection reasoning if it was generated
        if pre_selection_reasoning is not None:
            result['pre_selection_reasoning'] = pre_selection_reasoning
        
        # Generate reasoning if engine is available and we have a selected answer
        if engine is not None and selected_answer is not None and task_type in ['multiple_choice', 'schema']:
            try:
                # Build question context based on task format
                if task_type == 'schema':
                    # Schema tasks: show all context options and continuation
                    context_options = item.get('context_options', [])
                    continuation = item.get('continuation', '')
                    question_context = {
                        'context_options': context_options,
                        'continuation': continuation,
                        'selected_idx': pred_idx
                    }
                elif task_name and 'boolq' in task_name.lower() and 'passage' in item:
                    # BoolQ tasks have passage and question separate
                    question_context = {
                        'passage': item.get('passage', '')[:500],  # Truncate long passages
                        'question': item.get('question', '')
                    }
                else:
                    # Other multiple choice tasks
                    question_context = item.get('query', item.get('question', ''))[:500]
                
                reasoning = generate_reasoning(engine, tokenizer, question_context, selected_answer, task_name or '', device, task_type=task_type, is_correct=is_correct)
                # Ensure reasoning is not None or empty - if it is, set an error message
                if reasoning is None:
                    reasoning = "[Reasoning generation returned None]"
                elif reasoning == "":
                    reasoning = "[Reasoning generation returned empty string]"
                result['reasoning'] = reasoning
            except Exception as e:
                # If reasoning generation fails, set error message
                result['reasoning'] = f"[Could not generate reasoning: {str(e)}]"
        # Note: If condition not met, we don't add 'reasoning' key to result at all
        
        return result
    else:
        return is_correct


def evaluate_task(model, tokenizer, data, device, task_meta, return_details=False, engine=None, task_name=None):
    """
    This function is responsible for evaluating one task across many examples.
    It also handles dispatch to all processes if the script is run with torchrun.
    
    If return_details=True, returns dict with accuracy and list of answer details.
    
    If engine is provided, will generate reasoning for answers when return_details=True.
    """
    rank = dist.get_rank() if dist.is_initialized() else 0
    world_size = dist.get_world_size() if dist.is_initialized() else 1
    correct = torch.zeros(len(data), dtype=torch.float32, device=device)
    answer_details = [] if return_details else None
    
    # stride the examples to each rank
    for idx in range(rank, len(data), world_size):
        if return_details:
            result = evaluate_example(idx, model, tokenizer, data, device, task_meta, return_details=True, engine=engine, task_name=task_name)
            correct[idx] = float(result['is_correct'])
            # Add question/query text if available for context
            item = data[idx]
            detail = {
                'idx': idx,
                'is_correct': result['is_correct'],
                'selected_answer': result.get('selected_answer'),
                'correct_answer': result.get('correct_answer'),
                'selected_idx': result.get('selected_idx'),
                'correct_idx': result.get('correct_idx'),
                'query': item.get('query', item.get('question', ''))[:200]  # Truncate long queries
            }
            if 'plausibility_score' in result:
                detail['plausibility_score'] = result['plausibility_score']
            # Add pre-selection reasoning if available
            if 'pre_selection_reasoning' in result:
                detail['pre_selection_reasoning'] = result['pre_selection_reasoning']
            
            # Add reasoning if available and not None
            if 'reasoning' in result and result['reasoning'] is not None:
                detail['reasoning'] = result['reasoning']
                # Evaluate reasoning coherence and detect chain-of-thought
                if result.get('selected_answer') and result.get('reasoning'):
                    coherence_score = evaluate_reasoning_coherence(
                        result['reasoning'],
                        result['selected_answer'],
                        all_choices=item.get('choices') if 'choices' in item else None
                    )
                    detail['reasoning_coherence'] = coherence_score
                    
                    # Detect chain-of-thought patterns
                    cot_analysis = detect_chain_of_thought(result['reasoning'])
                    detail['chain_of_thought'] = cot_analysis['is_cot']
                    detail['cot_confidence'] = cot_analysis['confidence']
                    detail['cot_indicators'] = cot_analysis['indicators']
                    detail['cot_sentence_count'] = cot_analysis['sentence_count']

                # Topical relevance: reasoning vs question (and passage for BoolQ); independent of selected answer
                rel_q = build_relevance_query_text(item, task_name)
                detail['reasoning_relevance'] = evaluate_reasoning_relevance(rel_q, result['reasoning'])
                detail['reasoning_topic_probe'] = evaluate_topic_probe_touch(rel_q, result['reasoning'])

            # Pre-selection reasoning relevance (same question text)
            if result.get('pre_selection_reasoning'):
                rel_q = build_relevance_query_text(item, task_name)
                detail['pre_selection_reasoning_relevance'] = evaluate_reasoning_relevance(
                    rel_q, result['pre_selection_reasoning']
                )
                detail['pre_selection_reasoning_topic_probe'] = evaluate_topic_probe_touch(
                    rel_q, result['pre_selection_reasoning']
                )
            answer_details.append(detail)
        else:
            is_correct = evaluate_example(idx, model, tokenizer, data, device, task_meta)
            correct[idx] = float(is_correct)
        # Clear cache periodically to prevent memory fragmentation
        # Especially important for large tasks like bigbench_language_identification
        if idx % 50 == 0 and device.type == 'cuda':
            torch.cuda.empty_cache()
    # sync results across all the processes if running distributed
    if world_size > 1:
        dist.barrier()
        dist.all_reduce(correct, op=dist.ReduceOp.SUM)
    # compute the mean
    mean_correct = correct.mean().item()
    
    if return_details:
        return {
            'accuracy': mean_correct,
            'answer_details': answer_details
        }
    else:
        return mean_correct
