# Features to Add for Next Training Run

**Last Updated:** January 6, 2025

---

## Reasoning for Language Modeling Tasks

### Overview
Add reasoning generation for LM tasks (like Lambda) during benchmark evaluation. This could help break repetitive loops by forcing meta-awareness, similar to how feature selection broke loops in conversation.

### Implementation Plan

**Phase 1: Simple Reasoning (Start Here)**
- Add `generate_lm_reasoning()` function in `nanochat/core_eval.py`
- Similar to existing `generate_reasoning()` for MC tasks
- Modify `evaluate_example()` to generate reasoning for LM tasks when `engine` is provided
- Simple prompt: "Why did you predict this word given the context?"
- **Benchmark-only** - not during training or every token

**Phase 2: Optional Feature Awareness (If Phase 1 Works)**
- Add top 3 active SAE features to reasoning prompt
- Make it optional via flag: `include_feature_awareness=False`
- Connects to SAE feature work

### Reference
- Full analysis: `docs/analysis/REASONING_FOR_LM_TASKS_REPETITION_BREAKER.md`
- Connection to loop escape: `collaborative_journals/shared/LOOP_ESCAPE_AND_BASIN_EXPLORATION.md`

### Benefits
- Helps model "flex meta-awareness muscle"
- Controlled environment (benchmarks only)
- Not expensive (only during evaluation)
- Could reduce repetition in LM task predictions

---

## Notes
- Start with Phase 1 (simple reasoning)
- Test if it helps with repetition
- Consider Phase 2 (feature awareness) only if Phase 1 shows benefits

