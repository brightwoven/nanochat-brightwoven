#!/bin/bash
# Test script to diagnose monitor issues

echo "🔍 Testing Monitor Script"
echo "========================"
echo ""

echo "1. Checking Python version:"
python3 --version
echo ""

echo "2. Checking if script exists:"
if [ -f "scripts/monitor_progress.py" ]; then
    echo "   ✅ monitor_progress.py exists"
    ls -lh scripts/monitor_progress.py
else
    echo "   ❌ monitor_progress.py not found"
fi
echo ""

echo "3. Checking script permissions:"
ls -l scripts/monitor_progress.py
echo ""

echo "4. Testing Python imports:"
python3 -c "
import os
import sys
import time
import re
import json
from datetime import datetime
print('   ✅ All imports successful')
" 2>&1
echo ""

echo "5. Testing simple monitor:"
python3 scripts/simple_monitor.py 2>&1
echo ""

echo "6. Testing if we can read log file:"
if [ -f "/tmp/base_training.log" ]; then
    echo "   ✅ Log file exists"
    ls -lh /tmp/base_training.log
    echo "   First few lines:"
    head -3 /tmp/base_training.log | sed 's/^/      /'
else
    echo "   ❌ Log file not found"
fi
echo ""

echo "7. Testing process check:"
if pgrep -f "base_train" > /dev/null; then
    echo "   ✅ Training process found"
    pgrep -f "base_train" | head -1 | xargs ps -p
else
    echo "   ❌ Training process not found"
fi
echo ""

echo "✅ Test complete!"
echo ""
echo "If you see errors above, that's what needs to be fixed."

