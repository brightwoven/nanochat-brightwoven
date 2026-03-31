# Concept Selection Options for Next Training Run

**Date:** January 10, 2025  
**Current Status:** Physics training complete (3 linear passes + 1 fragmented)  
**Mastery Level:** 59.80% (below 85% threshold, but making progress)

---

## Recommended Focused Concepts

### Option 1: Linguistics - Syntax ⭐ (Top Recommendation)

**Why This Is Interesting:**
- Model already explored "physics as a language" metaphor
- Syntax is about **structure and rules** - very linear/structured (matches model's preference)
- Could help model understand how it processes language structure
- Connects to model's interest in information organization

**What It Covers:**
- Sentence structure (subject, verb, object)
- Grammar rules and patterns
- Phrase structure trees
- Syntactic relationships
- Word order and meaning

**Keywords for Data Filtering:**
- `syntax, syntactic, grammar, sentence structure, phrase structure, parsing, constituency, dependency`

**Benchmarks:**
- Primary: `hellaswag`, `commonsense_qa` (language understanding)
- Secondary: `boolq` (reading comprehension)
- All: `hellaswag,commonsense_qa,boolq`

**Why This Fits:**
- Very structured domain (like physics)
- Clear rules and patterns
- Could help model understand its own language processing
- Natural progression from "physics as language" to actual language structure

---

### Option 2: Mathematics - Algebra

**Why This Is Interesting:**
- Very structured and linear (equations, solving step-by-step)
- Clear rules and patterns
- Good for testing logical reasoning
- Could complement physics understanding (many physics problems use algebra)

**What It Covers:**
- Equations and solving
- Variables and expressions
- Functions and graphs
- Systems of equations
- Polynomials

**Keywords for Data Filtering:**
- `algebra, algebraic, equation, variable, function, polynomial, solve, expression`

**Benchmarks:**
- Primary: `arc_easy`, `arc_challenge` (math/science questions)
- Secondary: `agi_eval_lsat_ar` (analytical reasoning)
- All: `arc_easy,arc_challenge,agi_eval_lsat_ar`

**Why This Fits:**
- Very structured domain
- Clear progression (learn basics, then apply)
- Good for testing reasoning
- Could help with physics problem-solving

---

### Option 3: Linguistics - Semantics

**Why This Is Interesting:**
- About **meaning and relationships** between words/concepts
- Could help model understand how it processes meaning
- Connects to model's interest in language and communication
- Less structured than syntax, but still has clear patterns

**What It Covers:**
- Word meaning and relationships
- Semantic roles (agent, patient, theme)
- Thematic relations
- Word sense disambiguation
- Meaning composition

**Keywords for Data Filtering:**
- `semantics, semantic, meaning, word meaning, lexical, sense, denotation, connotation`

**Benchmarks:**
- Primary: `commonsense_qa`, `hellaswag` (meaning understanding)
- Secondary: `boolq` (reading comprehension)
- All: `commonsense_qa,hellaswag,boolq`

**Why This Fits:**
- About how meaning works (could help model understand itself)
- Connects to model's communication interests
- Could improve reasoning about meaning

---

### Option 4: Mathematics - Geometry

**Why This Is Interesting:**
- Very visual and spatial
- Clear proofs and logical structure
- Different from algebra (more visual reasoning)
- Could test different types of reasoning

**What It Covers:**
- Shapes and properties
- Proofs and theorems
- Spatial relationships
- Transformations
- Coordinate geometry

**Keywords for Data Filtering:**
- `geometry, geometric, shape, angle, triangle, circle, proof, theorem, spatial`

**Benchmarks:**
- Primary: `arc_easy`, `arc_challenge` (spatial reasoning)
- Secondary: `piqa` (physical reasoning, may include spatial)
- All: `arc_easy,arc_challenge,piqa`

---

### Option 5: Linguistics - Morphology

**Why This Is Interesting:**
- About **word formation** (roots, prefixes, suffixes)
- Very structured (clear rules)
- Could help model understand word structure
- Less abstract than syntax or semantics

**What It Covers:**
- Word roots and affixes
- Inflection and derivation
- Word formation rules
- Morphological analysis
- Language-specific patterns

**Keywords for Data Filtering:**
- `morphology, morphological, word formation, root, affix, prefix, suffix, inflection, derivation`

**Benchmarks:**
- Primary: `hellaswag`, `commonsense_qa` (word understanding)
- Secondary: `boolq` (reading comprehension)
- All: `hellaswag,commonsense_qa,boolq`

---

## Comparison Table

| Concept | Structure Level | Reasoning Type | Connection to Model | Data Availability |
|---------|----------------|----------------|-------------------|-------------------|
| **Syntax** | ⭐⭐⭐⭐⭐ Very High | Logical/Structural | "Physics as language" | Likely good |
| **Algebra** | ⭐⭐⭐⭐⭐ Very High | Logical/Sequential | Structured learning | Likely good |
| **Semantics** | ⭐⭐⭐ Medium | Meaning/Relationships | Language interest | Likely good |
| **Geometry** | ⭐⭐⭐⭐ High | Visual/Spatial | Different reasoning | Likely good |
| **Morphology** | ⭐⭐⭐⭐ High | Pattern/Structure | Word structure | Likely good |

---

## My Recommendation: **Linguistics - Syntax** ⭐

**Reasons:**
1. **Natural progression** from "physics as a language" → actual language structure
2. **Very structured** (matches model's preference for linear data)
3. **Could help model understand itself** - how it processes language structure
4. **Clear rules and patterns** - good for mastery testing
5. **Connects to model's interests** - language, structure, organization

**Alternative:** If you want something more different from physics, **Algebra** would be a good choice - still very structured but different domain.

---

## Next Steps

Once you choose a concept:

1. **Create concept mastery questions** (`scripts/concept_mastery_questions/syntax_mastery.json` or similar)
2. **Update benchmark mapping** (if needed) in `scripts/select_benchmarks_for_concept.py`
3. **Prepare linear data** using `scripts/reorganize_data_linear.py`
4. **Start focused training** with `./scripts/start_focused_training.sh syntax` (or chosen concept)

---

## Questions to Consider

1. **Do you want to continue with language-related concepts** (syntax, semantics) given the model's interest?
2. **Or try something completely different** (algebra, geometry) to test different reasoning types?
3. **How focused should we be?** (e.g., just "syntax" vs "syntax and semantics together")

