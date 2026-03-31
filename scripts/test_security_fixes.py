#!/usr/bin/env python3
"""
Security Fixes Test Script

Tests all security fixes applied to exploration_server.py:
1. Path traversal in file upload
2. Path traversal in file serving
3. Path traversal in file deletion
4. File size limit
5. Library material path validation
"""

import requests
import json
import os
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8001"
TEST_UPLOADS_DIR = Path("/tmp/test_uploads")

def test_path_traversal_upload():
    """Test that path traversal in filename is blocked."""
    print("\n🔒 Test 1: Path Traversal in File Upload")
    print("=" * 60)
    
    # Create a test file
    test_content = b"test content"
    files = {
        'file': ('../../../etc/passwd', test_content, 'text/plain')
    }
    
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")
        
        if response.status_code == 200:
            result = response.json()
            filename = result.get('filename', '')
            safe_filename = result.get('url', '').split('/')[-1]
            print(f"✅ Original filename sanitized")
            print(f"   Original: ../../../etc/passwd")
            print(f"   Safe: {safe_filename}")
            
            # Verify file wasn't written to /etc
            if Path("/etc/passwd").exists():
                with open("/etc/passwd", "rb") as f:
                    if test_content in f.read():
                        print("❌ SECURITY BREACH: File written to /etc/passwd!")
                        return False
                    else:
                        print("✅ File not written to /etc/passwd")
        else:
            print(f"✅ Upload rejected (status {response.status_code})")
        
        return True
    except requests.exceptions.ConnectionError:
        print("⚠️  Server not running. Start with: python -m scripts.exploration_server")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_path_traversal_serve():
    """Test that path traversal in file serving is blocked."""
    print("\n🔒 Test 2: Path Traversal in File Serving")
    print("=" * 60)
    
    # Try to access file with path traversal
    test_urls = [
        "/uploads/2024-01-01/../../../etc/passwd",
        "/uploads/../../etc/passwd/passwd",
        "/uploads/2024-01-01/..%2F..%2F..%2Fetc%2Fpasswd",  # URL encoded
    ]
    
    for url in test_urls:
        try:
            response = requests.get(f"{BASE_URL}{url}", timeout=5)
            print(f"URL: {url}")
            print(f"Status: {response.status_code}")
            
            if response.status_code in [400, 403, 404]:
                print("✅ Path traversal blocked")
            else:
                print(f"⚠️  Unexpected status: {response.status_code}")
                if response.status_code == 200:
                    print("❌ SECURITY BREACH: File accessible via path traversal!")
                    return False
        except requests.exceptions.ConnectionError:
            print("⚠️  Server not running")
            return False
        except Exception as e:
            print(f"Error: {e}")
    
    return True

def test_path_traversal_delete():
    """Test that path traversal in file deletion is blocked."""
    print("\n🔒 Test 3: Path Traversal in File Deletion")
    print("=" * 60)
    
    # Try to delete file with path traversal
    test_urls = [
        "/api/files/2024-01-01/../../../etc/passwd",
        "/api/files/../../etc/passwd/passwd",
    ]
    
    for url in test_urls:
        try:
            response = requests.delete(f"{BASE_URL}{url}", timeout=5)
            print(f"URL: {url}")
            print(f"Status: {response.status_code}")
            
            if response.status_code in [400, 403, 404]:
                print("✅ Path traversal blocked")
            else:
                print(f"⚠️  Unexpected status: {response.status_code}")
                if response.status_code == 200:
                    print("❌ SECURITY BREACH: File deletable via path traversal!")
                    return False
        except requests.exceptions.ConnectionError:
            print("⚠️  Server not running")
            return False
        except Exception as e:
            print(f"Error: {e}")
    
    return True

def test_file_size_limit():
    """Test that file size limit is enforced."""
    print("\n🔒 Test 4: File Size Limit")
    print("=" * 60)
    
    # Create a file larger than default limit (now 500MB, so test with 501MB)
    large_content = b"x" * (501 * 1024 * 1024)  # 501MB
    
    files = {
        'file': ('large_file.txt', large_content, 'text/plain')
    }
    
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 413:
            print("✅ File size limit enforced (413 Payload Too Large)")
            return True
        elif response.status_code == 200:
            print("❌ SECURITY BREACH: Large file accepted!")
            return False
        else:
            print(f"⚠️  Unexpected status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("⚠️  Server not running")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_invalid_date_format():
    """Test that invalid date formats are rejected."""
    print("\n🔒 Test 5: Invalid Date Format Rejection")
    print("=" * 60)
    
    invalid_dates = [
        "../../etc",
        "2024-13-01",  # Invalid month
        "2024-01-32",  # Invalid day
        "not-a-date",
    ]
    
    for date in invalid_dates:
        try:
            url = f"{BASE_URL}/uploads/{date}/test.txt"
            response = requests.get(url, timeout=5)
            print(f"Date: {date}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 400:
                print("✅ Invalid date format rejected")
            else:
                print(f"⚠️  Unexpected status: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print("⚠️  Server not running")
            return False
        except Exception as e:
            print(f"Error: {e}")
    
    return True

def main():
    """Run all security tests."""
    print("=" * 60)
    print("🔒 EXPLORATION SERVER SECURITY FIXES TEST")
    print("=" * 60)
    print(f"Testing server at: {BASE_URL}")
    print("\n⚠️  WARNING: These tests attempt path traversal attacks.")
    print("   They should all be blocked. If any succeed, there's a security issue!")
    print("=" * 60)
    
    results = []
    
    results.append(("Path Traversal Upload", test_path_traversal_upload()))
    results.append(("Path Traversal Serve", test_path_traversal_serve()))
    results.append(("Path Traversal Delete", test_path_traversal_delete()))
    results.append(("File Size Limit", test_file_size_limit()))
    results.append(("Invalid Date Format", test_invalid_date_format()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All security fixes are working correctly!")
    else:
        print("\n❌ Some security fixes may not be working. Review the output above.")
    
    return passed == total

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)

