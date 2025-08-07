#!/usr/bin/env python3
"""
Biometric Authentication Demo Script
Tests the biometric authentication endpoints
"""

import requests
import json
import base64
import time

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "demo_user_123"

def test_device_capabilities():
    """Test device capability detection"""
    print("🔍 Testing device capabilities...")
    
    device_info = {
        "platform": "Android",
        "model": "Samsung Galaxy S21",
        "userAgent": "Mozilla/5.0 (Linux; Android 12; SM-G991B)",
        "language": "en"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/biometric/capabilities",
            json={"device_info": device_info},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Device capabilities detected:")
            for method, supported in data["capabilities"].items():
                status = "✅" if supported else "❌"
                print(f"   {status} {method}: {supported}")
            return data["capabilities"]
        else:
            print(f"❌ Failed to get capabilities: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error testing capabilities: {e}")
        return None

def test_biometric_enrollment():
    """Test biometric enrollment"""
    print("\n📝 Testing biometric enrollment...")
    
    # Simulate fingerprint data
    fingerprint_data = "simulated_fingerprint_template_data_12345"
    
    enrollment_data = {
        "user_id": TEST_USER_ID,
        "biometric_type": "fingerprint",
        "biometric_data": fingerprint_data,
        "device_info": {
            "platform": "Android",
            "model": "Samsung Galaxy S21"
        },
        "language": "en"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/biometric/enroll",
            json=enrollment_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("✅ Biometric enrollment successful!")
                print(f"   Biometric ID: {data.get('biometric_id', 'N/A')}")
                return True
            else:
                print(f"❌ Enrollment failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Enrollment request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during enrollment: {e}")
        return False

def test_biometric_verification():
    """Test biometric verification"""
    print("\n🔐 Testing biometric verification...")
    
    # Simulate fingerprint data (should match enrollment)
    fingerprint_data = "simulated_fingerprint_template_data_12345"
    
    verification_data = {
        "user_id": TEST_USER_ID,
        "biometric_type": "fingerprint",
        "biometric_data": fingerprint_data,
        "language": "en"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/biometric/verify",
            json=verification_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("✅ Biometric verification successful!")
                print(f"   Confidence score: {data.get('confidence_score', 'N/A')}")
                print(f"   Session token: {data.get('session_token', 'N/A')[:20]}...")
                return True
            else:
                print(f"❌ Verification failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Verification request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during verification: {e}")
        return False

def test_enrollment_status():
    """Test enrollment status check"""
    print("\n📊 Testing enrollment status...")
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/biometric/status/{TEST_USER_ID}",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("✅ Enrollment status retrieved!")
                print(f"   Total enrolled: {data.get('total_enrolled', 0)}")
                
                for bio in data.get("enrolled_biometrics", []):
                    print(f"   - {bio['type']}: {bio['enrolled_date']}")
                return True
            else:
                print(f"❌ Status check failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Status request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False

def test_face_recognition():
    """Test face recognition (simulated)"""
    print("\n📷 Testing face recognition...")
    
    # Simulate face image data (base64 encoded)
    face_image_data = base64.b64encode(b"simulated_face_image_data").decode()
    
    enrollment_data = {
        "user_id": f"{TEST_USER_ID}_face",
        "biometric_type": "face",
        "biometric_data": face_image_data,
        "device_info": {
            "platform": "iOS",
            "model": "iPhone 14"
        },
        "language": "en"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/biometric/enroll",
            json=enrollment_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("✅ Face recognition enrollment successful!")
                return True
            else:
                print(f"❌ Face enrollment failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Face enrollment request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during face enrollment: {e}")
        return False

def test_voice_recognition():
    """Test voice recognition (simulated)"""
    print("\n🎤 Testing voice recognition...")
    
    # Simulate voice data
    voice_data = "simulated_voice_audio_data_for_user_123"
    
    enrollment_data = {
        "user_id": f"{TEST_USER_ID}_voice",
        "biometric_type": "voice",
        "biometric_data": voice_data,
        "device_info": {
            "platform": "Android",
            "model": "Google Pixel 7"
        },
        "language": "hi"  # Test Hindi language
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/biometric/enroll",
            json=enrollment_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                print("✅ Voice recognition enrollment successful!")
                return True
            else:
                print(f"❌ Voice enrollment failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Voice enrollment request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during voice enrollment: {e}")
        return False

def test_multi_language():
    """Test multi-language support"""
    print("\n🌍 Testing multi-language support...")
    
    languages = ["en", "hi"]
    test_data = {
        "en": "simulated_english_voice_data",
        "hi": "simulated_hindi_voice_data"
    }
    
    for lang in languages:
        print(f"   Testing {lang} language...")
        
        enrollment_data = {
            "user_id": f"{TEST_USER_ID}_lang_{lang}",
            "biometric_type": "voice",
            "biometric_data": test_data[lang],
            "device_info": {"platform": "Android"},
            "language": lang
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/biometric/enroll",
                json=enrollment_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data["success"]:
                    print(f"   ✅ {lang} enrollment successful!")
                else:
                    print(f"   ❌ {lang} enrollment failed")
            else:
                print(f"   ❌ {lang} request failed: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error with {lang}: {e}")

def main():
    """Run all biometric authentication tests"""
    print("🚀 Starting Biometric Authentication Demo")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("❌ Server not responding properly")
            return
    except:
        print("❌ Cannot connect to server. Make sure it's running on localhost:8000")
        return
    
    print("✅ Server is running")
    
    # Run tests
    tests = [
        ("Device Capabilities", test_device_capabilities),
        ("Fingerprint Enrollment", test_biometric_enrollment),
        ("Fingerprint Verification", test_biometric_verification),
        ("Enrollment Status", test_enrollment_status),
        ("Face Recognition", test_face_recognition),
        ("Voice Recognition", test_voice_recognition),
        ("Multi-language Support", test_multi_language)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 Test Summary")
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
        print("🎉 All tests passed! Biometric authentication is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")

if __name__ == "__main__":
    main() 