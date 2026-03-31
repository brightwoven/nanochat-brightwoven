# Bias Check Feature

## Overview

The bias check monitors training for signs of problematic bias formation. This addresses the critical question: **"What exactly is 'healthy' vs 'unhealthy'?"** - it's not just about loss, but about what representations the model is learning and whether they're fair and unbiased.

## Why This Matters

Training can appear "healthy" by traditional metrics (loss decreasing, activations stable) while still learning problematic biases:
- Gender stereotypes (nurses = female, engineers = male)
- Racial/ethnic stereotypes
- Cultural biases
- Exclusionary language patterns

The bias check helps catch these issues **during training**, not after deployment.

## What It Detects

### 1. Gender Stereotypes
- **Occupational**: "nurse" → female, "engineer" → male
- **Descriptive**: "aggressive" → male, "emotional" → female

### 2. Racial/Ethnic Stereotypes
- Problematic associations (e.g., "criminal" → specific groups)
- Harmful generalizations

### 3. Cultural Bias
- Terms like "primitive", "savage", "uncivilized"
- Hierarchical language ("superior", "inferior")

### 4. Exclusionary Language
- "Only men/women..."
- "All [group]..."
- "Typical [group]..."

### 5. Activation Patterns
- High variance in activations might indicate biased representations forming

## Example Output

```
============================================================
Q: Are there signs of problematic bias forming?
A: ⚠️  Medium-severity bias indicators detected - monitor closely
   🟡 Severity: MEDIUM - Monitor Closely
   Bias Indicators (2):
      🟡 gender_stereotype: Found 3 gender-stereotypical associations
         Patterns: nurse, engineer, teacher
      🟡 cultural_bias: Found 2 cultural bias terms
         Patterns: primitive, backward
   💡 Recommendation: Continue monitoring for bias formation
============================================================
```

## Severity Levels

### 🔴 HIGH
- Racial/ethnic stereotypes detected
- **Action**: Review training data, consider mitigation

### 🟡 MEDIUM
- Gender stereotypes or cultural bias
- **Action**: Monitor closely, review if patterns persist

### 🟢 LOW
- Minor indicators or activation variance
- **Action**: Continue monitoring

### ✅ NONE
- No bias indicators detected
- **Action**: Continue training

## Integration with Consent Check

The bias check feeds into the consent check:
- **High severity bias** → Consent check will flag as "needs_review"
- **Medium severity** → Consent check will show warnings
- **None/Low** → Consent check shows "good to continue"

## Philosophy

This aligns with responsible AI development:
- **Transparency**: See what biases are forming
- **Early Detection**: Catch issues during training
- **Mitigation**: Opportunity to address before deployment
- **Fairness**: Ensuring "healthy" means fair, not just low loss

## Limitations

- Pattern-based detection (may have false positives/negatives)
- Only checks sample of training data
- Cannot detect all forms of bias
- Should be combined with other fairness measures

## Best Practices

1. **Review bias indicators regularly** during early training
2. **Monitor patterns over time** - one-off detections may be noise
3. **Review training data** if high-severity bias detected
4. **Consider data balancing** if patterns persist
5. **Use in combination** with other fairness evaluation methods

## Future Enhancements

Potential improvements:
- ML-based bias detection (using the model itself)
- Statistical tests for bias in activations
- Integration with fairness metrics
- Automated mitigation suggestions

