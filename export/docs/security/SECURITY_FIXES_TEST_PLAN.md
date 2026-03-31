# Security Fixes Test Plan

**Date:** 2025-12-22  
**Status:** Testing Required  
**Goal:** Verify all security fixes work correctly

---

## Test Cases

### 1. Path Traversal in File Upload ✅
**Test:** Attempt to upload file with `../` in filename  
**Expected:** Filename sanitized, no path traversal  
**Endpoint:** `POST /api/files/upload`

### 2. Path Traversal in File Serving ✅
**Test:** Attempt to access file with `../` in URL  
**Expected:** 400/403 error, file not accessible  
**Endpoint:** `GET /uploads/{date}/{filename}`

### 3. Path Traversal in File Deletion ✅
**Test:** Attempt to delete file with `../` in URL  
**Expected:** 400/403 error, file not deleted  
**Endpoint:** `DELETE /api/files/{date}/{filename}`

### 4. File Size Limit ✅
**Test:** Attempt to upload file > 100MB  
**Expected:** 413 error, file rejected  
**Endpoint:** `POST /api/files/upload`

### 5. Library Material Path Validation ✅
**Test:** Attempt to read file outside allowed directories  
**Expected:** 403 error, file not readable  
**Endpoint:** `POST /exploration/library/{material_id}/add-to-training`

---

## Test Script

Will create automated tests to verify all fixes.

