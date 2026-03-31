# Cleanup Ready to Execute

## What We'll Do

1. **Organize 80+ markdown files** into a clean `docs/` structure
2. **Move 8 test files** to `tests/diagnostics/`
3. **Keep essential files** in root for easy access
4. **Create documentation index** for easy navigation

## Safety

- ✅ **No deletions** - only moves files
- ✅ **Git tracked** - all moves are visible in git
- ✅ **Reversible** - easy to undo if needed
- ✅ **Dry run available** - can preview first

## Files That Will Stay in Root

These are the main entry points:
- `README.md` - Main project readme
- `PROJECT_GOALS_AND_APPROACH.md` - Core philosophy
- `QUICK_START_GUIDE.md` - Getting started
- `QUICK_REFERENCE.md` - Quick commands
- `TRAINING_IMPROVEMENTS_SUMMARY.md` - Recent improvements
- `COMPREHENSIVE_REVIEW_SUMMARY.md` - Full review
- `TIDY_UP_LIST.md` - Known issues
- `CLEANUP_PLAN.md` - This cleanup plan
- `CLEANUP_READY.md` - This file

## Directory Structure Created

```
docs/
├── guides/          # User guides and tutorials
├── features/        # Feature documentation
├── status/          # Historical status/troubleshooting
├── analysis/        # Analysis and results
├── plans/           # Planning documents
├── technical/       # Technical deep dives
├── misc/            # Miscellaneous
└── ui/              # UI documentation

tests/
└── diagnostics/     # Diagnostic test scripts
```

## How to Run

### Option 1: Preview First (Recommended)
```bash
# See what would be moved
cd $NANOCHAT_ROOT
./scripts/organize_docs.sh --dry-run  # (if we add this feature)
```

### Option 2: Execute Cleanup
```bash
cd $NANOCHAT_ROOT
./scripts/organize_docs.sh
```

### Option 3: Review Script First
```bash
cat scripts/organize_docs.sh
```

## After Cleanup

1. **Review the structure**: `ls -R docs/`
2. **Check git status**: `git status` (should show moves)
3. **Test that everything works**: Scripts and imports should still work
4. **Update any hardcoded paths**: If any code references moved files

## What Gets Moved

- **~60 markdown files** → `docs/` subdirectories
- **8 test files** → `tests/diagnostics/`
- **Total**: ~68 files organized

## Benefits

1. **Easier navigation** - Find docs quickly
2. **Cleaner root** - Only essential files visible
3. **Better organization** - Related docs grouped together
4. **Maintained history** - Nothing deleted, just organized

## Ready?

If you approve, I can run the cleanup script. Or you can review the script first and run it manually.

