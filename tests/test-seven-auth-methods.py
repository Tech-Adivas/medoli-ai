#!/usr/bin/env python3
"""
Test Script for 7 Authentication Methods
Tests: Biometric, Mobile OTP, Email Login, Voice, Face, Emergency, Guest
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "demo_user_123"
TEST_MOBILE = "+919876543210"
TEST_EMAIL = "demo@medoli.ai"

def test_health_check():
    """Test if server is running"""
    print("🔍 Testing server health...")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
            return True
        else:
            print(f"❌ Server not responding properly: {response.status_code}")
            return False
    except:
        print("❌ Cannot connect to server. Make sure it's running on localhost:8000")
        return False

def test_biometric_auth():
    """Test biometric authentication"""
    print("\n🔐 Testing Biometric Authentication...")
    
    try:
        # Test device capabilities
        device_info = {
            "platform": "Android",
            "model": "Samsung Galaxy S21",
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/biometric/capabilities",
            json={"device_info": device_info},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Biometric capabilities: {data.get('supported_methods', [])}")
            return True
        else:
            print(f"   ❌ Biometric test failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Biometric test error: {e}")
        return False

def test_mobile_otp():
    """Test mobile OTP authentication"""
    print("\n📱 Testing Mobile OTP Authentication...")
    
    try:
        # Request OTP
        request_data = {
            "mobile": TEST_MOBILE,
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/auth/request-otp",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Mobile OTP request successful")
                return True
            else:
                print(f"   ❌ Mobile OTP request failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Mobile OTP request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Mobile OTP test error: {e}")
        return False

def test_email_login():
    """Test email OTP authentication"""
    print("\n✉️ Testing Email Login...")
    
    try:
        # Request email OTP
        request_data = {
            "email": TEST_EMAIL,
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/auth/request-email-otp",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Email OTP request successful")
                return True
            else:
                print(f"   ❌ Email OTP request failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Email OTP request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Email login test error: {e}")
        return False

def test_voice_auth():
    """Test voice authentication"""
    print("\n🎤 Testing Voice Authentication...")
    
    try:
        request_data = {
            "voice_data": "demo_user",
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/simple-auth/voice",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Voice authentication successful")
                return True
            else:
                print(f"   ❌ Voice authentication failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Voice authentication failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Voice auth test error: {e}")
        return False

def test_face_auth():
    """Test face authentication"""
    print("\n📷 Testing Face Authentication...")
    
    try:
        request_data = {
            "face_data": "demo_face",
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/simple-auth/face",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Face authentication successful")
                return True
            else:
                print(f"   ❌ Face authentication failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Face authentication failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Face auth test error: {e}")
        return False

def test_emergency_access():
    """Test emergency access"""
    print("\n🚨 Testing Emergency Access...")
    
    try:
        request_data = {
            "emergency_code": "911",
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/simple-auth/emergency",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Emergency access successful")
                return True
            else:
                print(f"   ❌ Emergency access failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Emergency access failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Emergency access test error: {e}")
        return False

def test_guest_access():
    """Test guest access"""
    print("\n👤 Testing Guest Access...")
    
    try:
        request_data = {
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/simple-auth/guest",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("   ✅ Guest access successful")
                return True
            else:
                print(f"   ❌ Guest access failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"   ❌ Guest access failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Guest access test error: {e}")
        return False

def test_auth_options():
    """Test authentication options endpoint"""
    print("\n📋 Testing Authentication Options...")
    
    try:
        request_data = {
            "language": "en"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/simple-auth/options",
            json=request_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            options = data.get('options', [])
            print(f"   ✅ Found {len(options)} authentication options:")
            
            for option in options:
                print(f"      - {option.get('text', 'Unknown')}: {option.get('description', 'No description')}")
            
            # Check if we have exactly 7 options
            if len(options) == 7:
                print("   ✅ All 7 authentication methods available")
                return True
            else:
                print(f"   ⚠️ Expected 7 options, found {len(options)}")
                return False
        else:
            print(f"   ❌ Auth options request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Auth options test error: {e}")
        return False

def main():
    """Run tests for all 7 authentication methods"""
    print("🚀 Testing 7 Authentication Methods")
    print("=" * 50)
    
    # Check server health first
    if not test_health_check():
        return
    
    # Test all 7 authentication methods
    tests = [
        ("Authentication Options", test_auth_options),
        ("Biometric Authentication", test_biometric_auth),
        ("Mobile OTP", test_mobile_otp),
        ("Email Login", test_email_login),
        ("Voice Authentication", test_voice_auth),
        ("Face Authentication", test_face_auth),
        ("Emergency Access", test_emergency_access),
        ("Guest Access", test_guest_access)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 50)
    print("📋 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All 7 authentication methods are working correctly!")
        print("\nAvailable Methods:")
        print("✅ Biometric (Fingerprint, Face, Voice)")
        print("✅ Mobile OTP (SMS verification)")
        print("✅ Email Login (Email verification)")
        print("✅ Voice (Voice recognition)")
        print("✅ Face (Face recognition)")
        print("✅ Emergency (Emergency access)")
        print("✅ Guest (Limited access)")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")

if __name__ == "__main__":
    main() 