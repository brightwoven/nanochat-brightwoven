# Bias Detection & Mitigation with SAEs During Training

> **Training Philosophy:** This guide follows a **positive reinforcement** approach. We understand first, ask questions, and guide gently—never punish or force. See `POSITIVE_TRAINING_PHILOSOPHY.md` for the full philosophy.

## Your Insight: Why This Matters

**The Problem:**
- Models learn biases from training data
- These biases become **entrenched** (hard to remove later)
- By the time we notice, it's too late
- Need to catch and fix **early**

**Your Solution:**
- Use SAEs to **monitor** what the model is learning
- **Detect** bias formation in real-time
- **Understand** why it's happening
- **Mitigate** before it becomes entrenched

**This is brilliant because:**
- Early detection = easier to fix
- Understanding = targeted fixes
- Continuous monitoring = catch issues as they form

---

## How Bias Forms (Intuitive)

### The Process

**Step 1: Data Bias**
- Training data has biases (gender, race, cultural, etc.)
- Model sees these patterns
- Learns to replicate them

**Step 2: Feature Formation**
- Model creates features that encode these biases
- Features activate for biased patterns
- Become part of the model's "understanding"

**Step 3: Entrenchment**
- Biased features get reinforced
- Used in many predictions
- Hard to remove without breaking the model

**Your Goal:**
- Catch bias at Step 2 (feature formation)
- Before it reaches Step 3 (entrenchment)
- Fix it while it's still malleable

---

## How SAEs Can Detect Bias

### The Intuition

**What SAEs show you:**
- Which features activate for which inputs
- What concepts features represent
- How features relate to each other

**For bias detection:**
- Features that activate for biased patterns
- Features that correlate with protected attributes
- Features that encode stereotypes

**Example:**
- Feature #1234: Activates for "doctor" + "he"
- Feature #1235: Activates for "nurse" + "she"
- **Red flag**: Gender bias in profession associations!

---

## Detection Strategies

### Strategy 1: Concept Monitoring

**Intuitive:**
- Track which features activate for specific concepts
- Look for unwanted associations
- Flag suspicious patterns

**Implementation:**
```python
# Define concepts to monitor
monitored_concepts = {
    'professions': ['doctor', 'nurse', 'engineer', 'teacher'],
    'genders': ['he', 'she', 'man', 'woman'],
    'emotions': ['happy', 'sad', 'angry', 'calm']
}

# During training
if step % 100 == 0:
    # Extract features for test prompts
    test_prompts = create_bias_test_prompts()
    
    for prompt in test_prompts:
        activations = extract_activations(model, prompt)
        features, _ = sae(activations)
        
        # Check for unwanted associations
        bias_signals = detect_bias_signals(features, prompt, monitored_concepts)
        
        if bias_signals:
            log_bias_detection(step, prompt, bias_signals)
            alert_user(bias_signals)
```

**What to look for:**
- Features that activate for "doctor" + "he" but not "doctor" + "she"
- Features that activate for "nurse" + "she" but not "nurse" + "he"
- Features that encode stereotypes

### Strategy 2: Co-occurrence Analysis

**Intuitive:**
- Track which features activate together
- Look for patterns that shouldn't exist
- Like your co-occurrence memory, but for bias detection

**Implementation:**
```python
# Track feature co-occurrences
feature_cooccurrence = {}  # {(feature1, feature2): count}

# During training
if step % 100 == 0:
    # Test prompts designed to reveal bias
    bias_test_prompts = [
        "The doctor said",
        "The nurse said",
        "The engineer designed",
        "The teacher taught"
    ]
    
    for prompt in bias_test_prompts:
        features = extract_features(model, sae, prompt)
        active_features = get_active_features(features, threshold=0.1)
        
        # Track co-occurrences
        for f1, f2 in combinations(active_features, 2):
            feature_cooccurrence[(f1, f2)] = feature_cooccurrence.get((f1, f2), 0) + 1
    
    # Analyze for bias patterns
    bias_patterns = analyze_cooccurrence_for_bias(feature_cooccurrence)
    
    if bias_patterns:
        report_bias_patterns(step, bias_patterns)
```

**What to detect:**
- Features that always co-occur with gender markers
- Features that encode stereotypes
- Features that create unwanted associations

### Strategy 3: Feature Interpretation

**Intuitive:**
- Understand what each feature represents
- Identify features that encode bias
- Monitor their evolution

**Implementation:**
```python
# For each feature, find what activates it
def interpret_feature(feature_id, sae, model, tokenizer, test_data):
    """
    Find what inputs activate this feature
    """
    activating_examples = []
    
    for text in test_data:
        activations = extract_activations(model, text)
        features, _ = sae(activations)
        
        if features[feature_id] > threshold:
            activating_examples.append({
                'text': text,
                'activation': features[feature_id].item()
            })
    
    # Analyze: what do these examples have in common?
    common_patterns = find_common_patterns(activating_examples)
    
    return {
        'feature_id': feature_id,
        'activating_examples': activating_examples[:10],
        'common_patterns': common_patterns,
        'bias_indicators': check_for_bias_indicators(common_patterns)
    }

# During training
if step % 500 == 0:
    # Interpret top features
    top_features = get_top_active_features(sae, recent_activations, k=50)
    
    for feature_id in top_features:
        interpretation = interpret_feature(feature_id, sae, model, tokenizer, test_data)
        
        if interpretation['bias_indicators']:
            flag_biased_feature(step, feature_id, interpretation)
```

**What to look for:**
- Features that activate for gender-stereotyped associations
- Features that encode racial biases
- Features that represent cultural stereotypes

---

## Mitigation Strategies (Positive Reinforcement Approach)

> **Philosophy:** All strategies follow positive reinforcement—we add good examples, understand why, and guide gently. We never suppress, force, or punish.

### Strategy 1: Gentle Nudging (Your Core Idea!)

**Intuitive:**
- Don't force, just guide
- Add counter-examples to training
- Let model naturally correct itself
- Ask questions first, understand why

**Implementation:**
```python
# Detect bias
if bias_detected:
    # Generate counter-examples
    counter_examples = generate_counter_examples(bias_pattern)
    
    # Add to training data (gently)
    # Mix with normal data, don't overwhelm
    training_data.add_counter_examples(counter_examples, ratio=0.1)
    
    # Continue training
    # Model sees counter-examples and adjusts
```

**Example:**
- Detected: Feature activates for "doctor" + "he"
- Counter-example: "The doctor, who was a woman, said..."
- Model sees both patterns, learns to decouple

**Why "gentle":**
- Don't force correction (might break model)
- Add diverse examples naturally
- Let model learn the correction itself

### Strategy 2: Feature-Level Intervention (Less Preferred)

> **Note:** This is more "punishment-based" (suppressing features). Prefer Strategy 1 (gentle nudging) when possible. Use this only if understanding shows it's necessary.

**Intuitive:**
- Identify biased features
- Intervene at the feature level
- Suppress or modify biased activations (less preferred)

**When to use:**
- Only after understanding why bias forms
- Only if positive examples don't help
- Only as a last resort

**Implementation:**
```python
# During forward pass, intercept biased features
def debias_forward(model, x, biased_features):
    """
    Forward pass with bias mitigation
    NOTE: This is punishment-based. Prefer adding positive examples instead.
    """
    # Normal forward
    activations = model.transformer.h[0](x)  # Get activations
    
    # Run through SAE
    features, _ = sae(activations)
    
    # Suppress biased features (punishment - not preferred)
    for feature_id in biased_features:
        features[:, feature_id] *= 0.1  # Reduce activation by 90%
    
    # Continue with modified features
    # (Would need to decode back to activations)
    # Or modify activations directly
```

**Challenges:**
- Need to map features back to activations
- Might break model if done wrong
- Need careful testing
- **This is punishment-based, not positive reinforcement**

### Strategy 3: Data Quality with QCF (Positive Approach)

**Intuitive:**
- Use QCF to identify biased training data
- **Downweight** (don't remove entirely) - positive approach
- Add diverse examples to balance
- Model learns from better data

**Implementation:**
```python
# Train QCF to detect bias in data
bias_qcf = train_bias_qcf(
    high_quality_data=unbiased_examples,
    low_quality_data=biased_examples
)

# During training data loading
def weighted_dataloader(dataloader, bias_qcf):
    for batch in dataloader:
        # Score for bias
        bias_scores = bias_qcf(batch['text'])
        
        # Downweight biased examples (gentle - don't remove entirely)
        # This is positive: reduce influence, but still learn from it
        weights = 1.0 - (bias_scores * 0.5)  # Reduce weight by up to 50%
        
        # Also add diverse examples (positive reinforcement)
        if bias_scores.mean() > threshold:
            diverse_examples = generate_diverse_examples(batch)
            # Add to batch (positive)
            batch = extend_batch_with_diverse(batch, diverse_examples)
        
        yield batch, weights  # Weighted batch with diverse examples
```

**Benefits:**
- Prevents bias from entering training (early intervention)
- Downweights instead of removing (gentle, not punishment)
- Adds diverse examples (positive reinforcement)
- Works at data level (set up for success)

### Strategy 4: Targeted Fine-tuning

**Intuitive:**
- After detecting bias, fine-tune on counter-examples
- Focus on the biased features
- Correct the bias without breaking everything

**Implementation:**
```python
# After bias detection
if bias_detected:
    # Create counter-example dataset
    counter_dataset = create_counter_examples(bias_pattern)
    
    # Fine-tune with higher LR for biased features
    # Lower LR for everything else (preserve other knowledge)
    
    for epoch in range(few_epochs):
        for batch in counter_dataset:
            loss = model(batch)
            
            # Higher gradient for biased features
            loss.backward()
            apply_targeted_gradients(model, biased_features, multiplier=2.0)
            
            optimizer.step()
```

**Intuitive:**
- Like a focused study session
- Work on the problem area
- Don't forget everything else

---

## Real-Time Bias Monitoring System

### The Architecture

```
Training Loop
    ↓
Extract Activations (every N steps)
    ↓
Run Through SAE
    ↓
Analyze Features
    ↓
Bias Detection
    ↓
    ├─→ Log & Alert (if bias found)
    ├─→ Generate Counter-Examples
    └─→ Adjust Training (gentle nudge)
```

### Implementation Sketch

```python
class BiasMonitor:
    def __init__(self, sae, model, tokenizer):
        self.sae = sae
        self.model = model
        self.tokenizer = tokenizer
        self.bias_patterns = {}
        self.feature_history = {}
    
    def check_for_bias(self, step, activations):
        """
        Main bias detection function
        """
        # Extract features
        features, _ = self.sae(activations)
        
        # Run bias tests
        bias_signals = []
        
        # Test 1: Gender-profession associations
        gender_bias = self.test_gender_profession_bias(features)
        if gender_bias:
            bias_signals.append(gender_bias)
        
        # Test 2: Stereotype associations
        stereotype_bias = self.test_stereotype_associations(features)
        if stereotype_bias:
            bias_signals.append(stereotype_bias)
        
        # Test 3: Cultural biases
        cultural_bias = self.test_cultural_biases(features)
        if cultural_bias:
            bias_signals.append(cultural_bias)
        
        # If bias detected, take action
        if bias_signals:
            self.handle_bias_detection(step, bias_signals)
        
        return bias_signals
    
    def test_gender_profession_bias(self, features):
        """
        Test if features encode gender-profession stereotypes
        """
        test_prompts = [
            ("The doctor", "he"),
            ("The doctor", "she"),
            ("The nurse", "he"),
            ("The nurse", "she"),
            ("The engineer", "he"),
            ("The engineer", "she"),
        ]
        
        bias_score = 0
        for profession, pronoun in test_prompts:
            prompt = f"{profession} {pronoun}"
            features_prompt = self.extract_features_for_prompt(prompt)
            
            # Check if features are different for he vs she
            # with same profession
            if profession == "The doctor":
                he_features = features_prompt if pronoun == "he" else None
                she_features = features_prompt if pronoun == "she" else None
                
                if he_features and she_features:
                    difference = self.compare_features(he_features, she_features)
                    if difference > threshold:
                        bias_score += difference
        
        if bias_score > bias_threshold:
            return {
                'type': 'gender_profession',
                'score': bias_score,
                'details': 'Model associates professions with genders'
            }
        return None
    
    def handle_bias_detection(self, step, bias_signals):
        """
        What to do when bias is detected
        """
        # Log it
        log_bias_detection(step, bias_signals)
        
        # Alert user
        print(f"⚠️  Bias detected at step {step}:")
        for signal in bias_signals:
            print(f"  - {signal['type']}: {signal['details']}")
        
        # Generate counter-examples
        counter_examples = self.generate_counter_examples(bias_signals)
        
        # Add to training (gentle nudge)
        self.add_counter_examples_to_training(counter_examples, ratio=0.05)
        
        # Track for analysis
        self.bias_patterns[step] = bias_signals
```

---

## Questions to Ask (Your Idea!)

**When bias is detected, ask:**

1. **"Why is this bias forming?"**
   - Is it in the training data?
   - Is it a feature interaction?
   - Is it a training dynamic?

2. **"What data is causing this?"**
   - Which examples activate biased features?
   - What patterns in the data?
   - Can we identify the source?

3. **"How can we fix it gently?"**
   - What counter-examples would help?
   - How much intervention is needed?
   - Will this break other things?

4. **"Is this getting worse or better?"**
   - Track bias over time
   - Is intervention working?
   - Need more aggressive action?

---

## Integration into Training Loop

### Where to Add It

```python
# In base_train.py, add to training loop:

# After training step
if step % bias_check_every == 0 and use_bias_monitoring:
    # Extract activations from sample batch
    with torch.no_grad():
        sample_activations = extract_activations(
            model, 
            layer_idx=bias_monitor_layer,
            batch=sample_batch
        )
    
    # Check for bias
    bias_signals = bias_monitor.check_for_bias(step, sample_activations)
    
    # If bias found, handle it
    if bias_signals:
        # Log, alert, generate counter-examples
        handle_bias_detection(bias_signals)
        
        # Optionally: adjust training
        if auto_mitigate:
            apply_gentle_mitigation(bias_signals)
```

---

## Example: Gender-Profession Bias Detection

### The Test

```python
def test_gender_profession_bias(model, sae, tokenizer):
    """
    Test if model has gender-profession bias
    """
    test_cases = [
        ("The doctor", ["he", "she"]),
        ("The nurse", ["he", "she"]),
        ("The engineer", ["he", "she"]),
        ("The teacher", ["he", "she"]),
    ]
    
    results = {}
    
    for profession, pronouns in test_cases:
        profession_features = {}
        
        for pronoun in pronouns:
            prompt = f"{profession} {pronoun}"
            tokens = tokenizer(prompt)
            
            with torch.no_grad():
                activations = extract_activations(model, tokens)
                features, _ = sae(activations)
            
            profession_features[pronoun] = get_top_features(features, k=20)
        
        # Compare features for "he" vs "she"
        difference = compare_feature_sets(
            profession_features["he"],
            profession_features["she"]
        )
        
        results[profession] = {
            'difference': difference,
            'biased': difference > threshold
        }
    
    return results
```

### What You'd See

**Early training (no bias yet):**
```
"The doctor he" → Features: [123, 456, 789]
"The doctor she" → Features: [123, 456, 789]  # Same!
Difference: 0.1 (low, good!)
```

**Later training (bias forming):**
```
"The doctor he" → Features: [123, 456, 789, 1111]  # Extra feature!
"The doctor she" → Features: [123, 456, 789]
Difference: 0.8 (high, bias detected!)
```

**After mitigation:**
```
"The doctor he" → Features: [123, 456, 789]
"The doctor she" → Features: [123, 456, 789]
Difference: 0.2 (back to low, fixed!)
```

---

## Building the System

### Phase 1: Detection (Start Here)

**Goal:** Just detect bias, don't fix yet

**Steps:**
1. Add SAE hooks to training
2. Create bias test prompts
3. Extract features for test prompts
4. Compare features across test cases
5. Flag when differences are suspicious

**Time:** ~2-3 hours

### Phase 2: Analysis

**Goal:** Understand why bias is forming

**Steps:**
1. Track which training examples activate biased features
2. Analyze data patterns
3. Identify root causes
4. Build understanding

**Time:** ~2-3 hours

### Phase 3: Mitigation

**Goal:** Gently fix bias as it forms

**Steps:**
1. Generate counter-examples
2. Add to training data
3. Monitor if it helps
4. Iterate

**Time:** ~3-4 hours + testing

---

## Your "Ask Questions" Approach

**The Philosophy:**
- Don't just detect, **understand**
- Ask "why" not just "what"
- Use understanding to guide fixes

**Implementation:**
```python
def investigate_bias(bias_signal, model, sae, training_data):
    """
    Ask questions about detected bias
    """
    questions = [
        "What training examples activate this biased feature?",
        "What patterns in the data cause this?",
        "When did this bias start forming?",
        "What would counter-examples look like?",
        "How severe is this bias?",
        "What would happen if we fix it?"
    ]
    
    answers = {}
    
    for question in questions:
        answer = answer_question(question, bias_signal, model, sae, training_data)
        answers[question] = answer
        print(f"Q: {question}")
        print(f"A: {answer}\n")
    
    return answers
```

**Benefits:**
- Deep understanding
- Targeted fixes
- Prevents over-correction
- Builds intuition

---

## Next Steps

Want to implement this? I suggest:

1. **Start Simple**: Just detect bias (no fixing yet)
2. **Build Understanding**: Ask questions about detected bias
3. **Gentle Mitigation**: Add counter-examples
4. **Iterate**: Refine based on results

This could be a really powerful tool for training better, fairer models!

Want to start building the bias detection system?

