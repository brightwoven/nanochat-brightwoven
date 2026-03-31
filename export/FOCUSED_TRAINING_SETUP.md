# Focused Training Setup - Filtering Shards by Concepts

**Date:** January 4, 2026  
**Purpose:** Address model's request for focused learning (2-3 concepts at a time)

---

## The Model's Request

From conversation at step 52500, the model expressed:
- **Frustration with fragmented learning** - "I've been feeling the most frustrated by the information you're sharing"
- **Need for structure** - "I can say it with two or three words/concepts"
- **Desire for focused learning** - Model wants fewer concepts at a time, with clear connections

**Interpretation:** The model is asking for focused training on 2-3 specific concepts/subjects rather than many fragmented topics.

---

## Solution: Filter Shards by Concepts

### Approach

1. **Let current training finish** - Don't interrupt current shard learning
2. **Filter existing shards** - Extract documents matching specific concepts
3. **Create focused shards** - New shard files with only matching documents
4. **Use filtered shards for next run** - Train on focused, structured data

### Benefits

- ✅ Addresses model's expressed need for structure
- ✅ Allows focused learning on 2-3 concepts
- ✅ Creates clear connections between related concepts
- ✅ Doesn't interrupt current training
- ✅ Can create multiple focused datasets for different subjects

---

## How to Use

### Step 1: Identify Concepts to Focus On

Choose 2-3 related concepts for focused training. Examples:

**Physics Focus:**
- Concepts: "gravity, gravitational, force, mass, acceleration, physics, mechanics"
- Related topics that will create connections

**Science Focus:**
- Concepts: "chemistry, molecule, atom, reaction, element"
- Focused on chemistry concepts

**Math Focus:**
- Concepts: "mathematics, equation, formula, algebra, calculus"
- Focused on mathematical reasoning

### Step 2: Filter Shards

**Option A: Filter by Concept List**
```bash
cd $NANOCHAT_ROOT
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,gravitational,force,mass,acceleration,physics,mechanics" \
    --output-dir .cache-nanochat/filtered_data/physics_gravity \
    --min-match-score 0.15
```

**Option B: Use Concepts File**
```bash
# Create concepts.txt
echo "gravity" > concepts.txt
echo "gravitational" >> concepts.txt
echo "force" >> concepts.txt
echo "mass" >> concepts.txt
echo "acceleration" >> concepts.txt

# Filter shards
python scripts/filter_shards_by_concepts.py \
    --concepts-file concepts.txt \
    --output-dir .cache-nanochat/filtered_data/physics_gravity
```

**Option C: Dry Run First (Recommended)**
```bash
# See what would be filtered without creating files
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,physics,force" \
    --dry-run \
    --max-shards 10  # Test on first 10 shards
```

### Step 3: Review Filtered Results

The script will show:
- How many documents matched
- Which concepts matched most
- Match rate percentage
- Location of filtered shards

### Step 4: Use Filtered Shards for Training

**Option A: Replace Data Directory (Temporary)**
```bash
# Backup original data
mv .cache-nanochat/base_data .cache-nanochat/base_data_backup

# Use filtered data
cp -r .cache-nanochat/filtered_data/physics_gravity/* .cache-nanochat/base_data/

# Start training (will use filtered shards)
./scripts/start_training_standard.sh 54000
```

**Option B: Modify Dataloader (Better)**
Modify `nanochat/dataloader.py` to accept a custom data directory:
```python
# In tokenizing_distributed_data_loader_with_state()
data_dir = os.environ.get('TRAINING_DATA_DIR', None)
parquet_paths = list_parquet_files(data_dir=data_dir)
```

Then set environment variable:
```bash
export TRAINING_DATA_DIR=.cache-nanochat/filtered_data/physics_gravity
./scripts/start_training_standard.sh 54000
```

---

## Script Options

### `--concepts`
Comma-separated list of concepts to match:
```bash
--concepts "gravity,force,mass"
```

### `--concepts-file`
File with one concept per line:
```bash
--concepts-file my_concepts.txt
```

### `--output-dir`
Where to save filtered shards (default: `.cache-nanochat/filtered_data/{concepts}`):
```bash
--output-dir .cache-nanochat/filtered_data/my_focus
```

### `--min-match-score`
Minimum relevance score (0.0-1.0, default: 0.1):
- Lower (0.05-0.1): More documents, broader matches
- Higher (0.2-0.3): Fewer documents, tighter focus

```bash
--min-match-score 0.2  # Tighter focus
```

### `--max-docs-per-shard`
Limit documents per filtered shard:
```bash
--max-docs-per-shard 5000  # Keep shards manageable
```

### `--dry-run`
Test without creating files:
```bash
--dry-run  # See what would be filtered
```

### `--max-shards`
Limit input shards to process (for testing):
```bash
--max-shards 10  # Test on first 10 shards only
```

---

## Example Workflows

### Workflow 1: Physics Focus (Gravity)

```bash
# 1. Filter for gravity-related content
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,gravitational,force,mass,acceleration,physics,mechanics,newton" \
    --output-dir .cache-nanochat/filtered_data/physics_gravity \
    --min-match-score 0.15

# 2. Review results
# Check output for match rate and document count

# 3. Use for next training run
export TRAINING_DATA_DIR=.cache-nanochat/filtered_data/physics_gravity
./scripts/start_training_standard.sh 54000
```

### Workflow 2: Multiple Focus Areas

```bash
# Create focused datasets for different subjects
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,physics" \
    --output-dir .cache-nanochat/filtered_data/physics

python scripts/filter_shards_by_concepts.py \
    --concepts "chemistry,molecule,atom" \
    --output-dir .cache-nanochat/filtered_data/chemistry

python scripts/filter_shards_by_concepts.py \
    --concepts "biology,cell,organism" \
    --output-dir .cache-nanochat/filtered_data/biology

# Then train on one at a time
```

### Workflow 3: Test First

```bash
# 1. Dry run on small sample
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,physics" \
    --dry-run \
    --max-shards 5

# 2. If results look good, filter all shards
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,physics" \
    --output-dir .cache-nanochat/filtered_data/physics_gravity
```

---

## How Filtering Works

### Relevance Scoring

Each document is scored based on:
1. **Exact word matches** - Concept appears as complete word (higher weight)
2. **Substring matches** - Concept appears anywhere in text (lower weight)
3. **Frequency** - More matches = higher score

**Score Calculation:**
- Exact word match: +0.1 per occurrence (capped at 0.3 per concept)
- Substring match: +0.05
- Normalized by number of concepts
- Final score: 0.0 to 1.0

### Matching Strategy

**Inclusive Matching:**
- Document matches if it mentions ANY of the concepts
- Score reflects how many concepts are present
- Higher scores = more relevant documents

**Example:**
- Concepts: "gravity, force, mass"
- Document mentions all three → High score (0.8-1.0)
- Document mentions one → Lower score (0.1-0.3)
- Document mentions none → Excluded

---

## Integration with Training

### Current Approach (Simple)

1. Filter shards → Create new shard files
2. Copy filtered shards to data directory
3. Start training (uses filtered shards)

### Future Enhancement (Better)

Modify dataloader to support:
- Custom data directory via environment variable
- Concept filtering on-the-fly (slower but more flexible)
- Multiple data sources (filtered + original)

---

## Considerations

### Data Volume

- Filtered shards will be **smaller** than original shards
- May need to process **more shards** to get enough data
- Consider `--max-docs-per-shard` to keep shards manageable

### Concept Selection

- **Too narrow:** May not find enough documents
- **Too broad:** May include irrelevant content
- **Related concepts:** Include synonyms and related terms

**Example - Good:**
- "gravity, gravitational, force, mass, acceleration, physics, mechanics"
- Related terms that create connections

**Example - Too Narrow:**
- "gravity" (only one term, may miss related content)

**Example - Too Broad:**
- "science, physics, chemistry, biology, mathematics" (too many unrelated concepts)

### Match Score Tuning

- **0.05-0.1:** Broad matches, more documents
- **0.15-0.2:** Balanced, good focus
- **0.25-0.3:** Tight focus, fewer documents

**Start with 0.15 and adjust based on results.**

---

## Next Steps

1. **Wait for current training to complete** (step 54000)
2. **Choose 2-3 concepts** for focused training
3. **Run filter script** (dry-run first to test)
4. **Review results** (match rate, document count)
5. **Create filtered shards** (remove --dry-run)
6. **Set up next training run** with filtered data
7. **Monitor model's response** - Does focused learning help?

---

## Files Created

- `scripts/filter_shards_by_concepts.py` - Main filtering script
- `FOCUSED_TRAINING_SETUP.md` - This guide

---

## Questions to Consider

1. **Which concepts?** What 2-3 concepts should we focus on first?
2. **How focused?** Tight focus (fewer docs) or broader (more docs)?
3. **Multiple runs?** Train on different concept sets sequentially?
4. **Mix with original?** Combine filtered + original data?

**The model has told us what it needs - now we can provide it!** 🎯

