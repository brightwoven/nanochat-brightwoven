#!/bin/bash
# UI Test Script

echo "=== UI COMPREHENSIVE TEST ==="
echo ""

# Test 1: Server Health
echo "1. Testing server health..."
HEALTH=$(curl -s http://localhost:8001/health)
if echo "$HEALTH" | grep -q '"status":"ok"'; then
    echo "   ✓ Server is healthy"
else
    echo "   ✗ Server health check failed"
    exit 1
fi
echo ""

# Test 2: Status Endpoint
echo "2. Testing status endpoint..."
STATUS=$(curl -s http://localhost:8001/exploration/status)
if echo "$STATUS" | grep -q '"status"'; then
    echo "   ✓ Status endpoint works"
    echo "$STATUS" | python3 -c "import json, sys; d = json.load(sys.stdin); print(f'   Training: {d.get(\"status\", {}).get(\"text\", \"unknown\")}')"
else
    echo "   ✗ Status endpoint failed"
    exit 1
fi
echo ""

# Test 3: Understanding Data Format
echo "3. Testing understanding data format..."
UNDERSTANDING=$(echo "$STATUS" | python3 -c "import json, sys; d = json.load(sys.stdin); print(json.dumps(d.get('understanding', {}), indent=2))")
if [ -n "$UNDERSTANDING" ]; then
    echo "   ✓ Understanding data structure exists"
    echo "$UNDERSTANDING" | head -5
else
    echo "   ⚠ No understanding data (expected if training complete)"
fi
echo ""

# Test 4: Chat Endpoint
echo "4. Testing chat endpoint..."
CHAT_RESPONSE=$(curl -s -X POST http://localhost:8001/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"messages": [{"role": "user", "content": "test"}], "max_tokens": 5}' 2>&1 | head -3)
if echo "$CHAT_RESPONSE" | grep -q "data:"; then
    echo "   ✓ Chat endpoint works (streaming response)"
else
    echo "   ✗ Chat endpoint failed or returned unexpected format"
    echo "   Response: $CHAT_RESPONSE"
fi
echo ""

# Test 5: UI HTML Structure
echo "5. Testing UI HTML structure..."
UI_HTML=$(curl -s http://localhost:8001/ | head -50)
if echo "$UI_HTML" | grep -q "Exploration Interface"; then
    echo "   ✓ UI HTML loads"
else
    echo "   ✗ UI HTML failed to load"
    exit 1
fi

# Check for key elements
if echo "$UI_HTML" | grep -q "understandingContent"; then
    echo "   ✓ Understanding panel exists"
else
    echo "   ✗ Understanding panel missing"
fi

if echo "$UI_HTML" | grep -q "featuresPanel"; then
    echo "   ✓ Features panel exists"
else
    echo "   ✗ Features panel missing"
fi

if echo "$UI_HTML" | grep -q "explorerPanel"; then
    echo "   ✓ Explorer panel exists"
else
    echo "   ✗ Explorer panel missing"
fi

if echo "$UI_HTML" | grep -q "chatContainer"; then
    echo "   ✓ Chat container exists"
else
    echo "   ✗ Chat container missing"
fi
echo ""

# Test 6: JavaScript Functions
echo "6. Testing JavaScript function definitions..."
if echo "$UI_HTML" | grep -q "function updateUnderstanding"; then
    echo "   ✓ updateUnderstanding function exists"
else
    echo "   ✗ updateUnderstanding function missing"
fi

if echo "$UI_HTML" | grep -q "function updateTrainingStatus"; then
    echo "   ✓ updateTrainingStatus function exists"
else
    echo "   ✗ updateTrainingStatus function missing"
fi

if echo "$UI_HTML" | grep -q "function switchTab"; then
    echo "   ✓ switchTab function exists"
else
    echo "   ✗ switchTab function missing"
fi

if echo "$UI_HTML" | grep -q "function sendMessage"; then
    echo "   ✓ sendMessage function exists"
else
    echo "   ✗ sendMessage function missing"
fi
echo ""

echo "=== TEST SUMMARY ==="
echo "All critical components tested."
echo "Open http://localhost:8001 in your browser to test UI interactivity."

