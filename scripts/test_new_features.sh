#!/bin/bash
# Quick test script for new features
# Tests all the new API endpoints

set -e

BASE_URL="http://localhost:8001"
CONTROL_URL="http://localhost:8000"

echo "🧪 Testing New Features"
echo "======================"
echo ""

# Test 1: Health check
echo "1. Testing health endpoint..."
if curl -s "$BASE_URL/health" > /dev/null; then
    echo "   ✅ Health check passed"
else
    echo "   ❌ Health check failed"
    exit 1
fi

# Test 2: Hardware status
echo ""
echo "2. Testing hardware status endpoint..."
RESPONSE=$(curl -s "$BASE_URL/api/hardware/status")
if echo "$RESPONSE" | grep -q "cpu"; then
    echo "   ✅ Hardware status endpoint working"
    echo "   CPU usage: $(echo "$RESPONSE" | grep -o '"usage_percent":[0-9.]*' | cut -d: -f2)%"
    if echo "$RESPONSE" | grep -q "gpu"; then
        echo "   GPU: Available"
    else
        echo "   GPU: Not available"
    fi
else
    echo "   ❌ Hardware status endpoint failed"
fi

# Test 3: Loss history
echo ""
echo "3. Testing loss history endpoint..."
RESPONSE=$(curl -s "$BASE_URL/api/loss/history")
if echo "$RESPONSE" | grep -q "loss_history"; then
    echo "   ✅ Loss history endpoint working"
    LOSS_COUNT=$(echo "$RESPONSE" | grep -o '"loss_history":\[.*\]' | grep -o '{' | wc -l)
    echo "   Loss data points: $LOSS_COUNT"
else
    echo "   ⚠️  Loss history endpoint returned unexpected format"
fi

# Test 4: Files list
echo ""
echo "4. Testing files list endpoint..."
RESPONSE=$(curl -s "$BASE_URL/api/files/list")
if echo "$RESPONSE" | grep -q "files"; then
    echo "   ✅ Files list endpoint working"
    FILE_COUNT=$(echo "$RESPONSE" | grep -o '"files":\[.*\]' | grep -o '{' | wc -l)
    echo "   Uploaded files: $FILE_COUNT"
else
    echo "   ⚠️  Files list endpoint returned unexpected format"
fi

# Test 5: Control panel (if running)
echo ""
echo "5. Testing control panel..."
if curl -s "$CONTROL_URL/api/status" > /dev/null 2>&1; then
    echo "   ✅ Control panel is running"
    RESPONSE=$(curl -s "$CONTROL_URL/api/status")
    if echo "$RESPONSE" | grep -q "running"; then
        STATUS=$(echo "$RESPONSE" | grep -o '"running":[^,]*' | cut -d: -f2)
        echo "   Exploration server status: $STATUS"
    fi
else
    echo "   ⚠️  Control panel not running (start with: ./scripts/start_control_panel.sh)"
fi

echo ""
echo "======================"
echo "✅ Basic endpoint tests complete!"
echo ""
echo "Next steps:"
echo "1. Open http://localhost:8001 in browser to test UI"
echo "2. Open http://localhost:8000 to test control panel (if started)"
echo "3. Try uploading files, using voice-to-text, etc."
echo ""
echo "See docs/testing/TESTING_CHECKLIST_2025-12-20.md for full test plan"

