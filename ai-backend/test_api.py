"""
Test script for Medora AI Backend API
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_register():
    """Test user registration"""
    print("Testing user registration...")
    user_data = {
        "email": "demo@medora.ai",
        "username": "demo",
        "full_name": "Demo User",
        "password": "demo123",
        "role": "Patient",
        "preferred_language": "en"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Token: {result['access_token']}")
        print(f"User: {result['user']['full_name']}")
        return result['access_token']
    else:
        print(f"Error: {response.json()}")
        return None

def test_login():
    """Test user login"""
    print("Testing user login...")
    login_data = {
        "email": "demo@medora.ai",
        "password": "demo123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Token: {result['access_token']}")
        print(f"User: {result['user']['full_name']}")
        return result['access_token']
    else:
        print(f"Error: {response.json()}")
        return None

def test_chat(token):
    """Test AI chat"""
    print("Testing AI chat...")
    headers = {"Authorization": f"Bearer {token}"}
    chat_data = {
        "message": "Hello, I have a headache",
        "language": "en"
    }
    
    response = requests.post(f"{BASE_URL}/conversation/chat", json=chat_data, headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"AI Response: {result['response']}")
        print(f"Intent: {result['intent']}")
    else:
        print(f"Error: {response.json()}")
    print()

def test_profile(token):
    """Test user profile"""
    print("Testing user profile...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/user/profile", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"User: {result['full_name']}")
        print(f"Email: {result['email']}")
        print(f"Role: {result['role']}")
    else:
        print(f"Error: {response.json()}")
    print()

def test_medical_analysis(token):
    """Test medical image analysis"""
    print("Testing medical image analysis...")
    headers = {"Authorization": f"Bearer {token}"}
    analysis_data = {
        "image_type": "xray",
        "image_data": "base64_encoded_image_data"
    }
    
    response = requests.post(f"{BASE_URL}/medical/analyze-image", json=analysis_data, headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Analysis ID: {result['analysis_id']}")
        print(f"Findings: {result['analysis_result']['findings']}")
        print(f"Confidence: {result['confidence_score']}")
    else:
        print(f"Error: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("=== Medora AI Backend API Tests ===\n")
    
    # Test health endpoint
    test_health()
    
    # Test registration
    token = test_register()
    if not token:
        # Try login if registration fails (user might already exist)
        token = test_login()
    
    if token:
        # Test other endpoints
        test_chat(token)
        test_profile(token)
        test_medical_analysis(token)
        
        print("=== All tests completed! ===")
        print(f"Backend is running at: {BASE_URL}")
        print("You can now use the webapp at http://localhost:3000")
    else:
        print("Failed to get authentication token")

if __name__ == "__main__":
    main() 