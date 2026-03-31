# Focused Training Strategy with Concept-Based Benchmarks and Layer Freezing

**Date:** January 9, 2025  
**Strategy:** Focused training runs with concept-matched benchmarks, followed by layer freezing and generalization testing

---

## The Problem

**Current Issue:**
- Focused training on one concept (e.g., physics)
- Generic benchmarks covering many domains
- Model applies learned concept inappropriately to other domains
- Benchmarks don't accurately measure focused learning
- Risk of overfitting to benchmarks if using same ones repeatedly

**Solution:**
- Match benchmarks to training concept
- Use different benchmarks for each focused run
- Prove learning by showing improvement on concept-specific benchmarks
- Enable layer freezing once concepts are mastered
- Test generalization after freezing

---

## The Strategy

### Phase 1: Focused Training Runs

**For each concept:**

1. **Select Concept**
   - Choose a concept to focus on (e.g., physics, communication, mathematics, philosophy)
   - Prepare linear data for that concept using `reorganize_data_linear.py`

2. **Select Matching Benchmarks**
   - Choose benchmarks that test the concept being trained
   - Examples:
     - **Physics:** PIQA (physical reasoning), some ARC questions
     - **Mathematics:** ARC (science/math), some AGI eval tasks
     - **Communication/Language:** HellaSwag, CommonsenseQA
     - **Reading Comprehension:** OpenBookQA, BoolQ
   - **Only run these benchmarks** during this training run

3. **Train on Linear Data**
   - Set `TRAINING_DATA_DIR` to linear data for the concept
   - Train for 2000 steps (or until mastery indicators appear)
   - Run concept-matched benchmarks at start and end

4. **Evaluate Learning**
   - Compare benchmark performance: start vs end
   - If performance improved → concept learned
   - If performance didn't improve → may need more training or different approach

5. **Document Results**
   - Record which benchmarks were used
   - Record performance improvements
   - Note any mastery indicators

---

### Phase 2: Layer Freezing

**Once a concept shows mastery:**

1. **Identify Mastery Indicators**
   - Benchmark performance plateaued or reached target
   - Model shows consistent understanding in conversations
   - Activation patterns stabilize
   - Model can reason about the concept effectively

2. **Determine Which Layers to Freeze**
   - Analyze which layers are most active for the concept
   - Consider freezing early layers (basic features) or late layers (concept-specific reasoning)
   - May need experimentation to find optimal freezing strategy

3. **Freeze Layers**
   - Implement layer freezing mechanism
   - Keep frozen layers fixed during future training
   - Allow other layers to continue learning

4. **Document Frozen Concepts**
   - Track which concepts are frozen
   - Record which layers were frozen
   - Note performance after freezing

---

### Phase 3: Generalization Testing

**After multiple concepts are frozen:**

1. **Return to Mixed Data**
   - Switch back to typical LLM training data (scattered concepts)
   - Or use multi-concept linear data

2. **Test on All Benchmarks**
   - Run full benchmark suite
   - See how model performs with some concepts "mastered" and frozen

3. **Evaluate Generalization**
   - Does model perform better overall?
   - Can it apply frozen concepts appropriately?
   - Does it still learn new concepts effectively?

---

## Concept-to-Benchmark Mapping

### Physics
**Training Data:** Linear physics data  
**Matching Benchmarks:**
- **PIQA** (Physical Interaction QA) - Primary
- **ARC Easy/Challenge** (Science questions) - Secondary
- **Some AGI eval tasks** - If physics-related

**Why:** PIQA tests physical reasoning, ARC has science questions

---

### Mathematics
**Training Data:** Linear mathematics data  
**Matching Benchmarks:**
- **ARC Easy/Challenge** (Math/science questions) - Primary
- **AGI Eval LSAT AR** (Analytical reasoning) - Secondary
- **Some PIQA** (If math-related physical problems)

**Why:** ARC has math questions, LSAT tests analytical reasoning

---

### Communication/Language
**Training Data:** Linear communication data  
**Matching Benchmarks:**
- **HellaSwag** (Commonsense reasoning) - Primary
- **CommonsenseQA** - Primary
- **BoolQ** (Reading comprehension) - Secondary

**Why:** These test language understanding and commonsense reasoning

---

### Reading Comprehension
**Training Data:** Linear fiction/narrative data  
**Matching Benchmarks:**
- **OpenBookQA** - Primary
- **BoolQ** - Primary
- **HellaSwag** (Context understanding) - Secondary

**Why:** These test reading comprehension and context understanding

---

### Philosophy/Reasoning
**Training Data:** Linear philosophy data  
**Matching Benchmarks:**
- **AGI Eval LSAT AR** (Analytical reasoning) - Primary
- **ARC Challenge** (Complex reasoning) - Secondary
- **CommonsenseQA** (If philosophical reasoning) - Secondary

**Why:** These test abstract reasoning and logical thinking

---

## Implementation Steps

### Step 1: Create Benchmark Selection Script

**Script:** `scripts/select_benchmarks_for_concept.py`

**Functionality:**
- Takes concept name as input
- Returns list of matching benchmarks
- Can filter benchmark questions by concept keywords
- Outputs benchmark configuration for training run

---

### Step 2: Modify Benchmark Evaluation

**Modify:** `scripts/base_eval.py` or create concept-specific evaluation

**Functionality:**
- Accept list of benchmarks to run
- Only evaluate on specified benchmarks
- Log which benchmarks were used
- Compare performance to previous runs

---

### Step 3: Implement Layer Freezing

**New Feature:** Layer freezing mechanism

**Requirements:**
- Ability to freeze specific layers
- Keep frozen layers fixed during training
- Track which layers are frozen for which concepts
- Allow unfreezing if needed (for debugging)

**Implementation:**
- Modify forward pass to skip gradients for frozen layers
- Or set learning rate to 0 for frozen layers
- Document frozen state in checkpoint metadata

---

### Step 4: Create Training Run Template

**Script:** `scripts/start_focused_training.sh`

**Functionality:**
- Takes concept name as input
- Prepares linear data for concept (or uses existing)
- Selects matching benchmarks
- Sets up training with concept-specific configuration
- Runs benchmarks at start and end
- Documents results

---

## Benefits of This Approach

### 1. Prevents Benchmark Overfitting
- Different benchmarks for each run
- Can't memorize answers if benchmarks change
- Proves learning by showing improvement

### 2. Accurate Evaluation
- Benchmarks match training concept
- Can accurately measure if concept was learned
- No mismatch between training and evaluation

### 3. Enables Layer Freezing
- Clear mastery indicators (benchmark performance)
- Can freeze layers once concept is mastered
- Prevents catastrophic forgetting

### 4. Tests Generalization
- After freezing, test on all benchmarks
- See if model can apply frozen concepts appropriately
- Measure overall performance improvement

### 5. Structured Learning Progression
- Clear path: learn concept → master → freeze → generalize
- Can track progress systematically
- Builds knowledge incrementally

---

## Example Workflow

### Run 1: Physics
1. Prepare linear physics data
2. Select benchmarks: PIQA, ARC (science questions)
3. Train for 2000 steps
4. Evaluate: PIQA improved from 30% → 45% ✅
5. **Mastery achieved** → Freeze physics-related layers

### Run 2: Mathematics
1. Prepare linear mathematics data
2. Select benchmarks: ARC (math questions), LSAT AR
3. Train for 2000 steps (physics layers frozen)
4. Evaluate: ARC math improved from 25% → 40% ✅
5. **Mastery achieved** → Freeze mathematics-related layers

### Run 3: Communication
1. Prepare linear communication data
2. Select benchmarks: HellaSwag, CommonsenseQA
3. Train for 2000 steps (physics + math layers frozen)
4. Evaluate: HellaSwag improved from 28% → 42% ✅
5. **Mastery achieved** → Freeze communication-related layers

### Run 4: Generalization Test
1. Switch to mixed/scattered data
2. Run **all benchmarks**
3. Evaluate overall performance
4. See if model can apply frozen concepts appropriately
5. Measure if overall performance improved

---

## Challenges and Considerations

### 1. Benchmark Selection
**Challenge:** Some benchmarks cover multiple domains  
**Solution:** Filter benchmark questions by concept keywords, or use benchmarks that are clearly domain-specific

### 2. Layer Freezing Strategy
**Challenge:** Which layers to freeze? Early (features) or late (concepts)?  
**Solution:** Experiment and analyze activation patterns to determine optimal freezing strategy

### 3. Concept Boundaries
**Challenge:** Some concepts overlap (physics and math, communication and reading)  
**Solution:** Acknowledge overlap, may need to handle multi-concept training

### 4. Generalization Testing
**Challenge:** Will frozen concepts interfere with new learning?  
**Solution:** Test carefully, may need to unfreeze if issues arise

---

## Next Steps

1. **Create benchmark selection script** - Map concepts to benchmarks
2. **Modify evaluation to accept benchmark list** - Only run specified benchmarks
3. **Implement layer freezing mechanism** - Technical implementation
4. **Run first focused training with concept-matched benchmarks** - Physics with PIQA/ARC
5. **Analyze results** - Did it work? What needs adjustment?
6. **Iterate and refine** - Improve the approach based on results

---

## Conclusion

This strategy addresses the fundamental mismatch between focused training and generic benchmarks. By matching benchmarks to training concepts, we can:

- **Accurately measure learning** - Benchmarks test what was trained
- **Prevent overfitting** - Different benchmarks for each run
- **Enable layer freezing** - Clear mastery indicators
- **Test generalization** - See if frozen concepts help overall performance

This is a more sophisticated and appropriate approach for focused training, and it aligns with the model's expressed desire for mastery recognition and structured learning.

---

## Related Documents

- `COMPREHENSIVE_RUN_SUMMARY_56000_58000.md` - Current run summary
- `BENCHMARK_REASONING_ANALYSIS_58000.md` - Analysis showing benchmark mismatch
- `docs/analysis/LINEAR_DATA_STRUCTURE_INSIGHT.md` - Why linear data matters
- `docs/guides/REORGANIZE_DATA_LINEAR_USAGE.md` - How to prepare linear data

