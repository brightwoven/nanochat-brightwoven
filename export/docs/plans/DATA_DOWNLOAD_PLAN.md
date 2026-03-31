# Data Download Plan

## Current Status
- **Have**: 4 shards (~359MB, ~1B characters)
- **Dataset**: FineWeb-Edu 100BT (Karpathy's educational dataset)
- **Source**: `karpathy/fineweb-edu-100b-shuffle` on HuggingFace
- **Total Available**: 1822 shards (~182GB)

## Recommendations

### Option 1: Small Foundation (Recommended for Start)
- **8-16 shards** (~800MB-1.6GB)
- Good for testing and initial training
- Enough to see patterns form
- Quick download (~5-10 minutes)

### Option 2: Medium Foundation
- **32-64 shards** (~3-6GB)
- Better foundation for exploration
- More diverse concepts
- Download time: ~20-40 minutes

### Option 3: Full Training Set
- **240 shards** (~24GB) - what speedrun.sh uses for d20
- Complete foundation
- Best for serious training
- Download time: ~2-3 hours

## For Your Use Case

Since you want to:
- Build a foundation with quality educational data
- Then add your curated books (Odyssey, etc.)
- Let the model explore concepts

**Recommendation**: Download **16-32 shards** (~1.6-3GB)
- Enough for a solid foundation
- Not too long to download
- Can always add more later
- Your curated books will add the specialized knowledge

## Download Command

```bash
# Download 16 shards (recommended)
python -m nanochat.dataset -n 16

# Or download 32 shards (more comprehensive)
python -m nanochat.dataset -n 32
```

The code automatically downloads from the right HuggingFace dataset - no link needed!

