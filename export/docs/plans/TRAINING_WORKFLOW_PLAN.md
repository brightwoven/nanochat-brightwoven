# Training Workflow Plan

## Your Vision: Slow, Exploratory Learning

You want to:
- **Chat with the model as it trains** - not just after
- **Use your own data** - books from Kiwix/Gutenberg (starting with The Odyssey)
- **Jump around topics** - like human learning (Odyssey → colors → physics → Hegel)
- **Interactive training** - see what it's learning in real-time

## Phase 0: Quick Test Run (Now)

**Goal**: Verify everything works with existing shards

**Steps**:
1. Quick base training test (small model, few iterations)
2. Verify understanding module works
3. Confirm all features functioning

**Time**: ~10-15 minutes

## Phase 0.5: Interactive Training Interface (Next Priority)

**Goal**: Build interface to chat with model during training

**What we need**:
1. **Training-aware chat interface**
   - Can interrupt training to chat
   - Shows current training state
   - Real-time understanding visualization

2. **Data integration**
   - Convert your books to training format
   - Paragraph-by-paragraph processing
   - Mix with existing data

3. **Interactive workflow**
   - Start training
   - Chat with model mid-training
   - See what it's learning
   - Adjust training based on conversations
   - Continue training

**This is Phase 3 from the plan** - but we're prioritizing it because it's core to your workflow!

## Your Data: Books from Kiwix/Gutenberg

**Format needed**:
- Paragraph-by-paragraph text
- Can mix different books/topics
- The model will learn from the diversity (like jumping from Odyssey to colors to physics)

**Integration**:
- Convert to Parquet format (we have `dev/create_custom_parquet.py`)
- Add to training data
- Model learns from your curated content

## The Workflow You Want

```
1. Start training on your data
   ↓
2. Model learns paragraph by paragraph
   ↓
3. You can chat with it anytime
   ↓
4. See what it's learning (understanding module)
   ↓
5. Adjust or continue training
   ↓
6. Repeat - slow, exploratory learning
```

## Next Steps

1. ✅ Quick test run (verify everything works)
2. 🎯 Build interactive training interface (Phase 0.5)
3. 📚 Integrate your custom data
4. 🚀 Start your slow, exploratory training workflow

This is going to be amazing - training while chatting, seeing what it learns in real-time, using your own curated data!

