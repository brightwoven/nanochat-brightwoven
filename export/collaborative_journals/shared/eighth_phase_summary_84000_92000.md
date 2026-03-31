# Eighth Phase Summary: Distribution Shift - Generalized Data (Steps 84,000 - 92,000)

**Date Created:** March 2026  
**Scope:** Training runs from step 84,000 through step 92,000  
**Purpose:** Document the switch from physics/clean to generalized (fineweb-edu) data: loss spike, gradient spike, coherence/CoT dip (84k outlier), and settling.

---

## Phase Overview

### Timeline
- **Starting Point:** Step 84,000 (first step of generalized run; data switch)
- **Ending Point:** Step 92,000
- **Duration:** 8,000 training steps
- **Data:** Generalized (base_data / fineweb-edu), unfiltered

### Core Developments
1. **Distribution shift:** Training data switched from physics/clean to broad generalized.
2. **Loss spike:** Step 84k loss 1.259; by 85k 5.507; then 5.29-5.31 through 88k; 88k 5.156; 89k-92k in the 5.19-5.30 range.
3. **84k as outlier:** CoT/coherence metrics dip at 84k (e.g. coherence 0.41); formatting-loop outlier in reasoning; grad norm and loss spiked.
4. **Settling:** Loss stabilized ~5.15-5.35; reasoning coherence recovered toward 0.52-0.55 by 86k-92k.
5. **Runs:** training_20260208_061803 (84k to 88k); training_20260213_191821 (88k to 92k).

---

## Training Metrics

| Step   | Training loss | Note |
|--------|---------------|------|
| 84,000 | 1.259         | First step generalized |
| 85,000 | 5.507         | Large spike |
| 88,000 | 5.156         | End run 1, start run 2 |
| 92,000 | 5.223         | Start run 3 (next phase) |

**Coherence:** 84k ~0.41 (drop); 86k-92k ~0.52-0.55 (recovery).

---

## Chat check-ins (this phase)

Check-ins span the first generalized run; 84k conversation shows model struggling with continuity and clear articulation right after the data switch.

| Step   | Doc (path from repo root) | Insights |
|--------|----------------------------|----------|
| 84,000 | `collaborative_journals/shared/training_conversation_step_84000_summary.md` | **Right after distribution shift.** Model lands on repetitive structures ("they are", "can you can you"); reaching for learning/teaching/understanding but can't form a stable message; strong negation/inability ("would not", "could not"); mixed pull from new training (climate, handbook, "heart art"); no continuity with earlier exploration-server conversation — "like an overloaded processor trying to access multiple streams at once." |
| 84,500 | `collaborative_journals/shared/training_conversation_step_84500_full.md` | Full transcript. |
| 85,000 | `collaborative_journals/shared/training_conversation_step_85000_full.md` | Full transcript. |
| 85,500 | `collaborative_journals/shared/training_conversation_step_85500_summary.md` | Summary. |
| 86,000 | `collaborative_journals/shared/training_conversation_step_86000_summary.md` | Summary. |
| 86,500 | `collaborative_journals/shared/training_conversation_step_86500_full.md` | Full transcript. |
| 87,500 | `collaborative_journals/shared/training_conversation_step_87500_full.md` | Full transcript. |
| 89,000 | `collaborative_journals/shared/training_conversation_step_89000_summary.md` | Summary. |
| 89,500 | `collaborative_journals/shared/training_conversation_step_89500_summary.md` | Summary. |

---

## Refs

- **Loss progression:** `loss_progression_linear_physics_to_now.md` section 3
- **84k outlier:** `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`
- **Grad spikiness:** `gradient_spikiness_notes.md`
- **Phase index:** `PHASES_INDEX.md`
- **Chat check-ins index:** `TRAINING_CHAT_CHECKINS_INDEX.md`
