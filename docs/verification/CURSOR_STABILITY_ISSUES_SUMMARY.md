# Cursor IDE Stability Issues - Complete Summary

**Date:** December 12, 2025  
**Status:** Multiple interconnected issues causing app instability

---

## 🚨 Executive Summary

Cursor IDE is experiencing multiple stability issues that are interconnected:
1. **Write tool creating CRLF files** (tool behavior change)
2. **Connection errors** (backend connectivity issues)
3. **Network timeouts** (frequent popups, backend connectivity)
4. **FileWatcher crashes** (mount timing race condition)
5. **High inotify usage** (system resource pressure)
6. **Extension host failures** (cascading from other issues)

**Overall Impact:** App feels like it's "resetting" or unstable, connection errors, network timeouts, FileWatcher crashes on startup.

**Timeline:** All issues started appearing on December 12, 2025, after Cursor restart at 05:09 (likely auto-update).

---

## 📋 Issue #1: Write Tool CRLF Line Endings

### Problem
- Write tool creates files with Windows-style CRLF (`\r\n`) instead of Unix LF (`\n`)
- Affects ALL files created by write tool on Dec 12, 2025
- Shell scripts won't execute correctly
- Inconsistent with project standards

### Root Cause
- **Timeline:** Clear transition point
  - Dec 10, 21:09: Last LF file created
  - Dec 12, 05:09: Cursor restarted
  - Dec 12, 05:27: First CRLF file created
- **Most likely:** Cursor auto-updated during restart (Dec 12, 05:09)
- Update changed write tool to default to CRLF for cross-platform compatibility
- User reports: No manual update performed

### Evidence
- All Dec 12 files have CRLF (8 files affected)
- All Dec 9-10 files have LF (correct)
- Python itself writes LF correctly (tested)
- Only write tool affected (not system-wide)

### Impact
- Shell scripts fail to execute
- Inconsistent line endings
- Could cause git issues

### Status
- ✅ **NOT malicious code injection** (verified)
- ⚠️ **Tool behavior bug** (needs fix)
- 📝 **Files need conversion** (CRLF → LF)

---

## 📋 Issue #2: Network Timeouts

### Problem
- Frequent network timeout popups in Cursor IDE
- Appears to be Cursor trying to connect to backend/update servers
- Not related to training code (no network operations in scripts)

### Root Cause
- Likely related to Cursor backend connectivity issues
- Possibly related to auto-update at 05:09
- Could be firewall/VPN interference
- Or general Cursor backend instability

### Evidence
- User reports: "happening so much today"
- Started after Cursor restart at 05:09
- No network operations in training code (wandb set to "dummy")
- Workspace is on local disk (not network mount)

### Impact
- Annoying popups
- May indicate Cursor backend connectivity issues
- Could affect auto-updates, telemetry, language server

### Status
- ⚠️ **Ongoing** - Symptom of broader Cursor instability
- ✅ **Not affecting training** - Training code has no network operations
- ✅ **Not critical** - Just popups, doesn't break functionality

---

## 📋 Issue #3: Connection Errors

### Problem
- Cursor showing "Connection Error" popups
- "Connection failed. If the problem persists, please check your internet connection or VPN"
- Intermittent connectivity to Cursor backend

### Root Cause
- Connection to `api2.cursor.sh` failing intermittently
- Could be network, firewall, or backend issues
- Network connectivity tests show OK (DNS and ping work)

### Impact
- FileWatcher needs backend connection → crashes when connection fails
- Extension host needs connection → exits when connection fails
- Workspace initialization may fail
- Auto-reconnection attempts feel like "resets"
- UI freezes during reconnection

### Evidence
- Connection error popup visible in UI
- FileWatcher crash correlates with connection issues
- Extension host exit correlates with connection issues

### Status
- ⚠️ **Active issue** (ongoing)
- 🔍 **Needs investigation** (firewall/proxy/VPN settings)

---

## 📋 Issue #4: FileWatcher Crash (CRITICAL)

### Problem
- FileWatcher process crashes on startup
- Error: `[UtilityProcess id: 1, type: fileWatcher, pid: 3545]: crashed with code 15 and reason 'killed'`
- Code 15 = SIGTERM (process was killed)

### Root Cause: **Mount Timing Race Condition** ⚠️

**Timeline:**
- 05:09:36 - Cursor starts, tries to open workspace
- 05:09:36 - **ENOENT error:** `$BRIGHTWOVEN_WORKSPACE` doesn't exist yet
- 05:09:45 - Drive finishes mounting (9 seconds later)
- 05:09:47 - FileWatcher crashes (11 seconds after startup)

**The Problem:**
- Workspace is on secondary SATA drive (`/dev/sda1`, labeled "bowie")
- Drive is auto-mounted by udisks2 (not in fstab)
- Cursor starts **BEFORE** drive finishes mounting
- FileWatcher tries to watch non-existent path → crashes

### Evidence
- Log shows ENOENT error at startup
- Path exists now (verified)
- Mount completed 9 seconds after Cursor started
- FileWatcher crashed 11 seconds after startup

### Impact
- File watching broken (no file change detection)
- Workspace initialization fails
- Cascades to other issues (extension host, connection errors)
- App feels unstable

### Status
- 🔴 **CRITICAL** - Root cause of instability
- 💡 **Fixable** - Need to ensure drive mounts before Cursor starts

---

## 📋 Issue #5: High Inotify Usage

### Problem
- Current inotify instances: **28,929**
- System limit: 65,536
- Usage: **44% of limit** (HIGH)

### Root Cause
- FileWatcher uses inotify for file watching
- Multiple processes watching files
- Could be contributing to FileWatcher crashes

### Impact
- System resource pressure
- Could hit limits if more watchers added
- May contribute to FileWatcher instability

### Status
- ⚠️ **Warning** - Not critical yet, but high
- 💡 **Monitor** - May need to increase limits

---

## 📋 Issue #6: Extension Host Exit

### Problem
- Extension host process exits unexpectedly
- Error: `Extension host with pid 3568 exited with code: 0, signal: unknown`
- Happens shortly after FileWatcher crash

### Root Cause
- Cascading failure from FileWatcher crash
- Extension host needs FileWatcher and backend connection
- When FileWatcher crashes, extension host can't function

### Impact
- Extensions don't work
- Language servers may fail
- IDE features broken

### Status
- ⚠️ **Symptom** - Caused by FileWatcher crash
- ✅ **Will fix** - When FileWatcher issue is resolved

---

## 📋 Issue #6: Workspace Path Error

### Problem
- Error at startup: `Invalid path provided: $BRIGHTWOVEN_WORKSPACE, ENOENT: no such file or directory`
- Path doesn't exist when Cursor tries to open it

### Root Cause
- Same as FileWatcher issue: mount timing race condition
- Cursor tries to open workspace before drive is mounted

### Impact
- Workspace fails to initialize
- Triggers FileWatcher crash
- Causes cascading failures

### Status
- ⚠️ **Symptom** - Same root cause as FileWatcher
- ✅ **Will fix** - When mount timing is fixed

---

## 🔗 How Issues Are Connected

```
Mount Timing Race Condition (ROOT CAUSE)
    ↓
Workspace Path Error (ENOENT)
    ↓
FileWatcher Crash
    ↓
Extension Host Exit
    ↓
Connection Errors (compounded)
    ↓
App Feels Unstable / "Resetting"
```

**Plus:**
- Write Tool CRLF Issue (separate, but discovered same day)
- High Inotify Usage (contributing factor)

---

## 🎯 Priority Fixes

### 1. **CRITICAL: Fix Mount Timing** (Fixes Issues #3, #5, #6)
- Ensure drive mounts before Cursor starts
- Options:
  - Add systemd dependency
  - Delay Cursor startup
  - Use fstab for earlier mount
  - Check mount status before opening workspace

### 2. **HIGH: Fix Connection Errors** (Fixes Issue #2)
- Check firewall/proxy/VPN settings
- Verify Cursor can reach `api2.cursor.sh`
- Check network stability

### 3. **MEDIUM: Fix Write Tool CRLF** (Fixes Issue #1)
- Convert affected files (CRLF → LF)
- Report bug to Cursor
- Use workaround (fix line endings after creation)

### 4. **LOW: Monitor Inotify** (Issue #4)
- Watch usage levels
- Increase limits if needed

---

## 📊 Files Affected by CRLF Issue

All created Dec 12, 2025:
- `scripts/test_selfplay_integration.sh` (CRLF)
- `docs/plans/TRAINING_WITH_SELFPLAY_PLAN.md` (CRLF)
- `docs/verification/PICKLE_LOADING_SECURITY_FIX.md` (CRLF)
- `docs/verification/PRE_TRAINING_SECURITY_AUDIT.md` (CRLF)
- `docs/verification/SCRIPTS_REDUNDANCY_ANALYSIS.md` (CRLF)
- `docs/verification/PROJECT_FAMILIARIZATION_SUMMARY.md` (CRLF)
- `docs/verification/PAST_TRAINING_RUNS_REVIEW.md` (CRLF)
- `docs/features/SELF_PLAY_SYSTEM.md` (CRLF)

---

## ✅ What's NOT Wrong

- ✅ **NOT malicious code injection** (verified)
- ✅ **NOT system compromise** (Python and system are normal)
- ✅ **NOT drive failure** (drive works fine, just timing issue)
- ✅ **NOT permanent damage** (all issues are fixable)

---

## 🔧 Recommended Actions

### Immediate
1. ✅ **Document issues** (this document)
2. 🔧 **Fix mount timing** (ensure drive mounts before Cursor)
3. 🔧 **Fix connection errors** (check network/firewall)
4. 🔧 **Convert CRLF files** (fix line endings)

### Short-term
1. Monitor FileWatcher stability
2. Check connection error frequency
3. Report write tool bug to Cursor
4. Consider increasing inotify limits if needed

### Long-term
1. Set up proper mount dependencies
2. Configure Cursor to wait for workspace path
3. Monitor system health

---

## 📝 Notes

- All issues discovered on Dec 12, 2025
- Cursor restarted at 05:09:35 (likely auto-update)
- Drive is secondary SATA drive (1TB, labeled "bowie")
- Workspace path: `$BRIGHTWOVEN_WORKSPACE`
- Cursor version: 2.1.49 (update available)

---

## 🎯 Conclusion

**Main Issue:** Mount timing race condition causing FileWatcher crash, which cascades into other problems.

**Secondary Issue:** Write tool behavior change (CRLF instead of LF).

**Overall:** Multiple interconnected issues making app feel unstable, but all are fixable. Root cause is the mount timing, which should be addressed first.
