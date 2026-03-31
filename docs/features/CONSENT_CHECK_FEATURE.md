# Consent Check Feature

## Overview

The consent check adds a "safety pause" after each understanding check, allowing you to review training health before proceeding. This gives you control over training progression and helps catch issues early.

## How It Works

After each understanding check, the system:
1. **Assesses training health** - Checks activations, loss, and patterns
2. **Shows consent status** - Displays whether training looks healthy
3. **Waits for confirmation** - Pauses and waits for your decision (if enabled)

## Enabling Consent Checks

Add `--understanding_require_consent=True` to your training command:

```bash
python -m scripts.base_train \
  --use_understanding=True \
  --understanding_every=10 \
  --understanding_require_consent=True
```

## Consent Status

### ✅ Good to Continue
- All layers show healthy activation norms
- Loss is in reasonable range
- No warning signs detected

**Action**: Training will wait for confirmation (or auto-continue after 30 seconds)

### ⚠️ Needs Review
- High or low activation norms detected
- Loss is suspiciously high or low
- Warning signs present

**Action**: Training pauses and requires explicit confirmation

## How to Give Consent

### Option 1: File-Based (Recommended)
Create a file to signal your decision:

```bash
# Continue training
touch /tmp/nanochat_continue

# Stop training
touch /tmp/nanochat_stop
```

### Option 2: Auto-Continue
Wait 30 seconds - training will automatically continue if no action is taken.

## Example Output

```
============================================================
Step 5: Understanding What's Happening
============================================================
Q: What is the model learning?
A: Model shows late_focused learning pattern
...

Q: Is everything good with training? (Consent Check)
A: Training looks healthy - safe to continue
   ✅ Status: GOOD TO CONTINUE
   Health Signals:
      ✓ layer_0 looks healthy (norm: 360.715)
      ✓ layer_2 looks healthy (norm: 360.263)
      ✓ layer_3 looks healthy (norm: 360.798)
      ✓ Loss looks reasonable (9.973)
   💡 Recommendation: Safe to continue training
============================================================

======================================================================
✅ Training looks healthy - Ready to continue
======================================================================
Options:
  1. Continue: Create file '/tmp/nanochat_continue' (or wait 30s to auto-continue)
  2. Stop: Create file '/tmp/nanochat_stop'
======================================================================

   ⏳ Auto-continuing in 25 seconds... (create /tmp/nanochat_continue to continue now)
```

## Use Cases

1. **Early Training Monitoring**: Check every step during first 100 steps
2. **Debugging Issues**: Pause when warnings appear
3. **Manual Review**: Review training health before proceeding
4. **Safety Net**: Catch issues before they become problems

## Philosophy

This aligns with the positive training philosophy:
- **Understand first**: See what's happening
- **Consent before action**: Confirm it's safe to continue
- **Human in the loop**: You maintain control
- **Safety by design**: Built-in pause mechanism

## Tips

- Use file-based consent for automation/scripts
- Review the health signals carefully when warnings appear
- The 30-second timeout prevents indefinite pauses
- You can always stop training by creating `/tmp/nanochat_stop`

