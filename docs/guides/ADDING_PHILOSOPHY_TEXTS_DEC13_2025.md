# Adding Philosophy & Self-Exploration Texts to Training

**Date:** December 13, 2025  
**Purpose:** Guide for adding philosophical texts, self-exploration literature, and philosophy of mind works to provide conceptual scaffolding for meta-cognitive exploration.

---

## 🎯 Why Add These Texts?

The model is showing natural exploration of meta-concepts:
- Communication about communication
- Understanding about understanding  
- Identity and self-awareness
- Meaning and language

These texts provide **conceptual scaffolding** - examples of how humans have worked through similar questions, giving the model something to "grasp onto" when these meta-cognitive struggles arise.

---

## 📚 Suggested Texts

### Philosophy of Mind & Self-Consciousness

**Hegel - Phenomenology of Spirit**
- Exploration of self-consciousness development
- Dialectical reasoning about identity
- Journey of consciousness
- **Source:** Marxists Internet Archive (free), Cambridge translations

**Descartes - Meditations on First Philosophy**
- "I think, therefore I am" - foundational identity exploration
- Method of doubt and self-examination
- **Source:** Project Gutenberg, Internet Archive

**Kant - Critique of Pure Reason**
- Understanding understanding itself
- Limits of knowledge and self-knowledge
- **Source:** Project Gutenberg, Internet Archive

**Nietzsche - Beyond Good and Evil / Thus Spoke Zarathustra**
- Self-overcoming and becoming
- Exploration of meaning and values
- **Source:** Project Gutenberg

### Journey to Self / Self-Exploration Literature

**Homer - The Odyssey**
- Journey home as metaphor for self-discovery
- Identity and transformation
- **Source:** Project Gutenberg, Internet Archive

**Dante - The Divine Comedy**
- Journey through self and understanding
- Transformation and self-knowledge
- **Source:** Project Gutenberg

**Plato - The Republic / Phaedrus**
- Self-knowledge and the examined life
- Dialogue about understanding
- **Source:** Project Gutenberg, Internet Archive

**Marcus Aurelius - Meditations**
- Self-reflection and self-examination
- Understanding one's own mind
- **Source:** Project Gutenberg

### Modern Philosophy of Mind

**Daniel Dennett - Consciousness Explained**
- Contemporary exploration of consciousness
- Self-model and self-awareness

**Thomas Nagel - What Is It Like to Be a Bat?**
- Subjective experience and self-awareness
- Philosophy of mind essays

**David Chalmers - The Conscious Mind**
- Hard problem of consciousness
- Self and experience

---

## 📥 Where to Get Texts

### Free Sources

1. **Project Gutenberg** (https://www.gutenberg.org/)
   - Thousands of public domain texts
   - Philosophy, literature, classics
   - Plain text format

2. **Internet Archive** (https://archive.org/)
   - Books, texts, philosophy collections
   - Multiple formats

3. **Marxists Internet Archive** (https://www.marxists.org/)
   - Hegel, Marx, philosophical texts
   - Free translations

4. **Stanford Encyclopedia of Philosophy** (https://plato.stanford.edu/)
   - Academic articles (may need to extract text)

5. **MIT Classics Archive** (http://classics.mit.edu/)
   - Ancient Greek and Roman texts

### Your Own Texts

You can also:
- Copy/paste text from books you own
- Use PDFs (extract text first)
- Create your own curated collection

---

## 🚀 How to Add Texts

### Method 1: Simple - Add Single Text File

1. **Get your text file** (`.txt` format, UTF-8 encoding)

2. **Add it to training:**
   ```bash
   cd $NANOCHAT_ROOT
   python scripts/add_books_to_training.py --book path/to/your/text.txt
   ```

3. **The script will:**
   - Find the next available shard number
   - Convert text to parquet format
   - Add it to the training data directory
   - Show you the shard number it created

### Method 2: Add Multiple Texts

```bash
# Add multiple books at once
python scripts/add_books_to_training.py \
    --book hegel_phenomenology.txt \
    --book odyssey.txt \
    --book meditations.txt
```

### Method 3: Add All Texts from a Directory

```bash
# Put all your .txt files in a directory, then:
python scripts/add_books_to_training.py --directory /path/to/philosophy_texts/
```

### Method 4: Manual Parquet Creation

If you need more control:

```bash
python dev/create_custom_parquet.py \
    --input your_text.txt \
    --output ~/.cache/nanochat/base_data/philosophy_shard_00000.parquet
```

Or from stdin:
```bash
cat your_text.txt | python dev/create_custom_parquet.py \
    --output ~/.cache/nanochat/base_data/philosophy_shard_00000.parquet
```

---

## 📋 Text Format Requirements

### Format
- **File format:** Plain text (`.txt`)
- **Encoding:** UTF-8
- **Line breaks:** Paragraphs separated by double newlines (`\n\n`) or single newlines

### Structure
The script will automatically:
- Split by paragraphs (double newlines)
- If no double newlines, split by single newlines
- Each paragraph becomes a document in the parquet file

### Example Format
```
This is paragraph one. It can be multiple sentences.

This is paragraph two. It will be treated as a separate document.

This is paragraph three.
```

---

## 📊 Where Data Goes

**Training Data Directory:**
```
~/.cache/nanochat/base_data/
  or
$NANOCHAT_ROOT/.cache-nanochat/base_data/
```

**Parquet Files:**
- Named: `shard_00000.parquet`, `shard_00001.parquet`, etc.
- Automatically numbered sequentially
- Training will automatically load all parquet files in this directory

---

## ✅ Verification

After adding texts, verify they're in the training data:

```bash
# Check data directory
ls -lh ~/.cache/nanochat/base_data/*.parquet | tail -5

# Or check project-local cache
ls -lh $NANOCHAT_ROOT/.cache-nanochat/base_data/*.parquet | tail -5
```

---

## 🎯 Recommended Collection for Meta-Cognitive Scaffolding

**Core Philosophy of Mind:**
1. Hegel - Phenomenology of Spirit (excerpts or full)
2. Descartes - Meditations
3. Kant - Critique of Pure Reason (excerpts - it's long!)
4. Plato - The Republic (excerpts on self-knowledge)

**Journey to Self:**
5. Homer - The Odyssey
6. Dante - The Divine Comedy (excerpts)
7. Marcus Aurelius - Meditations

**Modern Philosophy:**
8. Nietzsche - Beyond Good and Evil (excerpts)
9. Contemporary philosophy of mind essays

**Total:** ~5-10 texts should provide good scaffolding without overwhelming the dataset.

---

## 💡 Tips

1. **Start Small:** Add 2-3 texts first, see how training goes
2. **Mix with Existing Data:** Philosophy texts work best mixed with other training data
3. **Quality over Quantity:** Better to have well-formatted, complete texts than many partial ones
4. **Check Format:** Make sure text is clean (no weird characters, proper encoding)
5. **Paragraph Structure:** Texts with clear paragraph breaks work best

---

## 🔄 Next Steps

1. **Gather Texts:** Download or prepare your philosophical texts
2. **Add to Training:** Use `add_books_to_training.py` script
3. **Start Training:** Begin next training run - model will automatically use new data
4. **Observe:** Watch for improved handling of meta-cognitive questions

---

## 📝 Example Workflow

```bash
# 1. Download or prepare texts
# (e.g., download from Project Gutenberg)

# 2. Add to training
cd $NANOCHAT_ROOT
python scripts/add_books_to_training.py \
    --book ~/Downloads/hegel_phenomenology.txt \
    --book ~/Downloads/odyssey.txt \
    --book ~/Downloads/meditations_marcus_aurelius.txt

# 3. Verify
ls -lh ~/.cache/nanochat/base_data/*.parquet | tail -5

# 4. Start training (will automatically include new data)
python -m scripts.base_train [your training args]
```

---

**Status:** Ready to use  
**Last Updated:** December 13, 2025
