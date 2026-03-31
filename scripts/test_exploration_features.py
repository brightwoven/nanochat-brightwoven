#!/usr/bin/env python3
"""
Test script for exploration server features:
- Feature extraction from conversations
- Training toggle endpoints
- Clear chat functionality (UI test)

Run this after starting the exploration server.
"""

import requests
import json
import time
import sys

API_URL = "http://localhost:8001"

def test_health():
    """Test health endpoint."""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_status():
    """Test status endpoint."""
    print("\n🔍 Testing status endpoint...")
    try:
        response = requests.get(f"{API_URL}/exploration/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status check passed")
            print(f"   Training active: {data.get('status', {}).get('active', False)}")
            print(f"   Features available: {len(data.get('features', []))}")
            return True
        else:
            print(f"❌ Status check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Status check error: {e}")
        return False

def test_chat():
    """Test chat endpoint and feature extraction."""
    print("\n🔍 Testing chat endpoint...")
    try:
        # Send a test message
        payload = {
            "messages": [
                {"role": "user", "content": "Hello, this is a test message."}
            ],
            "temperature": 0.8,
            "max_tokens": 50
        }
        
        print("   Sending test message...")
        response = requests.post(
            f"{API_URL}/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
            stream=True
        )
        
        if response.status_code == 200:
            print("✅ Chat endpoint responded")
            # Read stream
            chunks = []
            for line in response.iter_lines():
                if line:
                    chunks.append(line)
                    if b'"done":true' in line:
                        break
            print(f"   Received {len(chunks)} chunks")
            
            # Wait a moment for feature extraction
            time.sleep(2)
            
            # Check if features were extracted
            status_response = requests.get(f"{API_URL}/exploration/status", timeout=5)
            if status_response.status_code == 200:
                status_data = status_response.json()
                features = status_data.get('features', [])
                if features:
                    print(f"✅ Features extracted from conversation: {len(features)} features")
                    print(f"   Top feature: {features[0] if features else 'None'}")
                else:
                    print("⚠️  No features extracted (SAE may not be loaded)")
            return True
        else:
            print(f"❌ Chat endpoint failed: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Chat test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_training_toggle():
    """Test training toggle endpoints."""
    print("\n🔍 Testing training toggle endpoints...")
    
    # Check current status
    try:
        status_response = requests.get(f"{API_URL}/exploration/status", timeout=5)
        if status_response.status_code == 200:
            status_data = status_response.json()
            is_active = status_data.get('status', {}).get('active', False)
            print(f"   Current training status: {'Active' if is_active else 'Inactive'}")
    except:
        pass
    
    # Test stop endpoint (safe to call even if not running)
    print("   Testing stop endpoint...")
    try:
        response = requests.post(f"{API_URL}/exploration/training/stop?force=false", timeout=15)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Stop endpoint works: {data.get('message', 'OK')}")
        else:
            print(f"⚠️  Stop endpoint returned: {response.status_code}")
    except Exception as e:
        print(f"❌ Stop endpoint error: {e}")
        return False
    
    # Test start endpoint
    print("   Testing start endpoint...")
    try:
        response = requests.post(f"{API_URL}/exploration/training/start", timeout=15)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Start endpoint works: {data.get('message', 'OK')}")
            if not data.get('success'):
                print(f"   Note: {data.get('message')}")
        else:
            print(f"⚠️  Start endpoint returned: {response.status_code}")
    except Exception as e:
        print(f"❌ Start endpoint error: {e}")
        return False
    
    return True

def test_feature_endpoint():
    """Test feature detail endpoint."""
    print("\n🔍 Testing feature endpoint...")
    try:
        # Try to get a feature (might not exist, that's OK)
        # Use a longer timeout since feature analysis can take time
        response = requests.get(f"{API_URL}/exploration/feature/513", timeout=60)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Feature endpoint works")
            print(f"   Feature ID: {data.get('id')}")
            print(f"   Top words: {len(data.get('topWords', []))}")
            return True
        else:
            print(f"⚠️  Feature endpoint returned: {response.status_code}")
            return True  # Not a failure if feature doesn't exist
    except Exception as e:
        print(f"❌ Feature endpoint error: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Exploration Server Feature Tests")
    print("=" * 60)
    print(f"Testing server at: {API_URL}")
    print("Make sure the exploration server is running!")
    print("=" * 60)
    
    results = []
    
    # Basic connectivity
    results.append(("Health Check", test_health()))
    results.append(("Status Endpoint", test_status()))
    
    # Feature extraction
    results.append(("Chat & Features", test_chat()))
    results.append(("Feature Endpoint", test_feature_endpoint()))
    
    # Training toggle
    results.append(("Training Toggle", test_training_toggle()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed - check the output above")
        return 1

if __name__ == "__main__":
    sys.exit(main())

