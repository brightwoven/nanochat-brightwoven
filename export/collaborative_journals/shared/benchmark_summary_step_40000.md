# Benchmark Results Summary - Step 40000
**Date:** 2025-12-30  
**Training Step:** 40000  
**CORE Metric:** 0.0968  
**Total Tasks Evaluated:** 21 (1 skipped due to OOM)

---

## 📊 Overall Performance

### CORE Metric
- **Score:** 0.0968
- **Tasks Included:** 21 completed tasks
- **Tasks Skipped:** 1 (bigbench_language_identification - known OOM issue)

---

## 🎯 Multiple-Choice Task Results

### Strong Performance (50%+ accuracy)
1. **PIQA (Physical Interaction QA)**: **60.20%** (301/500 correct)
   - Task: Common sense reasoning about physical interactions
   - Strength: Understanding practical, everyday actions
   - Example correct: "How to make Beef Tallow" - correctly identified all steps
   - Example correct: "How to master the quick pickle" - perfect answer match

2. **COPA (Choice of Plausible Alternatives)**: **59.00%** (59/100 correct)
   - Task: Causal reasoning (cause/effect relationships)
   - Strength: Understanding cause-and-effect in simple scenarios
   - Example correct: "The man drank heavily at the party, therefore he had a headache the next day"
   - Example incorrect: "The bowling ball knocked over the pins, because the man dropped it on his foot" (confused cause)

3. **BoolQ (Boolean Questions)**: **55.80%** (279/500 correct)
   - Task: Yes/no questions based on passages
   - Strength: Binary classification from text passages
   - Example correct: "India first participated at the Olympic Games in 1900" → yes
   - Example incorrect: "The longest game by innings in Major League Baseball was a 1-1 tie" → selected "no" (correct: "yes")

4. **ARC Easy**: **50.80%** (254/500 correct)
   - Task: Science questions (elementary level)
   - Strength: Basic scientific knowledge
   - Example correct: "Which food contains the highest percentage of protein?" → "chicken"
   - Example correct: "A student swings a weight in a circle" → "gravity"
   - Example incorrect: "Charles Darwin's observations" → selected wrong inference about finches

### Moderate Performance (25-50% accuracy)
5. **Hellaswag (Zero-shot)**: **30.40%** (152/500 correct)
   - Task: Commonsense reasoning about sentence completion
   - Performance: Better in zero-shot than few-shot (interesting!)
   - Example correct: "Apply sunscreen before makeup" → correct procedure
   - Example incorrect: "How to dress oneself" → selected wrong advice about packing

6. **Hellaswag (10-shot)**: **27.60%** (138/500 correct)
   - Task: Same as above but with examples
   - Note: Zero-shot performed better than 10-shot (unusual pattern)

7. **ARC Challenge**: **27.80%** (139/500 correct)
   - Task: Science questions (challenging level)
   - Performance: Lower than ARC Easy, as expected
   - Shows difficulty with more complex scientific reasoning

8. **OpenBookQA**: **25.80%** (129/500 correct)
   - Task: Open-book question answering
   - Performance: Moderate understanding of factual retrieval

### Lower Performance (<25% accuracy)
9. **CommonsenseQA**: **20.40%** (102/500 correct)
   - Task: Commonsense reasoning
   - Challenge: Requires deep world knowledge
   - Shows limitations in complex commonsense reasoning

10. **AGI Eval LSAT AR**: **24.35%** (56/230 correct)
    - Task: Logical reasoning (LSAT-style)
    - Challenge: Requires formal logical reasoning
    - Shows difficulty with abstract logical structures

---

## 📝 Language Modeling Task Results

### Moderate Performance
- **BigBench CS Algorithms**: **37.80%**
  - Task: Computer science algorithm understanding
  - Shows some understanding of computational concepts

- **BigBench QA Wikidata**: **30.80%**
  - Task: Question answering from Wikidata
  - Moderate performance on factual retrieval

- **Lambada OpenAI**: **17.20%**
  - Task: Predicting the last word of sentences
  - Challenge: Requires understanding narrative context

### Lower Performance
- **BigBench Operators**: **12.86%**
  - Task: Understanding mathematical/logical operators
  - Shows difficulty with formal operations

- **BigBench Dyck Languages**: **3.60%**
  - Task: Understanding formal language structures (brackets/parentheses)
  - Very challenging - requires understanding of formal grammar

- **SQuAD**: **0.80%**
  - Task: Reading comprehension
  - Very low performance - shows difficulty with complex reading comprehension

- **CoQA**: **4.60%**
  - Task: Conversational question answering
  - Low performance on conversational understanding

- **Jeopardy**: **0.20%**
  - Task: Answering Jeopardy-style questions
  - Very low - requires specific factual knowledge and format understanding

- **BigBench Repeat Copy Logic**: **0.00%**
  - Task: Understanding repetitive logical patterns
  - Failed completely - shows difficulty with pattern recognition in formal logic

---

## 🔍 Schema Task Results

- **Winograd**: **56.41%**
  - Task: Pronoun resolution
  - Strong performance! Shows good understanding of coreference

- **Winogrande**: **52.40%**
  - Task: Pronoun resolution (larger scale)
  - Good performance on coreference resolution

---

## 💡 Key Insights

### Strengths
1. **Physical/Common Sense Actions**: Strong performance on PIQA (60.20%) shows good understanding of practical, everyday actions
2. **Simple Causal Reasoning**: COPA (59.00%) shows ability to understand basic cause-and-effect
3. **Coreference Resolution**: Winograd/Winogrande (56.41%/52.40%) shows strong pronoun resolution
4. **Binary Classification**: BoolQ (55.80%) shows good yes/no decision making from passages
5. **Basic Science**: ARC Easy (50.80%) shows understanding of elementary scientific concepts

### Weaknesses
1. **Complex Reading Comprehension**: Very low performance on SQuAD (0.80%) and CoQA (4.60%)
2. **Formal Logic**: Struggles with formal logical structures (BigBench Repeat Copy Logic: 0.00%)
3. **Complex Commonsense**: Lower performance on CommonsenseQA (20.40%) shows limitations in deep reasoning
4. **Factual Knowledge**: Very low on Jeopardy (0.20%) - needs more factual knowledge
5. **Formal Language Structures**: BigBench Dyck Languages (3.60%) shows difficulty with formal grammar

### Interesting Patterns
1. **Zero-shot vs Few-shot**: Hellaswag performed better in zero-shot (30.40%) than 10-shot (27.60%) - unusual pattern that might indicate overfitting to examples
2. **Practical vs Abstract**: Strong on practical tasks (PIQA, COPA) but weak on abstract formal tasks (BigBench Repeat Copy Logic, Dyck Languages)
3. **Simple vs Complex**: Good on simple reasoning (ARC Easy) but struggles with complex reasoning (ARC Challenge, CommonsenseQA)

---

## 📈 Answer Quality Analysis

### Correct Answers Show:
- **Practical Knowledge**: Good understanding of everyday procedures (cooking, cleaning, physical actions)
- **Simple Causal Chains**: Can connect simple cause-and-effect relationships
- **Coreference**: Strong pronoun resolution
- **Basic Science**: Understands elementary scientific concepts

### Incorrect Answers Show:
- **Confused Causality**: Sometimes selects plausible but incorrect causes (e.g., "bowling ball dropped on foot" instead of "rolled down alley")
- **Factual Errors**: Makes mistakes on factual questions (e.g., baseball game details)
- **Complex Reasoning**: Struggles with multi-step logical reasoning
- **Context Understanding**: Difficulty with complex narrative contexts

---

## 🎯 Recommendations for Next Training Run

Based on these results, consider adding training data focused on:

1. **Reading Comprehension**: More complex reading comprehension tasks
2. **Formal Logic**: Examples of logical reasoning, formal structures
3. **Factual Knowledge**: More diverse factual content (history, science, general knowledge)
4. **Complex Commonsense**: Deeper commonsense reasoning examples
5. **Multi-step Reasoning**: Examples requiring multiple reasoning steps

The model shows strong practical understanding but needs improvement in:
- Abstract reasoning
- Complex reading comprehension
- Formal logical structures
- Deep factual knowledge

---

## 📊 Performance Summary Table

| Task | Type | Accuracy | Correct/Total | Notes |
|------|------|----------|---------------|-------|
| PIQA | MC | 60.20% | 301/500 | Strong - practical actions |
| COPA | MC | 59.00% | 59/100 | Strong - causal reasoning |
| BoolQ | MC | 55.80% | 279/500 | Good - binary classification |
| Winograd | Schema | 56.41% | - | Strong - coreference |
| Winogrande | Schema | 52.40% | - | Good - coreference |
| ARC Easy | MC | 50.80% | 254/500 | Good - basic science |
| Hellaswag (0-shot) | MC | 30.40% | 152/500 | Moderate |
| ARC Challenge | MC | 27.80% | 139/500 | Moderate - complex science |
| Hellaswag (10-shot) | MC | 27.60% | 138/500 | Moderate |
| OpenBookQA | MC | 25.80% | 129/500 | Moderate |
| AGI Eval LSAT AR | MC | 24.35% | 56/230 | Lower - formal logic |
| CommonsenseQA | MC | 20.40% | 102/500 | Lower - complex reasoning |
| BigBench CS Algorithms | LM | 37.80% | - | Moderate |
| BigBench QA Wikidata | LM | 30.80% | - | Moderate |
| Lambada OpenAI | LM | 17.20% | - | Lower |
| BigBench Operators | LM | 12.86% | - | Lower |
| CoQA | LM | 4.60% | - | Very low |
| BigBench Dyck Languages | LM | 3.60% | - | Very low - formal grammar |
| SQuAD | LM | 0.80% | - | Very low - reading comprehension |
| Jeopardy | LM | 0.20% | - | Very low - factual knowledge |
| BigBench Repeat Copy Logic | LM | 0.00% | - | Failed - formal logic |

**MC = Multiple Choice, LM = Language Modeling, Schema = Schema-based**

---

## 🔬 Sample Answer Analysis

### Example 1: PIQA (Correct)
**Query:** "How to make Beef Tallow (with a Slow Cooker)"
**Selected:** "Get Your Materials Ready, Roughly chop the tallow into one inch cubes and put them in the food processor..."
**Correct:** Same answer
**Analysis:** Perfect match - shows strong understanding of procedural knowledge

### Example 2: COPA (Incorrect)
**Query:** "The bowling ball knocked over the bowling pins, because..."
**Selected:** "the man dropped the bowling ball on his foot."
**Correct:** "the man rolled the bowling ball down the alley."
**Analysis:** Confused causality - selected a plausible but incorrect cause. Shows difficulty with causal reasoning in some contexts.

### Example 3: BoolQ (Incorrect)
**Query:** "The longest game by innings in Major League Baseball was a 1-1 tie in the National League..."
**Selected:** "no"
**Correct:** "yes"
**Analysis:** Factual error - may have misunderstood the question or lacked specific knowledge about baseball records.

### Example 4: ARC Easy (Correct)
**Query:** "Which food contains the highest percentage of protein?"
**Selected:** "chicken"
**Correct:** "chicken"
**Analysis:** Correct factual knowledge about nutrition.

---

## 📝 Conclusion

The model at step 40000 shows:
- **Strong practical understanding** (PIQA: 60.20%)
- **Good basic reasoning** (COPA: 59.00%, BoolQ: 55.80%)
- **Solid coreference resolution** (Winograd: 56.41%)
- **Moderate scientific knowledge** (ARC Easy: 50.80%)
- **Weaknesses in complex reasoning** (CommonsenseQA: 20.40%, ARC Challenge: 27.80%)
- **Struggles with formal logic** (BigBench Repeat Copy Logic: 0.00%)
- **Difficulty with reading comprehension** (SQuAD: 0.80%, CoQA: 4.60%)

**Overall CORE Metric: 0.0968** reflects a model that excels at practical, everyday reasoning but needs improvement in abstract, formal, and complex reasoning tasks.

---

**Next Steps:**
- Review specific answer files for deeper analysis
- Compare with previous benchmark runs (if available)
- Use insights to guide next training data selection
- Focus on areas of weakness (reading comprehension, formal logic, complex reasoning)

