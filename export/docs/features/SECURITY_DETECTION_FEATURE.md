# Security Pattern Detection During Training

## Overview

The understanding module now includes **security pattern detection** that can identify vulnerabilities and problematic patterns in training data as the model learns. This aligns with the positive training philosophy: the model can "see" and flag security issues in what it's learning from, helping protect the training process.

## How It Works

During training, when the understanding module checks in (every `understanding_every` steps), it:

1. **Extracts activations** - Understands what the model is learning
2. **Analyzes content** - Decodes a sample of the training batch
3. **Detects patterns** - Scans for security vulnerabilities and dangerous patterns
4. **Flags concerns** - Reports findings without interrupting training

## Detected Patterns

The system detects several categories of security concerns:

### High Severity
- **Code Injection**: `eval()`, `exec()`, `__import__`, `compile()`, `os.system`, `subprocess`, `shell=True`, `pickle.load`, `torch.load` without `weights_only=True`
- **Path Traversal**: `../`, `..\\`, `/etc/`, `C:\\Windows`, `~/.ssh`, `/root`

### Medium Severity
- **SQL Injection**: `'; DROP`, `UNION SELECT`, `OR 1=1`, `--`, `/*`, `xp_cmdshell`
- **XSS Patterns**: `<script`, `javascript:`, `onerror=`, `onload=`, `<iframe`
- **Sensitive Data**: `password`, `api_key`, `secret`, `token`, `private_key`, `credential`
- **Unsafe File Ops**: `open()`, `file()`, `rm -rf`, `del /f`, `shutil.rmtree`, `os.remove`

## Example Output

When a security pattern is detected during training:

```
============================================================
Step 100: Understanding What's Happening
============================================================
Q: Are there any concerns?
A: Found 1 potential concerns
   🔒 SECURITY: code_injection pattern detected: 'eval(' (severity: high)
      Context: def calculate(x): return eval(x)...
```

## Integration

The security detection is automatically enabled when:
- `--use_understanding=True` is set
- A tokenizer is available (passed to `ask_questions()`)

In `base_train.py`, the tokenizer is automatically passed to enable this feature.

## Philosophy

This feature embodies the positive training philosophy:
- **Observe**: The model can see what it's learning
- **Understand**: It identifies potential security issues
- **Protect**: Flags concerns for review (doesn't interrupt training)
- **Guide**: Helps ensure training data quality

## Future Enhancements

Potential improvements:
1. **ML-based detection**: Use the model itself to detect more nuanced security issues
2. **Pattern learning**: Learn from flagged patterns to improve detection
3. **Integration with QCF**: Use security flags as quality signals for data filtering
4. **Contextual analysis**: Better understanding of when patterns are dangerous vs. educational

## Usage

No additional configuration needed! Just enable understanding monitoring:

```bash
python -m scripts.base_train --use_understanding=True --understanding_every=100
```

Security detection happens automatically when a tokenizer is available.

