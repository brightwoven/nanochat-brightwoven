# Quick Testing Guide

**Date:** 2025-12-20

## Current Status

✅ **python-multipart installed** - Required for file uploads  
⏳ **Server restarting** - Loading model (may take 30-60 seconds)

## Quick Test Steps

### 1. Wait for Server to Start
The exploration server needs time to load the model. Check if it's ready:

```bash
curl http://localhost:8001/health
```

When you see `{"status":"ok","ready":true,...}`, the server is ready.

### 2. Test in Browser

**Open:** http://localhost:8001

**Test these features:**

1. **File Upload**
   - Click the 📤 button
   - Upload a PDF, image, or text file
   - Check if file appears in chat
   - Check if processed content shows (PDF text, OCR, etc.)

2. **Files Tab**
   - Click "Files" tab in sidebar
   - See list of uploaded files
   - Try opening a file
   - Try deleting a file

3. **Voice-to-Text**
   - Click the 🎤 button
   - Allow microphone access
   - Speak something
   - See text appear in input
   - Click again to stop

4. **Control Panel** (Optional)
   ```bash
   ./scripts/start_control_panel.sh
   ```
   - Open http://localhost:8000
   - Test start/stop buttons

### 3. Test API Endpoints

```bash
# Hardware status
curl http://localhost:8001/api/hardware/status | python3 -m json.tool

# Loss history
curl http://localhost:8001/api/loss/history | python3 -m json.tool

# Files list
curl http://localhost:8001/api/files/list | python3 -m json.tool
```

## Known Issues

- Server takes 30-60 seconds to fully start (model loading)
- File processing requires optional dependencies:
  - PDF: `pdfplumber` or `PyPDF2`
  - OCR: `pytesseract` + `Pillow`
  - Audio: `whisper`
- Voice-to-text: Works in Chrome/Edge, may not work in Firefox

## If Something Doesn't Work

1. Check server logs: `tail -f /tmp/exploration_server.log`
2. Check browser console (F12) for errors
3. Verify server is running: `ps aux | grep exploration_server`
4. Restart server: `./scripts/stop_exploration.sh && ./scripts/start_exploration.sh`

## Next Steps After Testing

Once testing is complete:
- Document any issues found
- Fix critical bugs
- Move on to next features (Hardware Monitoring UI, Loss Tracking UI)

