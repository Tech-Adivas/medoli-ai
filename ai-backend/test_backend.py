#!/usr/bin/env python3
"""
Simple test script to verify backend endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the main health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health endpoint: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    endpoints = [
        "/api/v1/ps4-ps5-ps6/ps4/health",
        "/api/v1/ps4-ps5-ps6/ps4/sources",
        "/api/v1/auth/health",
        "/api/v1/users/health"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            print(f"{endpoint}: {response.status_code}")
            if response.status_code == 200:
                print(f"Response: {response.json()}")
            elif response.status_code == 401:
                print("Unauthorized (expected for protected endpoints)")
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"{endpoint} failed: {e}")

def test_ps4_search():
    """Test PS4 search endpoint"""
    try:
        # Test with authentication header
        headers = {
            "Authorization": "Bearer test_token_1234567890",
            "Content-Type": "application/json"
        }
        
        data = {
            "query": "test search",
            "category": "all",
            "max_results": 5
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/ps4-ps5-ps6/ps4/search",
            headers=headers,
            json=data
        )
        
        print(f"PS4 Search: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"PS4 search test failed: {e}")

if __name__ == "__main__":
    print("Testing backend endpoints...")
    print("=" * 50)
    
    # Test health endpoint
    if test_health():
        print("✅ Health endpoint working")
    else:
        print("❌ Health endpoint failed")
    
    print("\nTesting API endpoints...")
    test_api_endpoints()
    
    print("\nTesting PS4 search...")
    test_ps4_search()
    
    print("\nTest completed!") 