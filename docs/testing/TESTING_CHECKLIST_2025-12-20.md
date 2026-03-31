# Testing Checklist - Exploration UI Features

**Date:** 2025-12-20  
**Purpose:** Comprehensive testing of all new features

---

## Pre-Testing Setup

### 1. Start Control Panel
```bash
./scripts/start_control_panel.sh
```
- [ ] Control panel starts successfully
- [ ] Accessible at http://localhost:8000
- [ ] Shows server status (running/stopped)

### 2. Start Exploration Server (via Control Panel or Script)
```bash
# Via control panel: Click "Start Server" button
# OR via script:
./scripts/start_exploration.sh
```
- [ ] Server starts successfully
- [ ] Accessible at http://localhost:8001
- [ ] Health check returns OK

---

## Test 1: Control Panel

### 1.1 Homepage Display
- [ ] Open http://localhost:8000
- [ ] See "nanoChat Exploration Control Panel"
- [ ] See server status indicator (green if running, gray if stopped)
- [ ] See three buttons: Start Server, Stop Server, Open Exploration

### 1.2 Start Server
- [ ] Click "Start Server" button
- [ ] See "Starting server..." message
- [ ] Status updates to "Running" after a few seconds
- [ ] "Start Server" button becomes disabled
- [ ] "Stop Server" and "Open Exploration" buttons become enabled

### 1.3 Stop Server
- [ ] Click "Stop Server" button
- [ ] See "Stopping server..." message
- [ ] Status updates to "Stopped" after a few seconds
- [ ] "Stop Server" button becomes disabled
- [ ] "Start Server" button becomes enabled

### 1.4 Open Exploration
- [ ] Click "Open Exploration" button
- [ ] Opens http://localhost:8001 in new tab
- [ ] Exploration UI loads correctly

---

## Test 2: File Upload

### 2.1 Upload Button
- [ ] See upload button (📤) in chat input area
- [ ] Button is clickable
- [ ] Clicking opens file picker

### 2.2 Upload PDF
- [ ] Upload a PDF file
- [ ] See "📤 Uploading..." message
- [ ] See "📎 Uploaded: [filename]" message
- [ ] See PDF text extraction (if pdfplumber/PyPDF2 installed)
- [ ] See file preview with PDF icon
- [ ] File appears in Files tab

### 2.3 Upload Image
- [ ] Upload an image (jpg, png, etc.)
- [ ] See upload progress
- [ ] See image preview in chat
- [ ] See OCR text (if pytesseract installed)
- [ ] File appears in Files tab

### 2.4 Upload Audio
- [ ] Upload an audio file (mp3, wav, etc.)
- [ ] See upload progress
- [ ] See transcription (if whisper installed)
- [ ] File appears in Files tab

### 2.5 Upload Text File
- [ ] Upload a .txt or .md file
- [ ] See upload progress
- [ ] See text content preview
- [ ] File appears in Files tab

### 2.6 Multiple Files
- [ ] Upload multiple files at once
- [ ] All files upload successfully
- [ ] All files appear in chat
- [ ] All files appear in Files tab

---

## Test 3: File Browser

### 3.1 Files Tab
- [ ] Click "Files" tab in sidebar
- [ ] Tab becomes active
- [ ] Files list loads
- [ ] See all uploaded files

### 3.2 File Display
- [ ] Each file shows:
  - [ ] File name
  - [ ] File size
  - [ ] Upload date
  - [ ] Open button
  - [ ] Delete button

### 3.3 Open File
- [ ] Click "Open" button on a file
- [ ] File opens in new tab
- [ ] File displays correctly

### 3.4 Delete File
- [ ] Click "Delete" button on a file
- [ ] Confirmation dialog appears
- [ ] After confirming, file is deleted
- [ ] File disappears from list

### 3.5 Refresh Files
- [ ] Upload a new file
- [ ] Click "Refresh" button in Files tab
- [ ] New file appears in list

---

## Test 4: Voice-to-Text

### 4.1 Voice Button
- [ ] See voice button (🎤) in chat input area
- [ ] Button is clickable

### 4.2 Start Recording
- [ ] Click voice button
- [ ] Button turns red (recording state)
- [ ] See "🎤 Voice recording started..." message
- [ ] Browser asks for microphone permission (if first time)

### 4.3 Recording
- [ ] Speak into microphone
- [ ] See transcribed text appearing in chat input
- [ ] Text appears in real-time (interim results)
- [ ] Final text appears when you stop speaking

### 4.4 Stop Recording
- [ ] Click voice button again
- [ ] Recording stops
- [ ] Button returns to normal state
- [ ] See "🎤 Voice recording stopped" message
- [ ] Transcribed text remains in input field

### 4.5 Send Voice Text
- [ ] After recording, send message
- [ ] Message contains transcribed text
- [ ] Model responds to voice input

---

## Test 5: File Processing Display

### 5.1 PDF Text Extraction
- [ ] Upload PDF with text
- [ ] See "📄 PDF Text (X pages):" in chat
- [ ] See text preview (first 200 chars)
- [ ] Full text available for model context

### 5.2 Image OCR
- [ ] Upload image with text
- [ ] See "🔍 Extracted Text:" in chat (if OCR available)
- [ ] See extracted text
- [ ] Text available for model context

### 5.3 Audio Transcription
- [ ] Upload audio file
- [ ] See "🎤 Transcription:" in chat (if whisper available)
- [ ] See transcribed text
- [ ] Text available for model context

### 5.4 Model Context
- [ ] Upload a file
- [ ] Send a message referencing the file
- [ ] Model can see and reference file content
- [ ] Model responds appropriately

---

## Test 6: Chat Integration

### 6.1 File in Conversation
- [ ] Upload a file
- [ ] Send a message
- [ ] File is included in message context
- [ ] Model can reference the file

### 6.2 Multiple Files
- [ ] Upload multiple files
- [ ] Send a message
- [ ] All files included in context
- [ ] Model can reference all files

### 6.3 File + Text
- [ ] Upload a file
- [ ] Type a message
- [ ] Send both together
- [ ] Model sees both file and text

---

## Test 7: Error Handling

### 7.1 Invalid File
- [ ] Try to upload unsupported file type
- [ ] See appropriate error message
- [ ] System handles gracefully

### 7.2 Large File
- [ ] Try to upload very large file (>100MB)
- [ ] See appropriate error or warning
- [ ] System handles gracefully

### 7.3 Network Error
- [ ] Disconnect network (if testing offline)
- [ ] Try to upload file
- [ ] See appropriate error message
- [ ] System handles gracefully

### 7.4 Voice Permission Denied
- [ ] Deny microphone permission
- [ ] Try to use voice-to-text
- [ ] See appropriate error message
- [ ] System handles gracefully

---

## Test 8: Hardware Monitoring (Backend)

### 8.1 Hardware Status Endpoint
```bash
curl http://localhost:8001/api/hardware/status
```
- [ ] Endpoint responds
- [ ] Returns CPU info
- [ ] Returns GPU info (if available)
- [ ] Returns process info
- [ ] Returns efficiency metrics

### 8.2 GPU Information
- [ ] GPU utilization shown
- [ ] GPU memory usage shown
- [ ] Temperature shown (if available)
- [ ] Power draw shown (if available)

### 8.3 CPU Information
- [ ] CPU usage shown
- [ ] Memory usage shown
- [ ] Swap usage shown

### 8.4 Process Information
- [ ] nanoChat processes listed
- [ ] Process details shown (PID, CPU%, memory)

---

## Test 9: Loss Tracking (Backend)

### 9.1 Loss History Endpoint
```bash
curl http://localhost:8001/api/loss/history
```
- [ ] Endpoint responds
- [ ] Returns loss history array
- [ ] Returns current loss
- [ ] Returns current step

---

## Test 10: Benchmark Endpoints (Backend)

### 10.1 Run Benchmark
```bash
curl -X POST "http://localhost:8001/benchmarks/run?step=7020&model_tag=d12&tasks=ARC-Easy"
```
- [ ] Endpoint responds
- [ ] Returns benchmark ID
- [ ] Benchmark starts (check logs)

### 10.2 Get Results
```bash
curl http://localhost:8001/benchmarks/results/[benchmark_id]
```
- [ ] Endpoint responds
- [ ] Returns benchmark output
- [ ] Returns results (if available)

---

## Known Issues / Notes

### Optional Dependencies
- PDF extraction requires: `pdfplumber` or `PyPDF2`
- Image OCR requires: `pytesseract` + `Pillow`
- Audio transcription requires: `whisper` or `speech_recognition`
- Voice-to-text: Uses browser Web Speech API (no server dependency)

### Browser Compatibility
- Voice-to-text: Works in Chrome/Edge (WebKit Speech API)
- May not work in Firefox (different API)
- Safari support varies

---

## Test Results

**Date:** _____________  
**Tester:** _____________  
**Browser:** _____________  
**OS:** _____________

### Summary
- [ ] All critical features working
- [ ] All optional features working (if dependencies installed)
- [ ] No blocking errors
- [ ] Performance acceptable

### Issues Found
1. 
2. 
3. 

### Next Steps
- [ ] Fix any critical issues
- [ ] Document any limitations
- [ ] Proceed to next features

---

## Quick Test Commands

```bash
# Check servers
curl http://localhost:8000/api/status  # Control panel
curl http://localhost:8001/health      # Exploration server

# Test endpoints
curl http://localhost:8001/api/hardware/status
curl http://localhost:8001/api/loss/history
curl http://localhost:8001/api/files/list

# Check logs
tail -f /tmp/exploration_server.log
```

---

**Ready to test!** Start with the control panel, then move through each test systematically.

