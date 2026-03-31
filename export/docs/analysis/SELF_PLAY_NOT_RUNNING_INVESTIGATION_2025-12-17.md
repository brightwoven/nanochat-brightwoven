# Self-Play Not Running Investigation

**Date:** 2025-12-17  
**Issue:** Self-play hasn't been running for the last few training runs, even though it worked before.

---

## Findings

### Current Status
- **Self-play traces:** Only 2 traces with step numbers (18,000 and 19,000 from earlier run)
- **Step 25,000:** Should have triggered but didn't (no trace found)
- **Step 26,000:** Will trigger in current run (if it reaches that step)
- **Current step:** ~25,879 (hasn't reached 26,000 yet)

### Self-Play Condition
Self-play runs when ALL of these are true:
1. `self_play_every > 0` ✅ (set to 1000)
2. `step > 0` ✅ (we're at step 25,000+)
3. `step % self_play_every == 0` ✅ (25,000 % 1000 == 0)
4. `master_process` ❓ (this is `ddp_rank == 0`)

### What Changed
- **Journal writing integration added** - But this shouldn't prevent self-play from running
- **Better error logging added** - Will help diagnose issues

---

## Debug Logging Added

Added debug logging to see what's happening:

```python
# Debug: Log condition check every 100 steps near trigger points
if self_play_every > 0 and step > 0 and (step % 100 == 0 or step % self_play_every < 10):
    debug_msg = f"Step {step:05d} | Self-play check: self_play_every={self_play_every}, step % self_play_every={step % self_play_every}, master_process={master_process}"
    if step % self_play_every == 0:
        print0(debug_msg + " ⚠️ SHOULD TRIGGER!")
    elif step % 100 == 0:
        print0(debug_msg)
```

**What this will show:**
- Every 100 steps: Current values of all conditions
- At trigger steps (26,000, 27,000, etc.): Clear message if it should trigger
- Will reveal if `master_process` is False or if another condition is failing

---

## Possible Causes

### 1. `master_process` is False
**Most likely cause** - If `ddp_rank != 0`, self-play won't run.

**How to check:**
- Look for debug messages in log
- Check if other master_process-only features are working (checkpointing, logging, etc.)

**Why this might happen:**
- If training is somehow running in multi-GPU mode
- If process rank changed somehow

### 2. Silent Exception
**Possible** - Self-play might be failing silently before logging.

**Fix:** Already added - now always prints traceback on failure.

### 3. GPU Memory Check Failing
**Possible** - But user says GPU shouldn't be an issue.

**Fix:** Already improved - now shows actual free memory when skipping.

### 4. Step Counter Issue
**Unlikely** - Step counter seems correct (25,020 → 25,879).

---

## Next Steps

### 1. Monitor Next Trigger (Step 26,000)
When training reaches step 26,000, check the log for:
- Debug messages showing condition values
- "⚠️ SHOULD TRIGGER!" message
- "Triggering self-play reflection..." message
- Any error messages

### 2. Check Log Messages
```bash
# Look for debug messages
grep "Self-play check" /tmp/base_training.log | tail -20

# Look for trigger attempts
grep -i "Triggering\|Skipping\|self-play" /tmp/base_training.log | tail -20
```

### 3. Verify master_process
Check if other master_process-only features are working:
- Checkpoint saving (should work)
- Training state JSON updates (should work)
- Understanding module logging (should work)

If these work, `master_process` is True, so the issue is elsewhere.

---

## What to Look For

**At step 26,000, you should see:**
```
Step 26000 | Self-play check: self_play_every=1000, step % self_play_every=0, master_process=True ⚠️ SHOULD TRIGGER!
Step 26000 | Triggering self-play reflection...
Step 26000 | ✅ Self-play reflection saved
```

**If you see:**
```
Step 26000 | Self-play check: self_play_every=1000, step % self_play_every=0, master_process=False ⚠️ SHOULD TRIGGER!
```
→ Then `master_process` is False, which is the problem.

**If you see:**
```
Step 26000 | Self-play check: self_play_every=1000, step % self_play_every=0, master_process=True ⚠️ SHOULD TRIGGER!
Step 26000 | ⚠️ Skipping self-play: insufficient GPU memory...
```
→ Then GPU memory is the issue.

**If you see nothing:**
→ Then the condition check itself isn't being reached (unlikely but possible).

---

## Summary

✅ **Debug logging added** - Will show what's happening at trigger steps  
✅ **Better error logging** - Always prints tracebacks  
✅ **Journal integration ready** - Will work when self-play runs  

**Next trigger:** Step 26,000 (in ~121 steps from current step 25,879)

The debug logging will reveal exactly why self-play isn't running. Once we see the debug messages at step 26,000, we'll know what's wrong and can fix it.
