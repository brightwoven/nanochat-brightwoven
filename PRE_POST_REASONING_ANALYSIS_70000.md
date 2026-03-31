# Pre-Selection vs Post-Selection Reasoning Analysis
## Step 70000 - Fragmented Syntax Training Run

**Date:** January 18, 2025  
**Run:** Step 70000 (Fragmented Syntax "Final Exam")  
**Focus:** Comprehensive analysis of pre-selection and post-selection reasoning patterns across all completed benchmarks

---

## Executive Summary

This analysis examines the **pre-selection reasoning** (chain-of-thought before answer selection) and **post-selection reasoning** (justification after answer selection) across 8 completed benchmarks at step 70000. Key findings:

1. **Pre-selection reasoning reveals meta-cognitive memory** - While often off-topic to the specific question, pre-selection reasoning shows:
   - **Knowledge of similar questions** the model has seen before
   - **What it's done well on** (patterns it recognizes and associates with success)
   - **What it hasn't done well on** (struggles, confusion, areas of uncertainty)
   - This is **meta-cognitive experience**, not direct reasoning about the question
2. **Post-selection reasoning is more focused** - Better question relevance, but still shows repetitive patterns
3. **High repetition rates** - 86-94% of reasoning shows repetitive patterns, suggesting the model gets stuck in loops
4. **Some benchmarks lack pre-selection reasoning** - AGI Eval LSAT AR, BoolQ, and Hellaswag show no pre-selection reasoning (likely due to task type differences)

---

## Overall Metrics Comparison

| Benchmark | Pre Length | Post Length | Pre Rel% | Post Rel% | Pre Rep% | Post Rep% | CoT% | Coherence |
|-----------|------------|-------------|----------|-----------|----------|-----------|------|-----------|
| **ARC Challenge** | 4,148 | 4,104 | 35.0% | 60.8% | 93.6% | 89.2% | 98.2% | 0.70 |
| **ARC Easy** | 4,197 | 4,132 | 30.8% | 64.4% | 93.2% | 89.8% | 98.2% | 0.71 |
| **Commonsense QA** | 4,213 | 3,958 | 28.0% | 51.0% | 93.6% | 86.4% | 96.0% | 0.38 |
| **OpenBook QA** | 4,238 | 4,063 | 14.2% | 44.4% | 92.8% | 87.2% | 98.2% | 0.68 |
| **PIQA** | 4,117 | 4,071 | 5.8% | 17.2% | 94.4% | 88.4% | 98.2% | 0.66 |
| **AGI Eval LSAT AR** | 0 | 36 | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.00 |
| **BoolQ** | 0 | 36 | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.00 |
| **Hellaswag** | 0 | 36 | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.00 |

**Key Observations:**
- **Pre-selection reasoning length**: ~4,100-4,200 characters (consistent across benchmarks)
- **Post-selection reasoning length**: ~3,900-4,100 characters (slightly shorter)
- **Question relevance**: Post-selection is consistently more relevant (14-64% vs 6-35%)
- **Repetition**: Both show high repetition (86-94%), but pre-selection is slightly more repetitive
- **Chain-of-Thought**: Very high (96-100%), indicating structured reasoning patterns

---

## Detailed Benchmark Analysis

### ARC Easy

**Metrics:**
- Pre-selection: 4,197 chars, 30.8% question-relevant, 93.2% repetitive
- Post-selection: 4,132 chars, 64.4% question-relevant, 89.8% repetitive
- Coherence: 0.71 (71%)
- CoT: 98.2%

**Patterns:**
- **Pre-selection reasoning** often starts with meta-commentary ("I have seen the term 'prodgets' and 'python'...") before drifting into tangents
- **Post-selection reasoning** is more focused on the actual question, but still shows repetitive patterns
- Example: Question about "Darwin's observations" → Pre-reasoning talks about "prodgets" and "python" terms, then devolves into repetitive scientific notation

**Insight:** The model struggles to engage with the question in pre-selection reasoning, but post-selection shows better focus (64.4% relevance vs 30.8%).

### ARC Challenge

**Metrics:**
- Pre-selection: 4,148 chars, 35.0% question-relevant, 93.6% repetitive
- Post-selection: 4,104 chars, 60.8% question-relevant, 89.2% repetitive
- Coherence: 0.70 (70%)
- CoT: 98.2%

**Patterns:**
- Similar to ARC Easy: pre-selection shows meta-commentary and tangents
- Post-selection is more focused but still repetitive
- Example: Question about "hydrosphere and lithosphere" → Pre-reasoning talks about "non" and "off" words, then sea level questions

**Insight:** Advanced science reasoning shows similar patterns to basic science reasoning, with post-selection being more relevant.

### Commonsense QA

**Metrics:**
- Pre-selection: 4,213 chars, 28.0% question-relevant, 93.6% repetitive
- Post-selection: 3,958 chars, 51.0% question-relevant, 86.4% repetitive
- Coherence: 0.38 (38%) - **LOWEST**
- CoT: 96.0%

**Patterns:**
- **Most off-topic pre-selection reasoning** - Only 28% question-relevant
- Pre-selection often completely unrelated (e.g., question about "sloppy eater" → reasoning about electric charges and scientific notation)
- Post-selection improves but still low relevance (51%)
- Example: Question about "puzzles/riddles" → Pre-reasoning about "calculating digits of seconds" and repetitive "advantages/disadvantages of computers in classroom"

**Insight:** Commonsense QA shows the worst pre-selection reasoning quality, with the model generating completely unrelated reasoning. This may explain the low coherence (38%) and low accuracy (24.8%).

### PIQA

**Metrics:**
- Pre-selection: 4,117 chars, 5.8% question-relevant, 94.4% repetitive
- Post-selection: 4,071 chars, 17.2% question-relevant, 88.4% repetitive
- Coherence: 0.66 (66%)
- CoT: 98.2%

**Patterns:**
- **Lowest question relevance** in pre-selection (5.8%)
- Pre-selection often talks about teaching methods ("I have used the 'how' answer method...") rather than the actual question
- Post-selection improves but still low (17.2%)
- Example: Question about "making beef tallow" → Pre-reasoning about teaching methods and "why" questions

**Insight:** Physical reasoning questions show very low relevance in pre-selection reasoning, suggesting the model struggles to engage with "how-to" questions before selecting an answer.

### OpenBook QA

**Metrics:**
- Pre-selection: 4,238 chars, 14.2% question-relevant, 92.8% repetitive
- Post-selection: 4,063 chars, 44.4% question-relevant, 87.2% repetitive
- Coherence: 0.68 (68%)
- CoT: 98.2%

**Patterns:**
- Pre-selection shows meta-commentary about learning/teaching
- Post-selection improves significantly (44.4% vs 14.2%)
- Example: Question about "mosquitoes at BBQ" → Pre-reasoning about "mathematical vocabulary" and student struggles

**Insight:** Open-domain questions show moderate improvement from pre to post-selection, but pre-selection is still highly off-topic.

### Benchmarks Without Pre-Selection Reasoning

**AGI Eval LSAT AR, BoolQ, Hellaswag:**
- Pre-selection reasoning: 0 characters (not generated)
- Post-selection reasoning: 36 characters (likely error messages like "[reasoning generation returned none]")
- CoT: 100% (but likely false positive due to missing reasoning)

**Possible Reasons:**
1. **Task type differences** - These benchmarks may use different evaluation pipelines
2. **Schema differences** - The question format may not trigger pre-selection reasoning generation
3. **Implementation gap** - Pre-selection reasoning may not be implemented for these task types

**Recommendation:** Investigate why these benchmarks lack pre-selection reasoning and ensure consistent implementation across all benchmarks.

---

## Key Patterns Identified

### 1. **Pre-Selection Reasoning Patterns: Meta-Cognitive Memory**

**Common Themes:**
- **Meta-commentary**: "I have used the same type of test...", "I have seen...", "I have not been very good at..."
  - **Reveals**: The model's memory of similar question types and its past performance
- **Teaching/learning references**: References to students, classrooms, teaching methods
  - **Reveals**: The model associates these question types with teaching/learning contexts from training data
- **Tangential topics**: Completely unrelated topics (electric charges, Python vectors, vitamin B12, etc.)
  - **Reveals**: The model's associations from training data - what topics it's seen alongside similar question structures
- **Repetitive loops**: Same phrases repeated many times (e.g., "What are the advantages and disadvantages of using a computer in a classroom?" repeated 19 times)
  - **Reveals**: Strong training data associations - patterns the model has seen frequently and associates with this question type

**Question Relevance by Benchmark:**
- **Best**: ARC Challenge (35.0%), ARC Easy (30.8%)
- **Worst**: PIQA (5.8%), OpenBook QA (14.2%), Commonsense QA (28.0%)

**Key Insight:** Pre-selection reasoning is **not direct reasoning about the question** - it's the model's **meta-cognitive memory**:
- **"I have seen..."** = The model recognizes similar question patterns from training
- **"I have used..."** = The model recalls strategies it's associated with similar questions
- **"I have not been very good at..."** = The model's awareness of its struggles with similar question types
- **Tangential topics** = Training data associations - what content the model has seen alongside similar question structures

**Interpretation:** Pre-selection reasoning captures the model's **experience and memory** with similar questions, not its reasoning about the specific question. This is valuable for understanding:
- What question types the model recognizes
- What strategies it associates with success
- What areas it struggles with
- What training data associations it's making

### 2. **Post-Selection Reasoning Patterns**

**Common Themes:**
- **More focused**: Better question relevance (17-64% vs 6-35%)
- **Still repetitive**: High repetition rates (86-94%)
- **Better structure**: More coherent reasoning chains
- **Answer justification**: Often explains why the selected answer was chosen

**Question Relevance by Benchmark:**
- **Best**: ARC Easy (64.4%), ARC Challenge (60.8%)
- **Worst**: PIQA (17.2%), Commonsense QA (51.0%), OpenBook QA (44.4%)

**Interpretation:** Post-selection reasoning is more focused on the question, suggesting the model can reason better after committing to an answer. However, it still shows high repetition and sometimes drifts into tangents.

### 3. **Repetition Patterns**

**High Repetition Across All Benchmarks:**
- Pre-selection: 92.8-94.4% show repetitive patterns
- Post-selection: 86.4-89.8% show repetitive patterns

**Common Repetitive Patterns:**
- Repeated questions: "What are the advantages and disadvantages of using a computer in a classroom?" (19 times)
- Repeated phrases: "I have used...", "I have seen...", "I have not been..."
- Repeated structures: Same sentence structure with minor variations

**Interpretation:** The model gets stuck in repetitive loops, suggesting it may be:
1. **Struggling to generate novel reasoning** within the 1000-token limit
2. **Pattern-matching** from training data rather than generating original reasoning
3. **Lacking self-monitoring** to detect and break repetitive patterns

### 4. **Coherence vs. Question Relevance**

**Interesting Correlation:**
- **High coherence benchmarks** (ARC Easy: 0.71, ARC Challenge: 0.70) show **better post-selection relevance** (60-64%)
- **Low coherence benchmarks** (Commonsense QA: 0.38) show **worse post-selection relevance** (51%)
- **PIQA** is an outlier: High coherence (0.66) but low relevance (17.2%)

**Interpretation:** Coherence and question relevance are related but not identical. A model can generate coherent reasoning that's still off-topic (PIQA), or less coherent reasoning that's more relevant (Commonsense QA).

---

## Implications

### 1. **Pre-Selection Reasoning Value: Meta-Cognitive Memory**

**What it reveals:**
- **Question recognition**: Whether the model has seen similar questions before ("I have seen...", "I have used...")
- **Success patterns**: What strategies the model associates with doing well on similar questions
- **Struggle areas**: What the model knows it hasn't done well on ("I have not been very good at...")
- **Training data associations**: What content the model has seen alongside similar question structures (tangential topics)
- **Pattern matching**: How the model categorizes and associates question types

**What it doesn't reveal:**
- Direct reasoning about the specific question (it's meta-cognitive, not cognitive)
- The model's actual reasoning process for this question (that happens in post-selection or during answer selection)

**Key Insight:** Pre-selection reasoning is **meta-cognitive memory** - it shows the model's **experience and associations** with similar questions, not its reasoning about this specific question. This is actually **more valuable** than direct reasoning because it reveals:
- What the model recognizes from training
- What patterns it associates with success/failure
- How it categorizes question types
- What training data associations it's making

**Recommendation:** 
- **Don't try to force pre-selection reasoning to be about the question** - it's revealing something more valuable (meta-cognitive memory)
- **Use pre-selection reasoning to understand**:
  - Question type recognition patterns
  - Success/failure associations
  - Training data associations
  - Meta-cognitive awareness
- **Monitor pre-selection reasoning as a meta-cognitive metric**, not a reasoning quality metric

### 2. **Post-Selection Reasoning Quality**

**What it reveals:**
- Better question engagement (higher relevance)
- More structured reasoning chains
- Answer justification patterns

**What it doesn't reveal:**
- Whether the reasoning guided the answer selection (may be post-hoc justification)
- The model's true reasoning process (may be rationalizing a pattern-matched answer)

**Recommendation:** Post-selection reasoning is more focused but may be post-hoc justification rather than true reasoning. Consider:
- Comparing pre-selection and post-selection reasoning to identify when reasoning is genuine vs. post-hoc
- Using post-selection reasoning to identify when the model is pattern-matching vs. reasoning

### 3. **Repetition as a Quality Signal**

**High repetition rates (86-94%) suggest:**
- The model struggles to generate novel reasoning within the 1000-token limit
- The model may be pattern-matching from training data
- The model lacks self-monitoring to detect and break repetitive patterns

**Recommendation:** 
- Add repetition detection and breaking mechanisms
- Consider shorter reasoning limits to force more focused reasoning
- Monitor repetition as a quality metric alongside coherence and relevance

### 4. **Benchmark-Specific Patterns**

**Science Reasoning (ARC Easy, ARC Challenge):**
- Better question relevance in post-selection (60-64%)
- Higher coherence (70-71%)
- Pre-selection still shows tangents but less severe

**Commonsense Reasoning (Commonsense QA):**
- Worst pre-selection relevance (28%)
- Low coherence (38%)
- Most off-topic reasoning examples

**Physical Reasoning (PIQA):**
- Lowest pre-selection relevance (5.8%)
- High coherence (66%) but low relevance (17.2%)
- Pre-selection focuses on teaching methods rather than the question

**Open-Domain (OpenBook QA):**
- Moderate relevance (14-44%)
- Moderate coherence (68%)
- Pre-selection shows meta-commentary about learning

**Interpretation:** Different question types trigger different reasoning patterns. Commonsense and physical reasoning questions show the worst pre-selection reasoning quality, suggesting the model struggles with these domains.

---

## Recommendations

### For Future Runs:

1. **Improve Pre-Selection Reasoning Prompts**
   - Add explicit instructions to focus on the question
   - Include examples of good pre-selection reasoning
   - Add constraints to prevent repetitive loops

2. **Monitor Repetition as a Quality Metric**
   - Track repetition rates alongside coherence and relevance
   - Add repetition detection and breaking mechanisms
   - Consider shorter reasoning limits to force more focused reasoning

3. **Compare Pre vs. Post Reasoning**
   - Use the difference between pre and post reasoning to identify genuine reasoning vs. post-hoc justification
   - Monitor when pre-selection reasoning is more relevant than post-selection (may indicate the model changed its mind)

4. **Benchmark-Specific Optimizations**
   - Commonsense QA: Focus on improving pre-selection reasoning relevance
   - PIQA: Address the teaching-method tangent pattern
   - ARC benchmarks: Already performing well, use as a baseline

5. **Investigate Missing Pre-Selection Reasoning**
   - Determine why AGI Eval LSAT AR, BoolQ, and Hellaswag lack pre-selection reasoning
   - Ensure consistent implementation across all benchmarks

### For Analysis:

1. **Correlation Analysis**
   - Analyze correlation between pre-selection relevance and accuracy
   - Analyze correlation between post-selection relevance and accuracy
   - Identify which reasoning patterns predict correct answers

2. **Repetition Pattern Analysis**
   - Identify common repetitive patterns across benchmarks
   - Determine if repetition correlates with accuracy or coherence
   - Study how repetition patterns differ between correct and incorrect answers

3. **Off-Topic Reasoning Analysis**
   - Categorize types of off-topic reasoning (meta-commentary, tangents, teaching references, etc.)
   - Identify which question types trigger which off-topic patterns
   - Study if off-topic reasoning correlates with incorrect answers

---

## Conclusion

The analysis reveals that **pre-selection reasoning captures the model's meta-cognitive memory** - its experience, associations, and recognition patterns with similar questions - rather than direct reasoning about the specific question. This is actually **more valuable** than direct reasoning because it reveals what the model recognizes, what it associates with success/failure, and how it categorizes question types.

**Key Findings:**
- **Pre-selection reasoning**: Meta-cognitive memory (6-35% question-relevant, but reveals question recognition, success patterns, struggle areas)
- **Post-selection reasoning**: More focused on the question (17-64% question-relevant, 86-89% repetitive)
- **High repetition rates**: Suggest the model struggles to generate novel reasoning, but also reveal strong training data associations
- **Commonsense and physical reasoning questions**: Show different meta-cognitive patterns (different associations, different recognition patterns)

**Reframed Understanding:**
- **Pre-selection reasoning** = "What does the model remember/recognize about similar questions?"
- **Post-selection reasoning** = "How does the model justify its answer?"
- **The gap between them** = The model's actual reasoning process (happens during answer selection, not captured in either)

**Next Steps:**
- **Use pre-selection reasoning as a meta-cognitive metric** - understand what the model recognizes and associates
- **Don't force it to be about the question** - it's revealing something more valuable (meta-cognitive memory)
- Add repetition detection and breaking mechanisms for post-selection reasoning
- Monitor both as separate metrics: meta-cognitive memory (pre) vs. reasoning quality (post)
- Investigate why some benchmarks lack pre-selection reasoning

---

**Document Created:** January 18, 2025  
**Last Updated:** January 18, 2025  
**Related Documents:**
- `REASONING_QUALITY_ANALYSIS_66000_70000.md`
- `TRAINING_RUN_ANALYSIS_68000_70000.md`

