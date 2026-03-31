# Dataset Analysis for Next Training Run
**Date:** 2025-12-30  
**Current Training Data:** 1167 parquet files  
**Goals:** Physics, Linguistics, Machine Learning, Raspberry Pi/RGB data

---

## 📊 Dataset Recommendations

### ✅ **HIGHLY RECOMMENDED**

#### 1. **HuggingFaceFW/fineweb-edu** ⭐⭐⭐⭐⭐
**Status:** You mentioned you might already have this downloaded

**Why it's perfect:**
- **1.3 trillion tokens** of high-quality educational content
- Filtered from CommonCrawl for educational value
- **Directly addresses your goals:**
  - Physics content (educational physics)
  - Linguistics (language learning, grammar)
  - Machine learning (educational ML content)
- Already structured in Parquet format
- Enhances performance on MMLU, ARC, OpenBookQA (which you're already evaluating)

**Recommendation:** 
- If you have it: **Use it!** It's excellent foundational data
- If not: **Download it** - it's one of the best educational datasets available
- Size: Can download subsets (16-32 shards recommended for ~1.6-3GB)

**How to check if you have it:**
```bash
ls -lh .cache-nanochat/base_data/*fineweb* 2>/dev/null
# or
find .cache-nanochat -name "*fineweb*" -o -name "*edu*"
```

---

#### 2. **IUTVanguard/PhysicsEval** ⭐⭐⭐⭐⭐
**Why it's perfect:**
- **Directly addresses your physics goal**
- Physics evaluation dataset with questions and answers
- Likely includes reasoning and explanations
- Structured format for training

**Recommendation:** **Add this** - it's exactly what you need for physics

**Considerations:**
- Check if it's evaluation-only or has training data
- May need conversion to parquet format
- Could be used for both training and evaluation

---

#### 3. **gallen881/arxiv-physics** ⭐⭐⭐⭐
**Why it's good:**
- **ArXiv physics papers** - real scientific literature
- High-quality, peer-reviewed content
- Covers all physics subfields
- Good for advanced physics understanding

**Recommendation:** **Add this** - complements PhysicsEval with deeper content

**Considerations:**
- May be large (ArXiv has many papers)
- More technical/advanced than PhysicsEval
- May need preprocessing (extract text from PDFs/LaTeX)
- Good for building deep physics knowledge

---

#### 4. **TuringEnterprises/Turing-Open-Reasoning** ⭐⭐⭐⭐
**Status:** You already have a script for this! (`scripts/add_turing_reasoning_dataset.py`)

**Why it's good:**
- **Open-domain reasoning** across multiple subjects
- Includes: chemistry, physics, mathematics, biology, code
- Questions and answers with reasoning
- **Addresses your benchmark weaknesses:**
  - Complex reasoning (you scored low on CommonsenseQA)
  - Multi-step reasoning
  - Formal logic

**Recommendation:** **Use your existing script** to add this

**How to add:**
```bash
python -m scripts.add_turing_reasoning_dataset
```

---

### ⚠️ **CONSIDER CAREFULLY**

#### 5. **HuggingFaceTB/finemath** ⭐⭐⭐
**Why it might be useful:**
- Math-focused dataset
- Could help with mathematical reasoning
- Your benchmarks show 0% on GSM8K (math problems)

**Why to be cautious:**
- You already have Turing-Open-Reasoning (includes math)
- FineWeb-Edu likely has math content
- May be redundant

**Recommendation:** 
- **Check if FineWeb-Edu has sufficient math** first
- If math performance is still low after adding FineWeb-Edu, **then add this**
- Don't add everything at once - see what works first

---

#### 6. **aps/super_glue** ⭐⭐
**Why it might be useful:**
- Collection of NLP tasks
- Could help with reading comprehension (you scored 0.80% on SQuAD)

**Why to be cautious:**
- **This is a benchmark dataset**, not training data
- Using benchmark data for training can cause overfitting
- Better to use it for evaluation only

**Recommendation:** **Don't use for training** - use for evaluation only

**Alternative:** Look for training versions of these tasks, or use FineWeb-Edu which likely has similar content

---

#### 7. **google/frames-benchmark** ⭐⭐
**Why it might be useful:**
- Structured data/reasoning
- Could help with formal logic

**Why to be cautious:**
- **This is a benchmark**, not training data
- May be too specialized
- Your benchmark weaknesses are more general (reading comprehension, complex reasoning)

**Recommendation:** **Skip for now** - focus on foundational data first

---

## 🎯 **PRIORITY RECOMMENDATIONS**

### **Phase 1: Foundation (Do First)**
1. ✅ **FineWeb-Edu** - If you have it, use it. If not, download 16-32 shards
2. ✅ **Turing-Open-Reasoning** - Use your existing script to add this
3. ✅ **PhysicsEval** - Add for physics-specific content

### **Phase 2: Specialized (Add After Phase 1)**
4. ✅ **ArXiv Physics** - Add for deeper physics knowledge
5. ⚠️ **FineMath** - Only if math performance is still low

### **Phase 3: Custom Data (Your Unique Content)**
6. ✅ **Raspberry Pi/RGB light data** - Your custom project data
7. ✅ **Linguistic data** - Your curated linguistic content
8. ✅ **Machine learning content** - Your ML educational materials

---

## 📋 **IMPLEMENTATION PLAN**

### **Step 1: Check What You Have**
```bash
# Check for FineWeb-Edu
find .cache-nanochat -name "*fineweb*" -o -name "*edu*"

# Check current data
ls -lh .cache-nanochat/base_data/*.parquet | wc -l
```

### **Step 2: Add High-Priority Datasets**
```bash
# Add Turing-Open-Reasoning (you have a script!)
python -m scripts.add_turing_reasoning_dataset

# Add PhysicsEval (need to create script or use add_books_to_training.py)
# Download from HuggingFace and convert to parquet

# Add ArXiv Physics (similar process)
```

### **Step 3: Add Your Custom Data**
```bash
# Raspberry Pi/RGB data
python scripts/add_books_to_training.py --book your_raspberry_pi_data.txt

# Linguistic data
python scripts/add_books_to_training.py --book your_linguistics_data.txt

# Machine learning content
python scripts/add_books_to_training.py --book your_ml_content.txt
```

---

## 🔍 **DATASET DETAILS**

### **FineWeb-Edu**
- **Size:** 1.3 trillion tokens (can download subsets)
- **Format:** Parquet files
- **Content:** Educational web pages
- **Best for:** General knowledge, educational content, diverse topics
- **Download:** `python -m nanochat.dataset -n 16` (for 16 shards)

### **Turing-Open-Reasoning**
- **Size:** Varies by subset
- **Format:** JSON (needs conversion to parquet)
- **Content:** Open-domain reasoning questions
- **Best for:** Complex reasoning, multi-step problems
- **Add:** Use `scripts/add_turing_reasoning_dataset.py`

### **PhysicsEval**
- **Size:** Check HuggingFace for details
- **Format:** Likely JSON or CSV
- **Content:** Physics questions and answers
- **Best for:** Physics-specific knowledge
- **Add:** Download and convert to parquet

### **ArXiv Physics**
- **Size:** Large (many papers)
- **Format:** Likely LaTeX/PDF (needs extraction)
- **Content:** Physics research papers
- **Best for:** Advanced physics understanding
- **Add:** Download, extract text, convert to parquet

---

## 💡 **KEY INSIGHTS**

### **What Your Benchmarks Show You Need:**
1. **Reading Comprehension** (SQuAD: 0.80%) → FineWeb-Edu helps
2. **Complex Reasoning** (CommonsenseQA: 20.40%) → Turing-Open-Reasoning helps
3. **Formal Logic** (BigBench Repeat Copy Logic: 0.00%) → Turing-Open-Reasoning helps
4. **Physics Knowledge** (ARC Easy: 50.80% is good, but can improve) → PhysicsEval + ArXiv Physics

### **What You're Already Good At:**
- Practical actions (PIQA: 60.20%)
- Simple causal reasoning (COPA: 59.00%)
- Coreference (Winograd: 56.41%)

### **Strategy:**
- **Build on strengths** while addressing weaknesses
- **Add diverse, high-quality data** (FineWeb-Edu, Turing-Open-Reasoning)
- **Add specialized data** for your goals (Physics, Linguistics, ML)
- **Add unique data** (Raspberry Pi/RGB) for your specific use case

---

## ✅ **FINAL RECOMMENDATIONS**

### **Must Add:**
1. ✅ **FineWeb-Edu** (if not already have)
2. ✅ **Turing-Open-Reasoning** (use existing script)
3. ✅ **PhysicsEval** (for physics goal)
4. ✅ **ArXiv Physics** (for deeper physics)

### **Maybe Add:**
5. ⚠️ **FineMath** (only if math still low after FineWeb-Edu)

### **Don't Add:**
6. ❌ **SuperGLUE** (benchmark, not training data)
7. ❌ **Frames Benchmark** (benchmark, not training data)

### **Your Custom Data:**
8. ✅ **Raspberry Pi/RGB data** (your unique content)
9. ✅ **Linguistic data** (your curated content)
10. ✅ **Machine learning content** (your ML materials)

---

**Next Steps:**
1. Check if you have FineWeb-Edu
2. Run the Turing-Open-Reasoning script
3. Download and add PhysicsEval
4. Prepare your custom data (Raspberry Pi, Linguistics, ML)
5. Start next training run with enriched dataset!

